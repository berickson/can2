# Sim training frames for review

48 random Isaac Sim training frames (seeds 1-6), 8 per sheet, with their ground-truth labels drawn.
Made by `detector/sim/review_sheets.py` (seed 7); rerun it to draw a different set.

| Sheet | What's in it |
|---|---|
| [sheet1](sheet1.jpg) | standing cans, nearest under 0.7 m (grasp range) |
| [sheet2](sheet2.jpg) | standing cans, nearest 0.7-1.8 m |
| [sheet3](sheet3.jpg) | standing cans, all beyond 1.8 m (2x zoom inset on small cans) |
| [sheet4](sheet4.jpg) | frames with lying cans |
| [sheet5](sheet5.jpg) | frames with two or more partial cans |
| [sheet6](sheet6.jpg) | empty frames (negatives, no can) |

How to read the labels:
- **Box:** cyan means a full can; magenta means partial (cut by the frame edge, or less than 90% visible). Partial cans are reported but never grasped.
- **Standing-can keypoints:** the bottom ring (r = 33 mm) and the lid rim (r = 27 mm), relative to the camera. Green is front, yellow right, red back, blue left.
- **Lying-can keypoints:** green is the bottom-end center and yellow the lid-end center.
- **Dots:** filled means visible, a ring means hidden by the can itself or another object. Keypoints outside the frame aren't drawn.
- **Text:** pose, color class and distance from the camera. The tile corner shows the frame id (`seed_frame`) and any branded cans (coke / diet_coke look-alike textures).

Floor textures aren't stored in the labels. To spread floors, the sampler skips frames whose bottom strip looks like one already picked.
