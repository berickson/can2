# red-crash with an arm: RSSC clean-the-room build plan

Dec 12, 2026, updated Dec 14 · @Brian Erickson

## Summary

red-crash is a working robot, so this is a set of mods, not a new build: add the SO-101 follower arm, put the OAK-D on the pan-tilt, find cans with a custom detector, and drop them into a short real trash can in the corner. That can score the full 100 points on March 13, 2027, and leaves red-crash a general-purpose mobile manipulator afterward.

Where the arm stands (Dec 14, 2026): the follower is printed, assembled with the six 12 V STS servos, and picking fake cans on the bench through nerd-servo-buddy. The order of the remaining work is in [work-plan.md](work-plan.md).

- **Arm:** SO-101 follower (STS3215 bus servos at 1:345). A leader arm can come later for teleop and LeRobot demos.
- **Gripper:** a can is 66 mm across. Check the stock jaw on a real painted can; fit wide printed fingers or an 84 mm parallel gripper if it's short, and grab cans from the side.
- **Brains:** all on board (Orange Pi 5B plus OAK-D), so CSULB Wi-Fi can't hurt you.
- **Pick-and-place:** scripted first. A learned grasp is a stretch goal, never on the critical path.
- **Test run:** the Feb 13 meeting on the real hallway floor, four weeks before the contest.

Buying anything here is your call. Prices are as listed on Dec 12, 2026.

## Contest rules and the score to aim for

The target is 100 points: three cans in a real trash can, colors called, and a clear end signal. Nobody scored that in November. Alex won with 80 and skipped the color and end-signal points.

| Item | Points | How red-crash gets it |
| --- | --- | --- |
| Each can in the trash | 20 (60 for three) | Arm drops each can into the bin |
| Identifying colors | 10 (flat, as applied in Nov) | Speak the color at each pickup, light an LED to match |
| Real trash can, lifted over the rim | 20 | Arm lifts over a short bin's rim |
| Stop and signal done | 10 | Spoken "done", LED pattern, arm wave |
| Tiebreaker | fastest time | Aim for under 3 minutes |

Key rules: a 6 ft taped square on gray hallway tile at CSULB, with a 2 ft clear border. Red, green and blue cans sit about a foot apart near the center, and you may bring your own painted cans. Runs are autonomous, with a 5 minute limit. Off-board brains are allowed, but bring your own router. No size or weight limit is written down, and the robot may leave the square.

To settle with the club at the Jan 9 meeting:

- [ ] Is the arena the usual gray tile with tape, or Ben's black surface with a white trash sheet?

A bin carried on the robot no longer matters: red-crash won't carry one.

Sources: the rules brief in this channel (from rssc.org, the meeting transcripts and the rssc-list mail), and the club's [contest topic page](https://github.com/berickson/rssc-transcripts/blob/main/topics/clean-the-room-contest.md).

## red-crash today

red-crash already has the base, compute, camera and audio the contest needs, running on ROS 2 Jazzy in Docker (red-crash repo, `jazzy` branch, last commit Oct 31, 2026).

| Part | What it is | Role in the contest |
| --- | --- | --- |
| Chassis | Modified goBILDA BeeLine v2, two drive motors, 120 mm wheels. Omni wheels are under consideration | Base for the arm |
| Motor controller | RoboClaw on USB with quadrature encoders | Drive, with encoder odometry |
| Computer | Orange Pi 5B | ROS 2, arm control, mission logic |
| Camera | OAK-D with its IMU switched on | Can and bin detection; IMU for turning |
| Head | New pan-tilt to be designed around STS3215 servos, on the same nerd-servo-buddy board and bus as the arm (decided Dec 15, one board since Dec 20; replaces the LewanSoul pan-tilt on the BusLinker) | Aims the OAK-D over the arm and down at the grasp |
| Audio | ReSpeaker mic and speaker, Piper text-to-speech (offline) | Color calls and the end signal |
| Controller | 8BitDo Pro 3 on its 2.4 GHz USB receiver | Teleop, and the kill switch |
| Power | Fused 3S pack; the arm's 12 V servos run straight from it (fine at 12.6 V) | Arm and drive |
| Lidar | None | — |

Still to check on the robot:

