# Project journal

A running log of red-crash's entry in the RSSC clean-the-room contest on March 13, 2027: what was decided, what Brian asked the AI for, what the AI did, and what came of it. It's kept for a possible club talk about building a contest robot with AI help.

Notes on how it's written:

- Times are Pacific. Commit hashes link the log to the repos.
- Brian's prompts are paraphrased, not quoted. He often prompts by voice dictation, in short messages through the day.
- "The AI" is Claude. Several Claude sessions worked in parallel: a chat that planned and tracked the work, and Claude Code sessions on the lab Mac and the desktop that wrote code and CAD.
- Every session doing contest work adds its entries here, newest at the bottom of each day.

## The project at a glance

- **Contest:** three colored cans in a taped 6 ft square go into a trash can, autonomously, within 5 minutes. Bonus points for knowing colors, an end signal and using a real trash can. Details are in [contest-rules.md](contest-rules.md).
- **Robot:** red-crash, an existing ROS 2 robot (modified goBILDA BeeLine base, RoboClaw, Orange Pi 5B, OAK-D on a pan-tilt), plus an SO-101 follower arm.
- **Approach:** mods to a robot that already works, not a new build. Bring each piece up on the bench on its own, then integrate.

## 2026-12-12 (Sat): deciding what to build

**Research.** Brian said he'd enter the next contest. The AI read the club's meeting transcripts and the mailing list to pin down the rules, the scoring, the March date and what November's entrants did. November's winner scored 80 using YOLO on a Raspberry Pi with an AI accelerator. Result: a rules brief, now [contest-rules.md](contest-rules.md).

**Platform.** Brian asked to brainstorm: a new robot just for this, red-crash, or even his robot dog. His test was that an involved robot should be general purpose afterward. The AI laid out three options and recommended red-crash with an SO-101 arm, since the contest becomes its first job rather than its only one. Brian picked red-crash with an arm.

**Parts.** Brian thought he already had most of the SO-101 parts and asked for an inventory. The AI checked the SO-101 parts list against his past orders and photos of his servos. It found that his 7.4 V servos were leader-arm parts and that his six unmarked 12 V STS3215s were very likely the follower's 1:345 ratio, with a turn-counting bench test to confirm. Everything structural prints in PLA on a 1 kg spool.

**Plans.** The AI wrote a system design and an arm build plan, and worked through choices with Brian:

- Camera for grasping: use the OAK-D on the pan-tilt rather than adding a wrist camera.
- Can location: monocular geometry from a flat floor and the known can size, with OAK-D depth as an option.
- Failsafe: on link loss the arm holds position at reduced torque and latches a fault. Brian's rule was that the e-stop should know nothing about what triggers it.
- Trash can: the robot won't carry its own bin. Brian felt that would be cheating the spirit of the contest.

**Repo.** Brian wanted the plans in a public repo. The old can2 content moved to `white-crash-sim`, and this repo got the contest docs (3df7032).

**Arm software started.** A Claude Code session started the `so-arm` ROS 2 package: robot description, mock and real bringup, and a framed binary protocol over USB at about 100 Hz.

## 2026-12-13 (Sun): the arm moves

**Printing and assembly.** The SO-101 follower finished printing and was assembled. By evening it moved through the servo-buddy board.

**Host protocol.** The servo-buddy firmware got a binary host protocol over USB serial so a PC or ROS 2 can drive it (nerd-servo-buddy 7448f7c). The servo library gained a block read across several servos at once (nerd-bus-servo 71e1989).

## 2026-12-14 (Mon): fast enough, then picking cans

**ROS 2 interface plan.** Brian asked for a plan before code for moving the ROS 2 driver into nerd-servo-buddy, so it serves any robot and not just the arm. The plan calls for a generic driver at 100 Hz and an e-stop with no knowledge of what triggers it (nerd-servo-buddy f30c7e1).

