# red-crash layout study: camera head on the tower, SO-101 on the left front beam

Layout and clearance check only, done before any parts are designed. The docks are 15 mm placeholder blocks.
Design file: `red_crash_layout.sc` (SolidCraft).

## What is in the model

- **Base frame.** These bodies come from `cad/base/red_crash_base.sc`: both rails, both cross members, the 5-hole tower channel, the deck, the wheels and the front pillow blocks. The 144 mm plate is left out. They were exported to STEP and inserted, then moved +86 mm so the floor is Z = 0. Linking the whole base file failed: SolidCraft refused its STEP blob, which expands to 533 MB against a 512 MB import limit, after trying for 15 minutes. The base file was opened read-only and not changed.
- **Pan-tilt.** `cad/pan-tilt/red_crash_pan_tilt.sc` is linked as a flexible subassembly, so the `pan` and `tilt` joints drive. Its 4 mm placeholder base plate sits in the top of the camera dock, because the dock replaces that plate.
- **Placeholders.** `CameraDock_placeholder` (54 × 74.5 × 15 mm on the tower top) and `ArmDock_placeholder` (91 × 116 × 15 mm on the left rail).
- **Cans.** `Can_standing` and `Can_lying` sit at the gap centre. `Can_standing_sidegrasp_x-70` marks the side-grasp spot, and `Can_held_tucked` is the can in the carry pose.
- **Pumpkin.** `Pumpkin_r125_h150_tilt0`: a 250 mm sphere 150 mm above the tilt axis.
- **Arm poses.** Four SO-101 poses: side grasp, top grasp, lying can and tuck. Each is a mesh built from the URDF meshes in `so-arm/so_arm_description` at joint values solved from the URDF joint table (`*_lite` bodies, decimated to about 60k triangles for display). SolidCraft's interference check skips mesh bodies. So the arm clearances come from the full-resolution meshes, measured point-to-box in Python against the frame, docks, head and cans. They were cross-checked against SolidCraft's measured mesh bounding boxes: floor gap 10.3 mm and right-rail gap 6.6 mm, the same values in both.

**Coordinates.** Floor Z = 0, robot forward = −Y. +X is the robot's left (Z up, facing −Y). The tower is centred at (0, −192). The can gap between the front beams is x ±132 (264 mm wide) by y −216 to −336 (120 mm deep), centred at (0, −276).

> **Check the side.** The base model's wheel names call −X "left" (`Rhino120_FL` is at x = −237), but with Z up and forward = −Y, +X is left. This study puts the arm on +X. The frame is mirror-symmetric, so the numbers hold for either side; confirm which physical side +X is.

## Results

