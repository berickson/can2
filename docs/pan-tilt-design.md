# red-crash pan-tilt design

Dec 15, 2026 · @Brian Erickson

A head that carries the original OAK-D on two STS3215 servos, driven by a second Waveshare ESP32 servo driver running nerd-servo-buddy. The CAD is in [cad/pan-tilt/](../cad/pan-tilt/):

| File | What it is |
| --- | --- |
| `red_crash_pan_tilt.sc` | SolidCraft design: parts, servo and camera models, pan and tilt joints, fit parameters |
| `red_crash_pan_tilt_print.3mf` | The 6 printed parts, each laid on its print face |
| `red_crash_pan_tilt_assembly.step` | Assembly for other CAD tools (no camera mesh) |

![Pan-tilt, back view](images/pan-tilt-iso.png)

![Panned 150° and tilted 60° down](images/pan-tilt-tilted.png)

## Verified specs

Checked Dec 15 against vendor documents (sources at the end) and the SO-ARM100 STEP model of the servo. The "checked here" column is what Brian confirmed on the parts in hand.

### STS3215 (both servos)

| Item | Value | Source |
| --- | --- | --- |
| Variants | 7.4 V C001: 19.5 kg·cm, 0.192 s/60°. 12 V C047 (Waveshare "ST3215"): 30 kg·cm, 0.222 s/60°. Both 1:345 | Feetech C047 sheet, Waveshare docs, Seeed |
| Case | 45.2 × 24.7 × 35 mm on every Feetech sheet (7.4 V and 12 V alike), dual shaft. The STEP model measures 45.4 × 24.8 mm, with a 28.8 mm body plus covers | Feetech sheets, STEP |
| Same case for both voltages? | Every sheet gives the same size line and "see drawings". No sheet says outright that the drawing is shared; fit-test with the 7.4 V servos | Feetech sheets |
| Position mode | 0–4095 = 360°, no mechanical stop, centre 2048. Multi-turn ±7 turns and speed modes also exist | Feetech C044/C047, Waveshare |
| Output | 25-tooth spline, OD 5.9 mm, M3×6 centre screw. Horn Ø19.2 (drawing) / Ø20 (STEP), 4 × Ø2.5 holes on a 14 mm bolt circle (M3) | Feetech, Waveshare DXF, STEP |
| Idler | Same Ø19.2–20 horn with the same 4-hole pattern, coaxial with the output, on the bottom face | Waveshare DXF, STEP |
| Case screws | Ø1.5–1.6 pilot holes; SO-101 uses 4 × M2×6 ("two from the top and two from the bottom"). Waveshare's DXF and the STEP model disagree on which hole pair is on which face, and the design uses the STEP model's positions | SO-101 guide, DXF, STEP |
| Bus | Two Molex 5264 3-pin ports on the bottom face (checked here), 20 cm cable in the box | Feetech, Waveshare |
| Mass | 55 g | Feetech |

### Waveshare Servo Driver with ESP32

65 × 30 mm board, Ø2.75 holes on 23 × 58 mm, 6–12 V in. The older ST3215 manual says 6–8.4 V, so stay on the 3S rail (12.6 V max) only with the 12 V servos. Source: Waveshare wiki.

### OAK-D (original, BW1098OAK)