- [ ] Does the drive stop on its own when commands stop?
- [x] Deck height: the base model built from goBILDA's STEP file puts the top of the frame rails 86 mm above the floor (the centre wheels sit 2 mm lower than the ends, on the kit's drop-center plates). The 5 mm plywood deck puts its top at 91 mm.
- [ ] How the Orange Pi and RoboClaw are fed from the 3S pack, and how long one pack lasts.

## Arm choice

Decided and built: the SO-101 follower, because it uses the STS3215 bus servos you already stock and it plugs into LeRobot for the learned work you want later. It runs from nerd-servo-buddy (your firmware on the Waveshare ESP32 servo driver) over USB with the host protocol.

A leader arm can wait until after March. With the Stemedu 1:345 servo and three of your C046s, a leader is short only two 1:191 servos.

## Gripper, mounting and the bin

Grab each can from the side at mid-height, mount the arm low on the deck, and use a short real trash can that the arm can clear.

**Gripper.** A standard 12 oz can is [66 mm wide and 122 mm tall](https://crowncork.com/beverage-packaging/products/beverage-cans/12oz-355ml-standard). If the stock jaw can't close well on a real painted can, print one of these:

- **Wide curved fingers** on the stock gripper servo: cheapest, and the curve centers the can.
- **A parallel gripper** such as the open [SO-ARM100/101 parallel gripper](https://github.com/roboninecom/SO-ARM100-101-Parallel-Gripper), with an 84 mm stroke.

Add a grip pad (TPU) and check the grip from the gripper servo's position and load, so the robot knows a can is held before it drives.

**Mounting (decided Dec 16, refined Dec 23).** The arm goes on the left, so the camera's view ahead stays clear, on a 3D-printed plate and pedestal on the left rail, over the left front wheel. The robot stops with the can about 170 mm ahead of its front wheels and grabs it from the side; the gap between the front beams was too close to the arm for a side grasp ([layout study](../cad/layout/README.md#option-d-arm-over-the-left-front-wheel-side-grasp-in-front-of-the-robot-2026-12-23)). The original plan follows. From the SO-101 URDF's joint limits the tool point reaches the floor at most about 22 cm below the mounting surface. Model red-crash and the arm together before printing the plate, and check three poses: can on the floor, can carried tucked over the deck, and can over the bin rim. Keep the OAK-D above and behind the arm so the arm doesn't block its view of the floor ahead.

**The bin.** A short real trash can, about 25 to 30 cm tall, in the trash corner. red-crash won't carry the bin. The rules allow tags, reflectors and colors on your own can, so it can carry an AprilTag or a color band if that's how the robot finds it. Three round trips inside a 6 ft square fit comfortably in 5 minutes.

## Vision

Train your own small detector on your own cans and bin, run it on the OAK-D, and take each can's floor position from its pixel position and size (flat floor, known can size, head angles), with stereo depth as an optional check. That's what won in November, and off-the-shelf models weren't precise enough for anyone.

- **Detector:** a small YOLO with four classes: red can, green can, blue can, trash can. Running it on the OAK-D keeps the Orange Pi free and gives you XYZ per box directly. The class name is the color callout.
- **Color check:** confirm each class with a hue check on the box's center pixels. Bob's camera mixed up green and blue in November, so a second opinion is cheap insurance.
- **Lighting:** lighting caused most of November's failures. Lock exposure and white balance after a short warm-up instead of leaving them on auto, and train with photos from the CSULB hallway, not just your house.
- **Data:** shoot a few hundred frames at home on gray tile and on a black mat, then add hallway frames from the Jan 9 meeting. Bring your own painted cans so the cans you trained on are the cans you'll see.
- **The bin:** an AprilTag on the bin would give distance and bearing in one shot, more reliably than the detector does; a color band or its known corner position are the other options (open). Your wheel odometry carries you back to the bin when it's out of view.
- **Tape and the square:** you don't need to see the tape to score, since the robot may leave the square. Detect it only as a stretch, to keep searches inside the area.
- **Close-in grasp:** start without a wrist camera (see the system design). Print a wrist mount and leave cable slack, so a small USB camera can go on for the final few centimeters if the head can't see the jaw. That same wrist view is what a learned grasp policy needs later.

## Pick-and-place

Script the whole run for March, and add a learned grasp only after the scripted one works end to end. A script you can debug beats a policy you can't, with one shot on contest day.

The scripted loop, run once per can:

1. **Find:** spin in place until the detector sees a can; pick the nearest.
2. **Approach:** drive to a stand-off point about 25 cm from the can, facing it squarely.
3. **Grasp:** open the gripper, move to the can with inverse kinematics from the SO-101 model, close, and lift a few centimeters.
4. **Check:** confirm the grip from the gripper servo's position and load. If the can isn't held, back off and retry from step 2, at most twice.
5. **Call the color:** say it and light the LED to match.
6. **Deliver:** drive to the bin, lift over the rim, open.
7. **Repeat** until three cans are in, then give the end signal.

Behavior logic lives in one ROS 2 node as a simple state machine. Log every state change with a timestamp so a failed run tells you where it failed.

**Learned grasp, after the scripted one works:**

- Record 50 or more grasps with the leader arm through LeRobot, using the wrist camera.
- Train a small imitation policy (ACT is LeRobot's usual starting point) for step 3 only, and keep the scripted approach and delivery around it.
- Swap it in only if it beats the script over 20 timed tries. Otherwise it's a project for after March.

Your Isaac Sim setup is the long-term home for training, but keep it off the March critical path. If you use it, use it to check reach and mounting before printing the arm plate.

## End signal

Make the end signal impossible to miss: a spoken "Room clean, three cans", a ring of LEDs going green, and the arm waving. It's 10 cheap points that Alex left on the table.

- **Voice:** red-crash's ReSpeaker speaker with Piper text-to-speech, which runs offline, so it doesn't depend on Wi-Fi. The same voice calls each can's color.
- **Lights (optional):** a short addressable LED strip on the deck, driven like your nerdlights strips: can color during carry, green at the finish.
- **Motion:** stop the wheels, then a short arm wave. A clear stop matters, because the rules score stopping as well as signaling.

## Risks

The biggest risk is time: about 12 weeks, with holidays, to add the head, detector, arm and mission to red-crash. Each row below has the fallback that protects the score.

| Risk | Likelihood | Fallback |
| --- | --- | --- |
| Hallway lighting fools the color calls | High (it did in November) | Hallway training photos, locked exposure, hue double-check |
| Grasps miss because the arm reaches from a tall, heavy base | Medium | Wide fingers, stand-off approach, grip check with retry |
| Arena surface changes (Ben's black surface) | Low to medium | Ask on Jan 9; take training photos on both surfaces |
| red-crash is big for a 6 ft square | Medium | Rules let it leave the square; plan turns outside it |
| Arm servos overheat or the battery sags late in a run | Low | Relax the arm while driving; fresh pack before each run; carry spares |
| Something breaks in transport or on the day | Medium | Spare servo, spare gripper fingers, printed spares, kill switch |

## Milestones to March 13

The order of work and the dates are in [work-plan.md](work-plan.md): bring each piece up on the bench first, pan-tilt camera and detection next, then integrate on red-crash before the Jan 30 freeze, test at the Feb 13 meeting, and freeze again on Mar 6.

## SO-101 parts

Done: the follower's parts are printed (PLA+, 0.2 mm layers, 15% infill, supports on) and the arm is assembled with your six 12 V STS3215 servos (very likely 1:345; the screws came with the servos). A 60-second no-load spin at 12 V confirms the ratio if you want it: about 45 turns a minute means 1:345.

On the shelf for later: 5 or 6 STS3215 C046 servos (1:147, 7.4 V, leader servos), one Stemedu 7.4 V 1:345 servo, about 6 SCS0009 micro servos (too weak for the arm, fine for a flag or a small tilt), and the Waveshare Serial Bus Servo Driver Board.

Still to check on your shelf:

- [ ] The Hilitchi kit: whether it has M2x6 screws
- [ ] The RCmall box: whether its controller is a USB bus adapter you can use as a second board

## Parts to consider buying

The arm needs nothing more. What's left is small, and each is your call.

| Item | Price seen Dec 12, 2026 | Notes |
| --- | --- | --- |
| [Spare STS3215 12 V servo](https://www.robotshop.com/products/feetech-12v-30kgcm-magnetic-encoding-servo-sts3215) (RobotShop) | $31.71 | One spare for contest day |
| Small real trash can, about 25 to 30 cm tall | not priced | Any light bin with a stiff rim |
| Short addressable LED strip | likely on hand | Optional, for color during carry and the end signal |
| Second charged 3S pack | likely on hand | For back-to-back runs on the day |

