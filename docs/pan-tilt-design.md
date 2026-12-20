# red-crash pan-tilt design

Dec 15, 2026 · @Brian Erickson

A head that carries the original OAK-D on two STS3215 servos, driven by a second Waveshare ESP32 servo driver running nerd-servo-buddy. The CAD is in [cad/pan-tilt/](../cad/pan-tilt/):

| File | What it is |
| --- | --- |
| `red_crash_pan_tilt.sc` | SolidCraft design: parts, servo and camera models, pan and tilt joints, fit parameters |
| `red_crash_pan_tilt_print.3mf` | The 6 printed parts, each laid on its print face |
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

- **Layout.** The pan servo stands upright in the base with its horn up. The pan head carries the tilt servo standing on end with its shaft across the robot (Y). A yoke bolts to **both** tilt horns, the driven one and the idler, with 6 mm arms that have round bosses at the horns (R12.5 on the driven arm, R10.2 on the idler arm) and blend into the camera sleeve with R3 fillets. The sleeve wraps the camera's bulge: the back plate with the ¼-20 screw, both sides, a front band over the lower half of the bulge, and a floor with a cutout for the USB-C plug. The camera drops into the sleeve from above and rests on the floor. The camera looks along +X at pan 0.
- **Style, after the SO-101 parts.** Servos sit in form-fitting holders closed by a separate strap, walls are thick (the tilt holder's side walls are 6 mm), outside corners are rounded (R4 to R8), joins between walls are filleted (R2 to R3) and outside edges have R0.3 to R1 fillets. Chamfers are used only on edges that lie on the print bed and where a pocket copies a chamfer on the servo case.
- **Rules from the first print (v2, Dec 17).** Every joint between parts is keyed, so it goes together one way and the screw holes line up. The only hardware is what comes with the servos (the horns, their M3 screws and the M2 self-tapping screws), plus the bearing and the camera's ¼-20 screw. Servos are a friction fit in their pockets. Parts that bolt to a tilt horn have a chamfered lip that the horn seats in. The hub has no horn recess, since the bearing already centres it (see Hub).
- **Pan load path.** The head's tipping torque goes through a 6806ZZ bearing (30 × 42 × 7 mm, Amazon 10-pack) into a cap screwed to the base. The hub is screwed straight to the pan horn and is a friction fit in the bearing's inner race, so the bearing takes the moment and the servo turns the head.
  - **Hub.** The hub goes up through the bearing from below. Its flat 3.5 mm floor sits on the horn top and is held by 4 × M3×6 horn screws. The bearing centres the hub, and the horn screws' Ø3.4 holes line it up with the horn. The second print's 0.6 mm horn recess printed as a 20 mm bridge and sagged, so the bottom is flat now (Z 53.1). You drive them from above through the hub's open top before the head goes on. The spigot through the bearing is `hubD` (30.0 mm, a friction fit). A shoulder under the inner race backs it up, and the pan-stop lug is part of the hub. The race clamp and its screws are gone.
  - **Outer race.** The bearing is a friction fit in the cap (`bearingBore` 42.2, the fit that worked on the first print) and sits on the cap's lower lip. The race retainer is gone. The pan head turns with the inner race, so it can't hold the outer race down without rubbing on it. The head's underside sits 1 mm over both races, but it rises with the hub, so it does **not** stop the bearing walking up: only the bore friction holds the outer race. For that reason the bearing goes onto the hub first and the pair is pressed into the cap by the outer race (step 3). Pushing the hub up into a bearing that's already in the cap pushes the bearing up out of its bore.
  - **Head to hub.** A key ring on the hub top (r 10.5–13.2, 1.3 mm tall, notch at 180°, toward −X) drops into a matching groove in the head's underside, which has a bridge at the notch. The head goes on one way only. 4 × M2×6 self-tapping screws go down through Ø4.4 counterbores in the tilt pocket floor into the hub top at r 11.85, at 60°, 120°, 240° and 300°. At those angles the counterbores stay clear of the tilt pocket's walls and corner fillets, so the heads and a driver go straight down; at 0° and 180° (v2's first layout) the ±X walls covered half of each counterbore. The ring is cut through at each screw, so the self-tappers can't split its 0.55 mm walls.
  - **No shims.** The hub's height comes from the horn. The bearing finds its own height on the friction-fit hub as the cap screws pull the cap down.
- **Pockets.** Pockets are a friction fit: 0.1 mm per side (`fitL`, `fitW` for the pan pocket; the tilt pocket's outline is drawn at the same 0.1 mm), the clearance that gave a good fit for the bearing in the cap. The first print's 0.4–0.5 mm let both servos wobble about 1 mm. Pockets follow the case, including the bumps on its two faces. Inside corners stay sharp only where they sit against the case's own sharp edges. Each pocket has a 3 mm chamfer where the case is chamfered and a 2.4 mm fillet where the case has its 2 mm radius.
- **Servo retention.**
  - **Pan servo:** a friction fit, dropped in from the top. The bearing cap closes the top and traps it (0.6 mm of float at most), so it needs no screws. The four columns under it are solid; v1's screw seats, which left them as 0.5 mm tubes, are gone. To get it out, push it up with a finger through the Ø16 hole in the base plate.
  - **Base to cap:** each of the four screw pilots in the base stands up through a 1 mm tall Ø5 spigot with a 0.4 mm chamfer. The spigots drop into Ø5.2 sockets, 1.1 mm deep with a 0.4 mm lead-in, under the cap's screw holes, so every screw hole is lined up by its own spigot. The four positions, at (26, ±13.5) and (−33, ±16.8), aren't symmetric under a half turn, so the cap only sits one way. (The second print's two tapered pins didn't line the holes up well enough.) 4 × M3×6 horn-kit screws go through 0.8 mm counterbores (Ø6.4 front, Ø6.2 at the back so they stay inside the flange) into the Ø2.5 pilots, leaving a 1.2 mm floor over each socket and 4.7 mm of thread in the base. A 6 × 1 mm index mark on the cap top at −X (r 22–28) shows where the hub's key notch must point (step 4).
  - **Tilt servo, two pieces like the SO-101 holders:**
    - **Holder (pan head):** a tube with 6 mm side walls wraps all four sides of the lower 16 mm of the case, as a friction fit. The servo drops in from above and stands on the pocket floor, which is its height datum. The 4 side holes take the kit's M2 self-tapping screws into the case's lower holes, two from each face, in counterbores. They're optional with the friction fit. The −Y counterbores are 4.5 mm deep, so those screws reach about 2.8 mm into the case and leave 1.3 mm of plastic under the head; the +Y side leaves 1.4 mm.
    - **Strap (TiltStrap):** a separate piece that slides down over the top half of the servo and caps its end. It is a real clamp:
      - Its legs sit on top of the tube's side walls, and flanges on their outer faces lap 12 mm down the outside of the tube, with 0.15 mm clearance to it. 4 × M2×6 self-tapping kit screws go through the flanges into the tube walls from the sides, so the tube walls stay solid. The flange holes are vertical slots (2.2 × 3.0 mm), so you press the strap down by hand and then tighten; the screws, not the ribs, give the clamping.
      - Three 0.05 mm crush ribs under the cap take up the last of the slack against the servo top. (They were 0.2 mm, which would have needed about 3 kN to crush.) Four 0.15 mm ribs on the inside of the legs centre the case's upper end.
      - Its top is rounded about the tilt axis (R19), which keeps it clear of the camera's USB plug at every tilt angle.
      - **Key:** a 1.5 mm tab under the +X leg (x 14.0–17.1), offset to +Y (y 4–10), drops into a notch in the top of the holder wall (x 13.8–17.3, which leaves 1.5 mm of wall outside it). Turned the other way round, the strap won't seat.
    - Fit the strap before the yoke: the camera sleeve covers it from above.
- **Base.** The base is a placeholder plate, but it's 68.5 × 50 mm, not 50 × 50. The cap needs two screw columns in front of the pan axis, which sits only 12.5 mm from the front of the servo. Swap it for the real mount once the head's spot on red-crash is chosen.
- **Yoke on the horns.** Each arm has a lip over the top of its horn. The driven lip runs 170° (5° to 175° from the nose) and is 1.0 mm tall, so it stays 0.7 mm off the servo case's +Y face down to the nose-down stop (it was 1.5 mm, which left 0.2 mm). The idler lip is 0.8 mm tall, since the strap face is 0.4 mm away, and runs only from 45° to 175°, so its front end stays clear of the bus plugs at the nose-down stop. Both lips have a 0.4 mm lead-in chamfer. Lowered onto the horns, the yoke lands on both lips, which set its height and fore-aft position, and the screw holes line up. Both arms have 2.5 mm deep counterbores (Ø6 on the driven side, Ø5.8 on the idler side so they stay inside the boss rim), so the kit's M3×6 screws leave 3.5 mm of PLA under the head and reach the full 2.5 mm into the driven horn, ending flush with its back (2.1 mm idler disc; the tip ends 0.4 mm past it, clear of the case).
- **Yoke back.** The back plate has a large window for airflow to the camera's heat sink. A 14 mm bar across the middle carries the ¼-20 screw, which splits it into a 38 × 12.4 mm opening and a 38 × 16.1 mm opening. The windows also let tree supports reach the bed under the front band.
- **Height.** From the top of the base plate: pan horn 53.1 mm, hub bottom 53.1 mm (flat on the horn), bearing 59–66 mm, head plate 67 mm, tilt axis 107.2 mm, camera top 195.7 mm (199.7 mm from the plate bottom).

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
| Pan | ±160° | a lug on the hub, under the bearing, hits a tooth inside the bearing cap | ±155° (2048 ± 1764 counts) |

- **Tilt.** The stop is a block on the pan head's driven-horn (+Y) side, away from the USB and bus cables on the idler side.
  - It is 6.3 mm thick and runs the full 37.6 mm width of the pan head, so it is part of the wall rather than a post. It rises 7.6 mm above the holder at the back and 15.6 mm at the front corner.
  - Its top faces are where the arm's straight edges lie at each stop angle, so the arm lands flat on a face about 4 mm wide and the load goes into the block mostly as compression. At the servo's 12 V stall torque, the bending stress at the block's base is under 3 MPa, well under PLA's 15–30 MPa between layers.
  - A 13.1 mm radius clears the arm's R12.5 boss between the two faces.
  - Nothing else touches between the stops: the sweeps are clear from −92° to +46.5° against the servo, plugs and the strap.
- **Pan.** The lug and tooth sit inside the bearing cap's cavity, under the bearing, so the cable loop can't catch on them.
  - Each spans 20°, which gives ±160°. They meet on flat radial faces; the contact patch is about 16 mm², which is fine in compression.
  - The tooth's inner step reaches in to a 15 mm radius (Z 52–54.4). The hub's stem is r 13.5 there, and the 45° cone up to the race shoulder starts above it, so they clear by at least 1.5 mm. The tooth's outer part (r 16.9 and out) stands to Z 58.5 beside the shoulder. The lug (r 11.6–19, Z 52.5–58.5) is part of the hub, with its bottom flush with the hub's bottom.
  - With the RGB camera's 69° field of view, ±155° still sees straight behind the robot from either side.
  - The lug is part of the hub, so it can't be fitted the wrong way round. The stops are symmetric about pan 0 as long as the horn goes on with the servo centred (step 2) and the hub's notch points at the cap's index mark (step 4).
- **Servo settings.** Set a torque limit of about 50 % and the overload protection on both servos, with moderate acceleration, before the first powered move. A stall against a stop then never sees full torque or full-speed impact.

### Pan without a slip ring

±160° is the most the cables ever see, so the service loop below is sized for it. Going past ±180° would need a slip ring that passes USB 3 and the servo bus.

## Cables

- **Camera.** Use a 90° USB-C plug whose cable leaves sideways along the port's long side, toward −Y (the idler side). Since USB-C is reversible, flip the plug so the cable points that way. The port sits under the bulge, 6 mm toward +Y. The design is sized for the measured cable (`Ref_USBplug`): a 5.6 × 10.8 mm slot-shaped collar stands 2 mm off the camera, then a rigid Ø8 barrel runs 38 mm to the end of the strain relief. The barrel's closed end reaches 3 mm past the collar (8.4 mm past the port centre on the +Y side), so the strain relief ends 29.6 mm past the port centre on the −Y side, just outboard of the idler arm (Y −23.6). The cable is Ø4.5 and bends comfortably at R16. v4 raised the camera and sleeve 6 mm; the barrel bottom is now at Z 131.2, 4.6 mm clear of the strap at the nose-down stop. A straight plug doesn't fit.
- **Tilt loop: cable guide.** A guide block (`GuideBlock`) sits on the idler side, under the sleeve and outboard of the arm (Y −17.7 to −44.1, Z 117.5–139.7, X −22 to 9.5, down to the print bed):
  - `BarrelChannel` and `PlugClearance` leave 1.5 mm or more round the measured plug, so a similar cable of slightly different size should also fit. Under the plug the sleeve floor is cut through to the camera, from X −0.8 to 10.6 and from Y 16.3 to the sleeve's −Y side. The camera rests on the floor behind and in front of the slot; the slot's front edge is a 45° slope so it prints without support. The channel then runs through the guide block to Y −29. It is open at the front and bottom, and deep enough below the barrel for the 6.6 mm the plug travels as it goes into the port, plus 1.5 mm;
  - from the end of the strain relief, the groove (`GuideArc`) bends the cable down at R16 (the comfortable radius), outboard of the arm;
  - a short straight (`GuideDrop`) exits on the block's underside at Z 117.5, 39.6 mm outboard of the centre line and 10 mm above the tilt axis.

  The groove is 5.0 mm wide for the Ø4.5 cable. The mouth narrows to 4.1 mm between two 45° ridges, with a 45° lead-in in front of them, so the cable snaps in from the front and stays. The cable runs outboard of the arm the whole way, so it can't get between the yoke and the strap, and it needs no zip ties at the yoke. The groove opens upward in the yoke's print orientation and every step in its profile is 45°, so it prints without support. Rounds: R1.5 on the block's outer bottom edge, R1 on its front edges, R0.8 on the arc's front edge and the exit, R0.6 where the block meets the sleeve side. From the exit to the pan-head tab, leave about 40 mm of slack. The tilt servo's bus cable leaves its bottom-face connector on the same side, turns down along the holder's face and joins the bundle at the tab. The idler-side arm's round boss passes 1.36 mm over the plug envelope at the nose-up stop, so use plugs no taller than the stock 5264 housing.
- **Pan loop.** The tab ties the bundle 44 mm out from the pan axis. The largest radius on the base and cap is 40.9 mm, so the bundle hangs clear of them at every pan angle. The head plate covers the bearing 1 mm above it, so the bundle can't get under it. The tab passes 12 mm above the cap, too high to pinch the cable. Leave **110–120 mm of free cable** between the tab and the tie slots on the base plate. The worst case, at the ±160° stops, needs about 100 mm of wrap, and at pan 0 the extra hangs as a loop on the −Y side.
- **Bus cable.** The pan servo's second port exits the −Y window toward the driver. The cable from the pan servo to the tilt servo runs through both loops and needs **30–40 cm**, so the 20 cm cable in the box is too short.

## Printing

There are no supports and no overhangs past 45°, with two bridges (the yoke's front band and the pan head's 3 mm key groove). Edges are filleted, except edges that lie on the bed, which are chamfered. The 3MF already lays each part on its print face.

| Part | Print face | Notes |
| --- | --- | --- |
| Base | plate bottom | windows (now Z 2–14 plus a 45° peak to 19) have 45° pointed tops; the four cap spigots stand 1 mm up around the screw pilots; the finger push hole goes through the plate |
| BearingCap | flat bottom | bearing bore 42.2 mm (`bearingBore`); the pan stop tooth stands up from the bed inside the cavity, with its inner step 2.4 mm tall; the four spigot sockets (Ø5.2, 1.1 mm deep, 0.4 mm chamfer) open into the bed face |
| PanHead | plate bottom | servo and strap screw holes are Ø2.2 / Ø1.6 horizontal holes; the tilt stop block's top faces all face up; the hub key groove in the plate bottom (r 10.3–13.4, 1.6 mm deep) prints as a 3.1 mm annular bridge; the M2 counterbores open into the tilt pocket floor; the strap key notch is in the top of the +X wall |
| TiltStrap | its −Y side | the whole profile, flanges included, is in the bed plane, so nothing overhangs; the inner ribs overhang 0.55 mm; the flange slots run in the bed plane |
| PanHub | bottom (horn side) | flat bottom; the stop lug stands on the bed; a 45° cone carries the race shoulder; the key ring is on top |
| Yoke | back face | arms' lower back edges are at 45°; horn holes (Ø3.3, Ø7, and 2.5 mm deep Ø6 / Ø5.8 counterbores) are small horizontal holes; the horn lips stand 0.8–1.0 mm off the arms' inner faces; the cable guide's groove opens upward and its mouth ridges are 45° on both sides, so they need no support; the plug slot through the sleeve floor ends in a 45° slope; two ribs on each sleeve side (Z 147 and 153, 0.2 mm off the camera) limit its roll; the front band is anchored on three sides with one free edge, so paint tree supports under it (supports on, **not** build-plate-only, manual type): they reach the bed through the back windows |

Besides the designed fillets, an automatic edge pass rounded the remaining joins (R2, R1 or R0.5), the outside edges where R0.8 fits, and chamfered edges on the bed (0.5 or 0.3 mm). Smaller outside rounds were taken out, so short outside edges where R0.8 doesn't fit are left sharp. The edge pass left alone:
- surfaces that set a fit: servo pockets, bearing and hub bores, screw counterbores, the crush ribs;
- the stop tooth and lug, so fillets can't move the stops;
- the strap's inside corners that sit over the holder's top edge.

Also sharp: the tie-slot rims, some bed edges on the strap and yoke, and the counterbore rims on the yoke.

Thinnest places, all by design:
- **PanHub:** 0.25 mm between the screw access holes and the centre bore, which merge into one cloverleaf opening (intended, so a screwdriver reaches every horn screw).
- **Yoke:** 0.5 mm between the driven-side counterbores and the Ø7 centre hole, over the counterbores' 2.5 mm depth.
- **PanHub:** 2.35 mm between each head-screw pilot and the bearing seat.
- **PanHead:** 1.9 mm of plate under the M2 head-screw heads, and 2 mm of wall under every tilt-servo screw head.
- **Base:** about 0.7 mm at the front pads, where the screw hole meets the chamfer that keeps 1.3 mm off the idler horn.

Fit tuning in the `.sc` file: `fitL` and `fitW` (pan pocket, now 0.1), `bearingBore`, `hubD` (hub in the bearing, 30.0) and `lipGap` (camera sleeve clearance). The tilt pocket's outline (`TiltPocketSk`) is drawn at 0.1 mm per side and isn't tied to `fitW`. The design rebuilds without errors at fitL/fitW 0.6, bearingBore 42.4, lipGap 0.8 and hubD 29.7.

## Hardware

| Qty | Part | Where |
| --- | --- | --- |
| 1 | 6806ZZ bearing, 30 × 42 × 7 | cap (not from the servo kit) |
| 4 | M3×6 (servo kit horn screws) | hub to pan horn, from above through the hub's open top |
| 4 | M2×6 self-tapping (servo kit) | pan head to hub, in counterbores in the tilt pocket floor |
| 4 | M3×6 (servo kit) | cap to base, into the Ø2.5 pilots |
| 4 | M2×6 self-tapping (servo kit), optional | tilt holder to tilt servo case, two per face |
| 4 | M2×6 self-tapping (servo kit) | strap flanges to the tilt holder walls, from the sides |
| 8 | M3×6 (servo kit horn screws) | yoke to both tilt horns, in 2.5 mm counterbores |
| 1 | ¼-20 × ½" button head, with a nylon washer | camera (check the camera's thread depth; use ⅜" if it is shallower than 7.7 mm) |
| 1 | 90° USB-C (USB 3) cable with side exit | camera |
| 1 | 30–40 cm 5264 3-pin servo cable | pan servo to tilt servo |
| — | 2.5 mm zip ties | pan head tab, base |

## Assembly

1. Thread the pan servo's cables out through the base windows and press the servo into its pocket. To remove it later, push up through the hole in the base plate.
2. Centre the pan servo (2048) and press its horn on with the four screw holes on the diagonals (45°, 135°, 225°, 315°), as near as the spline allows.
3. Press the bearing onto the hub's spigot from above, pushing on the inner race only, until it sits on the shoulder. Then lower the pair into the cap from above and press the outer race down onto the cap's lip. Don't push the hub up into a bearing that's already in the cap: that pushes the bearing out of its bore.
4. Set the cap on the base: the spigots around the four screw holes drop into the sockets under the cap, so it sits one way only and the holes line up. The hub lands flat on the horn. The hub bolts on in any of four positions: use the one where the notch in its top ring points at the index mark on the cap top (−X). Drive 4 × M3×6 horn screws through the hub's open top into the horn, then the 4 cap screws into the base.
5. Lay the pan head on the hub, turning it until the key ring drops into the groove (one position only), and drive 4 × M2×6 through the tilt pocket floor into the hub.
6. Press the tilt servo into the pan head's holder, horn toward +Y. The 4 side screws are optional.
7. Slide the strap down over the servo, with its key tab into the notch on the +X wall. Fit 4 × M2×6 loosely through the flange slots, press the strap down firmly by hand, then tighten.
8. Centre the tilt servo and take out the driven horn's centre screw (its head reaches 1.5 mm past the arm's inner face). Lower the yoke over both horns: the arms spread a little to pass the idler's hub, then both lips land on the horns and the holes line up. Refit the horn's centre screw through the Ø7 hole, then fit 4 × M3×6 on each side.
9. Before powering up, turn both joints by hand to each stop and check that the cables still have slack there. Set the software limits (−85° to +40° tilt, ±155° pan), the torque limit and the overload protection in the driver before the first powered move.
10. Bolt the camera on with the ¼-20 screw and its nylon washer. Plug the USB-C in from below with the cable pointing toward the idler arm: the barrel rises into its channel under the sleeve, with the cable held forward out of the guide's front while it goes in. Then press the cable into the groove from the front, round the R16 bend and down the drop, then tie the rest of the cables as above.

## Still to check on the printed parts

- [ ] Friction fits at 0.1 mm: pan servo in the base, tilt servo in the head, hub in the bearing (`hubD`). Adjust `fitL` / `fitW`, `TiltPocketSk` or `hubD` if they're too tight or loose.
- [ ] Which face has which pair of case holes: confirm the hole positions on a real servo against the screw holes in the parts.
- [ ] Servo-kit screw lengths: the counterbores assume M3×6 horn screws and M2×6 self-tappers. Longer kit screws need deeper counterbores.
- [ ] Servo-kit screw count: the design uses 16 × M3×6 and 8 × M2×6 (12 with the optional holder screws). Count what two kits hold.
- [ ] Horn lips: the idler lip's inner face overhangs in the yoke's print orientation and may sag. Trial-fit the yoke on a horn and ease the lip if it's tight.
- [ ] Camera sleeve (`lipGap`): the bulge drops in from above, sits on the floor and seats on the back plate. The bulge's sides are at most 24.45 mm from the centre (detailed mesh), and the sleeve ribs stand 0.2 mm off them.
- [ ] USB plug and cable: the v4 guide didn't fit the real cable (its sizes were photo estimates). v5 uses measured sizes (collar 5.6 × 10.8 × 2, Ø8 × 38 rigid barrel, Ø4.5 cable, R16 bend). Check that the plug goes in with the barrel in its channel, and that the cable snaps in past the 4.1 mm mouth and stays. To change the fit, move the ridge points in `GuideArcSk` and `GuideDropSk`.
- [ ] Cable lengths through both loops.
- [ ] Strap fit: the strap should press down by hand, and the servo shouldn't rattle once the strap is screwed down. Trim the ribs if they're too tight.
- [ ] Stops: each joint stops on its block or lug by hand, with the cables slack at every stop.
- [ ] Re-tighten the screws you can reach (strap flanges, holder faces, yoke) after the first hour of driving.
- [ ] The idler-side arm's boss clears the bus plugs (1.36 mm on the model at the nose-up stop).
- [ ] Tilt-holder screw depth: check the real servo's M2 bosses take 3.4 mm (+Y) and 3.8 mm (−Y).

## Sources

- Feetech ST-3215-C047 (12 V): https://files.seeedstudio.com/products/Feetech/108090003_FEETECH_ST-3215-C047-Datasheet.pdf
- Feetech ST-3215-C044 / C046 (7.4 V): https://akizukidenshi.com/goodsaffix/ST-3215-C044%20SEPC.pdf, https://akizukidenshi.com/goodsaffix/ST-3215-C046%20SEPC.pdf
- Seeed STS3215 C001 (7.4 V): https://www.seeedstudio.com/STS3215-19kg-cm-7-4V-Serial-Servo-p-6338.html
- Waveshare ST3215: https://docs.waveshare.com/ST3215_Servo, https://www.waveshare.com/wiki/ST3215_Servo, drawing https://files.waveshare.com/upload/0/08/ST3215-2D.zip
- Waveshare Servo Driver with ESP32: https://www.waveshare.com/wiki/Servo_Driver_with_ESP32
- SO-101 assembly guide: https://huggingface.co/docs/lerobot/so101
- SO-ARM100 STS3215 STEP model and SO-101 holders (Apache-2.0): https://github.com/TheRobotStudio/SO-ARM100
- Luxonis OAK-D: https://docs.luxonis.com/hardware/products/OAK-D, datasheet and README at https://github.com/luxonis/oak-hardware/tree/master/BW1098OAK_USB3C, enclosure https://oak-files.fra1.cdn.digitaloceanspaces.com/OAK-D/BW1098OAK_enclosure.STL
