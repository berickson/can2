# can2: red-crash in the RSSC clean-the-room contest

Plans for red-crash's entry in the RSSC clean-the-room contest (Can-Do 2) on Saturday, March 13, 2027.

The earlier Isaac Sim setup for white-crash that used to live in this repo is now `berickson/white-crash-sim`.

## Documents

These markdown files are the source of truth. The Claude Docs linked below are Dec 12, 2026 copies and are not kept up to date.

| Doc | File | Dec 12 copy |
| --- | --- | --- |
| Work plan: what's done, what's next in order, dates, packing list | [docs/work-plan.md](docs/work-plan.md) | — |
| System design: hardware and control diagrams, arm camera decision, open questions | [docs/system-design.md](docs/system-design.md) | [Claude Doc](https://claude.ai/artifact/FGdFn7ACySjjFVdB8Shtc6) |
| Arm build plan: SO-101, gripper, mounting, vision, pick-and-place | [docs/arm-build-plan.md](docs/arm-build-plan.md) | [Claude Doc](https://claude.ai/artifact/LRLaprrzbmiAkg7YiQq58R) |
| Pan-tilt design: verified servo and OAK-D specs, decisions, ranges, cables, print and assembly notes (CAD in [cad/pan-tilt/](cad/pan-tilt/)) | [docs/pan-tilt-design.md](docs/pan-tilt-design.md) | — |
| Can detector: model, data, sim generator, camera assumptions, results by distance | [detector/README.md](detector/README.md) | — |
| Journal: dated log of decisions, prompts (paraphrased), what the AI did and results | [docs/journal.md](docs/journal.md) | — |
| Contest rules, scoring and the Nov 14, 2026 results | [docs/contest-rules.md](docs/contest-rules.md) | [Claude Doc](https://claude.ai/artifact/7914j2fKXy1n1svCfqGGX3) |

## Related repos

- `berickson/red-crash` (branch `jazzy`): the robot's ROS 2 Jazzy workspace. Contest ROS packages (mission, perception) go here.
- `berickson/so-arm` (private): the SO-101 ROS 2 package (description, bringup, ros2_control plugin).
- `berickson/nerd-servo-buddy`: ESP32 firmware for the Waveshare servo driver that runs the arm.
