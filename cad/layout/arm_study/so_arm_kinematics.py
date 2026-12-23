"""Minimal FK/IK for the 5-DOF SO-101 arm, read from the URDF (numpy only).

IK targets a tool-center position plus an approach direction (the TCP z axis),
with the jaw-closing axis (TCP x) kept horizontal so the jaws straddle a standing can.
"""
import xml.etree.ElementTree as ET

import numpy as np

ARM_JOINTS = ["shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll"]


def _rpy(r, p, y):
    cr, sr, cp, sp, cy, sy = np.cos(r), np.sin(r), np.cos(p), np.sin(p), np.cos(y), np.sin(y)
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                     [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                     [-sp, cp * sr, cp * cr]])


class ArmKinematics:
    def __init__(self, urdf_xml, base="world", tip="gripper_frame_link", prefix=""):
        root = ET.fromstring(urdf_xml)
        by_child = {j.find("child").get("link"): j for j in root.findall("joint")}
        chain, link = [], prefix + tip
        while link != base and link in by_child:
            chain.append(by_child[link])
            link = by_child[link].find("parent").get("link")
        self.steps = []  # (fixed 4x4, axis or None, joint index or None)
        names = [prefix + n for n in ARM_JOINTS]
        self.lower = np.zeros(5)
        self.upper = np.zeros(5)
        for j in reversed(chain):
            o = j.find("origin")
            xyz = [float(v) for v in o.get("xyz", "0 0 0").split()] if o is not None else [0, 0, 0]
            rpy = [float(v) for v in o.get("rpy", "0 0 0").split()] if o is not None else [0, 0, 0]
            M = np.eye(4)
            M[:3, :3] = _rpy(*rpy)
            M[:3, 3] = xyz
            if j.get("type") == "revolute":
                i = names.index(j.get("name"))
                lim = j.find("limit")
                self.lower[i], self.upper[i] = float(lim.get("lower")), float(lim.get("upper"))
                axis = np.array([float(v) for v in j.find("axis").get("xyz").split()])
                self.steps.append((M, axis, i))
            else:
                self.steps.append((M, None, None))

    def fk(self, q):
        M = np.eye(4)
        for F, axis, i in self.steps:
            M = M @ F
            if axis is not None:
                K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
                R = np.eye(4)
                R[:3, :3] = np.eye(3) + np.sin(q[i]) * K + (1 - np.cos(q[i])) * K @ K
                M = M @ R
        return M

    def _residual(self, q, pos, approach):
        M = self.fk(q)
        return np.concatenate([(M[:3, 3] - pos) * 10.0,       # metres weighted vs unit vectors
                               M[:3, 2] - approach,
                               [M[2, 0]]])                     # jaw-closing axis horizontal

    def ik(self, pos, approach, seed=None, iters=60):
        """Return joint angles reaching pos with TCP z along approach, or None."""
        approach = np.asarray(approach, float) / np.linalg.norm(approach)
        pan0 = -np.arctan2(pos[1], pos[0] - 0.0388)
        seeds = [seed] if seed is not None else []
        seeds += [np.array([pan0, s, e, w, r]) for s in (0.2, -0.8) for e in (1.2, 0.0)
                  for w in (-1.2,) for r in (-np.pi / 2,)]
        for q in seeds:
            q = np.clip(np.array(q, float), self.lower, self.upper)
            for _ in range(iters):
                r = self._residual(q, pos, approach)
                if np.linalg.norm(r) < 1e-4:
                    break
                J = np.empty((len(r), 5))
                for k in range(5):
                    dq = np.zeros(5)
                    dq[k] = 1e-6
                    J[:, k] = (self._residual(q + dq, pos, approach) - r) / 1e-6
                step = np.linalg.solve(J.T @ J + 1e-4 * np.eye(5), J.T @ r)
                q = np.clip(q - step, self.lower, self.upper)
            M = self.fk(q)
            err = np.linalg.norm(M[:3, 3] - pos)
            ang = np.arccos(np.clip(M[:3, 2] @ approach, -1, 1))
            if err < 0.003 and ang < 0.05 and abs(M[2, 0]) < 0.05:
                return q
        return None

    def grasp(self, pos, seed=None, min_tilt_deg=0, max_tilt_deg=80):
        """Side-ish grasp at pos: approach radially from the base, tilting down as far as needed."""
        radial = np.array([pos[0] - 0.0388, pos[1], 0.0])
        radial /= np.linalg.norm(radial)
        for tilt in np.radians(np.arange(min_tilt_deg, max_tilt_deg + 1, 5)):
            a = np.cos(tilt) * radial + np.array([0, 0, -np.sin(tilt)])
            q = self.ik(pos, a, seed)
            if q is not None:
                return q, a
        return None, None
