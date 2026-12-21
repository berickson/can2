# Camera dock, puck and desk stand

The pan-tilt head moves between the robot and the desk. One M4 thumbscrew holds it; no other tools needed.
Design: `red_crash_dock.sc`. Print files: one STL and one 3MF per part, already laid on their print faces.

![head on the dock](images/robot_head_on_dock.png)

## Parts

- **Puck** (`red_crash_puck`): the pan-tilt Base with its plate thickened from 4 to 7 mm downward, so head heights are unchanged (plate top z 0, bottom z -7).
  - The plate has a tapered dovetail flange on each side, plate level only. It is 27 mm half-width at the front, widening 2 deg per side toward the rear (29.4 mm at the back), with a 3 mm 45 deg chamfer on its top outer edge.
  - A boss in the front bay (x 18..31, y +-5.5, top z 4) carries a horizontal M4 heat-set insert (5.6 x 8.5 mm hole at z -1), plus a 4.5 mm relief behind it for the screw tip.
  - The old M3 mount holes and the old vertical thumbscrew hole are filled. The rear-right cable notch goes through the flange.
- **Dock** (`red_crash_dock`): goes on the goBILDA 48x48 tower channel. It is now 74.5 x 65 mm.
  - A spigot fits inside the channel. Skirts wrap the outside of both side walls and the front wall, so every ledge over a channel wall is a short bridge.
  - On top, two rails have 45 deg undercut lips that capture the puck flange. The rails narrow toward the front at the same 2 deg as the flange.
  - The front is closed by a 5 mm wall with a 4.5 mm clearance hole for the thumbscrew.
  - 3 M4 heat-set inserts (5.6 x 8.5 mm) in the spigot sides take the channel screws. The skirts have 8 mm teardrop holes over them, so the screw heads sit on the channel wall.
  - The 16 x 9 mm cable passage and zip-tie tunnels are kept. A 9 mm wide, 5 mm deep groove runs from the rear edge into the passage, so the cables lie below the dock top while the puck slides in.
- **Desk stand** (`red_crash_stand_column` + `red_crash_stand_foot`): the same dock on a column with a foot, at the same head height as on the robot.
  - The column side walls are now 2.5 mm (outer +-24 mm, like the goBILDA channel), so the dock skirts fit over them. The foot grooves were narrowed to match.

## Mounting the head

1. Feed the cables down through the dock's cable passage first.
2. Set the puck on the dock behind it, with the cables in the rear groove. Slide the puck in from the REAR.
3. It slides freely until it is about 6 mm from home, then the taper starts to take up the play.
4. Screw the M4 x 16 thumbscrew through the front wall into the puck's insert and tighten. It pulls the puck forward into the taper. The taper centres it sideways, the 45 deg lips press it down onto the dock, and the screw holds it forward.

With the screw out the puck is still captive: it can only slide out the rear.

## Hardware (metric)

- 1 x M4 x 16 thumbscrew (puck to dock)
- 4 x M4 heat-set inserts, M4 x 8.1 type (1 in the puck front, 3 in the dock spigot)
- 3 x M4 x 10 screws, socket or button head (dock to channel through the channel's 4 mm holes; M4 x 8 also works but engages only 5.4 mm). The stand uses the same 3.

Fit the inserts before mounting: the puck's goes in from the front face, the dock's from the spigot sides.

## Print orientation (no supports)

- **Dock:** upright, spigot down (as exported).
  - Every downward face is either 45 deg (the lips, the teardrop holes, the bottom chamfers) or a short bridge: 2.8 mm over the channel walls, 2.7 mm wall reliefs, 2 mm tie-tunnel roofs, and hole tops of 4.5 and 5.6 mm.
- **Puck:** plate down (as exported). The flange chamfer faces up.
- **Column:** on its front face. **Foot:** flat side down.

## Tuning parameters

| Parameter | Value | What it does |
|---|---|---|
| `taper` | 2 deg | Taper per side of the rails and flange. |
| `dtClr` | 0.2 mm | Side play per side at the start of screw travel. That point is `dtClr / tan(taper)` = 5.7 mm behind home. Also the gap at the flange's vertical face. |
| `wedgeFit` | 0 mm | Extra side gap at the 45 deg wedge faces. Raise it if a test print wedges short of home: 0.1 mm moves the wedge point about 2.9 mm forward. |
| `insD`, `insL` | 5.6 / 8.5 mm | Heat-set insert hole diameter and depth (all 4 inserts). |
| `fit` | 0.15 mm | Spigot-to-channel clearance per side. |
| `dtFront`, `dockY`, `lipTop`, `scrZ`, `scrClr`, `fwGap`, `fwT` | | Flange width, dock width, rail height, screw height, clearance hole, front gap and wall thickness. |

## Checks (all passed)

- **Head position unchanged.** Puck bbox x -37.5..31, z -7..53, as before; only y grew, from +-25 to +-29.39, because of the flange. The pan-tilt Base, bearing cap and pan servo bboxes are unchanged.
- **Interference:** 0 overlaps between dock, puck, channel, the pan-tilt bodies, the stand column and foot, and the stand's dock and puck copies. The OAK-D mesh can't be checked; it is far above.
- **Wedge.** In the home position the 45 deg faces touch (gap 0) and the vertical-face gap is 0.20 mm. With the puck 5.73 mm back, the 45 deg gap is 0.141 mm (0.20 mm sideways) and the vertical gap is 0.40 mm.
- **Captive.** The puck slides out the rear with no contact at 5.7, 20, 40, 60 and 75 mm back. At the start of travel, lifting it 0.5 mm or moving it 0.6 mm sideways runs into the lips.
- **Walls.**
  - Puck insert: 2.7 sides, 2.2 top, 3.2 bottom.
  - Dock inserts: 2.56 to the spigot front, 5.2 / 9.2 above / below.
  - Skirts: 8.35. Lip: 4.0 tall at its tip. Rail wall: 3.05 to 5.3, and 2.1 inside the rear corner round.
- **Thumbscrew M4 x 16.** Stack: 5 mm wall, 1 mm gap, insert at the puck front face.
  - Home: 10.0 mm engaged, so the full 8.1 mm insert plus 1.9 mm. The tip ends at x 21, 1.5 mm short of the relief's end.
  - Start of travel (5.7 mm back): 4.3 mm engaged.
- **Overhang** (45 deg, +Z, print orientations).
  - Dock: 9 faces, all short bridges ≤ 2.8 mm or hole tops ≤ 5.6 mm. The lips (45.0 deg) are not flagged.
  - Puck: insert and relief hole tops (5.6 / 4.5 mm), plus 8 small faces and 22 unmeasured spline faces that are all on the original pan-tilt Base and appear there the same way.
- **Rebuild:** taper 1.5 / 2.5, dtClr 0.1 / 0.3, insD 5.4 / 6.0, and wedgeFit 0.1 / fit 0.25 / headBase 200 all rebuild with no errors.

## Images

- `images/robot_head_on_dock.png`: the pan-tilt on the dock on the tower channel
- `images/dovetail_section_front.png`: section at x 0 seen from the front: flange in the dovetail, skirts over the channel walls
- `images/dovetail_section_wedged.png`: close-up of one lip in the home position
- `images/front_screw_section.png`: section at y 0: front wall, gap, insert boss and relief
- `images/dock_underside.png`, `images/dock_rails_from_rear.png`, `images/dock_on_channel.png`, `images/puck_underside.png`
