# red-crash contest work plan

Dec 14, 2026, updated Dec 15 · @Brian Erickson

Everything left between today and a full-scoring run on Saturday, March 13, 2027, in the order to do it. The design is in [system-design.md](system-design.md), the arm details in [arm-build-plan.md](arm-build-plan.md) and the rules in [contest-rules.md](contest-rules.md).

The dated log of how the work went is in [journal.md](journal.md).

## Approach

red-crash is a working robot, so this is a set of mods, not a new build. Each piece comes up on the bench, disconnected from the robot, until it works on its own. Then the pieces go onto red-crash and get integrated.

## Done

- **red-crash on ROS 2 Jazzy** in Docker (`jazzy` branch, last commit Oct 31, 2026): RoboClaw drive with encoder odometry, 8BitDo teleop, OAK-D node, ReSpeaker audio with Piper text-to-speech, Foxglove bridge.
- **SO-101 follower arm:** printed, assembled with the six 12 V STS servos (Dec 13), and picking fake cans on the bench (Dec 14).
- **nerd-servo-buddy host protocol v1** and its Phase 0 tests on six STS servos (6-servo cycle p99 6.7 ms with torque on), plus `tools/record_play.py`. On GitHub `main` as of Dec 14.
- **nerd-servo-buddy ROS 2 interface:** Brian says done (Dec 14). The newest commit on GitHub is Dec 14 (the plan and Phase 0 results).
- **Rules and date** researched; contest confirmed for Mar 13.

## Next, in order

### 1. Pan-tilt camera (bench, next)

Decided Dec 15: the pan-tilt moves from the LewanSoul servos on the BusLinker to STS3215 servos on a second nerd-servo-buddy board, with the same firmware and ROS 2 driver as the arm. 12 V STS3215s and a second ESP32 servo driver board are on order.

- [ ] Bench tests now with the two 7.4 V STS3215s on a 7.4 V supply and the current servo-buddy board.
- [x] Design a pan-tilt around the STS3215 form factor (Dec 15): [pan-tilt-design.md](pan-tilt-design.md), CAD in `cad/pan-tilt/`.
- [ ] Buy the parts for it: 6806ZZ bearing, 90° side-exit USB-C cable, 30–40 cm 5264 servo cable, M2/M3 screws (list in the design note).
- [ ] Print it and fit-test with the 7.4 V servos; tune `fitL`, `fitW`, `bearingBore` and `lipGap` (list in the design note).
- [ ] When the order arrives: flash servo-buddy on the second board, set the pan and tilt servo IDs, and switch to the 12 V servos on the 3S rail.
- [ ] Mount the OAK-D on the new pan-tilt.
- [ ] Bring the pan and tilt joints up through the servo-buddy ROS 2 driver: position commands with readback.
- [ ] Publish pan and tilt joint states with a small URDF for the head, so the camera's frame follows the head in TF.
- [ ] Check the camera-to-head transform against a can at a measured spot.

### 2. Can detection (bench, next)

- [ ] Photos of red, green and blue painted cans and the trash can at home, on gray tile and on a black surface. Hallway photos at the Jan 9 meeting.
- [ ] Train a small detector (red can, green can, blue can, trash can) and run it on the OAK-D.
- [ ] Lock exposure and white balance; add a hue check so green and blue don't get mixed up.
- [ ] Floor position of each can from one image (flat floor, known can size, head angles), with stereo depth as an optional check.
- [ ] Head tracking: the pan-tilt keeps a found can centered, which gives its bearing.
- [ ] Keep a list of seen cans in the odometry frame, so they stay known when out of view.

### 3. Arm on the bench, from a perceived can position

