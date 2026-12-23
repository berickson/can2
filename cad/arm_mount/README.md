# SO-101 arm mount (left front wheel)

A fixed mount that puts the SO-101 over red-crash's left front wheel, as chosen in the layout study ([cad/layout/README.md](../layout/README.md#option-d-arm-over-the-left-front-wheel-side-grasp-in-front-of-the-robot-2026-12-23)). Two printed parts, joined with M4 screws into heat-set inserts. No glue, no supports.

Design: `red_crash_arm_mount.sc` (layout frame: floor z 0, forward −Y, +X is the robot's left). The `Ref_*` bodies are stand-ins for the rail, wheel, deck, pillow block and front cross member, and `Ref_SO101_base` is the stock base at its mounted pose.

![assembly](images/arm_mount_assembly.png)

![plate underside](images/arm_plate_underside.png)

## Parts

- **Pedestal** (`red_crash_arm_pedestal`): a 54 × 90 × 44 mm block with R5 vertical corners. It stands on top of the left rail, from 29 mm behind the rail's front end to 1 mm short of the deck's front edge.
  - Two rings on its underside (Ø13.6 × 2.5 mm) drop into the rail's 2nd and 4th Ø14 holes, counted from the rail's front end. That locates it, and the four bolt holes then line up with the rail's Ø4 holes.
  - Four M4 bolt wells come down from its top face (Ø9, head seat 8 mm above the rail). They sit behind the front axle's pillow block, so the nuts go on under the rail's top wall where you can reach them.
  - Two M4 heat-set inserts in its inner face (the side facing the robot's center), 6 mm below its top, take the plate's two flat-head screws.
- **Plate** (`red_crash_arm_plate`): 90 × 118 × 11 mm, with a 17 mm skirt underneath that slides down over the pedestal. The arm's stock base screws onto its top.
  - **Self-registering:** the skirt's pocket is the pedestal's outline plus 0.15 mm a side, with matching R5.15 corners. The plate drops on in only one way and sits flat on the pedestal's top. A 1 mm lead-in chamfer on the skirt's bottom inside edge guides it on. The `skirtClr` parameter in the design sets the fit: 0.15 mm is a snug sliding fit, and 0.1 mm makes it a light press.
  - Skirt walls: 5 mm on the inner side, which carries the screws; 4 mm front and back; 3 mm on the wheel side, 3.85 mm clear of the tire.
  - The inner skirt wall is flush with the plate's inner edge, so the screw wall and the plate are one continuous face. It isn't a lip hanging off a filleted edge.
  - Two Ø4.5 M4 clearance holes through the inner skirt wall line up with the pedestal's inserts, 11 mm above the skirt's bottom edge. They take pan-head screws, and the screws go in from the open space in front of the robot. The plate and arm come off with a hex key without unbolting the pedestal.
  - Four M4 heat-set inserts in the top match the stock base's four corner holes.
  - No rib and no pins. The skirt does both jobs: it stiffens the plate and locates it.

Rounding:

- Plan corners: R8 on the plate, R4 on the skirt.
- R3 fillets where the skirt's outer and rear faces meet the plate's underside.
- R2 on the plate's exposed bottom edge, over the wheel and deck.
- R1.5 on the skirt's bottom outside edge.
- 0.8 mm chamfer on the plate's top edge, which prints on the bed.
- Pedestal: as before, with R5 corners, R1.5 bottom and a 0.6 mm top chamfer.

Left sharp:

- The inside corner where the skirt meets the plate's underside. It seats over the pedestal's 0.6 mm top chamfer, so it has to stay sharp.
- The edges of the screw and insert holes.

## Hardware (metric)

- 6 × M4 heat-set inserts, M4 × 8.1 type (hole Ø5.6 × 9): 4 in the plate top, 2 in the pedestal's inner face.
- 4 × M4 × 25 socket head: arm base to plate, through the base's four corner holes. The heads sit on the base's floor, and 8.4 mm of thread is in the insert. M4 × 20 also works, with 3.4 mm engaged.
- 2 × M4 × 12 pan or button head (ISO 7380): plate skirt to pedestal (7 mm engaged).
- 4 × M4 × 14 socket head plus 4 × M4 nuts: pedestal to rail. The tip ends 3.5 mm below the underside of the rail's top wall. Use M4 × 16 only if there's at least 6 mm clear above the belt.

## Print (no supports)

- PETG or PLA+, 0.2 mm layers, 4 perimeters, 5 top and bottom layers, 30 to 40% gyroid infill.
- **Pedestal:** upside down, with its top face on the bed (as exported, 46.5 mm tall). The rings print last, on top. The only bridges are the Ø9 roofs over the four bolt wells and the tops of the two horizontal insert holes.
- **Plate:** upside down, with the face the arm sits on, on the bed (as exported, 28 mm tall). The skirt grows straight up from it. The two screw holes are horizontal, and only their tops bridge.
- The two parts fit side by side on a 220 × 220 bed (144 × 118 mm together).
- **Fit test first:** if the skirt is tight, sand its inside or lower `skirtClr`. If it rocks, raise it. Before printing the full plate, you can print just the skirt by cutting it 18 mm above the bed in the slicer.

## Assembly

1. Fit the 6 inserts: 4 into the plate's top face, 2 into the pedestal's inner face.
2. Pedestal onto the rail: drop the rings into the 2nd and 4th Ø14 holes from the rail's front end. Put the 4 M4 × 14 bolts down the wells, and the nuts on from underneath, under the rail's top wall.
3. Arm base onto the plate: the arm faces inward (its zero pose points at the robot's center). Fit the 4 M4 × 25 screws through the base's four corner holes into the plate's inserts.
4. Plate and arm onto the pedestal: slide the skirt down over the pedestal until the plate sits flat on it. Fit the 2 M4 × 12 pan heads through the inner skirt wall from the robot's center side.

## Where the arm ends up

- SO-101 `base_link` at **(192, −250, 143.4)** in the layout frame, turned 180° (arm's zero points inward, −X). Pan axis at (153.2, −250). Use this for the robot description.
- Reach rechecked at this height (scripts in `cad/layout/arm_study/`): nominal can spot (0, −520), straight ahead of the robot's center and 172 mm ahead of the front wheels. Every spot within ±60 mm works with ≥ 10 mm clearance, and 28 mm at the nominal spot.

## Checks

- **Volume:** the plate before rounding and holes measured 137,917 mm³, against 137,917 mm³ expected. Finished: 135,930 mm³. The two screw holes took out 159.0 mm³, against 159.0 expected. The pedestal is 203,310 mm³ (pin sockets removed).
- **Interference:** 0 overlaps between the pedestal, plate, rail, wheel, deck, pillow block and front cross member.
- **Fit:** the plate touches the pedestal only on the pedestal's top face (clearance 0, no overlap). The skirt is 0.15 mm off each side.
- **Clearances:**
  - Plate skirt to wheel side: 3.85 mm.
  - Plate to wheel tread: 8.0 mm.
  - Pedestal to wheel side: 7.0 mm.
  - Pedestal to pillow block: 5.5 mm.
  - Pedestal to deck edge: 1.0 mm.
  - Plate to deck: 22 mm.
  - Plate to rail: 27 mm.
  - Plate to front cross member: 27 mm.
- **Walls:**
  - Pedestal inserts: 3.2 mm to the pedestal's top face.
  - Plate inserts: a 2 mm floor under each.
  - Bolt wells: 3.5 mm to the pedestal's inner face.
  - Insert to nearest bolt well: 4.7 mm.
  - Skirt screw holes: 11 mm above the skirt's bottom edge, 6 mm below the plate.
- **Print files:** both STLs watertight and lying on their print faces at z 0. The plate is 90.15 × 118.15 × 28 mm, the pedestal 54 × 90 × 46.5 mm.

## Not verified

- **What's inside the rail channel:** the base model leaves out the belt, pulleys and tensioner. Placing the nuts under the top wall relies on Brian's word that there's ≥ 5 mm of room there.
- **Base hole positions:** the stock base's corner holes (Ø4.95 to 5.0) were measured from the URDF mesh, ±0.3 mm. Insert holes this far off still line up, but check by holding the printed base on the plate before fitting the inserts.
- **Load:** the arm's load on the plate, skirt and pedestal wasn't calculated.
- **Not parametric:** the positions are fixed numbers worked out in the layout study.
