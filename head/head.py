"""Pan-tilt head: URDF forward kinematics and a servo thread over nerd-servo-buddy's host protocol.

    from head import Kinematics, Head
    kin = Kinematics()                       # head/red_crash_head_rig.urdf
    T = kin.fk({"pan": 0.1, "tilt": -0.3})   # 4x4, base_footprint <- camera_color_optical_frame
    with Head() as h:                        # head/calibration.yaml; torque on at the present pose (no jump)
        h.set_target(pan=0.2, tilt=-0.4)     # radians, clamped; the thread slews toward it
        pan, tilt = h.joints_at(t)           # joint angles at a time.monotonic() time (interpolated history)

The servo thread sends a command every 20 ms, which also keeps the board's failsafe fed. Goals move toward the
target at no more than max_speed (rad/s), so a far target never makes a full-speed jump. On exit it stops sending:
the failsafe then holds the head lightly where it is (it doesn't go limp and drop the camera). Clear it with
`python head/host_link.py /dev/ttyUSB0 release`, or just start Head again.
"""
import bisect
import math
import threading
import time
import xml.etree.ElementTree as ET
from collections import deque
from pathlib import Path

import numpy as np
import yaml

from host_link import READ_REGISTER, WRITE_REGISTER, HostLink

HERE = Path(__file__).resolve().parent
TICKS_PER_RAD = 4096 / (2 * math.pi)


def _rpy(r, p, y):
    cr, sr, cp, sp, cy, sy = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(y), math.sin(y)
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                     [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                     [-sp, cp * sr, cp * cr]])