**Phase 0 on the lab Mac.** A Claude Code session measured how fast the board can cycle all six servos:

- Fixed missing includes in the build.
- Found that bus reads went byte by byte. Chunked reads brought the 6-servo cycle's 99th percentile from 9.3 ms to 6.7 ms with torque on (nerd-bus-servo 1b9469f).
- Found that the servo doesn't clamp a torque-limit write to its EEPROM maximum, which matters for the failsafe.
- Added `record_play.py` to record and replay arm motions (nerd-servo-buddy 123565d).

**First picks.** That evening the arm was picking fake cans on the bench. Brian asked what came next.

**Replanning.** The AI's first answer was a fresh to-do list. Brian redirected it twice: can2 was already the source of truth, so he wanted a summary of the plan, and red-crash already exists, so the work is mods, not a build. He also chose to work disconnected, getting each piece working on the bench before integration, with the pan-tilt camera and can detection next. He asked whether the pan-tilt driver should match the arm's. The AI rewrote the plan around that order and added [work-plan.md](work-plan.md) (fe3b582).

Lesson: an AI-written plan drifts when it fills gaps with guesses. An earlier draft had the wrong base and a lidar the robot doesn't have. Since then the docs only list hardware Brian has confirmed.

## 2026-12-15 (Tue): a new pan-tilt

**Servo choice.** Brian ordered more 12 V STS3215 servos and a second servo-buddy board, and said he'd design a pan-tilt around that servo, using two 7.4 V STS3215s he had for bench tests. This replaces the old LewanSoul servos and BusLinker, so the pan-tilt and the arm share one firmware and one ROS 2 driver. The AI updated the plan (80f2e3d).

**Looking for a ready-made design.** Brian asked whether a printable STS3215 pan-tilt already existed. The AI found nothing fully printable for this servo and the OAK-D, so the design was done in-house.

**CAD.** A Claude Code session on the lab Mac designed the pan-tilt in CAD with Brian: STS3215s on both axes, a bearing race at the pan joint, a cable tie-down, tilt from -90 to +40 degrees and full-turn pan. Result: [pan-tilt-design.md](pan-tilt-design.md), the files in `cad/pan-tilt/` and renders (2ef11de). A second pass wrapped the tilt servo and camera and broke all outside edges (e9e65ff). Open items are thin slivers, mesh defects in two printed parts and the cable tie-down.

## 2026-12-16 (Wed): arm shake and a can detector

**Arm shake.** The arm shook while holding position, and it returned home between moves. Brian floated running the servos in PWM mode under model-predictive control. The AI pointed out that the servo's angle limits don't apply outside position mode and that it has no command timeout of its own, so the servo-buddy firmware would have to enforce limits and timeouts. Brian decided the firmware is trusted for that, since it also controls servo power, and parked advanced control as a side project for later.

**The can detector ask (8:32 AM).** With a couple of free hours before heading out, Brian asked the AI to set up and train a can detector while he was away: precise can position, can color, and brand (Coke vs Diet Coke) as a bonus.

**8:33 AM.** No cans on hand, so training data had to come from the internet. The AI noted that training needs the desktop's RTX 4090 through a Claude Code remote-control session. It proposed adding Isaac Sim synthetic cans to measure location accuracy, since internet photos have no ground truth. Brian agreed.

**8:36 AM, requirements.**

- Floor position within a few millimeters, for grasping.
- Cans cut off at the edge of view are flagged as partial and never grasped.

The AI's proposal: cans are round, so find the rim, not corners. Keypoints on the bottom and top rims, an ellipse fit and the known 66 mm diameter give the floor center. A full/partial flag comes from sim, where visibility is known exactly. Color always; brand as a separate, low-stakes guess.

**8:38 AM.** The arm grasps best at 250-350 mm. With the camera-to-arm offset, the target camera distance is about 0.5 m.