| Item | Value | Source |
| --- | --- | --- |
| Model | Original OAK-D: lens bar with a bulge below, USB-C and barrel jack on the bulge's end face (checked here) | Luxonis enclosure model |
| Enclosure | 110 × 54.5 × 33 mm (measured from Luxonis's enclosure STL) | Luxonis |
| Mount | One ¼-20 thread in the middle of the back, in a boss among the heatsink fins (checked here). The datasheet's two M4 holes 75 mm apart on the back are absent on this unit | Luxonis datasheet, enclosure STL |
| Power | USB-C alone works with a port that gives ≥ 1.5 A; otherwise the 5 V barrel jack | Luxonis hardware README |
| Fields of view | RGB 69° H × 55° V, stereo 72° H × 50° V | Luxonis docs |
| IMU | BNO086 | Luxonis docs |
| Mass | 115 g (one search snippet, not confirmed on a page) | — |

## Decisions

- **Layout.** The pan servo stands upright in the base with its horn up. The pan head carries the tilt servo standing on end with its shaft across the robot (Y). A yoke bolts to **both** tilt horns, the driven one and the idler. It holds the camera above the tilt axis in a sleeve that wraps the camera's bulge on all sides: the back plate with the ¼-20 screw, both sides, the front, and a floor with a cutout for the USB-C plug. The camera drops into the sleeve from above and rests on the floor. The camera looks along +X at pan 0.
- **Pan load path.** The head's weight and tipping torque go through a 6806ZZ bearing (30 × 42 × 7 mm, Amazon 10-pack) into a cap screwed to the base with 4 × M3. The bearing's inner race is clamped between the hub's shoulder and a race clamp, so it takes moment in both directions. The pan servo only turns the hub through its horn.
- **Pockets.** Pockets are tight like the SO-101 parts. The SO-101 base holder measures 46.4 × 29.6 mm around the 45.4 × 28.8 mm case, so the pockets here are 0.5 mm per end (`fitL`) and 0.4 mm per side (`fitW`). Every outside edge is chamfered, and outside edges facing the bed are chamfered rather than filleted. Inside corners stay sharp only where they sit against the case's own sharp edges. Each pocket has a 3 mm chamfer where the case is chamfered and a 2.4 mm fillet where the case has its 2 mm radius.
- **Servo retention.**
  - **Pan servo:** drops in from the top and is held by 4 × M2 countersunk screws from under the base plate into its bottom pilot holes. The screw seats are 90° cones, so they print without bridges.
  - **Tilt servo:** sits in a closed sleeve, SO-101 style: walls on both sides plus the head plate below and a top wall above, which wraps all four narrow sides of the case. It slides in from the driven-horn side, stops against strips on the idler side, and is held by 3 × M2×6 pan-head screws from the idler side. The fourth hole is left out because the yoke's idler-side arm sweeps past it.
- **Base.** The base is a placeholder plate, but it's 68.5 × 50 mm, not 50 × 50. The cap needs two screw columns in front of the pan axis, which sits only 12.5 mm from the front of the servo. Swap it for the real mount once the head's spot on red-crash is chosen.
- **Height.** From the top of the base plate: pan horn 53.1 mm, bearing 59–66 mm, head plate 67 mm, tilt axis 107.2 mm, camera top 189.7 mm (193.7 mm from the plate bottom).

### For the URDF

| Joint | Origin (from the top of the base plate, on the pan axis) | Axis | Note |
| --- | --- | --- | --- |
| pan | (0, 0, 67) | +Z | positive turns left (counter-clockwise from above) |
| tilt | (0, 0, 107.2) | −Y | positive is nose up |
| camera mount | tilt axis + (−17, 0, +52.4) | — | ¼-20 hole centre on the fin-tip plane; the camera body spans X −17 to +16 from the tilt axis |

## Range of motion

Checked as motion studies against the servo and camera models:

- **Tilt:** clear from **−90°** (straight down) to **+40°**. The first contact is at +45°. Set servo limits of −85° to +30°; that covers the floor next to the robot and well above level.
- **Pan:** nothing on the head can hit the base anywhere in 360°. The servo itself has no wrap past 0/4095, and the cables limit the rest, so set **±170°** (2048 ± 1934 counts). With the RGB camera's 69° field of view, ±170° sees straight behind the robot from either side.

### Pan without a slip ring

Use ±170° with the service loop below. Going past ±180° would need a slip ring that passes USB 3 and the servo bus.

## Cables

- **Camera.** Use a 90° USB-C plug whose cable leaves sideways along the port's long side, toward −Y (the idler side). The port sits under the bulge, 6 mm toward +Y, so the plug's cable runs under the bulge and out past the idler-side arm. Check which way the plug turns before ordering. A straight plug hits the tilt servo when the camera tilts down.
- **Tilt loop.** Zip-tie the USB cable to the slots on the idler-side yoke arm, 13 mm from the tilt axis. From there to the pan-head tab, leave about 40 mm of slack. The tilt servo's bus cable leaves its bottom-face connector on the same side and joins the bundle at the tab.
- **Pan loop.** The tab ties the bundle 46 mm out from the pan axis. The largest radius on the base and cap is 40.9 mm, so the bundle hangs clear of them at every pan angle. Nothing can get under the hub, because the head plate turns 1 mm above the bearing ring. The tab passes 12 mm above the cap, too high to pinch the cable. Leave **110–120 mm of free cable** between the tab and the tie slots on the base plate. The worst case at ±170–180° needs about 100–110 mm of wrap, and at pan 0 the extra hangs as a loop on the −Y side.
- **Bus cable.** The pan servo's second port exits the −Y window toward the driver. The cable from the pan servo to the tilt servo runs through both loops and needs **30–40 cm**, so the 20 cm cable in the box is too short.

## Printing

There are no supports and no overhangs past 45°. Edges are filleted or chamfered, and edges that face the bed are chamfered. The 3MF already lays each part on its print face.

| Part | Print face | Notes |
| --- | --- | --- |
| Base | plate bottom | windows have 45° pointed tops, screw seats are 45° cones |
| BearingCap | flat bottom | bearing bore 42.2 mm (`bearingBore`) |
| PanHead | plate bottom | tilt-servo screw holes are Ø2.2 horizontal holes |
| PanHub | collar face | steps get smaller going up, so nothing overhangs |
| RaceClamp | either face | — |
| Yoke | back face | arms' lower edges are at 45°; horn holes (Ø3.3, Ø7) are small horizontal holes |

Edges: a script found every convex edge of the six parts and chamfered it 0.5 mm, 378 edges in all. Another 60 convex edges border an existing chamfer or fillet and couldn't take a second one; most are already broken.

Thinnest walls, from SolidCraft's thickness check:

- **Yoke:** 1.4 mm.
- **BearingCap:** 1.5 mm.
- **RaceClamp:** 1.1 mm.
- **Two edges near 0.7 mm**, both accepted:
  - the base's front pads, where the screw hole meets the chamfer that keeps 1.3 mm off the idler horn;
  - a 0.6 mm ledge on the pan head beside the tilt pocket.

Fit tuning in the `.sc` file: `fitL`, `fitW`, `bearingBore` and `lipGap` (camera sleeve clearance). The design rebuilds without errors or interference at fitL 0.7, fitW 0.6, bearingBore 42.4 and lipGap 0.8.

## Hardware

| Qty | Part | Where |
| --- | --- | --- |
| 1 | 6806ZZ bearing, 30 × 42 × 7 | cap |
| 4 | M2 countersunk, 6–8 mm | base to pan servo, from below |
| 3 | M2×6 pan head | pan head to tilt servo, from the idler side |
| 3 | M2×6 pan head | race clamp to hub |
| 4 | M3×18 socket head | head plate and hub to pan horn |
| 4 | M3×12 self-tapping (or machine screws into Ø2.5 holes) | cap to base |
| 8 | M3×8 button head | yoke to both tilt horns |
| 1 | ¼-20 × ½" button head | camera |
| 1 | 90° USB-C (USB 3) cable with side exit | camera |
| 1 | 30–40 cm 5264 3-pin servo cable | pan servo to tilt servo |
| — | 2.5 mm zip ties | yoke, pan head tab, base |

## Assembly

1. Drop the pan servo into the base and fit the 4 countersunk M2 screws from underneath.
2. Centre the pan servo (2048) and fit its horn so that the camera faces +X.
3. Press the bearing into the cap. Push the hub down through the bearing from above, then fit the race clamp from below with 3 × M2.
4. Set the cap on the base walls with the hub resting on the horn, and start the 4 cap screws loosely. Lay the pan head on the hub and drive the 4 × M3×18 through the head and hub into the horn.
5. Tighten the cap screws last, so the cap centres on the servo axis. Before tightening the horn screws, check that the hub sits on the horn: shim it if there's a gap, so the horn screws don't pull the servo up.
6. Slide the tilt servo into the pan head from the driven-horn side and fit 3 × M2 from the idler side.
7. Centre the tilt servo and slide the yoke down over both horns. The arms spread about 0.6 mm to pass the idler's hub, then it drops into the Ø7 hole. Fit 4 × M3×8 on each side.
8. Bolt the camera on with the ¼-20 screw, then route and tie the cables as above.

## Still to check on the printed parts

- [ ] Pocket fit with the 7.4 V servos; adjust `fitL` / `fitW` if needed.
- [ ] Which face has which pair of case holes: confirm the hole positions on a real servo against the screw holes in the parts.
- [ ] Bearing press fit in the cap (`bearingBore`) and the hub's slip fit in the bearing.
- [ ] Stack height: whether the hub sits on the horn when the cap is seated (step 5).
- [ ] Camera sleeve (`lipGap`): the bulge drops in from above, sits on the floor and seats on the back plate. The bulge's sides vary from 22.5 to 24.9 mm from the centre, so the sides grip only at the widest points.
- [ ] Which way the 90° USB-C plug turns; cable lengths through both loops.

## Sources

- Feetech ST-3215-C047 (12 V): https://files.seeedstudio.com/products/Feetech/108090003_FEETECH_ST-3215-C047-Datasheet.pdf
- Feetech ST-3215-C044 / C046 (7.4 V): https://akizukidenshi.com/goodsaffix/ST-3215-C044%20SEPC.pdf, https://akizukidenshi.com/goodsaffix/ST-3215-C046%20SEPC.pdf
- Seeed STS3215 C001 (7.4 V): https://www.seeedstudio.com/STS3215-19kg-cm-7-4V-Serial-Servo-p-6338.html
- Waveshare ST3215: https://docs.waveshare.com/ST3215_Servo, https://www.waveshare.com/wiki/ST3215_Servo, drawing https://files.waveshare.com/upload/0/08/ST3215-2D.zip
- Waveshare Servo Driver with ESP32: https://www.waveshare.com/wiki/Servo_Driver_with_ESP32
- SO-101 assembly guide: https://huggingface.co/docs/lerobot/so101
- SO-ARM100 STS3215 STEP model and SO-101 holders (Apache-2.0): https://github.com/TheRobotStudio/SO-ARM100
- Luxonis OAK-D: https://docs.luxonis.com/hardware/products/OAK-D, datasheet and README at https://github.com/luxonis/oak-hardware/tree/master/BW1098OAK_USB3C, enclosure https://oak-files.fra1.cdn.digitaloceanspaces.com/OAK-D/BW1098OAK_enclosure.STL