def _axis_angle(axis, a):
    x, y, z = axis / np.linalg.norm(axis)
    c, s, C = math.cos(a), math.sin(a), 1 - math.cos(a)
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
                     [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
                     [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


class Kinematics:
    """Serial chain from a URDF, root -> tip, with revolute and fixed joints."""

    def __init__(self, urdf=HERE / "red_crash_head_rig.urdf", root="base_footprint", tip="camera_color_optical_frame"):
        joints = {}
        for j in ET.parse(urdf).getroot().findall("joint"):
            o = j.find("origin")
            xyz = [float(v) for v in (o.get("xyz", "0 0 0") if o is not None else "0 0 0").split()]
            rpy = [float(v) for v in (o.get("rpy", "0 0 0") if o is not None else "0 0 0").split()]
            ax = j.find("axis")
            T = np.eye(4); T[:3, :3] = _rpy(*rpy); T[:3, 3] = xyz
            joints[j.find("child").get("link")] = dict(
                name=j.get("name"), type=j.get("type"), parent=j.find("parent").get("link"), T=T,
                axis=np.array([float(v) for v in ax.get("xyz").split()]) if ax is not None else None)
        self.chain, link = [], tip
        while link != root:
            self.chain.insert(0, joints[link])
            link = joints[link]["parent"]

    def fk(self, q):
        """q: {joint name: radians} -> 4x4 root <- tip."""
        T = np.eye(4)
        for j in self.chain:
            T = T @ j["T"]
            if j["type"] in ("revolute", "continuous"):
                R = np.eye(4); R[:3, :3] = _axis_angle(j["axis"], q[j["name"]])
                T = T @ R
        return T

    def aim_point(self, P, min_r=0.03):
        """Exact pan, tilt (rad) that put a root-frame point on the optical axis, accounting for the camera's
        offset from the tilt axis (u up, which matters a lot up close). The pan axis passes through the camera's
        plane, so pan = atan2(y, x); in that vertical plane the axis line from the camera at (-u sin t, u cos t)
        (relative to the tilt axis) along (cos t, sin t) passes the point (r, h) when h cos t - r sin t = u,
        i.e. t = atan2(h, r) - asin(u / rho). Returns (pan or None, tilt or None): pan None when the point is
        within min_r of the pan axis (ill-defined), tilt None when it is closer than u to the tilt axis."""
        if not hasattr(self, "_tilt_z"):
            j = {c["name"]: c for c in self.chain}
            self._tilt_z = sum(j[n]["T"][2, 3] for n in ("head_mount", "pan", "tilt"))
            self._u = j["camera_color_joint"]["T"][2, 3]
        x, y, z = P
        r, h = math.hypot(x, y), z - self._tilt_z
        rho = math.hypot(r, h)
        pan = math.atan2(y, x) if r >= min_r else None
        tilt = math.atan2(h, r) - math.asin(self._u / rho) if rho > self._u * 1.05 else None
        return pan, tilt

    @staticmethod
    def aim(direction):
        """Pan, tilt (rad) that point the optical axis along a root-frame direction (ignores the small offsets
        of the camera from the joint axes; repeated aiming at a fresh detection converges to exact centring)."""
        dx, dy, dz = direction
        return math.atan2(dy, dx), math.atan2(dz, math.hypot(dx, dy))


class Head:
    def __init__(self, cal=HERE / "calibration.yaml", max_speed=math.radians(60), period=0.02, allow_uncalibrated=False):
        c = yaml.safe_load(Path(cal).read_text())
        if not c.get("calibrated") and not allow_uncalibrated:
            raise RuntimeError(f"{cal} is not calibrated: run head/calibrate.py first")
        self.cal = c["joints"]
        self.port, self.max_speed, self.period = c.get("port", "/dev/ttyUSB0"), max_speed, period
        self.ids = {n: j["id"] for n, j in self.cal.items()}
        self.lock = threading.Lock()
        self.history = deque(maxlen=500)  # (t, {joint: rad}) from servo readback
        self.target = self.goal = None
        self.error, self.running = None, False
        self.load = {}  # joint -> latest servo load, +-1000 (about +-100% of stall torque)
        # integral correction for steady-state sag (rad offset added to each goal)
        self.offset = {n: 0.0 for n in self.cal}
        self.ki, self.i_max, self.i_deadband = 3.0, math.radians(8), math.radians(0.3)

    # ---- ticks <-> radians
    def to_rad(self, name, ticks):
        j = self.cal[name]
        return j["sign"] * (ticks - j["zero_tick"]) / TICKS_PER_RAD

    def to_ticks(self, name, rad):
        j = self.cal[name]
        return int(round(j["zero_tick"] + j["sign"] * rad * TICKS_PER_RAD))

    def clamp(self, name, rad):
        j = self.cal[name]
        return min(max(rad, math.radians(j["min_deg"])), math.radians(j["max_deg"]))

    # ---- lifecycle
    def __enter__(self):
        self.link = HostLink(self.port)
        time.sleep(0.1)
        self.link.serial.reset_input_buffer()
        _, states = self.link.command(0, torque=False, goals={i: 0 for i in self.ids.values()})
        pos = {s["id"]: s["pos"] for s in states if s["ok"]}
        missing = [n for n, i in self.ids.items() if i not in pos]
        for n in [n for n in missing if self.cal[n].get("optional")]:  # e.g. the turntable: use it if present
            del self.ids[n], self.cal[n], self.offset[n]
            missing.remove(n)
        if missing:
            raise RuntimeError(f"no reply from {missing} (ids {[self.ids[n] for n in missing]}); servo power on?")
        q = {n: self.to_rad(n, pos[i]) for n, i in self.ids.items()}
        self.history.append((time.monotonic(), q))
        self.goal = dict(q)  # start exactly where it is
        self.target = {n: self.clamp(n, v) for n, v in q.items()}
        # torque on at the present ticks, clearing any latched failsafe (protocol: goals must be present positions)
        self.link.command(1, torque=True, goals={i: pos[i] for i in self.ids.values()}, clear_failsafe=True)
        # running torque limit (48) = each servo's configured max torque (EEPROM 16). Otherwise it is whatever the
        # failsafe restored, which is the power-up value from before any EEPROM change.
        for i in self.ids.values():
            _, p = self.link.request(READ_REGISTER, bytes([i, 16, 2]))
            if p[2]:
                self.link.request(WRITE_REGISTER, bytes([i, 48]) + bytes(p[3:5]))
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.running = False
        self.thread.join(1.0)
        self.link.serial.close()  # no more commands: the failsafe holds the head lightly

    def _loop(self):
        seq, last = 2, time.monotonic()
        while self.running:
            now = time.monotonic()
            dt, last = now - last, now
            with self.lock:
                for n in self.goal:
                    step = self.max_speed * dt
                    self.goal[n] += min(max(self.target[n] - self.goal[n], -step), step)
                # send goal + offset: the offset integrates the error between where we asked to be and where the
                # servo reports, so a joint that sags under load (tilt under the camera's weight) still arrives
                goals = {self.ids[n]: self.to_ticks(n, v + self.offset[n]) for n, v in self.goal.items()}
            try:
                latched, states = self.link.command(seq, torque=True, goals=goals)
            except Exception as e:  # noqa: BLE001 - a missed reply; the next command retries
                self.error = repr(e)
                time.sleep(self.period)
                continue
            seq += 1
            t = time.monotonic()
            byid = {s["id"]: s["pos"] for s in states if s["ok"]}
            self.load = {n: s["load"] for n, i in self.ids.items() for s in states if s["ok"] and s["id"] == i}
            self.error = "failsafe latched" if latched else None  # cleared again by the next good exchange
            if all(i in byid for i in self.ids.values()):
                with self.lock:
                    q = {n: self.to_rad(n, byid[i]) for n, i in self.ids.items()}
                    self.history.append((t, q))
                    for n in q:
                        err = self.goal[n] - q[n]
                        if abs(self.target[n] - self.goal[n]) < 1e-6 and abs(err) > self.i_deadband:
                            # settled goal but the joint is off: integrate (anti-windup clamp)
                            self.offset[n] = min(max(self.offset[n] + self.ki * err * dt, -self.i_max), self.i_max)
            time.sleep(max(0.0, self.period - (time.monotonic() - now)))

    # ---- interface
    def set_target(self, **q):
        with self.lock:
            for n, v in q.items():
                self.target[n] = self.clamp(n, v)

    def get_target(self):
        with self.lock:
            return dict(self.target)

    def joints(self):
        with self.lock:
            return dict(self.history[-1][1])

    def joints_at(self, t):
        """Joint angles at time t (time.monotonic seconds), linearly interpolated from the readback history."""
        with self.lock:
            h = list(self.history)
        ts = [x[0] for x in h]
        i = bisect.bisect_left(ts, t)
        if i <= 0:
            return dict(h[0][1])
        if i >= len(h):
            return dict(h[-1][1])
        (t0, q0), (t1, q1) = h[i - 1], h[i]
        a = (t - t0) / (t1 - t0) if t1 > t0 else 0.0
        return {n: q0[n] + a * (q1[n] - q0[n]) for n in q0}
