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

## Results (v1, Dec 16, in sim)

Model: YOLO11m-pose at 1280 px, 40 epochs on 15,000 renders plus 1,222 Open Images photos. Evaluated on 1,500 separate renders ([results/m1280_v1/eval.md](results/m1280_v1/eval.md)).

![Floor position error vs distance](../docs/images/detector-error-vs-distance.png)

- **Detection:** 100% recall on fully visible cans at every distance out to 4 m, 0.016 false positives per image, and 100% standing/lying class accuracy. Recall on partial cans is 91-99% out to 2.5 m.
- **Floor position (median / p90 error):**

  | distance | exact camera pose | camera pose ±0.5° (PnP) |
  | --- | --- | --- |
  | 0.4-0.6 m | 0.6 / 1.3 mm | 4.1 / 8.8 mm |
  | 2.5-3.0 m | 4.3 / 14 mm | 2.6 / 6.4 cm |

  The keypoints are precise enough that the camera pose sets the accuracy limit. With the pose off by 0.5°, the floor-ray method misses by 6.6 mm at 0.5 m and up to 20 cm at 3 m. PnP from the can's own outline holds 4 mm and 2.6 cm there.
- **Lying cans:** about 1 mm median up close and about 1 cm at 3 m, with the exact camera pose ([results/m1280_v1_val_lying/eval.md](results/m1280_v1_val_lying/eval.md)).
- **Attribute net** (sim validation crops): color 98.6%, brand 98.4% (on look-alike labels only), partial 98.7%.
- **Real photos:** on Open Images photos (close-up product shots, unlike the robot's view), the epoch-9 weights found 79% of labeled cans at 64% precision. Real accuracy can't be measured until there are photos with known can positions.

### OAK-D candidate: YOLO11n-pose at 640 px

2.7M parameters, 60 epochs ([results/n640_v1/eval.md](results/n640_v1/eval.md)):

- 100% recall on full cans out to 4 m and 0.025 false positives per image.
- Floor error at 0.4-0.6 m is 0.9 mm with the exact camera pose and 4.3 mm with PnP under a ±0.5° pose error. At 2.5-3 m it is 1.4 cm and 4.2 cm.
- Close up it is nearly as good as the 1280 px model; it loses ground past about 1.5 m.

## On the OAK-D

The original OAK-D (RVC2) runs FP16 blobs from OpenVINO 2022.3, the last OpenVINO version with Myriad X support. [oak/export_rvc2.sh](oak/export_rvc2.sh) goes from Ultralytics to ONNX to IR to blob, compiling offline with Luxonis's converter image. Both stages compile:

| model | input | blob | notes |
| --- | --- | --- | --- |
| YOLO11n-pose (detector) | 640x384 BGR U8 | 6.0 MB, 6 SHAVEs | The FP16 IR matches the PyTorch model to within 0.03 px. |
| Attribute net | 128x128 BGR U8 crop | 4.1 MB, 4 SHAVEs | [attr/export_attr.py](attr/export_attr.py) swaps HardSigmoid/HardSwish, which the Myriad compiler lacks, for identical relu6 forms. |

Output of the detector blob: (1, 30, 5040), one column per anchor. Rows 0-3 are the box (cx, cy, w, h in input pixels), rows 4-5 the class scores (standing, lying), and rows 6-29 the 8 keypoints as (x, y, visibility logit). The Luxonis YOLO pose parser should decode it on-device. The blobs are under `~/can_data/runs/n640_v1/weights/` and `~/can_data/attr/v1/` on the desktop, not in git.

### Live viewers (browser, 2026-12-20)

The live tools (`live_oak.py`, `live_oak_nn.py`, `track_can.py`, `depth_check.py`, `label_capture.py record`, `sim/watch_frames.py`) show their video in a browser instead of an OpenCV window ([webview.py](webview.py), standard library only). The OpenCV/Qt window went through Xwayland, which grew to 37 GB and froze the desktop.

- Running the script opens a Chrome app window (no tabs or address bar; the default browser if there is no Chrome). The video is on the left; readouts that used to be drawn on the image (fps, latency, pan/tilt, lens) are in the side panel, with a button for each key.
- The keys are the same as before and work anywhere in the window. `h` now hides the button panel; the key list is no longer drawn on the image.
- `q`, closing the window (the script stops ~2 s later), or Ctrl-C in the terminal all quit cleanly.
- `--no-browser` prints the URL (`http://localhost:8080` and the LAN address) for viewing from another machine or a phone. `--port` picks the port; if it is busy the next free one is used.
- Only the newest frame is sent (MJPEG at `/stream`), so a slow viewer drops frames instead of queuing them. `python detector/webview_test.py` checks the viewer without hardware; `--demo` shows a test pattern.

### Running on the camera (2026-12-18)

[live_oak_nn.py](live_oak_nn.py) runs the detector blob on the OAK-D itself; the host only decodes the (30, 5040) output, runs NMS and draws.

- **n640_v3** is the default since 2026-12-20 (round 3: 9 keypoints, overhead and close-range renders). Real frames: overhead keypoint confidence 0.95 (v2: 0.01), stereo/PnP size ratio 1.02 (v2: 0.92, cans read ~8% small); confirmed live by the user. Comparison in [results/round3/n640_v3_vs_v2.md](results/round3/n640_v3_vs_v2.md).
- **n640_v2** (YOLO11n-pose at 640, fine-tuned from n640_v1 with the keypoint-confidence fix and sweep motion blur on half the training images, 40 epochs, no early stopping): a steady **15 fps** (the camera rate) with about 140 ms from capture to result. The medium model compiled at 640x384 runs at under 4 fps and, trained at 1280, misses cans at 640.
- n640_v1 gives keypoint confidence 0 on real frames (trained before the fix), so don't use it.
- Held-out sim, 400 frames each, imgsz 640, median floor error with the exact camera pose (n640_v2):

| | recall 0.4-0.6 m | recall 1-1.5 m | recall 1.5-2 m | error at 0.4-0.6 m | false positives/image (conf 0.25) |
| --- | --- | --- | --- | --- | --- |
| Office | 1.000 | 0.957 | 0.909 | 1.2 mm | 0.46 |
| Hospital | 1.000 | 0.986 | 0.960 | 1.3 mm | 0.16 |
| eval_v2 with 30 px pan blur | 1.000 | 1.000 | 0.969 | 1.3 mm | 0.11 |

  For comparison, m1280_v2 (no blur training) finds 53% of cans at 1.5-2 m with 30 px of blur.
- On real frames the keypoint outline fits to 3-5 px, against 1-2 px for m1280 on the GPU. Good for finding cans; for grasp positions, average a few still frames or use the larger model.
- Real false positives seen so far: a black cable at the frame edge as a "lying" can (0.73), a CO2 monitor display (0.57). The viewers count a detection as a can at confidence 0.6 or more and draw weaker ones in gray.

## Open items

- **Real-world accuracy is unmeasured.** Everything above is in sim with perfect intrinsics. Next step: photos of real cans from the robot camera at taped, measured floor spots.
- **The camera pose sets the accuracy limit.** A ±0.5° camera tilt error costs more than the detector does. Calibrate the pan-tilt zero and the camera mount, or estimate the floor plane from the cans themselves: PnP gives each can's up-axis, which is the floor normal in camera coordinates. Until then, PnP (or the fused estimate) is the safer choice beyond about 0.5 m.
- **Intrinsics (v1 used datasheet values).** The desktop OAK-D's EEPROM gives fx 987.6 px at 1280x720 (HFOV 65.9°, vs the 69° assumed in v1); v2 renders use it, with ±3% jitter. Lens distortion isn't modeled.
- **Lock the color camera's focus.** The IMX378 has autofocus; a moving lens blurs some frames and shifts the focal length. Lens position 129 (0-255) is sharp from 0.5 m to 2 m on the desktop unit (calibrated at 135). `detector/live_oak.py` locks it there by default; the robot's OAK-D node needs the same manual-focus control.
- **Camera height and tilt ranges are estimates** until the base model gives the deck height.
- **Device speed is unmeasured.** No OAK-D was attached to the desktop, so detector FPS and the two-stage DepthAI pipeline still need testing.
- **Brand is trained on look-alike textures only.** The Coke vs Diet Coke set on Roboflow (CC BY 4.0) needs an API key. Real-photo crops would also help color under real lighting.
- **Sim-to-real gaps:** no camera noise, motion blur or real can wear (dents, glare) yet. On real close-up photos the model reached 79% recall and 64% precision (epoch 9). Adding a few hundred real robot-view photos would help most.