- [ ] Pick a real painted can (66 mm), not only the fake ones; print wide fingers or grip pads if the stock jaw slips.
- [ ] Pick from a floor position handed over by perception, not only a recorded move.
- [ ] Named poses: stow and carry (low, out of the camera's view), pre-grasp, over the bin rim, and a wave for the end signal.
- [ ] Grip check from the gripper servo's position and load.

### 4. Base mods

- [x] 3D model of the base: goBILDA's STEP file for the BeeLine chassis kit with red-crash's two motors and 120 mm wheels, in [cad/base/](../cad/base/), and a URDF with meshes in red-crash's `red_crash_description` package (`ros2 launch red_crash_description view.launch.py`). The top of the frame rails is 86 mm above the floor. Wheels and motors confirmed against the robot; the plywood deck's thickness is still to measure.
- [ ] Add what's been built onto red-crash since the kit to the base model (electronics, battery, camera mount, and the plywood deck while it stays), so the model matches the robot.
- [ ] Decide: keep two-wheel drive or move to omni wheels.
- [ ] Wheel odometry calibration: wheel diameter and track width, from a 360° spin and a 2 m straight run. Fuse the OAK-D IMU for heading.
- [ ] Check that the drive stops on its own when commands stop.
- [ ] Power for the Orange Pi and RoboClaw from the 3S pack.
- [ ] Arm mount: start from the base model (frame rails 86 mm above the floor). The plywood deck predates Brian's CNC and 3D printer, so the arm and camera will likely get 3D-printed adapters straight to the goBILDA frame. Choose the spot (Dec 16 options: between the two front beams, or off to the left or right side so the camera's view ahead stays clear; either way, the robot can drive up so the can sits in the gap between the front beams, close to both the camera and the arm), print the plate, and check the floor, carry and over-the-rim poses.
- [ ] Wire the arm's 12 V from the fused pack, and nerd-servo-buddy's USB to the Orange Pi with a fixed device name.
- [ ] Take the lidar out of the red-crash README and udev rules, since there isn't one.

### 5. Integration on red-crash

- [ ] nerd-servo-buddy's ROS 2 driver and so-arm running in red-crash's Jazzy container.
- [ ] Head and arm in one URDF and TF tree with the base.
- [ ] Kill switch: an 8BitDo button stops the drive and sends the arm's e-stop.
- [ ] One contest launch that starts everything in contest mode, with the Halloween soundboard and online chat off.
- [ ] Record a rosbag of every run, and a Foxglove layout for mission state, detections and battery.

### 6. Trash can

- [ ] Choose a short real trash can, about 25 to 30 cm tall with a stiff rim.
- [ ] Decide how the robot finds it: an AprilTag, a color band or its known corner.
- [ ] Check the arm clears the rim from the deck.

### 7. Mission

- [ ] One state machine: search, approach, grasp, carry, drop, three times; then the end signal.
- [ ] A timeout on every step and at most two grasp retries, so one stuck can doesn't use up the 5 minutes.
- [ ] Paths that keep clear of the other cans.
- [ ] Color callout at each pickup; end signal: stop, say "room clean", wave the arm.
- [ ] A start trigger, and a start pose that can be set, since start positions are fixed for all entrants.

### 8. Testing and practice

- [ ] Full Isaac Sim run, once the base model, arm and detector are far enough along: red-crash with the arm, cans, bystanders and floor reflections, to test the whole mission before the real runs.
- [ ] One can, end to end on red-crash at home.
- [ ] Three cans in a 6 ft taped square at home, before the Jan 30 freeze.
- [ ] Battery runtime test: the full 5-minute mission plus setup time on one pack, watching voltage sag; set 3S warning thresholds.
- [ ] 20 timed runs, Feb 1 to 12; log where each failure happens and fix the top few.
- [ ] Feb 13 test run in the hallway: lighting, floor, your own router, hallway photos for retraining.
- [ ] Feb 14 to Mar 5: fix what failed and retrain with hallway photos.

### 9. Contest day packing list

- [ ] red-crash with the arm in its stow pose, padded for the car
- [ ] 8BitDo controller and its receiver
- [ ] Charged 3S packs (two or more) and the charger
- [ ] Your own painted cans, plus spares
- [ ] The trash can and its marker
- [ ] Router or hotspot, and a laptop
- [ ] Spare 12 V STS servo, spare gripper fingers, printed spares, tools
- [ ] Tape for a practice square, an extension cord, a camera for video

## Dates

| Date | What |
| --- | --- |
| Dec 14 to Jan 3 | Your break: pan-tilt camera and detection on the bench |
| Sat Jan 9 | RSSC meeting: hallway photos; ask about the arena surface |
| Jan 10 | Original one-can goal |
| Fri Jan 30 | Freeze for the test run: bug fixes only after this |
| Sat Feb 13 | Test run at the RSSC meeting |
| Sat Mar 6 | Final freeze |
| Sat Mar 13 | Contest |

## Open decisions

All yours; details in [system-design.md](system-design.md#open-questions).

- Base: two-wheel drive or omni wheels
- Arm mount location
- How to find the trash can
- Wrist camera and ToF sensors, after the first single-can tests
- Orange Pi and RoboClaw power
- Arena surface (the club's call, Jan 9)
