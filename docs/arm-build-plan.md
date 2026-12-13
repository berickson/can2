# red-crash with an arm: RSSC clean-the-room build plan

Dec 12, 2026 · @Brian Erickson

## Summary

Put an SO-101 follower arm on red-crash's front deck, find cans with a custom detector on the OAK-D, and drop them into a small real trash can marked with an AprilTag. That setup can score the full 100 points on March 13, 2027, and it leaves red-crash a general-purpose mobile manipulator afterward.

- **Arm:** SO-101 (STS3215 bus servos, the family you already stock), with the leader arm kept on the desk for teleop and LeRobot demos later.
- **Gripper:** a can is 66 mm across, so fit wide printed fingers or an 84 mm parallel gripper and grab cans from the side.
- **Brains:** all on board (Orange Pi 5B plus OAK-D), so CSULB Wi-Fi can't hurt you.
- **Pick-and-place:** scripted first. A learned grasp is a stretch goal, never on the critical path.
- **Test run:** the Feb 13 meeting on the real hallway floor, four weeks before the contest.

Buying anything here is your call. The prices below are as listed on Dec 12, 2026.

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

Two questions to settle with the club at the Jan 9 meeting:

- [x] Does a bin carried on the robot count as "your own real trash can"?
- [ ] Is the arena the usual gray tile with tape, or Ben's black surface with a white trash sheet?

Sources: the rules brief in this channel (from rssc.org, the meeting transcripts and the rssc-list mail), and the club's [contest topic page](https://github.com/berickson/rssc-transcripts/blob/main/topics/clean-the-room-contest.md).

## red-crash today

red-crash already has the base, compute and depth camera the contest needs. The open question is how far the ROS 2 move has gotten.

| Part | What it is | Role in the contest |
| --- | --- | --- |
| Chassis | GoBilda six-wheel, heavy duty | Stable base for an arm reaching forward |
| Motor controller | RoboClaw | Drive, with encoder odometry |
| Computer | Orange Pi 5B (RK3588S, 6 TOPS NPU, Wi-Fi 6) | ROS 2, arm control, behavior logic |
| Camera | OAK-D (stereo depth plus on-camera neural inference) | Can and bin detection with XYZ |
| Lidar | RPLidar A3 | Optional; you planned to swap it for the pan-tilt FPV head |
| Planned | Stereo gimbal on SCS0009 bus servos, dedicated ESP32 with micro-ROS | Not needed for March |
| Software | Moving from ROS Melodic to ROS 2 Jazzy; Foxglove teleop panel | Must be finished first |

Things I couldn't confirm, worth checking before any parts arrive:

- [ ] Is the ROS 2 Jazzy move done, and does teleop stop the robot when commands stop? Your notes flagged that as a safety gap.
- [ ] Does red-crash have an IMU? Turning back to the bin is much easier with one.
- [ ] How tall is the top deck? It sets where the arm mounts and whether it can reach the floor.
- [ ] Battery voltage and spare capacity for a 12 V, 2 A arm supply.

This comes from your notes on red-crash (last detailed in Oct 2025 and Feb 2026). I couldn't read the red-crash repo from here, so its Nov 2026 changes aren't reflected.

## Arm choice

I suggest the SO-101, because it uses the STS3215 bus servos you already stock and it plugs into LeRobot for the learned work you want later. A DIY arm is cheaper but slower to get right, and a lift-and-grip mechanism would score but wouldn't leave a general-purpose robot.

