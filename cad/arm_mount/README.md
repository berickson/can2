# SO-101 arm mount (left front wheel)

A fixed mount that puts the SO-101 over red-crash's left front wheel, as chosen in the layout study ([cad/layout/README.md](../layout/README.md#option-d-arm-over-the-left-front-wheel-side-grasp-in-front-of-the-robot-2026-12-23)). Two printed parts, joined with M4 screws into heat-set inserts. No glue, no supports.

Design: `red_crash_arm_mount.sc` (layout frame: floor z 0, forward −Y, +X is the robot's left). The `Ref_*` bodies are stand-ins for the rail, wheel, deck, pillow block and front cross member, and `Ref_SO101_base` is the stock base at its mounted pose.

![assembly](images/arm_mount_assembly.png)

![inner side](images/arm_mount_inner_side.png)

## Parts

- **Pedestal** (`red_crash_arm_pedestal`): a 54 × 90 × 44 mm block that stands on top of the left rail, from 29 mm behind the rail's front end to 1 mm short of the deck's front edge.
  - Two rings on its underside (Ø13.6 × 2.5 mm) drop into the rail's 2nd and 4th Ø14 holes, counted from the rail's front end. That locates it, and the four bolt holes then line up with the rail's Ø4 holes.
  - Four M4 bolt wells come down from its top face (Ø9, head seat 8 mm above the rail). They sit behind the front axle's pillow block, so the nuts go on under the rail's top wall where you can reach them.
  - Two M4 heat-set inserts in its inner face (the side facing the robot's center) take the plate's screws. Two Ø6.4 sockets in its top take the plate's pins.
- **Plate** (`red_crash_arm_plate`): 90 × 114 × 11 mm. The arm's stock base screws onto its top, and it sits on the pedestal and over the wheel.
  - Four M4 heat-set inserts in the top match the stock base's four corner holes.
  - Two Ø6 pins underneath go into the pedestal's sockets.
  - A 5 mm lip runs down the pedestal's inner face, with two M4 clearance holes. The screws go in from the open space in front of the robot, so the plate and arm come off with a hex key without unbolting the pedestal.
  - A rib under the part over the wheel, behind the tire, stiffens the overhang.

Everything is rounded: plan corners R5 to R8, the rib and lip R2, bottom edges R1.5 to R2, and 0.6 to 0.8 mm chamfers on the faces that print on the bed. The edges left sharp are the inside corner where the lip meets the plate (it seats against the pedestal's chamfered edge) and the edges of the screw and insert holes.

## Hardware (metric)

- 6 × M4 heat-set inserts, M4 × 8.1 type (hole Ø5.6 × 9): 4 in the plate top, 2 in the pedestal's inner face.
- 4 × M4 × 25 socket head: arm base to plate, through the base's four corner holes. The heads sit on the base's floor, and 8.4 mm of thread is in the insert. M4 × 20 also works, with 3.4 mm engaged.
- 2 × M4 × 12 button or socket head: plate lip to pedestal (7 mm engaged).
- 4 × M4 × 14 socket head plus 4 × M4 nuts: pedestal to rail. The tip ends 3.5 mm below the underside of the rail's top wall. Use M4 × 16 only if there's at least 6 mm clear above the belt.

## Print (no supports)

- PETG or PLA+, 0.2 mm layers, 4 perimeters, 5 top and bottom layers, 30 to 40% gyroid infill.
- **Pedestal:** upside down, with its top face on the bed (as exported, 46.5 mm tall). The rings print last, on top. The only bridges are the Ø9 roofs over the four bolt wells and the tops of the two horizontal insert holes.
- **Plate:** upside down, with the face the arm sits on, on the bed (as exported, 41 mm tall). The lip, rib and pins grow up from it. The only bridges are the tops of the two Ø4.5 lip holes.
- The two parts fit side by side on a 220 × 220 bed (144 × 114 mm together).

## Assembly

1. Fit the 6 inserts: 4 into the plate's top face, 2 into the pedestal's inner face.
2. Pedestal onto the rail: drop the rings into the 2nd and 4th Ø14 holes from the rail's front end. Put the 4 M4 × 14 bolts down the wells, and the nuts on from underneath, under the rail's top wall.
3. Arm base onto the plate: the arm faces inward (its zero pose points at the robot's center). Fit the 4 M4 × 25 screws through the base's four corner holes into the plate's inserts.
4. Plate and arm onto the pedestal: pins into the sockets, lip down the inner face. Fit the 2 M4 × 12 screws through the lip from the robot's center side.

## Where the arm ends up

- SO-101 `base_link` at **(192, −250, 143.4)** in the layout frame, turned 180° (arm's zero points inward, −X). Pan axis at (153.2, −250). Use this for the robot description.
- Reach rechecked at this height (scripts in `cad/layout/arm_study/`): nominal can spot (0, −520), straight ahead of the robot's center and 172 mm ahead of the front wheels. Every spot within ±60 mm works with ≥ 10 mm clearance, and 28 mm at the nominal spot.

## Checks

- **Volumes match the hand calculation:**
  - Every hole in the pedestal: 5139 mm³ measured, against 5278 mm³ expected. The 139 mm³ gap was a rail bolt well cutting into a pin socket, so the pins moved, and the pedestal then matched to 0.2 mm³.
  - The plate's insert holes, lip and lip holes match to within 0.01 mm³.
- **Interference:** 0 overlaps between the pedestal, plate, rail, wheel, deck, pillow block and front cross member.
- **Clearances:**
  - Plate to wheel tread: 8.0 mm.
  - Pedestal to wheel side: 7.0 mm.
  - Pedestal to pillow block: 5.5 mm.
  - Pedestal to deck edge: 1.0 mm.
  - Lip to rail: 15.8 mm.
  - Plate to front cross member: 23.4 mm.
- **Walls:**
  - Insert holes to outside faces: ≥ 6.6 mm.
  - Plate inserts: a 2 mm floor under each.
  - Bolt wells: 3.5 mm to the pedestal's inner face, 9.5 mm to its outer face.
  - Insert to nearest well: ≥ 8 mm.
- **Print files:** both STLs watertight and lying on their print faces at z 0.

## Not verified

- **What's inside the rail channel:** the base model leaves out the belt, pulleys and tensioner. Placing the nuts under the top wall relies on Brian's word that there's ≥ 5 mm of room there.
- **Base hole positions:** the stock base's corner holes (Ø4.95 to 5.0) were measured from the URDF mesh, ±0.3 mm. Insert holes this far off still line up, but check by holding the printed base on the plate before fitting the inserts.
- **Load:** the arm's load on the plate, lip and pedestal wasn't calculated.
- **Not parametric:** the positions are fixed numbers worked out in the layout study.
