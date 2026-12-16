# Can detector

Finds soda cans in the OAK-D color image and reports, for each can, where it stands on the floor, its color, a brand guess, whether it's standing or lying, and whether it's fully in view. Large data (renders, downloads, weights) lives in `~/can_data`, outside git.

## How it works

1. **Detector:** YOLO11-pose, 2 classes (`can_standing`, `can_lying`) and 8 keypoints.
   - Standing can: points 0-3 lie on the bottom edge of the body (66 mm diameter, 9 mm up): front, right, back and left as seen from the camera. Points 4-7 are the same four on the lid rim (54 mm diameter, 122 mm up).
   - Lying can: point 0 is the center of the bottom end and point 1 the center of the lid end. The rest are unused.
2. **Floor position** ([can_geometry.py](can_geometry.py)):
   - `floor_from_rays` (main method): casts the bottom-ring keypoints onto the floor plane using the camera's height and tilt, then fits a 66 mm circle. That circle's center is the can's spot on the floor.
   - `pose_from_pnp`: runs PnP on all 8 points and needs no camera pose. It depends on the can's real size, so it's less precise.
   - `lying_center`: the midpoint of the two end centers, at axis height.
3. **Attributes** ([attr/train_attr.py](attr/train_attr.py)): a small second-stage network (MobileNetV3-small) runs on each can's crop. It outputs color (red/green/blue/silver), brand (coke/diet_coke/none, as a separate low-confidence guess) and partial (cut off by the frame edge or occluded). Partial cans are reported but never grasped.

## Data

- **Synthetic** ([sim/gen_cans.py](sim/gen_cans.py), Isaac Sim 6.0.1 headless): procedural cans on randomized floors with tape lines, white paper, walls, distractor shapes and lighting. Each frame comes with exact poses, keypoints, visibility and masks. The textures ([sim/make_textures.py](sim/make_textures.py)) are generic look-alikes: a red can with a white wave, a silver can with a red band, and red, green and blue painted cans.
- **Real photos:** Open Images V7 "Tin can" boxes ([data/get_openimages.py](data/get_openimages.py)). Annotations are CC BY 4.0 and the images are listed as CC BY 2.0, with per-image credits in `ATTRIBUTION.csv` next to the download. These photos have boxes only, so they train detection on real photos but not the keypoints.

Sample frames with their exact labels: cyan boxes are full cans, magenta boxes partial. Filled dots are visible keypoints and rings hidden ones. Dot colors mark front, right, back and left.

![Synthetic training frames](../docs/images/detector-sim-samples.jpg)

## Camera assumptions

- **Camera:** original OAK-D color camera (IMX378). Luxonis lists a 69° horizontal FOV for the 16:9 modes, so at 1280x720, fx = fy ≈ 931 px with the principal point at the center.
- **No distortion modeled.** Undistort real frames, or check the residual once the camera is calibrated.
- **No color-camera calibration found.** The red-crash repo has only a left mono-camera calibration (640x400, fx ≈ 552). The OAK-D stores its own factory calibration on the device, and the real intrinsics should come from there.
- **Camera height:** 0.20-0.36 m. This range is an estimate: an 84 mm deck plus the pan-tilt stack in [pan-tilt-design.md](../docs/pan-tilt-design.md). The exact height will come from the base model.
- **Tilt:** 5-65° down, with roll ±1.5° (1 sigma).

## Running

```bash
python detector/sim/make_textures.py ~/can_data/textures
python detector/sim/gen_watchdog.py --name train --seeds 1 2 3 --frames 2500   # restarts Isaac on GPU hangs
python detector/data/get_openimages.py ~/can_data/real/openimages
python detector/data/build_yolo.py --out ~/can_data/yolo/v1 --train ~/can_data/sim/train_s* --val ~/can_data/sim/val_s101 --openimages ~/can_data/real/openimages
yolo pose train data=~/can_data/yolo/v1/data.yaml model=yolo11m-pose.pt imgsz=1280
python detector/eval_sim.py --model best.pt --data ~/can_data/sim/eval_s201 --out detector/results/<name>
```

Results by distance are in [results/](results/).
