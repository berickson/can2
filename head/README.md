# Pan-tilt head tools

The OAK-D on the STS3215 pan-tilt (docs/pan-tilt-design.md), driven through nerd-servo-buddy
(~/projects/nerd-servo-buddy) on /dev/ttyUSB0. Pan servo ID 11, tilt servo ID 12. Everything runs
from `~/can_data/.venv/bin/python` and needs no ROS.

| File | What it is |
| --- | --- |
| `red_crash_head_rig.urdf` | Bench rig: pan-tilt on a 95 mm box. Joints from the design doc. The RGB optical center (16 mm forward, 68 mm above the tilt axis) is an estimate |
| `calibration.yaml` | Servo IDs, sign, zero tick, software limits (pan ±90°, tilt −90°/+30°). Written by `calibrate.py` |
| `focus.yaml` | Lens position vs focus distance, `lens = 125.1 + 5.24 / d` (rms 2.4). Written by `detector/focus_cal.py` |
| `head.py` | `Kinematics` (URDF forward kinematics, `aim`, exact `aim_point`) and `Head` (servo thread) |
| `calibrate.py` | Hand calibration with torque off |
| `host_link.py` | Copy of nerd-servo-buddy's host protocol client |

Tools in `detector/` that use the head:

| Command | What it does |
| --- | --- |
| `detector/track_can.py` | Detector on the OAK-D + head control, viewed in a browser window that opens by itself (`--no-browser` prints the URL). Keys in that window (also buttons): `t` track on/off, space stop (track off and hold here; never turns tracking on), `c` center, `v` straight down, arrows jog 5°, `s` save, `o` outline, `d` stereo dots, `w` weak boxes, `h` hide buttons, `q` quit. Closing the window or Ctrl-C also quits. Stereo depth runs by default: each can shows its PnP (mono) and stereo distance and their ratio, and the side panel shows both for the tracked can; control uses PnP (`--no-stereo` for mono only) |
| `detector/depth_check.py` | Same as `track_can.py --depth`: control and focus use the stereo-scaled distance instead of PnP; saves to `real/depth_check` |
| `detector/focus_cal.py` | Sweeps the lens at several tilts with the desk as target; `--here` adds one sample at whatever is in view |

## How the head behaves

- **Startup:** torque comes on at the present position (no jump), any latched failsafe is cleared, and each
  servo's running torque limit (register 48) is set to its EEPROM max torque (register 16). The firmware's
  failsafe clear otherwise restores the stale power-up value.
- **Motion:** a 50 Hz thread slews the goal toward the target at `max_speed` (60°/s default) and keeps the
  failsafe fed. On exit it stops sending; the failsafe then holds the head lightly in place. Free it with
  `python3 head/host_link.py /dev/ttyUSB0 release`.
- **Sag correction (I term):** once a goal has settled, the error between goal and readback is integrated into
  an offset on the commanded goal: gain 3/s, 0.3° deadband, ±8° clamp. The tracker HUD shows it as
  `sag corr`. Long term this belongs in the servo-buddy firmware.
- **Aiming:** each detection uses the head pose at the frame's capture time, from the readback history, so the
  ~150 ms network latency doesn't cause overshoot. The aim point is the detection's ray meeting the can's
  visible-center height (mid-can from the side, lid from above). `aim_point` solves the pan/tilt exactly for
  the camera's offset above the tilt axis. Direction-only aiming hunts when the can is within ~15 cm.
- **Focus:** with `focus.yaml` present, the lens follows the tracked can's lid, from its pose. With no can it
  focuses where the optical axis meets can-top height. Lids are sharp at 7 cm.

## Servo settings (Dec 20)

Both servos: P coefficient 16 (was 8), I 0, D 8. Max torque: pan 500, tilt 500 (was 200). These are EEPROM
settings, written with the lock register (55) opened and then closed. With P = 8 the tilt sagged ~4° under the
camera's weight.

## Checks done

- The forward kinematics and `aim` invert exactly. In simulation, `aim_point` centers in 2-3 steps, even with
  the can height off by 4 cm. Direction-only aiming diverged for a lid 12 cm away.
- In the focus sweep, distance from the head's geometry matched stereo depth to 1-11 mm at every tilt from −25°
  to −90°. That checks the URDF heights and the tilt calibration together.
- A can standing on the bench reads z = 0 ± 6 mm in the rig frame through PnP + URDF.

## Moving to the robot

The head will go on red-crash's goBILDA control tower, which already has a frame in the base model,
`tower_top_link`, 241 mm above the floor. That gives a lens height of about 43 cm at tilt 0. Replace the
`head_mount` joint in the URDF with the dock on the tower. See cad/layout/ for the layout study.