| Option | Cost (Dec 12) | Strengths | Weaknesses |
| --- | --- | --- | --- |
| [SO-ARM101 Pro, follower plus leader](https://www.seeedstudio.com/SO-ARM101-Pro-Unassembled-Bundle.html) | $189 servo kit (print the parts yourself); $295 unassembled bundle with printed parts and a USB camera; $299 pre-assembled | 5 joints plus gripper, 500 g payload, 12 V follower, leader arm for teleop and demos, big LeRobot community | Reach isn't published, so check it in the model before fixing the mount; stock gripper is narrow |
| DIY arm from your STS and SCS stock | Mostly on hand; [STS3215 12 V](https://www.robotshop.com/products/feetech-12v-30kgcm-magnetic-encoding-servo-sts3215) is $31.71 each if you need more | Geometry fitted to red-crash's deck height and the bin rim | Design, kinematics and tuning eat weeks you don't have before March |
| Two-axis lift plus gripper (forklift style) | Mostly servos and printed parts on hand | Fewest failure points; fast | A contest-only tool, which you said you'd rather avoid |

The follower arm rides on red-crash. Keep the leader arm on the bench: it's how you'll record demonstrations for a learned grasp after the contest, and it's handy for teleop tests now.

The arm draws 12 V at up to 2 A, and the kit's USB servo driver board talks to the Orange Pi. You could later move it to the dedicated ESP32 you planned for the gimbal, but don't do that before March.

## Gripper, mounting and the bin

Grab each can from the side at mid-height, mount the arm low at the front of the deck, and use a short real trash can that the arm can clear.

**Gripper.** A standard 12 oz can is [66 mm wide and 122 mm tall](https://crowncork.com/beverage-packaging/products/beverage-cans/12oz-355ml-standard). Measure the stock SO-101 jaw on arrival; if it can't open past about 75 mm, print one of these:

- **Wide curved fingers** on the stock gripper servo: cheapest, and the curve centers the can.
- **A parallel gripper** such as the open [SO-ARM100/101 parallel gripper](https://github.com/roboninecom/SO-ARM100-101-Parallel-Gripper), with an 84 mm stroke.

Add a grip pad (TPU from the X1C) and check the grip from the gripper servo's position and load, so the robot knows a can is held before it drives.

**Mounting.** Put the arm base on the centerline at the front of the deck, as low as the chassis allows, so the gripper reaches the floor about a can's width ahead of the bumper. Model red-crash and the arm together before printing the plate, and check three poses: can on the floor, can carried tucked over the deck, and can over the bin rim. Keep the OAK-D above and behind the arm so the arm doesn't block its view of the floor ahead.

**The bin.** Two designs, in order:

1. **Bin in the corner (baseline, rule-safe).** A short real trash can, about 25 to 30 cm tall, in the trash corner with an AprilTag on its side. The rules allow tags, reflectors and colors on your own can. Three round trips inside a 6 ft square fit comfortably in 5 minutes.
2. **Bin on the robot (if the club says yes).** A cup-shaped bin behind the arm: pick, drop in, move on, with no driving back. It's faster and it's also what a home robot wants (carry things in a tray). If the club rules that a carried bin doesn't count, set the bin down in the corner at the end, or skip this design for March.

Design the bin holder so the same bin works both ways.

## Vision

Train your own small detector on your own cans and bin, run it on the OAK-D, and take each can's position from the OAK-D's stereo depth. That's what won in November, and off-the-shelf models weren't precise enough for anyone.

- **Detector:** a small YOLO with four classes: red can, green can, blue can, trash can. Running it on the OAK-D keeps the Orange Pi free and gives you XYZ per box directly. The class name is the color callout.
- **Color check:** confirm each class with a hue check on the box's center pixels. Bob's camera mixed up green and blue in November, so a second opinion is cheap insurance.
- **Lighting:** lighting caused most of November's failures. Lock exposure and white balance after a short warm-up instead of leaving them on auto, and train with photos from the CSULB hallway, not just your house.
- **Data:** shoot a few hundred frames at home on gray tile and on a black mat, then add hallway frames from the Jan 9 meeting. Bring your own painted cans so the cans you trained on are the cans you'll see.
- **The bin:** an AprilTag on the bin gives distance and bearing in one shot, more reliably than the detector does. Your wheel odometry carries you back to the bin when it's out of view.
- **Tape and the square:** you don't need to see the tape to score, since the robot may leave the square. Detect it only as a stretch, to keep searches inside the area.
- **Close-in grasp:** the USB camera in the Seeed bundle can go on the wrist for the final few centimeters, where the OAK-D's minimum depth range starts to bite. That same wrist view is what a learned grasp policy needs later.

## Pick-and-place

Script the whole run for March, and add a learned grasp only after the scripted one works end to end. A script you can debug beats a policy you can't, with one shot on contest day.

The scripted loop, run once per can:

1. **Find:** spin in place until the detector sees a can; pick the nearest.
2. **Approach:** drive to a stand-off point about 25 cm from the can, facing it squarely.
3. **Grasp:** open the gripper, move to the can with inverse kinematics from the SO-101 model, close, and lift a few centimeters.
4. **Check:** confirm the grip from the gripper servo's position and load. If the can isn't held, back off and retry from step 2, at most twice.
5. **Call the color:** say it and light the LED to match.
6. **Deliver:** drive to the bin's AprilTag, lift over the rim, open. With an onboard bin, just turn and drop.
7. **Repeat** until three cans are in, then give the end signal.

Behavior logic lives in one ROS 2 node as a simple state machine. Log every state change with a timestamp so a failed run tells you where it failed.

**Learned grasp, after the scripted one works:**

- Record 50 or more grasps with the leader arm through LeRobot, using the wrist camera.
- Train a small imitation policy (ACT is LeRobot's usual starting point) for step 3 only, and keep the scripted approach and delivery around it.
- Swap it in only if it beats the script over 20 timed tries. Otherwise it's a project for after March.

Your Isaac Sim setup is the long-term home for training, but keep it off the March critical path. If you use it, use it to check reach and mounting before printing the arm plate.

## End signal

Make the end signal impossible to miss: a spoken "Room clean, three cans", a ring of LEDs going green, and the arm waving. It's 10 cheap points that Alex left on the table.

- **Voice:** a small USB or Bluetooth speaker on the Orange Pi with an offline text-to-speech engine, so it doesn't depend on Wi-Fi. The same voice calls each can's color.
- **Lights:** a short addressable LED strip on the deck, driven like your nerdlights strips: can color during carry, green at the finish.
- **Motion:** stop the wheels, then a short arm wave. A clear stop matters, because the rules score stopping as well as signaling.

## Risks

The biggest risk is time: about 13 weeks, with holidays, to finish the ROS 2 move and add an arm. Each row below has the fallback that protects the score.

| Risk | Likelihood | Fallback |
| --- | --- | --- |
| ROS 2 move on red-crash isn't finished by early January | Medium | Run the contest logic as plain Python on the Orange Pi talking to the RoboClaw and servo board directly |
| Hallway lighting fools the color calls | High (it did in November) | Hallway training photos, locked exposure, hue double-check |
| Grasps miss because the arm reaches from a tall, heavy base | Medium | Wide fingers, stand-off approach, grip check with retry |
| Arm or bin choice turns out not to fit the rules | Low to medium | Ask on Jan 9; corner bin is the rule-safe default |
| red-crash is big for a 6 ft square | Medium | Rules let it leave the square; plan turns outside it |
| Arm servos overheat or the battery sags late in a run | Low | Relax the arm while driving; fresh pack before each run; carry spares |
| Something breaks in transport or on the day | Medium | Spare servo, spare gripper fingers, printed spares, kill switch |

## Milestones to March 13

Use your break for assembly, get one can working by Jan 10, and do the full test run at the Feb 13 meeting, four weeks before the contest.

*(Build timeline chart: see the live Claude Doc.)*

What each step finishes with:

1. **Dec 13 to 19:** red-crash drives under ROS 2 with a teleop that stops on its own, and the OAK-D streams on the Orange Pi. Order the arm if you decide to.
2. **Dec 20 to Jan 3:** arm built, mounted and powered; it picks a can at a known spot on the bench. Shoot home training photos.
3. **Jan 4 to 10:** detector v1 trained; one can found, picked and dropped in the bin at home. At the Jan 9 meeting, shoot hallway photos and ask about the carried bin and the arena surface.
4. **Jan 11 to 31:** three cans in a row in a 6 ft taped square at home, with color calls and the end signal.
5. **Feb 1 to 12:** 20 timed runs; log where each failure happens and fix the top few.
6. **Feb 13:** test run on the real hallway floor at the meeting.
7. **Feb 14 to Mar 6:** fix what failed, retrain with hallway photos, then freeze features on Mar 6.
8. **Mar 7 to 12:** spare servo, gripper fingers and batteries charged; kill switch tested; packing list.
9. **Mar 13:** contest.

## SO-101 parts: what you have and what you need

Yes, everything structural prints on the X1C or H2C. What you can't print is the servos, a driver board, power, a USB cable and screws, and your past orders cover most of those. For the follower arm the contest needs, you may not have to buy anything. The leader arm only matters for teleoperation and learned grasps later, so it can wait past March.

The official parts list is from the SO-ARM100 repo and the LeRobot SO-101 docs. The follower uses six STS3215 servos at 1:345. The leader uses one at 1:345, two at 1:191 and three at 1:147, so it is easy to move by hand. The "have" column comes from your Gmail order receipts.

| Part | Needed | Status | What your orders show |
| --- | --- | --- | --- |
| Follower servos, STS3215 1:345, 12 V | 6 | Have 6 | You confirmed 6 STS3215 12 V servos on Dec 12, the RCmall set from Feb 2026. They have no box or markings, and the Amazon receipt only says 30 kg, 12 V. Every 12 V, 30 kg STS3215-size servo I found (Feetech C018 and C047, Waveshare ST3235) is 1:345, and a lower ratio would give well under 30 kg, so these are very likely 1:345. A 60-second spin test confirms it: about 45 turns a minute at 12 V means 1:345 |
| STS3215 C046 servos, 1:147, 7.4 V | 3 (leader only) | Have 5 or 6 | Your box label reads ST-3215-C046, 14.4 kg·cm at 7.4 V. C046 is the 1:147 version that the SO-101 leader uses at wrist flex, wrist roll and gripper. The follower needs 1:345 at every joint, so these don't replace follower servos. Likely the April 2026 AliExpress order |
| STS3215 7.4 V | 1 | Have | Stemedu 19 kg, Amazon, Dec 2025. 19 kg matches the 1:345 version, so it can be the leader's 1:345 joint |
| Leader servos at 1:191 | 2 | Need 2 | Only for the leader arm |
| Leader servos at 1:147 | 3 | Have | 3 of your C046s cover these, with 2 or 3 left as spares |
| Bus servo driver board | 1 per arm | Have 1 | Waveshare Serial Bus Servo Driver Board, Waveshare order, Dec 2025. Set its jumpers to B for USB. You also have Waveshare's ESP32 servo driver and General Driver boards, and the RCmall set lists a controller |
| 12 V power, 5 A or more | 1 | Partly | Five 12 V 2 A adapters, Amazon, Feb 2026. Fine for bench moves (Seeed's 12 V kit ships with 2 A) but short of the 5 A the docs ask for under load. On the robot, power the arm from red-crash's pack |
| USB-C cable | 1 per arm | Probably have | Anker USB-C cables, Amazon, Mar 2026 |
| M3x6 screws | many | Have | HELIFOUNER 540-piece M3 kit with 6 mm screws, Amazon, Dec 2025. Used for horns and the frame |
| M2x6 screws | many | Probably have | Hilitchi 400-piece M2, M2.5 and M3 kit, Amazon, 2018. Check it holds M2x6; used for motors and motor holders |
| Table clamps | 2 | Not needed | The arm bolts to red-crash's deck through a printed plate |
| Printed parts | 1 set per arm | Print | The repo's settings are for PLA+, 0.2 mm layers, 15% infill, supports on. Print the tolerance gauges first. Print the follower set and the wide can fingers now; the leader set can wait |

So the follower arm is covered by your six 12 V servos, and they run straight off red-crash's 12 V. The C046s are best kept for a leader arm later: with the Stemedu 1:345 servo, a leader is short only two 1:191 servos (C044). They aren't a good swap into the follower, since 1:147 gives less holding torque than 1:345.

You also have about 6 Feetech SCS0009 micro servos (2.3 kg·cm). They are far too weak for any SO-101 joint, but they suit light jobs on red-crash, such as a flag that pops up for the end signal or a small tilt mount for a camera. They use Feetech's SCS protocol rather than STS, so they need the SCS code path in Feetech's SDK, not the STS one.

Things to check on your shelf, since the receipts can't settle them:

- [ ] Optional: spin one 12 V servo in motor mode at full speed with no load for 60 seconds and count turns. About 45 means 1:345 (the follower's ratio); about 80 would mean 1:191, about 105 would mean 1:147
- [ ] Done Dec 12: you have 5 or 6 STS3215 C046 servos (1:147, 7.4 V), which are leader servos
- [ ] The Hilitchi kit: whether it has M2x6 screws
- [ ] The RCmall box: whether its controller is a USB bus adapter you can use as the second board

For March you likely need to buy nothing for the arm. A 12 V supply of 5 A or more helps on the bench if red-crash's pack can't power the arm there. Two 1:191 servos for a leader arm can wait until you want teleoperation.

## Parts to consider buying

The arm is the only real purchase; everything else is small or already on your shelf. Ordering the arm by about Dec 19 keeps your break free for assembly. Each of these is your call.

| Item | Price seen Dec 12, 2026 | Notes |
| --- | --- | --- |
| [SO-ARM101 Pro unassembled bundle](https://www.seeedstudio.com/SO-ARM101-Pro-Unassembled-Bundle.html) (Seeed) | $295 | Leader and follower servos, two driver boards, printed parts, USB camera for the wrist |
| or the SO-ARM101 Pro servo kit (same page) | $189 | Print the parts yourself on the X1C or H2C; no camera |
| [Spare STS3215 12 V servo](https://www.robotshop.com/products/feetech-12v-30kgcm-magnetic-encoding-servo-sts3215) (RobotShop) | $31.71 | One spare for contest day; check your stock first |
| 12 V regulator for the arm | not priced | Only if red-crash's pack isn't 12 V; 2 A minimum |
| Small real trash can, about 25 to 30 cm tall | not priced | Any light bin with a stiff rim |
| Speaker and short addressable LED strip | likely on hand | For color calls and the end signal |

Your earlier notes had an assembled SO-101 pair at about $339 on Amazon and a KLAYERS SE design at about $218. I didn't recheck those.
