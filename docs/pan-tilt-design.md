# red-crash pan-tilt design

Dec 15, 2026 · @Brian Erickson

A head that carries the original OAK-D on two STS3215 servos, driven by a second Waveshare ESP32 servo driver running nerd-servo-buddy. The CAD is in [cad/pan-tilt/](../cad/pan-tilt/):

| File | What it is |
| --- | --- |
| `red_crash_pan_tilt.sc` | SolidCraft design: parts, servo and camera models, pan and tilt joints, fit parameters |
| `red_crash_pan_tilt_print.3mf` | The 7 printed parts, each laid on its print face |
| `red_crash_pan_tilt_assembly.step` | Assembly for other CAD tools (no camera mesh) |

![Pan-tilt, back view](images/pan-tilt-iso.png)

![Panned 150° and tilted 60° down (camera model hidden)](images/pan-tilt-tilted.png)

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

- **Layout.** The pan servo stands upright in the base with its horn up. The pan head carries the tilt servo standing on end with its shaft across the robot (Y). A yoke bolts to **both** tilt horns, the driven one and the idler, with 6 mm arms that have round bosses at the horns (R12.5 on the driven arm, R11 on the idler arm) and blend into the camera sleeve with R3 fillets. The sleeve wraps the camera's bulge: the back plate with the ¼-20 screw, both sides, a front band over the lower half of the bulge, and a floor with a cutout for the USB-C plug. The camera drops into the sleeve from above and rests on the floor. The camera looks along +X at pan 0.
- **Style, after the SO-101 parts.** Servos sit in form-fitting holders closed by a separate strap, walls are thick (the tilt holder's side walls are 6 mm), outside corners are rounded (R4 to R8), joins between walls are filleted (R2 to R3) and outside edges have R0.3 to R1 fillets. Chamfers are used only on edges that lie on the print bed and where a pocket copies a chamfer on the servo case.
- **Pan load path.** The head's weight and tipping torque go through a 6806ZZ bearing (30 × 42 × 7 mm, Amazon 10-pack) into a cap screwed to the base with 4 × M3. The bearing's inner race is clamped between the hub's shoulder and a race clamp, so it takes moment in both directions. The pan servo only turns the hub through its horn.
  - The bearing sets the hub's height, so the hub must not also rest on the horn. The model leaves a 0.3 mm gap between them; measure it after assembly and fill it with shims (step 5), so tightening the horn screws doesn't pull the servo's output up.
  - The race clamp's 3 × M2 screws sit on a 12.4 mm radius, leaving 1.75 mm of hub between each pilot hole and the bearing seat.
- **Pockets.** Pockets are tight like the SO-101 parts. The SO-101 base holder measures 46.4 × 29.6 mm around the 45.4 × 28.8 mm case, so the pockets here are 0.5 mm per end (`fitL`) and 0.4 mm per side (`fitW`). Pockets follow the case, including the bumps on its two faces. Inside corners stay sharp only where they sit against the case's own sharp edges. Each pocket has a 3 mm chamfer where the case is chamfered and a 2.4 mm fillet where the case has its 2 mm radius.
- **Servo retention.**
  - **Pan servo:** drops in from the top and is held by 4 × M2 countersunk screws from under the base plate into its bottom pilot holes. The screw seats are 90° cones, so they print without bridges. The bearing cap closes the top.
  - **Tilt servo, two pieces like the SO-101 holders:**
    - **Holder (pan head):** a tube with 6 mm side walls wraps all four sides of the lower 16 mm of the case. The servo drops in from above and stands on the pocket floor, which is its height datum. 4 × M2 pan-head screws go through the tube into the case's lower holes, two from each face, in counterbores. The −Y wall is 5 mm thick, so at least 2 mm of plastic stays under every screw head.
    - **Strap (TiltStrap):** a separate piece that slides down over the top half of the servo and caps its end. It is a real clamp:
      - Its legs sit on top of the tube's side walls, and flanges on their outer faces lap 12 mm down the outside of the tube. 4 × M2×8 pan-head screws go through the flanges into the tube walls from the sides, so the tube walls stay solid.
      - Three 0.2 mm crush ribs under the cap press the servo onto the pocket floor; the screw holes only line up once the ribs are pressed in. Four 0.15 mm ribs on the inside of the legs centre the case's upper end.
      - Its top is rounded about the tilt axis (R19), which keeps it clear of the camera's USB plug at every tilt angle.
    - Fit the strap before the yoke: the camera sleeve covers it from above.
- **Base.** The base is a placeholder plate, but it's 68.5 × 50 mm, not 50 × 50. The cap needs two screw columns in front of the pan axis, which sits only 12.5 mm from the front of the servo. Swap it for the real mount once the head's spot on red-crash is chosen.
- **Height.** From the top of the base plate: pan horn 53.1 mm, hub bottom 53.4 mm, bearing 59–66 mm, head plate 67 mm, tilt axis 107.2 mm, camera top 189.7 mm (193.7 mm from the plate bottom).

### For the URDF

| Joint | Origin (from the top of the base plate, on the pan axis) | Axis | Note |
| --- | --- | --- | --- |
| pan | (0, 0, 67) | +Z | positive turns left (counter-clockwise from above) |
| tilt | (0, 0, 107.2) | −Y | positive is nose up |
| camera mount | tilt axis + (−17, 0, +52.4) | — | ¼-20 hole centre on the fin-tip plane; the camera body spans X −17 to +16 from the tilt axis |

## Range of motion

Both joints have **hard stops**, so a wrong command or a runaway servo can't drive the head into its cables or past the cable loops. SolidCraft's joint-limit sweep, which turns each joint until the first contact, confirms that the stops are the first thing to touch in both directions. The stops are a backstop; keep the servos inside the software limits below so they never stall against them.

| Joint | Hard stop (first contact) | Stop parts | Software limit |
| --- | --- | --- | --- |
| Tilt, nose down | −92.3° | the yoke's driven-side arm lands its front edge flat on the stop block on the pan head | −85° |
| Tilt, nose up | +46.8° | the same arm lands its 45° back edge flat on the block's back half | +40° |
| Pan | ±160° | a lug under the race clamp hits a tooth inside the bearing cap | ±155° (2048 ± 1764 counts) |

- **Tilt.** The stop is a block on the pan head's driven-horn (+Y) side, away from the USB and bus cables on the idler side.
  - It is 6.3 mm thick and runs the full 37.6 mm width of the pan head, so it is part of the wall rather than a post. It rises 7.6 mm above the holder at the back and 15.6 mm at the front corner.
  - Its top faces are where the arm's straight edges lie at each stop angle, so the arm lands flat on a face about 4 mm wide and the load goes into the block mostly as compression. At the servo's 12 V stall torque, the bending stress at the block's base is under 3 MPa, well under PLA's 15–30 MPa between layers.
  - A 13.1 mm radius clears the arm's R12.5 boss between the two faces.
  - Nothing else touches between the stops: the sweeps are clear from −92° to +46.5° against the servo, plugs and the strap.
- **Pan.** The lug and tooth sit inside the bearing cap's cavity, under the bearing, so the cable loop can't catch on them.
  - Each spans 20°, which gives ±160°. They meet on flat radial faces that overlap 4 mm radially and 4–6 mm in height (about 20 mm²).
  - The tooth reaches in to a 15 mm radius below the race clamp's ring, and the lug hangs 6 mm below the clamp.
  - With the RGB camera's 69° field of view, ±155° still sees straight behind the robot from either side.
  - The race clamp's screw holes are spaced 0°, 110° and 240°, so it fits only one way and the stops stay symmetric.
- **Servo settings.** Set a torque limit of about 50 % and the overload protection on both servos, with moderate acceleration, before the first powered move. A stall against a stop then never sees full torque or full-speed impact.

### Pan without a slip ring

±160° is the most the cables ever see, so the service loop below is sized for it. Going past ±180° would need a slip ring that passes USB 3 and the servo bus.

## Cables

- **Camera.** Use a 90° USB-C plug whose cable leaves sideways along the port's long side, toward −Y (the idler side). The port sits under the bulge, 6 mm toward +Y, so the plug's cable runs under the bulge and out past the idler-side arm. Check which way the plug turns before ordering. A straight plug hits the tilt servo when the camera tilts down.
- **Tilt loop.** Zip-tie the USB cable to the slots on the idler-side yoke arm, 10–12 mm from the tilt axis. From there to the pan-head tab, leave about 40 mm of slack. The tilt servo's bus cable leaves its bottom-face connector on the same side, turns down along the holder's face and joins the bundle at the tab. The idler-side arm's round boss passes about 0.8 mm over the plug envelope, so use plugs no taller than the stock 5264 housing.
- **Pan loop.** The tab ties the bundle 44 mm out from the pan axis. The largest radius on the base and cap is 40.9 mm, so the bundle hangs clear of them at every pan angle. Nothing can get under the hub, because the head plate turns 1 mm above the bearing ring. The tab passes 12 mm above the cap, too high to pinch the cable. Leave **110–120 mm of free cable** between the tab and the tie slots on the base plate. The worst case, at the ±160° stops, needs about 100 mm of wrap, and at pan 0 the extra hangs as a loop on the −Y side.
- **Bus cable.** The pan servo's second port exits the −Y window toward the driver. The cable from the pan servo to the tilt servo runs through both loops and needs **30–40 cm**, so the 20 cm cable in the box is too short.

## Printing

There are no supports and no overhangs past 45°, with one bridge (the yoke's front band). Edges are filleted, except edges that lie on the bed, which are chamfered. The 3MF already lays each part on its print face.

| Part | Print face | Notes |
| --- | --- | --- |
| Base | plate bottom | windows have 45° pointed tops, screw seats are 45° cones |
| BearingCap | flat bottom | bearing bore 42.2 mm (`bearingBore`); the pan stop tooth stands up from the bed inside the cavity, with its inner step 4.5 mm tall |
| PanHead | plate bottom | servo and strap screw holes are Ø2.2 / Ø1.6 horizontal holes; the tilt stop block's top faces all face up |
| TiltStrap | its −Y side | the whole profile, flanges included, is in the bed plane, so nothing overhangs; the inner ribs overhang 0.55 mm |
| PanHub | collar face | steps get smaller going up, so nothing overhangs |
| RaceClamp | top face (the one that touches the bearing) | the pan stop lug then points up, 6 mm tall |
| Yoke | back face | arms' lower back edges are at 45°; horn holes (Ø3.3, Ø7, and Ø6 counterbores on the driven side) are small horizontal holes; the front band is a 51 mm bridge between the sleeve sides, anchored on three sides |

An automatic edge pass rounded every remaining sharp edge: joins R2, R1 or R0.5, outside edges R0.8, R0.5 or R0.3, and edges on the bed 0.5 or 0.3 mm chamfers, taking the largest size that fits. It left alone:
- surfaces that set a fit: servo pockets, bearing and hub bores, screw counterbores, the crush ribs;
- the stop tooth and lug, so fillets can't move the stops or reach the race clamp;
- the strap's inside corners that sit over the holder's top edge.

A few small edges stay sharp because no fillet fits: the tie-slot rims, some bed edges on the strap and yoke, and the counterbore rims on the yoke.

Thinnest places, all by design:
- **RaceClamp:** about 0.3 mm between each screw hole and the bore. If the slicer drops it, the hole opens into the bore; the screw still clears the hub spigot by 0.4 mm.
- **Yoke:** 0.5 mm between the driven-side counterbores and the Ø7 centre hole, only over the counterbores' 3 mm depth.
- **PanHub:** 1.75 mm between each clamp pilot and the bearing seat.
- **PanHead:** 2.5 mm of plate under the pan-horn screw heads, and 2 mm of wall under every tilt-servo screw head.
- **Base:** about 0.7 mm at the front pads, where the screw hole meets the chamfer that keeps 1.3 mm off the idler horn.

Fit tuning in the `.sc` file: `fitL`, `fitW`, `bearingBore` and `lipGap` (camera sleeve clearance). The design rebuilds without errors or interference at fitL 0.7, fitW 0.6, bearingBore 42.4 and lipGap 0.8.

## Hardware

| Qty | Part | Where |
| --- | --- | --- |
| 1 | 6806ZZ bearing, 30 × 42 × 7 | cap |
| 4 | M2 countersunk, 6–8 mm | base to pan servo, from below |
| 2 | M2×8 pan head | tilt holder to tilt servo, +Y face |
| 2 | M2×10 pan head | tilt holder to tilt servo, −Y face (thicker wall) |
| 4 | M2×8 pan head | strap flanges to the tilt holder walls, from the sides |
| 3 | M2×6 pan head | race clamp to hub |
| 4 | M3×20 low-head socket (DIN 7984, 2 mm head) | head plate and hub to pan horn; the heads sit 0.5 mm below the tilt pocket floor |
| — | 0.1 and 0.2 mm shim washers (M3 or Ø7 ID) | between hub and pan horn, to fill the measured gap |
| 4 | M3×12 self-tapping (or machine screws into Ø2.5 holes) | cap to base |
| 4 | M3×6 socket head | yoke to the driven tilt horn, in 3 mm counterbores (full 2.5 mm horn thread) |
| 4 | M3×8 button head | yoke to the idler horn (2 mm into the horn) |
| 1 | ¼-20 × ½" button head | camera |
| 1 | 90° USB-C (USB 3) cable with side exit | camera |
| 1 | 30–40 cm 5264 3-pin servo cable | pan servo to tilt servo |
| — | 2.5 mm zip ties | yoke, pan head tab, base |

## Assembly

1. Drop the pan servo into the base and fit the 4 countersunk M2 screws from underneath.
2. Centre the pan servo (2048) and fit its horn so that the camera faces +X.
3. Press the bearing into the cap. Push the hub down through the bearing from above, then fit the race clamp from below with 3 × M2. The clamp fits only one way; check that its stop lug sits toward the camera's left-front (60° from +X) when the hub is turned to pan 0.
4. Set the cap on the base walls and start the 4 cap screws loosely. Tighten them, so the cap centres on the servo axis.
5. Measure the gap between the hub's bottom and the horn with a feeler gauge (0.3 mm nominal). Put shims of that thickness on the horn around the screw holes.
6. Lay the pan head on the hub and drive the 4 × M3×20 low-head screws through the head and hub into the horn. Use threadlocker only if the horn is metal.
7. Drop the tilt servo into the pan head's holder, horn toward +Y, and fit the M2×8 (+Y face) and M2×10 (−Y face) screws.
8. Slide the strap down over the servo until its legs sit on the holder's walls. Press it down to crush the cap ribs until the flange holes line up, then fit 4 × M2×8 from the sides.
9. Centre the tilt servo and slide the yoke down over both horns. The arms spread about 0.6 mm to pass the idler's hub, then it drops into the Ø7 hole. Fit 4 × M3×6 in the driven-side counterbores and 4 × M3×8 on the idler side.
10. Before powering up, turn both joints by hand to each stop and check that the cables still have slack there. Set the software limits (−85° to +40° tilt, ±155° pan), the torque limit and the overload protection in the driver before the first powered move.
11. Bolt the camera on with the ¼-20 screw, then route and tie the cables as above.

## Still to check on the printed parts

- [ ] Pocket fit with the 7.4 V servos; adjust `fitL` / `fitW` if needed.
- [ ] Which face has which pair of case holes: confirm the hole positions on a real servo against the screw holes in the parts.
- [ ] Bearing press fit in the cap (`bearingBore`) and the hub's slip fit in the bearing.
- [ ] Stack height: the hub-to-horn gap (0.3 mm on the model) and the shims that fill it (step 5).
- [ ] Camera sleeve (`lipGap`): the bulge drops in from above, sits on the floor and seats on the back plate. The bulge's sides vary from 22.5 to 24.9 mm from the centre, so the sides grip only at the widest points.
- [ ] Which way the 90° USB-C plug turns; cable lengths through both loops.
- [ ] Strap fit: the cap ribs should need a firm push to line up the flange holes, and the servo shouldn't rattle once the strap is screwed down. Trim the ribs if they're too tight.
- [ ] Stops: each joint stops on its block or lug by hand, with the cables slack at every stop.
- [ ] Re-tighten the screws you can reach (strap flanges, holder faces, yoke) after the first hour of driving.
- [ ] The idler-side arm's boss clears the bus plugs (about 0.8 mm on the model).

## Sources

- Feetech ST-3215-C047 (12 V): https://files.seeedstudio.com/products/Feetech/108090003_FEETECH_ST-3215-C047-Datasheet.pdf
- Feetech ST-3215-C044 / C046 (7.4 V): https://akizukidenshi.com/goodsaffix/ST-3215-C044%20SEPC.pdf, https://akizukidenshi.com/goodsaffix/ST-3215-C046%20SEPC.pdf
- Seeed STS3215 C001 (7.4 V): https://www.seeedstudio.com/STS3215-19kg-cm-7-4V-Serial-Servo-p-6338.html
- Waveshare ST3215: https://docs.waveshare.com/ST3215_Servo, https://www.waveshare.com/wiki/ST3215_Servo, drawing https://files.waveshare.com/upload/0/08/ST3215-2D.zip
- Waveshare Servo Driver with ESP32: https://www.waveshare.com/wiki/Servo_Driver_with_ESP32
- SO-101 assembly guide: https://huggingface.co/docs/lerobot/so101
- SO-ARM100 STS3215 STEP model and SO-101 holders (Apache-2.0): https://github.com/TheRobotStudio/SO-ARM100
- Luxonis OAK-D: https://docs.luxonis.com/hardware/products/OAK-D, datasheet and README at https://github.com/luxonis/oak-hardware/tree/master/BW1098OAK_USB3C, enclosure https://oak-files.fra1.cdn.digitaloceanspaces.com/OAK-D/BW1098OAK_enclosure.STL
