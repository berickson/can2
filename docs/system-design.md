# red-crash contest system design

Dec 12, 2026, updated Dec 20 · @Brian Erickson

## Goal and constraints

red-crash aims for the full 100 points on Saturday March 13, 2027: three cans picked up and dropped into a real trash can, colors announced, and a clear end signal, all inside 5 minutes. Full rules are in [RSSC clean-the-room contest rules](https://claude.ai/artifact/7914j2fKXy1n1svCfqGGX3); the arm details are in [red-crash arm build plan](https://claude.ai/artifact/LRLaprrzbmiAkg7YiQq58R).

| Scoring item | Points | What the robot needs |
| --- | --- | --- |
| Each can in the trash (x3) | 60 | Find, grasp and carry red, green and blue cans |
| Real trash can, lifted over the rim | 20 | Arm reach above the bin rim, and a way to find the bin |
| Colors identified | 10 | Color class per can, announced over red-crash's audio |
| Stop and signal done | 10 | End-of-run signal after the third drop |
| Tiebreaker | time | Fewer, faster grasp attempts |

The arena is a 6 ft taped square on gray hallway tile with a 2 ft clear border, and lighting there was the biggest problem for color cameras in November. Compute may be off-board, but the club Wi-Fi is poor, so plan on everything running on the Orange Pi 5B or over your own router.

Design rules that follow from this:

- One run must succeed on the first try: no rule guarantees a retry.
- Color must survive hallway lighting: locked exposure, trained on photos taken there.
- Every subsystem has a simpler fallback (push instead of lift, fixed bin pose instead of a detected one).

## Hardware block diagram

The Orange Pi 5B runs ROS 2 and everything above the servo level; the one nerd-servo-buddy ESP32 board drives the arm and the pan-tilt head on a single servo bus and only runs the servo loop and its link-loss failsafe.

![red-crash hardware block diagram](images/hardware-block-diagram.svg)

Three physical points shape the rest of the design:

- **Arm mount (decided Dec 16, refined Dec 23):** on the left, so the camera's view ahead stays clear. The arm's base sits on a printed plate over the left front wheel (base 143 mm above the floor), on a pedestal on the left rail, and takes almost none of the center. The robot stops with the can about 170 mm ahead of its front wheels, straight ahead of center, and the arm grabs it from the side at mid-height; a ±60 mm window works. The gap between the front beams turned out to be too close to the arm for a side grasp. Details: [cad/layout/README.md](../cad/layout/README.md#option-d-arm-over-the-left-front-wheel-side-grasp-in-front-of-the-robot-2026-12-23).
- **Head:** the OAK-D rides a new pan-tilt built around two 12 V STS3215 servos, on the same nerd-servo-buddy board and servo bus as the arm (decided Dec 15 to replace the LewanSoul pan-tilt on the BusLinker; Dec 20: one board for arm and head, not two). Pan is servo ID 11, tilt ID 12, and the head mounts on the goBILDA tower through a dovetail dock (cad/dock/). It mounts above the arm so it can look over the arm at the can and tilt down to watch the grasp. The stereo camera gimbal stays off red-crash.
- **Arm power:** the arm's 12 V rail runs direct from the fused 3S battery. A full pack is 12.6 V, which you've confirmed the 12 V servos handle.

The rest of the base comes from the red-crash repo (jazzy branch, last commit Oct 31): a RoboClaw on USB drives the two motors with quadrature encoders and publishes odometry, the OAK-D's built-in IMU is switched on, audio is a ReSpeaker mic and speaker, and an 8BitDo Pro 3 controller drives the robot through its 2.4 GHz USB receiver. red-crash has no lidar.

## Arm camera decision

Start without a wrist camera: the head OAK-D finds the can and works out where it sits on the floor, watches the grasp, and the gripper servo confirms the can is in hand. Print a wrist camera mount and leave cable slack through the wrist now, so a camera can be added in an evening if the January single-can test shows misses the head can't see.

| Option | What it adds | What it costs |
| --- | --- | --- |
| Head OAK-D only (start here) | One detector, one calibration, one camera to light-tune for the hallway | Gripper can block the view in the last few centimeters |
| Head + small USB wrist camera | Close-up view for final alignment and color check; useful later for learned grasping | Second USB stream on the Pi, cable through the wrist roll, camera-to-gripper calibration |
| Head + wrist depth camera | Close-range depth right at the jaw | Heavier wrist, more USB bandwidth, more work than the contest needs |

Why the head camera is enough for March:

- **Can position from one image:** the floor is flat and a can is a known size, so the can's pixel position and apparent size in the color image, plus the head's height and pan-tilt angles, give its spot on the floor with a little geometry. Stereo depth isn't needed for this.
- **Cans are simple targets:** a 66 mm cylinder standing upright, so a floor position plus a fixed approach from above or the front is a well-posed scripted grasp.
- **Depth stays available as a check:** if you want it, the OAK-D's minimum depth is about 70 cm at 800P and about 35 cm at 400P or with extended disparity ([Luxonis](https://docs.luxonis.com/hardware/platform/depth/configuring-stereo-depth)).
- **The pan-tilt fixes occlusion:** the head can tilt down and pan to look past the arm, instead of a second camera.
- **Grasp check without a camera:** the STS3215 reports position and load, so a gripper that stops short of closed under load means a can is in hand.

Add the wrist camera when either is true: the single-can test misses because the head can't see the jaw, or you move from the scripted grasp to a learned policy. The [SO-ARM100 repo](https://github.com/TheRobotStudio/SO-ARM100) already has wrist mounts for 32x32 mm USB camera modules and for RealSense cameras.

## Control block diagram

A single mission state machine sequences the run and calls three capabilities: perception, navigation and manipulation. Each device has exactly one driver node, so any one of them can be swapped for a mock or the simulator.

![red-crash control block diagram](images/control-block-diagram.svg)

Both diagrams are drawn by [images/make_block_diagrams.py](images/make_block_diagrams.py): edit the boxes there and rerun it.

The mission loop, run three times:

1. **Search:** spin in place and pan the head until perception reports a can, then say its color.
2. **Approach:** drive to a pose a fixed distance in front of the can, facing it.
3. **Grasp:** re-detect from the stopped pose, run the scripted pick, confirm the can by gripper load.
4. **Carry:** drive to the trash can, found by detection or from its known corner position.
5. **Drop:** lift over the rim and open the gripper.

After the third drop red-crash's audio gives the end signal and the robot stops. Every step has a timeout that skips to the next can, so one stuck grasp can't burn the 5 minutes. The 8BitDo is the kill switch to start; a dead man's version, or a switch on the robot itself, can come later.

## Not hitting the other cans

The cans are the only obstacles in the square, and perception already finds them, so avoidance can come from the same detections instead of a separate sensor:

- **Keep a can list:** every can the head sees goes into a list of floor positions in the odometry frame, and stays there when it drops out of view.
- **Plan around it:** before driving, check the straight path to the approach pose against every other can with a keep-out radius. If one is in the way, add a side waypoint or approach the target from another side.
- **Pick in an easy order:** take the can with the clearest path first, so later paths have fewer cans to dodge.
- **Watch the blind spot:** the head looks down and ahead, so the floor right at the bumper and beside the base is hard for it to see. That's where a short-range sensor helps.

ToF sensors would earn their place in two spots:

- **In the gripper palm:** measures the distance to the can during the last few centimeters, where the gripper blocks the head's view, and confirms the can is between the jaws before closing.
- **Low on the front bumper:** a stop if anything gets close in the blind spot, as a safety net under the planned paths.

## Operator station (optional)

A Steam Deck or the Meta Quest can join as an operator station for monitoring and manual control; the contest run itself stays autonomous, so manual control is for testing, demos and setup.

- **Joystick:** the 8BitDo Pro 3 already drives red-crash through its own 2.4 GHz receiver (hold B for normal speed, A for fast), so manual driving needs no Wi-Fi. A CRSF radio link is also an option, but it isn't planned for the contest.
- **Kill switch:** the 8BitDo is the easy kill switch. A dead man's version would stop the run whenever a held button is let go.
- **Monitoring:** camera views, detections, mission state and battery, shown over ROS 2 while the robot runs. red-crash already runs a Foxglove bridge for this.
- **Manual drive and arm:** teleop for testing the base, the arm and the grasp poses without the mission node.
- **Quest head tracking:** the Quest's head pose can aim the OAK-D pan-tilt, building on your Quest2ROS head-tracking work.
- **Network:** the Steam Deck and Quest need a link to the robot, and the club Wi-Fi is poor, so plan on your own hotspot or router at the meeting.

## Open questions

These are the facts the diagrams leave dashed or assume. Each piece comes up on the bench first (see [work-plan.md](work-plan.md)), so most of these only need settling before integration on red-crash.

- [x] **Arm mount height:** decided Dec 23: the base sits 143 mm above the floor, over the left front wheel (see Arm mount above). From the joint limits in the official SO-101 URDF (my calculation, ignoring collisions and the weight of a can), the gripper's tool point reaches about 42 cm out at the height of the mounting surface, about 34 cm out at 15 cm below it, and about 27 cm out at 20 cm below it, and no lower than about 22 cm below. Real usable reach will be shorter. The base model built from goBILDA's STEP file with red-crash's 120 mm wheels puts the top of the frame rails 86 mm above the floor and the top of the 5 mm plywood deck at 91 mm.
- [ ] **ToF sensors:** a palm sensor for grasp range and one or two on the bumper for the blind spot? If so, which sensor, and does it wire to the arm's ESP32 or to its own small board?
- [x] **Pi and RoboClaw power:** done. The Orange Pi 5B runs from a buck converter off the 3S pack, and the RoboClaw's motor power is fused VBAT.
- [ ] **Finding the trash can:** the robot uses the real can in the corner, never one it carries. Find it by an AprilTag, a color band or its known corner position.
- [ ] **Kill switch on the robot:** low priority; the 8BitDo covers it for now.
- [x] **Pan-tilt servos and driver:** decided Dec 15. The pan-tilt moves to STS3215 servos on the arm's nerd-servo-buddy board and bus (Dec 20: one board, not a second one), so it uses the same firmware and ROS 2 driver as the arm, and the LewanSoul bus-servo node no longer needs porting. Brian is designing a pan-tilt around the STS3215 form factor. 12 V STS3215s and a second ESP32 servo driver board are on order; his two 7.4 V STS3215s (on a 7.4 V supply) cover bench tests until they arrive.
- [x] **Base wheels:** decided Dec 23: no change.