**8:39 AM.** Lying-down cans as a show-off feature, grasped differently. Standing cans are the must-have and lying cans the stretch goal. For a lying can the keypoints are the two end centers, which give its center and axis.

**8:39 AM.** Far cans still need detecting for the approach, with looser accuracy, a bit past arena size. Targets: a few mm near 0.5 m, a few cm out to about 3 m (the arena's diagonal is about 2.6 m).

**8:41 AM.** Get the best model first, then shrink it to run on the OAK-D. The preference is all detection on the OAK-D, with a fallback of a first pass on the OAK-D and a second pass on a bigger computer.

**8:42 AM.** Brian asked for a running journal of all the contest work, not just the detector, for a possible club talk. He asked that his prompts be paraphrased and the journal kept public-facing. This file is that journal, backfilled from the project chat and the commit history.

**8:53 AM, a model of the base.** The plan still said to tape-measure the deck height. Brian pointed out that goBILDA publishes CAD for the chassis kit and he'd already given the wheel size, so measuring by hand was the wrong approach. He asked for a full 3D model of the base, like the arm's, to show the whole robot in RViz and to use as the basis for later designs. The AI found the STEP file on goBILDA's BeeLine kit page and changed the plan to build the base model and URDF from it, with the deck height taken from the model (74685df).

**9:00 AM, building the base model.** Brian asked for the model itself: goBILDA's BeeLine STEP file changed to red-crash's two drive motors and 120 mm wheels, part numbers checked on goBILDA's pages and in red-crash's code rather than guessed, and a URDF with meshes like the arm's, placed where red-crash's ROS 2 code expects it. The AI confirmed the motor from red-crash's encoder settings: 537.7 counts per turn is goBILDA's 5203 19.2:1, and the counts per meter work out to 120 mm wheels driven 1:1. In CAD it took two motors out of the kit, swapped in goBILDA's 120 mm Rhino and omni wheels, seated them on the kit's hubs and cleared every overlap. The top of the frame rails comes out at 86 mm above the floor, 2 mm over the plan's 84 mm, because the kit's centre wheels sit 2 mm lower on drop-center plates. The CAD went into [cad/base/](../cad/base/) (7a218c9), and the robot description into red-crash as a new `red_crash_description` package, the first one there. Brian then confirmed the model matches the robot: the Rhinos and omnis are where the model has them, and the motors are the kit's, one pair instead of two. Still to measure: the plywood deck's thickness.

![red-crash base model](images/base-iso.png)

**9:06 AM, a full simulation later.** Brian added a later goal: once the base model, the arm and the detector are further along, simulate the whole mission in Isaac Sim, with the robot and arm, cans, people standing around and light reflecting off the floor. The AI added it to the plan's testing section.

**Detector setup on the desktop (Claude Code).** Brian handed the full detector requirements to a Claude Code session on the desktop with the RTX 4090. This entry pins down how each requirement is being met:

- Standing cans: rim keypoints, a known-size fit and full/partial flags. Lying cans are the stretch goal.
- Accuracy is measured in sim against distance.
- The model family must shrink to run on the original OAK-D.

- **Model family.** The original OAK-D (RVC2) runs FP16 networks converted with OpenVINO 2022.3 at most, and Luxonis's maintained tooling converts YOLOv8 and YOLO11 detect/pose/seg models to it. Luxonis's own YOLOv8n-pose runs at about 33 inferences/s at 512x288 on RVC2. The choice: YOLO11-pose. Train a large model for accuracy first, then a nano one for the camera.
- **Keypoints.** There are 8 per can, defined relative to the camera so a symmetric can still has well-defined points.
  - Standing can: front, right, back and left on the body's bottom edge (66 mm), and the same four on the lid rim.
  - Lying can: the two end centers.
  - A small second network on each crop gives color, a brand guess and the partial flag.
- **Floor position.** Two methods, both checked on perfect keypoints in sim:
  - Ray-casting the bottom-ring points onto the floor (using the camera height and tilt) and fitting a 66 mm circle: about 0.2 mm median error.
  - PnP on all 8 points: about 6.5 mm, because it judges depth from apparent size, and the sim varies can size by ±2%.
  - The floor method is the main one. Its weak spot is camera-tilt error: about 2 cm per degree at 0.5 m.
- **Camera.** No color-camera calibration was in the robot repo (only a mono one). The sim uses the OAK-D datasheet: 69° horizontal FOV at 1280x720, so fx ≈ 931 px. The camera sits 0.20-0.36 m up and tilts 5-65° down.
- **Internet data.** Open Images V7 has about 1,500 photos with 3,273 "Tin can" boxes. Its annotations are CC BY 4.0 and its images are listed as CC BY 2.0, and per-image credits are saved with the download. Brand-labeled (Coke vs Diet Coke) sets exist only on Roboflow, which needs an API key. Datasets with a non-commercial or no-derivatives license were skipped.
- **Isaac Sim synthetic data.** Procedural cans in generic red/silver look-alike labels and red, green and blue paint, on randomized floors with tape lines, paper, walls, distractor shapes and lighting. Exact poses come from the scene.
  - Problem: frames came out as blurry blobs. Writing into a `Gf.Matrix4d` one element at a time edits a temporary copy, so every object sat at the origin. Building the matrix whole fixed it.
  - Problem: RTX hit GPU page faults and hung every few frames while texture files were being swapped on live materials. Creating one material per texture and rebinding them fixed it, and a watchdog restarts Isaac if it ever hangs again.
  - Generation runs at about 6 frames/s: 15,000 training, 500 validation and 1,500 evaluation frames.

**10:24 AM, where the arm goes.** Brian looked at the base model render and called it a good start. The things he has added to the robot since the kit (the deck, electronics and so on) still need to go into the model. For the arm he first leaned toward mounting it between the two front beams, then added a second option: off to the left or right side, so the camera's view ahead stays clear. He also suggested using the gap between the front beams: the robot drives up so the can sits in that gap, close to both the camera and the arm. The AI recorded both options and the gap idea in the plan, and added a step to bring the model up to date with the robot.

**10:26 AM, printed adapters over plywood.** Brian noted the plywood plank on red-crash went on before he had a good CNC and 3D printer. Now that he has both, the arm, the camera and the rest will likely mount through 3D-printed adapters. The AI noted this in the plan's arm mount step.

**10:27 AM, the arm goes on the side.** Brian locked in a side mount, with the left side his pick for now, so the camera's view ahead stays clear, with cans picked from the gap between the front beams. The AI marked the arm mount location decided in the plan.

**Detector, first numbers (afternoon).**

- **Data.** Generation finished with no Isaac Sim hangs: 15,000 training frames, plus validation and evaluation sets. About 60% of cans were cut by the frame edge, because near cans stand 300–400 px tall in the image. Placement was changed so about 70% of cans fit fully in view.
- **Training.** YOLO11m-pose at 1280 px trains in about 8.5 minutes per epoch on the 4090.
- **Early check.** Weights from epoch 3 of 40, on the evaluation renders:
  - Every fully visible can was detected, out to 4 m.
  - At grasp range (0.4–0.6 m), the floor-position error is 2.3 mm median when the camera pose is exact.
- **The camera pose limits accuracy, not the detector.** With 0.5° of noise added to camera tilt, the floor-ray method drifts to 7 mm at 0.5 m and 6 cm at 2 m, because a ray hitting the floor at a shallow angle amplifies tilt error. PnP from the can's own size doesn't use the floor plane, and it stays around 2 cm at 2 m. Blending the two by their expected errors gives 4.2 mm median at 0.5 m and 2–7 cm at 2–3 m.
- **OAK-D path.** A YOLO11n-pose blob compiled for the original OAK-D: ONNX, then OpenVINO 2022.3 IR, then Luxonis's offline compiler. It needed `MYRIAD_ENABLE_MX_BOOT NO` to compile without a camera attached. Speed on the device is still to be measured.

**Detector v1 done (evening).** Training and evaluation finished. All numbers are from Isaac Sim renders the model never saw. Details and a plot are in [detector/README.md](../detector/README.md).

- **Large model (YOLO11m-pose, 1280 px).**
  - Finds every fully visible can out to 4 m, with very few false alarms.
  - Floor-position error at grasp range is 0.6 mm median with the exact camera pose, and 4.3 mm at 2.5-3 m.
  - With 0.5° of camera tilt noise, the best method (PnP from the can's outline) gives 4 mm at 0.5 m and 2.6 cm at 3 m.
  - Lying cans come out at about 1 mm up close.
- **Nano model (YOLO11n-pose, 640 px), the on-camera candidate.** Nearly as good up close (0.9 mm, or 4.3 mm with pose noise) and weaker past 1.5 m.
- **On the camera.** The nano detector and the color/brand/partial network both compiled to Myriad X blobs. The Myriad compiler has no HardSigmoid, so the attribute network's MobileNetV3 activations were rewritten as identical relu6 forms.
- **Lesson.** The keypoints are now precise enough that knowing the camera's tilt matters more than the detector.
- **Open.**
  - Real photos of cans at measured spots.
  - Pan-tilt and camera-mount calibration.
  - Real intrinsics from the camera.
  - Speed on the device.
  - Real brand data.

### Sim frame review sheets

- Asked for a bigger batch of the training renders to eyeball.
- Drew 48 random frames with their labels as six contact sheets in `docs/images/sim-review/`: near, mid and far standing cans, lying cans, partial cans, and empty frames.

**7:30 PM, the deck and the rear wheels in the base model.** Brian gave the details the base model was missing:
- A 5 mm plywood deck, about 240 mm front to back and 360 mm across.
- Two identical cross members, where the kit has one full U-channel and one low-side channel.
- Two stacked omni wheels on each side at the back.

The AI checked the kit's assembly guide: step 6 puts two omni wheels on each hub-shaft, one either side of its flange, turned so the rollers alternate and together roll like one wide wheel.

What changed in the model:
- **Rear wheels.** Each now has the second omni wheel on the outer face of its flange, turned 15°, half the 30° spacing of its 12 rollers. Together the pair is 24 mm wide.
- **Cross members.** The low-side channel is now a copy of the full U-channel and its quad block mounts. The two channels span 240 mm, the deck's length, which puts the new one ahead of the centre axle.
- **Deck.** The plywood sits on the rails over both cross members.
- **Height.** The deck top is 91 mm above the floor (rail tops at 86 mm plus 5 mm of plywood), and the URDF's `deck_link` moved up to it.

The fit check turned up one clash: in the kit's layout, the new mounts land on the screw head that holds each belt-tensioner pulley. On the robot one of those parts must sit a little differently, so that's a question for Brian.

![red-crash base model with the deck](images/base-iso-deck.png)

**7:50 PM, the motors were on the wrong side.** Brian spotted that the model had the motors too far forward. On red-crash they sit two large holes further back, on the other side of the gears that drive the centre axle. The kit has one motor pair on each side of those gears, 24 mm away. The model had kept the forward pair, so the AI swapped it for the rear pair. It also took out the forward pair's gears and mounting screws, which the earlier version had left floating where the removed pair used to be.

**8:05 PM, a narrower frame.** Brian measured red-crash at 360 mm across the outside of its side rails, where the model had 384 mm, and counted 10 large holes along each cross member, where the model had 11. goBILDA parts are on a 24 mm pitch, so that's the 10-hole, 264 mm U-channel. The AI swapped in goBILDA's model of that channel and moved each side of the frame, with its wheels and motor, 12 mm inward. The deck now ends flush with the outside of the rails. This also settled an old mismatch: red-crash's drive code says the wheels are 414 mm apart, and the model had 438 mm. The narrower model has 414 mm exactly.

**8:15 PM, the control tower.** Brian described red-crash's control tower: a 5-hole goBILDA U-channel standing on the front cross member, with goBILDA's 144 mm round aluminum baseplate on top. Centring it was awkward because the 10-hole cross member has no hole at its middle, so he drilled extra holes to bolt it on. The AI added both parts from goBILDA's models. The top of the plate comes out 241 mm above the floor, and the robot description gained a frame there, `tower_top_link`, ready for the camera head. The electronics on the deck are left out for now.

![red-crash base model with the control tower](images/base-iso-tower.png)

**8:25 PM, a clash cleared.** The screws holding the kit's belt-tensioner pulleys ran into the front cross member's mounting blocks. Brian said the tensioner doesn't need to be exact, so the AI removed just those two screws. The rest of the overlaps in the model come from goBILDA's own parts, such as screws drawn into threaded holes.

## 2026-12-23 (Wed): where the arm goes, take two

**The arm moves over the left front wheel.** The layout study had shown that from the left front beam the arm can't grab a can in the gap from the side: the gap is too close to its shoulder. Brian picked grabbing cans in front of the front beams instead. The arm may sit on the side channel over the left front wheel and should take as little of the center as possible, and the wheels stay as they are. The AI scanned 30 mounts over the wheel with the SO-101's kinematics and checked each against cans spread across the floor ahead.
- The arm's base goes on a printed plate over the wheel, 143 mm above the floor, on a pedestal on the left rail. It turns so the arm's zero points inward, which keeps the base within 5 mm of the rail's inner face.
- The robot stops with the can about 170 mm ahead of its front wheels, straight ahead of its center, and anywhere within ±60 mm of that spot works with at least 10 mm to spare.
- The camera keeps most of the can in view while the arm comes in.
- The arm carries a can and stows folded along the left rail, inside the robot's outline. It can drop a can into a bin 200 to 300 mm across and 250 to 300 mm tall standing just ahead of the robot.
- Details and pictures: [cad/layout/README.md](../cad/layout/README.md#option-d-arm-over-the-left-front-wheel-side-grasp-in-front-of-the-robot-2026-12-23).

![arm over the left front wheel, side grasp](../cad/layout/images/d_side_grasp_front.png)

**The arm mount, printable.** Brian chose a fixed mount for today (quick release later), the stock SO-101 base, and heat-set inserts between the pedestal and the plate. The AI drew two printed parts in [cad/arm_mount/](../cad/arm_mount/README.md). A pedestal locates on the left rail by two rings in its Ø14 holes and bolts down behind the front axle's pillow block, with the nuts under the rail's top wall where Brian said there's room above the belt. A plate takes the arm's base on four inserts and sits on the pedestal on two pins. A lip down the pedestal's inner face carries two screws into inserts, reachable from the front of the robot, so the arm comes off without unbolting the pedestal. The plate clears the wheel tread by 8 mm. Screws that came up from underneath were dropped, because the front axle's pillow block sits in the way inside the channel.

**Arm mount, revised after review.** Brian questioned four things about the first plate:

- The rib sticking out toward the wheel.
- A perimeter fillet that thinned the plate where the lip hung off it.
- Plain (not countersunk) screw holes.
- No self-registration.

The plate now has a 12 mm skirt that slides down over the pedestal with 0.15 mm a side (the `skirtClr` parameter), so the arm drops on in exactly one place. The skirt also takes over the stiffening the rib did. The inner skirt wall is flush with the plate, so there's no weak joint, and it carries two countersunk M4 flat heads into the pedestal's inserts. Brian then asked for pan heads again, and for the skirt to go 5 mm deeper (17 mm) so the screws aren't at the edge. They now sit 11 mm above the skirt's bottom. The rib and the pins are gone. The skirt clears the tire by 3.85 mm.
