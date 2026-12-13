# can2: red-crash in the RSSC clean-the-room contest

Plans for red-crash's entry in the RSSC clean-the-room contest (Can-Do 2) on Saturday, March 13, 2027.

The earlier Isaac Sim setup for white-crash that used to live in this repo is now `berickson/white-crash-sim`.

## Documents

These are markdown snapshots taken Dec 12, 2026. The live, editable versions are Claude Docs.

| Doc | Snapshot | Live doc |
| --- | --- | --- |
| System design: hardware and control diagrams, arm camera decision, open questions | [docs/system-design.md](docs/system-design.md) | [Claude Doc](https://claude.ai/artifact/FGdFn7ACySjjFVdB8Shtc6) |
| Arm build plan: SO-101 parts, gripper, milestones | [docs/arm-build-plan.md](docs/arm-build-plan.md) | [Claude Doc](https://claude.ai/artifact/LRLaprrzbmiAkg7YiQq58R) |
| Contest rules, scoring and the Nov 14, 2026 results | [docs/contest-rules.md](docs/contest-rules.md) | [Claude Doc](https://claude.ai/artifact/7914j2fKXy1n1svCfqGGX3) |

## Related repos

- `berickson/red-crash` (branch `jazzy`): the robot's ROS 2 Jazzy workspace. Contest ROS packages (mission, perception) go here.
- so-arm: the SO-101 ROS 2 package (description, bringup, ros2_control plugin), not on GitHub yet.
- `berickson/nerd-servo-buddy`: ESP32 firmware for the Waveshare servo driver that runs the arm.
