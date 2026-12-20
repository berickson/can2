"""Calibrate the pan-tilt head by hand, torque OFF (nothing moves by itself).

    ~/can_data/.venv/bin/python head/calibrate.py

Hold the camera when it starts: turning torque off lets the head move freely. Then:
  1. point the camera straight ahead (away from the box, +X) and level, press Enter  -> zero ticks
  2. turn the head LEFT about 45 deg (counter-clockwise seen from above), press Enter -> pan sign
  3. tilt the nose UP about 30 deg, press Enter                                    -> tilt sign
Writes head/calibration.yaml with calibrated: true (keeps the ids, port and limits).
"""
import math
import sys
import threading
import time
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from host_link import HostLink  # noqa: E402

CAL = Path(__file__).resolve().parent / "calibration.yaml"
DEG_PER_TICK = 360 / 4096


def main():
    c = yaml.safe_load(CAL.read_text())
    ids = {n: c["joints"][n]["id"] for n in ("pan", "tilt")}  # others (turntable) are not hand-calibrated
    link = HostLink(c.get("port", "/dev/ttyUSB0"))
    time.sleep(0.1)
    link.serial.reset_input_buffer()
    pos, stop = {}, False

    def poll():  # torque off; keeps showing the live ticks
        seq = 0
        while not stop:
            _, states = link.command(seq, torque=False, goals={i: 0 for i in ids.values()}, clear_failsafe=True)
            seq += 1
            for s in states:
                if s["ok"]:
                    pos[s["id"]] = s["pos"]
            time.sleep(0.05)

    th = threading.Thread(target=poll, daemon=True)
    th.start()
    time.sleep(0.3)
    if any(i not in pos for i in ids.values()):
        sys.exit(f"no reply from some of {ids}; servo power on?")
    print("torque is OFF. live ticks:", {n: pos[i] for n, i in ids.items()})

    def grab(prompt):
        input(prompt + " then press Enter ")
        p = {n: pos[i] for n, i in ids.items()}
        print("   ticks", p)
        return p

    zero = grab("1) camera straight ahead (away from the box) and level,")
    left = grab("2) turn the head LEFT ~45 deg (counter-clockwise from above),")
    up = grab("3) tilt the nose UP ~30 deg,")
    stop = True
    th.join()

    d_pan, d_tilt = left["pan"] - zero["pan"], up["tilt"] - zero["tilt"]
    if abs(d_pan) < 100 or abs(d_tilt) < 100:
        sys.exit(f"moves too small to tell the direction (pan {d_pan} ticks, tilt {d_tilt} ticks); nothing written")
    c["joints"]["pan"].update(zero_tick=zero["pan"], sign=1 if d_pan > 0 else -1)
    c["joints"]["tilt"].update(zero_tick=zero["tilt"], sign=1 if d_tilt > 0 else -1)
    c["calibrated"] = True
    header = "".join(l + "\n" for l in CAL.read_text().splitlines() if l.startswith("#"))
    body = yaml.safe_dump({k: c[k] for k in ("port", "calibrated")}, sort_keys=False)
    body += "joints:\n" + "".join(
        "  %s: {%s}\n" % (n, ", ".join(f"{k}: {str(v).lower() if isinstance(v, bool) else v}" for k, v in j.items()))
        for n, j in c["joints"].items())
    CAL.write_text(header + body)
    print(f"pan:  sign {c['joints']['pan']['sign']:+d}, zero {zero['pan']}  (you turned it {abs(d_pan) * DEG_PER_TICK:.0f} deg)")
    print(f"tilt: sign {c['joints']['tilt']['sign']:+d}, zero {zero['tilt']}  (you tilted it {abs(d_tilt) * DEG_PER_TICK:.0f} deg)")
    print("wrote", CAL)


if __name__ == "__main__":
    main()