| # | Check | Result |
|---|---|---|
| 1 | Heights | **Pass** |
| 2 | Camera view of the can in the gap | **Pass** |
| 3a | Arm: side grasp at mid-height, can at gap centre | **Fail** (out of reach) |
| 3a' | Arm: side grasp, can 60–75 mm right of centre | **Marginal** (2–17 mm) |
| 3b | Arm: top grasp, standing can at gap centre | **Pass** (5.9 mm tightest) |
| 3c | Arm: reach a lying can from above | **Pass** for reach (the half-ring jaws can't grip it) |
| 3d | Arm: carry the can tucked over the deck | Pose **pass**; the swing past the head is **marginal** |
| 3e | Arm out of the camera's view | **Pass** for the side grasp; top grasps cover the lid at the end |
| 4 | Pan-tilt sweep at the tower top | **Pass** |
| 4' | Pumpkin sphere | **Pass** at 150 mm above the tilt axis; at 100 mm it hits the arm in grasp poses; the camera sits inside it either way |
| 5 | Dock envelopes | Proposed below |

### 1. Heights (above the floor)

- **Tower and head base.** The tower top with the plate removed is at 235 mm. The camera dock top, which is the head base, is at **250 mm**: 235 + 15 mm dock. If the pan-tilt's 4 mm plate is kept on top of the dock, add 4 mm.
- **Head axes.**
  - Pan axis (head plate): 317 mm.
  - **Tilt axis: 357.2 mm.**
  - **Lens at tilt 0: 425.2 mm.** This is the RGB frame from `head/red_crash_head_rig.urdf`: tilt axis + (16, 0, 68) mm. It sits at y −208.
  - Camera top: 439.7 mm.

### 2. Camera view

- **Tilt to the gap centre.** At pan 0 the optical axis hits the floor at the gap centre at **tilt −87.4°**. The lens has then swung to (0, −261, 344), looking almost straight down.
  - That is past the −85° software limit. The hard stop is −92°.
  - At −85° the axis lands 15 mm ahead of the centre.
- **Whole can in frame.** At −85° the can (66 × 122 mm, standing at the centre) spans **±8.3° H and −9.6 to +7.0° V** of the 69 × 55° field of view.
- **No blocking.** 13 rays from the lens to the lid and rim (`view.pick`) all hit the can first. The front beams, cross member, docks, wheels and tower are all out of the line of sight. The model has no bumper. The rails end at y −336 and the wheels at −348, both outside the view.
- **Seen from above.** From this nearly overhead view the camera sees the lid and rim, not the can's sides.

### 3. Arm on the left front beam

**Mount pose.**
- The SO-101 base sits on the 15 mm dock on the left rail: **mounting surface 101 mm** above the floor.
- `base_link` is at (156, −276, 103.4), turned 180° so the arm's forward points inward (−X). The pan axis is at **(117.2, −276)**.
- The base covers x 91.4–178.4 and y −331.5 to −220.5, so it overhangs the rail inward by 40 mm.
- It can't overhang outward: the front wheel (inner face x 193) stands 122 mm tall, above the 101 mm mounting surface.

| Task (tool) | Joint angles (deg) | Tightest clearances |
|---|---|---|
| Side grasp, can at (0, −276), TCP at mid-height (z 61), 0–40° down | **no solution** | The can is 117 mm from the pan axis. The SO-101 with the 118 mm side-grasp tool needs ≥ 180 mm (40° down), ≥ 260 mm (20° down) or ≥ 320 mm (level). |
| Side grasp, can at (−70, −276), 40° down | 0, 39.3, 85.9, −85.1, −75 | right rail 6.6, floor 10.3, camera head (aimed at the gap) 18.5, camera dock 19.8, tower 22.3, deck 24.7 |
| Side-grasp window | can at x −60 to −75 (y −250 to −300) | 2–17 mm, limited by the right rail. Nearer the centre is out of reach; farther right, the gripper hits the rail. |
| Top grasp (can-jaw, TCP 31 mm below the lid, straight down), can at centre | 0, −7.4, 66.6, 30.8, −90 (≥ 30° from every limit) | jaw ring to cross-member/tower front face 5.9; camera head at tilt −85: 9.3; floor 78 |
| Top grasp, can off-centre | can at x ±40 | ≥ 2 mm. At x −70 or beyond, the jaw ring hits the right rail (−1 to −8 mm). |
| Lying can from above (can-jaw TCP at the can axis, z 33) | 0, 33.1, 58.3, −1.4, −90 | cross member 5.9, camera head 11.3, floor 20 |
| Tuck, holding a can over the deck | 90, −60, 65, −5, −90 | see below |
| Swing from the gap to the tuck, holding a can | (search on a 10° grid) | see below |

**Tuck pose.**
- Held-can centre (92, −15, 295), can bottom 234.
- Clearances: frame ≥ 34, camera head ≥ 35 at any pan/tilt, tower ≥ 42.
- The can bottom is ≥ 38 mm above the electronics zone. That zone is assumed to be the deck inside the rails behind the tower, 80 mm tall (to z 171); it isn't modelled yet.
- SolidCraft's B-rep interference check finds no overlaps for the held can.

**Swing from the gap to the tuck.**
- With the head at pan 0 or ±90 and tilt 0, the best path still comes within −6 to +5 mm of the head at arm pan 20–40°.
- With the head parked nose-up (+40°) the path clears everything, but only by **2.6 mm** at its tightest.
- This needs a finer path plan, or a carry spot outboard of the left rail.

**Camera occlusion.**
- In the final side-grasp pose, 12 of 12 rays from the lens (head at pan −40°, tilt −82°) to the lid and the visible side reach the can. **The arm doesn't block the view.**
- Top and lying grasps come from above and hide the lid during the last part of the descent.

**Other findings.**
- When the arm pans 90° to tuck, the back of its shoulder reaches y −363. That is 27 mm past the rail end and 15 mm past the front wheel tread, a bumper risk.
- The SO-101's Waveshare driver plate faces outboard at x 179–187, 6 mm from the wheel's inner face.

**Right beam.** The frame is mirror-symmetric, so the right beam gives the same numbers mirrored: the side grasp then needs the can 60–75 mm left of centre. The one difference is the pan head's bus-plug side, which reaches x = −50 at pan 0 (against +24 on the left). A right-side arm would have about 26 mm less room near the head, so **the left is the better side.**

### 4. Pan-tilt sweep and pumpkin

- **Pan sweep.** `joint.sweep`, pan −155° to +155° at tilt −85°: no contact. The closest the pan head comes to the tower is 68.1 mm, so the moving parts stay ≥ 53 mm above the dock top. The yoke stays ≥ 108 mm away.
- **Tilt sweep.** −92° to +46.5° (at pan −40°): no contact; the yoke stays ≥ 104 mm from the frame.
- **Pumpkin.** A 250 mm sphere on the yoke, checked at tilt ±25° and pan ±155°:

| Centre above the tilt axis | Lowest point | Gap to dock / tower | Gap to the arm (all poses above) |
|---|---|---|---|
| 100 mm | z 322.8 | 72.8 / 88 mm | **hits** in grasp poses (−2.6 side, −12.9 top, −25.7 arm upright); tuck 18 |
| 150 mm | z 368.1 | 118 / 135 mm | **clear**: ≥ 15 (arm upright), top 24, side 41, tuck 47 |

- **The camera ends up inside the pumpkin** in both cases: its corners are up to 92 mm (100) or 135 mm (150) from the sphere's centre, against a 125 mm radius. SolidCraft's interference check confirms the sphere overlaps the whole camera and the USB plug.
- So the pumpkin has to be a hollow shell around the head with an opening for the lens, or sit at least about 208 mm above the tilt axis to clear the camera's top.

### 5. Dock envelopes

**Camera dock on the 5-hole U-channel.**
- **What the channel gives.** Measured in the model:
  - 48 × 48 mm outside, 2.5 mm walls; inside x ±21.5, y −213.5 to −168.
  - **The open side faces the rear (deck).**
  - Ø4 holes on an 8 mm grid, the top rows 8 and 16 mm below the top (z 227 and 219), on the front and both sides.
  - A Ø14 hole 24 mm below the top (z 211) on the front and the sides.
- **Proposed design.**
  - **Permanent part:** a cap with a spigot about 20 mm deep that fills the channel's inside (≈ 42.6 × 45 mm). It is bolted with two M4 through the side holes at z 219 or 227.
  - **Quick-release head plate:** keep it within x ±27, y −226 to −151, at z 235–250. Locate it with two pins placed asymmetrically, and hold it with one M4 thumbscrew from the rear or a side.
  - **Cables:** the OAK-D USB-C and the servo bus run down inside the channel and out the open rear at deck level.
  - **Connector pocket:** at the back of the cap, over the open face, about 43 wide × 17 deep (y −168 to −151), so the head unplugs at the dock.
- **Keep clear.** Nothing in front of y −226 below z 300, which keeps the nose-down view of the gap clear. The pan-tilt plate overhangs the tower by 7 mm at the front and 13.5 mm at the back.

**Arm dock on the left beam.**
- **Placeholder envelope:** x 89–180, y −334 to −218, z 86–101. That is 48 mm on the rail plus a 43 mm overhang inward, which needs a rib.
- **Keep-outs:**
  - x ≤ 180 below z 122 (front wheel).
  - y ≥ −336 (rail end).
  - The deck edge is at y −216; the deck top is 5 mm above the rail.
- **Registration:** two Ø14 bosses into the rail's top-face Ø14 holes at (156, −240) and (156, −312), 72 mm apart.
- **Permanent base:** M4 into the Ø4 grid at x 140, 148, 164 or 172, on an 8 mm pitch in y.
- **Quick release:** one M4 thumbscrew at the outboard rear corner, near (172, −232).
- **Connector pocket:** at the rear (+Y) end of the dock, with the bus and power cable run back along the rail to the deck.

## Recommendation

1. **The camera head on the tower without the plate works.**
   - Head base at 250, tilt axis at 357, lens at 425 mm.
   - The whole can in the gap is in view and nothing blocks it.
   - The full pan and tilt range clears the frame by ≥ 53 mm.
   - Note that looking straight down at the gap centre takes −87°, past the −85° soft limit.
2. **The arm on the left front beam works for top-down grasps of a can in the gap**, standing or lying (jaw-to-frame 5.9 mm), **but not for the planned side grasp at mid-height.**
   - The gap centre is only 117 mm from the arm's pan axis, and the side grasp needs ≥ 180 mm.
   - Options:
     - (a) Pick cans in the gap from above with the can-jaw gripper.
     - (b) Keep the side grasp and have the robot stop with the can 60–75 mm right of centre. This is marginal: a window about 15 mm wide with 2–17 mm clearance.
     - (c) Move the arm back so its pan axis is ≥ 180–200 mm from the can. Behind the deck's front edge this takes deck space and wasn't fully checked.
     - (d) Side-grasp cans in front of the beams rather than in the gap.
   - Mount pose if staying on the beam: base on a 15 mm dock (surface 101 mm), `base_link` at (156, −276), facing inward.
3. **Carrying a can back over the deck.** The tuck pose itself is fine, but swinging past the head is tight, 2.6 mm at best with the head nose-up. Park the head nose-up during the swing and plan the path, or carry the can outboard.
4. **The pumpkin** should sit about 150 mm above the tilt axis (or higher) as a hollow shell around the camera. At 100 mm it hits the arm.

## Option (d): arm over the left front wheel, side grasp in front of the robot (2026-12-23)

Brian picked option (d): grab cans **in front of the front beams**, not in the gap. The arm may sit on the left side channel above the left front wheel, and should take as little of the center as possible. The wheels stay as they are.

Scripts: `arm_study/` (URDF FK of every link, IK from `so_arm_bringup`, clearances from the full-resolution URDF meshes against boxes and cylinders for the frame, wheels, camera dock and a conservative cylinder around the pan-tilt's whole sweep, r 75 mm, z 250–445). Arm meshes in the model: `ArmD_*` (`work/d_*_lite.stl`). Placeholders: `ArmDockD_plate_placeholder`, `ArmDockD_pedestal_placeholder`, `CanD_front_0_-520`, `BinD_D250_H300`, `CanD_held_over_bin`. The old option's bodies are still in the file; hide them for pictures.

**Mount (chosen from 30 mounts scanned).**
- SO-101 `base_link` at **(192, −250, 140)**, turned 180° (arm's zero points inward, −X). Pan axis at (153, −250).
- Base footprint x 127.4–223, y −305.5 to −194.5, underside z 137.6. The outer edge stays inside the wheels' outer face (x 225), and the inner edge is 4.6 mm inboard of the rail's inner face (x 132). A custom base that drops the stock base's tail would remove that.
- Under it: a ~6.6 mm plate (z 131–137.6) over the rail and the wheel, at least 9 mm above the tread, on a 45 mm pedestal on the rail top (z 86–131, y −305.5 to −216, stopping at the deck edge).
- Other facings (−45°, −60°, −90°, −120°) reach about the same cans but push the base inward to x 110–115. Lower is better for reach, but 140 is about the lowest that clears the wheel with a plate under the base.

**Side grasp at mid-height (TCP z 61, approach 0–40° down, gripper fully open, plus a pre-grasp 60 mm back).**
- Reach map, clearance ≥ 5 mm to everything (the can itself excluded for the gripper):

![side grasp](images/d_side_grasp_front.png)

- **Nominal can spot: (0, −520)**, straight ahead of the robot's center, 172 mm in front of the front wheels (−348). Every spot in a **±60 mm square** around it works with ≥ 10 mm clearance (tightest 28 mm at the nominal spot: the open gripper over the floor).
- Reachable band: about 120–250 mm in front of the wheels, x −150 to +140. Cans closer than about 190 mm to the pan axis are out of reach, as before.
- **Camera view**, lens at (0, −225, 415) looking 50° down: before the grasp the arm hides at most 15% of the can's visible surface (0% from x −60). At the grasp the gripper covers about 20%.

**Lift, carry, bin, stow.**
- Lift 100 mm straight up: clear by ≥ 50 mm.
- **Carry** holding a can (pan 90, lift −70, elbow 83, wrist 0): the can upright at (128, −9, 256) over the left rail. Everything stays inside the robot's outline, at most 334 mm tall, ≥ 34 mm clear.
- **Stow** without a can (pan 100, lift −70, elbow 83, wrist 30): the arm folds back along the left rail, x 103–223, y −348 to +10, up to 334 mm, ≥ 42 mm clear.

![stow, top view](images/d_stow_top.png)

- **Bin drop**, the robot stopped with the bin 15 mm ahead of its front wheels. The held can is upright, its bottom ≥ 10 mm above the rim and its center ≥ 45 mm inside the rim. Works with ≥ 50 mm clearance for bins **200, 250 and 300 mm across, 250 or 300 mm tall** (best with the bin's center about 75 mm right of the robot's center for the 250 mm bin).

![bin drop](images/d_bin_drop.png)

**Final mount (Dec 23):** the printed plate came out 11 mm thick to hold the base's M4 inserts, so `base_link` is at **(192, −250, 143.4)**. The nominal spot and its ±60 mm window are unchanged at that height (28 mm clearance at the nominal spot). Parts: [cad/arm_mount/](../arm_mount/README.md).

**Not checked yet:** paths between the poses (only end poses and the pre-grasp), the pumpkin with this layout, the arm's reaction load on the plate and pedestal, and the held can's 25 mm shift as the jaw closes.

## Screenshots

- `images/side_grasp_left_beam.png`: side grasp of the can at x −70 from the left beam, with the head aimed at it.
- `images/top_grasp_left_beam.png`: top grasp of the can at the gap centre.
- `images/top_view_side_grasp.png`: top view (front of the robot at the bottom; +X, the robot's left, on the right).
- `images/tuck_and_pumpkin.png`: tuck pose holding a can, with the 250 mm pumpkin 150 mm above the tilt axis.
