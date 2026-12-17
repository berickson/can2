# red-crash pan-tilt: independent design review (critique2)

Inputs: the STLs in `critique2/parts/` (world mm, rest pose), `docs/pan-tilt-design.md`, and the SO-101 meshes (converted from metres to mm). Scripts are in `critique2/scripts/` and images in `critique2/out/`. Everything was measured with trimesh, manifold3d booleans and ray casts. Labels: **[m]** means measured from the meshes, **[j]** means engineering judgement or an assumed load. The load case is a 12 V stall of 2.94 N·m (30 kg·cm) [j: datasheet].

Sign conventions, checked: a rotation about +Y by a positive angle moves the nose down, so tilt = −(rotation about +Y). Pan is positive counter-clockwise seen from above. Both match the note.

---

## A: likely to fail or loosen in use

### A1. RaceClamp: no standard M2 head fits under the clamp, and the clamp ring is too thin to carry the pan stop
*Part and location: RaceClamp and PanHub, screws at r = 12.4 mm (angles 0°, 110°, 240°), Z 53.4–59. The lug is at 50–70°. Figure: `images/fig_clamp_head.png`.*

- **Screw head collides with the hub spigot** [m]. The hub spigot below the bearing is r = 11.00 mm from Z 53.4 to 59.1, measured at all three screw angles. Each clamp hole is centred at r = 12.4, so a screw head (under the clamp face at Z 57) can only reach in to r = 11.0, a head Ø of 2.8 mm at most. Every M2 head is larger: ISO 7045 pan Ø4.0, ISO 7380 button Ø3.5, ISO 4762 socket Ø3.8, ISO 10642 countersunk Ø3.8. A pan head overlaps the spigot by 0.6 mm. The note says the screw "clears the hub spigot by 0.4 mm", but that checks only the shank (Ø2 → inner edge at r 11.4), not the head. As drawn, the 3 × M2×6 pan heads can't seat. They will sit cocked against the spigot, so the clamp is never properly tightened.
- **Wall between each hole and the bore is 0.2 mm** [m]: Ø2.2 hole at r 12.4, clamp bore r 11.1. The note says 0.3 mm. That is below one extrusion width, so the slicer will drop it and the hole will be open to the bore.
- **The pan stop lug hangs off a 2.0 mm ring** [m]: ring Z 57–59, r 11.1–16.5. The lug runs Z 53.1–57 and r 11.6–18.4, and its horizontal section is 39 mm². Its contact centroid with the tooth is at r 17.1, Z 55.2, which is 1.8 mm below the lug root and 3.8 mm below the clamp/race face.
  - Stall force at the stop: 2.94 / 0.0171 = **172 N** [j].
  - Bending at the lug root: about 172 × 1.8 / (4.8 × 5.6² / 6) ≈ **12 MPa** [j]. This stress crosses the layer lines, because the clamp is printed top face down with the lug pointing up. The root has no fillet, since the note left the stop edges sharp, so Kt ≈ 2. PLA layer adhesion is 15–30 MPa [j].
  - The overturning moment (172 N × 3.8 mm ≈ 650 N·mm) has to reach the nearest screws, about 50° (11 mm of arc) away, through 2 mm × 5.4 mm of ring. A rough beam estimate gives ring bending stress well above 50 MPa at full stall [j]. The ring will flex or crack next to the lug, and the screws (see the head problem above) can't hold it flat.
- **Contact area is about half the claim** [m]. The note says the faces overlap 4 mm radially and 4–6 mm in height, about 20 mm². Measured on the section planes, the lug and tooth faces overlap r 15.6–18.4 by Z 53.1–57.9 in a non-rectangular shape: **11.8 mm²**. Contact stress at stall is 14.6 MPa [j]. That is acceptable in compression; the problem is the ring and lug root, not the faces.
- **Why it matters:** the pan stop is the only thing keeping a runaway servo out of the cable loop, and the note says it is designed for exactly that case. At present it relies on a clamp that can't be screwed down and on a 2 mm PLA ring.
- **SO-101:** there are no printed hard stops. Each joint is a horn plus idler, with screws straight into thick (4–6 mm) printed walls. There is nothing comparable to a 2 mm load-bearing ring.
- **Fix:**
  1. Cut a Ø4.6 mm relief into the hub spigot at each screw, from Z 53.4 to 57.2, centred on r 12.4. That leaves r ≥ 10.1 at the screws, about 4.9 mm clear of the M3 holes at 45°.
  2. Make the clamp ring **4 mm** thick (Z 55–59; the spigot is free down to 53.4). Merge the lug into the full thickness so it hangs only 2 mm below the ring, and give the lug root an R1 fillet; the fillet is outside the contact band.
  3. Move the screws out to r 12.8 to get about 0.6 mm of wall to the bore, or accept the open slot and say so.
  4. Widen the lug and tooth radially to 4 mm of overlap (tooth inner r 14.6, lug outer r 18.8) to get the 20 mm² the note claims.

### A2. Bearing outer race has nothing holding it down, and the bore is a clearance fit as modelled
*Part and location: BearingCap bore, r 21.1, Z 59–66 [m].*

- The 6806's outer race sits on a 1.6 mm lip at Z 59 (r 19.5–21.1). There is **nothing above it**: the cap ends at Z 66, and the PanHead plate is 1.0 mm higher at Z 67 [m].
- The bore is Ø42.2 against the race's Ø42.0, so 0.1 mm radial clearance on paper [m]. The note calls this a press fit.
- Any upward or tipping load reverses the load on the race: lifting the robot by the head, the camera hitting something, or a tip-over. One side of the outer race lifts, held only by bore friction. The note says "the pan servo only turns the hub", but the hub is rigidly bolted to the horn with 4 × M3, so whatever moment the loose race doesn't carry goes into the servo's output shaft [j]. On a robot called red-crash, with the camera top 190 mm up, expect the race to work loose and the head to rock.
- **SO-101:** puts every load on the servo, so it makes no claim here. This design's main advantage over the SO-101, the separate bearing, is lost if the race can rise.
- **Fix:**
  - Hold the race from above. The cleanest way is to lower the whole bearing stack 1.2 mm: cap lip to Z 57.8, hub flange skirt down to Z 64.8, clamp 1.2 mm lower. Then add an integral 1.0 mm lip on top of the cap (ID 38.5, Z 65.8–66.8). Insert the bearing from below before the cap goes on the base; that order already works, because the cap is loose at step 3.
  - Interim alternative: set the bore to Ø41.9 after a test print and fit with retaining compound or CA.

---

## B: will work, but weaker or harder than it should be

### B1. TiltStrap crush ribs can't be crushed by hand, and the flanges are line-to-line on the tube
*Part and location: TiltStrap cap ribs at X = −6, 0, +6, Z 117.2–117.4, 1.2 × 20 mm each; flanges at X ±18.8–22.3 [m].*

- **Cap ribs.** Each rib interferes with the servo top by 0.20 mm. The strap holes (Z 81.52) line up with the PanHead pilots (Z 81.50) only at full crush [m].
  - The cap spans 25.6 mm between the legs and is about 8 mm thick at the crown. Bending it 0.2 mm takes about **2.8 kN**, and yielding three 1.2 × 20 mm PLA ribs takes more than 3 kN [j].
  - So the strap will sit about 0.2 mm high. The 0.2 mm hole offset is more than the 0.1 mm radial clearance (Ø2.2 hole, Ø2.0 screw), so the M2×8 screws get forced in off-axis and cut new threads. You get preload by luck, not by design.
- **Flanges.** The flange inner faces (X ±18.8) are exactly on the tube's outer faces (X ±18.8), with zero clearance [m]. FDM outside sizes grow and inside gaps shrink by 0.1–0.2 mm each [j], so expect a 0.2–0.4 mm forced fit that spreads the legs.
- **SO-101:** the wrist holder and strap use about 0.3–0.5 mm clearance and get their clamping only from the screws into the case. There are no crush features.
- **Fix:**
  - Make the flange holes vertical slots, 2.2 × 3.0 mm (long axis Z). Press the strap down by hand, then tighten.
  - Put the preload in a compliant feature: one 0.3 mm interference rib on a 1.2 mm-thick cantilever tab about 10 mm long, or a 0.5 mm TPU pad. Or drop the ribs to 0.05 mm.
  - Open the flange inside faces to X ±18.95, which gives 0.15 mm per side.

### B2. Pan head bolts to the hub in any of four orientations
*Part and location: PanHead/PanHub interface at Z 67 [m].*

- Both faces are 4-fold symmetric: rotating either section by 90°, 180° or 270° changes it by ≤ 0.05 mm² [m]. The only features are the 4 × M3 holes on a 14.1 mm bolt circle and the centre hole.
- The race clamp is keyed to the hub (0/110/240°), but nothing keys the head to the hub. If the head goes on 90° off, the camera's forward direction is 90° off the middle of the stops. The ±155° software limit is then up to 90° outside the ±160° hard stops, so the servo would stall against the lug in normal use. That stall load goes straight into A1's weak ring.
- **Fix:** add a Ø3 × 1.5 mm dowel boss on the hub top at r 12.4 and 0°, above the clamp pilot, with a Ø3.2 × 1.8 hole in the PanHead underside. Or offset one M3 hole by 1 mm.

### B3. Idler-arm boss clears the bus plugs by only 0.5 mm
*Part and location: Yoke idler arm (−Y) over BusPlugs at Z 91–95.4, X ±9, Y −19 to −22.6 [m].*

- Minimum clearance over the full tilt range is **0.51 mm**, at the +46.8° stop, at (−9.1, −19.1, 95.9) [m]. At rest it is 0.8 mm. The interference test shows the yoke hitting the plugs at +50°, only 3° past the stop [m].
- A 5264 housing that isn't fully seated, a latch ramp, or a heat-shrunk lead easily takes 0.5 mm [j]. Once the boss rubs the plug, the plug walks out.
- **Fix:** make the idler boss R11 → R10.2. That still leaves 1.5 mm of wall outside the Ø3.3 holes at r 7.07, and gives about 1.3 mm at rest. Also move the idler arm's lower-back 45° edge 1 mm outward, so its radius from the tilt axis is at least 13 mm over the plug sector (±37° about straight down). Target at least 1.5 mm everywhere.

### B4. Camera can roll about ±2.4° on its single ¼-20 screw
*Part and location: Yoke sleeve, inner Y ±25.4 at Z 141–155; ¼-20 clearance hole Ø6.6 at (−19.5, 0, 159.6) [m].*

- Against the detailed OAK-D mesh, the bulge's widest point is Y ±24.45, so the sleeve leaves **0.95 mm per side** [m]. The note's 24.9 comes from the simplified box. The front band is 0.5 mm off the camera.
- The camera is located only by the ¼-20 button head clamping on 5 mm of PLA. PLA creeps under the head [j]. If the screw relaxes or the robot takes a knock, the camera can roll until the bulge corner (Z 137, 22.6 mm below the screw) touches the sleeve: 0.95 / 22.6 ≈ **±2.4°** [j].
- That roll shifts the camera's calibrated pose and puts in a URDF error the robot won't notice.
- **Fix:**
  - Set the sleeve inner faces to ±24.65 (0.2 mm) at Z 145–155 only, or add two 0.3 mm crush ribs per side there.
  - Put a nylon or rubber washer under the head.
  - Check the depth of the ¼-20 thread. Screw engagement is 12.7 − 5 = 7.7 mm [m]; if the camera's thread is shallower, the screw bottoms before it clamps [j]. Use a 3/8" screw (4.5 mm) if in doubt.

### B5. Driven-side horn screws grip only 3 mm of PLA, under small heads
*Part and location: Yoke driven arm (+Y), counterbores Ø6 × 3.0 deep at (±5, Y 21.7–24.7, Z 107.2 ± 5) [m].*

- The 6 mm arm is cut to **3 mm** under each M3×6 socket head [m]. The head bears on a 15 mm² annulus (Ø5.5 head, Ø3.3 hole).
- At the roughly 700 N preload an M3 gives, that annulus sees about 47 MPa, which is PLA's yield, so the preload relaxes [j].
- After that, stall torque is carried by the shanks bearing on 3 mm of PLA: 104 N per screw, about 12 MPa [j]. The holes ovalise and tilt backlash grows.
- The counterbores serve no clearance purpose: the outer face at Y 24.7 passes nothing on the +Y side; PanHead max Y is 24.2 [m].
- The idler side (full 6 mm, M3×8) is better.
- **SO-101:** the same horn pattern, but its screws are not counterbored into half the plate thickness.
- **Fix:** counterbore depth 3.0 → 1.0 mm and M3×8 screws. That gives 5 mm of PLA and the full 2.5 mm of horn thread; the tip ends 0.5 mm past the horn, inside its 1.8 mm gap [m]. Or keep the 3 mm counterbores and add M3 washers in Ø7.2 counterbores.

### B6. Tilt-holder screws go into the case 2.5 mm deeper than SO-101's
*Part and location: PanHead +Y wall, M2×8 at (±10.3, Y 16.3–18.5, Z 78.2); −Y wall, M2×10 at (±10.3, Y −20.1 to −16.3, Z 74.4) [m].*

- Plastic under the head is 2.2 mm on +Y and 3.8 mm on −Y, plus a 0.4 mm pocket gap [m]. Engagement in the case is therefore **5.4 mm (+Y) and 5.8 mm (−Y)** [m].
- SO-101: M2×6 through walls of about 3 mm, so about 3 mm in the case [j: SO-101 holder walls measured at 3.0 mm; screw length from the SO-101 guide].
- The STEP servo model's pilot holes are only 1.5 mm deep [m], so the real depth can't be checked from the model. If the bosses are shallower than 5.5 mm, the screws bottom out before they clamp, or push into the case.
- **Fix:** use M2×6 on +Y (3.4 mm engagement) and M2×8 on −Y (3.8 mm), or measure a real servo first.

### B7. Pan-horn screws are buried under the tilt servo
*Part and location: PanHead, 4 × M3×20 DIN 7984 at (±5, ±5), heads at Z 69.5–71.5 [m].*

- All four heads sit directly under the tilt servo's base: the servo footprint is X ±12.4, Y −17.7 to 17.0, and the heads are at r 7.07 [m].
- So the single most important torque joint can't be inspected or re-torqued without taking off the camera, yoke, strap, holder screws and tilt servo. The note's "re-tighten the screws you can reach" can't include them.
- The screw tip ends at Z 49.5, **0.7 mm** above the pan servo's case top (Z 48.8) [m]. The length tolerance on M3×20 is about ±0.4 mm [j], so a long screw lands on the case.
- **Fix:** use M3×18. That still gives 1.6 mm (3 threads) in the 2.5 mm horn, or 2.5 mm if the counterbore is made 0.9 mm shallower. If serviceability matters, add a Ø6 access hole through the tilt pocket floor over each head. The servo still stands on the rest of the floor: 29 × 34 mm, less four Ø6 holes.

---

## C: minor

- **C1. RaceClamp lug undercut** [m]. In the print orientation (Z 59 down), the lug's outer part (r 16.3–18.8) starts 0.5 mm above the bed with a **10.8 mm² flat ceiling** at (6–11.5, 12.8–17.2, 58.4–58.5). The note says no overhangs past 45°. Fix: 45° chamfer from r 16.3 at Z 58.7 to r 18.8 at Z 56.2. This also keeps the lug clear of the 6806 shields.
- **C2. Yoke front band bridge** [m]. 575 mm² of flat ceiling: 50 mm (Y) × 12 mm (Z) at X 13.4 in print. It is a bridge as the note says, but its underside is the face 0.5 mm in front of the camera, so sag will touch the camera. Fix: lipGap +0.3 on the band only, or a 0.4 mm sacrificial chamfer. There is also a 10 mm × 2 mm bridge over the USB cutout at X 10.5 [m], which is fine.
- **C3. Yoke assembly order** [m]. The driven horn's centre screw head reaches Y 20.2, 1.5 mm past the arm's inner face (18.7). The idler stub reaches −18.3 against the arm face at −17.7, 0.6 mm. Both arm faces are line-to-line with the horn faces. Step 9 counts only the 0.6 mm idler spread. Fix in the doc: remove the driven horn screw, fit the yoke, then put the horn screw back in through the Ø7 hole (the Ø5.5 head clears).
- **C4. Spline zero offset** [j]. The 25-tooth spline indexes in 14.4° steps and the 4-hole horns repeat every 90°. Both joints can be up to ±7.2° off zero, so calibrate with the servo offset register before setting limits.
- **C5. Over-the-stop margins** [m]. Nose-up: the yoke hits the bus plugs 3° past the stop (+50°). Nose-down: the USB plug hits the strap 5° past (−97°), and the clearance at the stop is 0.84 mm. That is fine while the stops are stiff. With A1 fixed, nothing else limits it.
- **C6. Yoke driven-side web** [m]: 0.57 mm between the Ø6 counterbores and the Ø7 centre hole (the note says 0.5). It goes away with B5's 1 mm counterbore.
- **C7. Base is a placeholder** [m]. The pocket end wall at the front is 1.6–1.8 mm, the side walls 2.5 mm, and the two front cap screws sit in Ø8 columns joined by 3 mm fins about 11 mm in front of the pocket. That is fine for the bench, not for the robot. Make the real mount's walls at least 3 mm (SO-101 base holder: 4–6 mm [m]).
- **C8. Workspace** [m]. At the −92° stop the camera sweeps down to Z 91 and out to about X +82 at pan 0. Check red-crash's chassis and sensors against that envelope when you pick the mount location.
- **C9. Note corrections** [m]: clamp wall 0.2 mm (not 0.3); pan stop contact 11.8 mm² (not about 20); idler boss to plug clearance 0.51 mm at the stop (not 0.8); camera sides 24.45 mm from the mesh (not 24.9). The 0.5 mm counterbore-to-centre-hole web is really 0.57 mm.

---

## Checked and fine

- **Joint limits** [m]. First contact at tilt **+46.8° / −92.3°**: the driven arm on the stop block, as the note says. Pan stops at **±160°**: lug on tooth. Nothing else touches in between, tested in 1° steps with boolean intersections.
- **Tilt stop contact** [m]. Flat patches: nose-up 13.6 × 4.3 mm, lever 16.1 mm, giving 183 N and **3.1 MPa** at stall [j]. Nose-down about 9.3 × 4.2 mm, lever 14.8 mm, giving 199 N and **5.0 MPa** [j]. The block is Y 18.0–24.2 (6.2 mm) by X ±18.8, loaded in its own plane, so base bending is about 1 MPa [j]. The block heights (7.5 / 14.9 mm above the holder) and the R13.1 relief also match the note.
- **Clearances across the tilt range** [m]: yoke to strap ≥ 1.20 mm; yoke arm faces to servo case 0.80 mm; camera (both models) to strap ≥ 5.2 mm; USB plug to servo ≥ 5.7 mm.
- **Clearances across the pan range** [m]: head plate 1.00 mm above the cap and bearing; lug to cap wall 0.5 mm radial; no part of the head group within 5 mm of base or cap otherwise. The tab is at r 44–50 over a base/cap maximum radius of 40.9 mm, as claimed.
- **Static interferences at rest** [m]: only the intended ones. Strap ribs into the servo: 0.15 mm side ribs and 0.2 mm cap ribs. Plugs in their sockets. Yoke floor against the simplified camera box's corners; the floor itself is at Z 135.2, the same as the real camera's bottom.
- **Pockets** [m]. Tilt pocket X ±12.8 and Y −18.1 to 17.4 around a 24.8 × 34.7 case, so 0.4 mm per side. Pan pocket 46.4 × 25.6 around 45.4 × 24.8, so 0.5 mm per end and 0.4 mm per side. Walls: tilt X 6.0, +Y 6.8, −Y 5.0 mm. The SO-101 base holder walls are 4–6 mm [m], so these are equal or thicker.
- **Holes** [m]:
  - Hub M3 Ø3.3; PanHead counterbore Ø6 with its floor at Z 69.5, so the head is 0.5 mm below the pocket floor and 2.5 mm of plate is under it.
  - Hub pilots Ø1.6, 6.1 mm deep, giving 4 mm M2 engagement; 1.75 mm of wall to the bearing seat.
  - Cap holes Ø3.6 over Ø2.5 base pilots, 3 mm flange + 9 mm engagement.
  - Strap Ø2.2 over PanHead Ø1.6, 4.5 mm engagement, tip 1.6 mm short of the pocket.
  - Yoke horn holes Ø3.3 on a 14.1 mm bolt circle; ¼-20 clearance hole Ø6.6.
  - Tilt case holes line up with the STEP model: +Y face Z 78.2, −Y face Z 74.4, X ±10.3.
  - Pan servo M2 countersinks seat on 18.5 mm columns.
- **Bearing stack** [m]:
  - Hub seat Ø29.9 (slip) and 7.0 mm long.
  - The clamp face sits 0.1 mm below the hub step, so the clamp loads the inner race, not the hub. Good, once A1 is fixed.
  - Clamp contact on the race spans r 15.0–16.3; hub flange r ≤ 16.44. Both stay inside a 6806 inner-ring land of about r 16.6, so they don't rub the shields [j: catalogue dimension].
- **Heights** [m]: all of the note's stack heights match. Horn 53.1, hub 53.4, bearing 59–66, plate 67, tilt axis 107.2, camera top 189.7.
- **Strap R19 crown** [m]: the top at 126.2 = 107.2 + 19.
- **Printability** [m]: no overhang steeper than 45° on Base, BearingCap, PanHub or TiltStrap beyond small horizontal-hole ceilings and the 0.55 mm inner ribs. The PanHead stop faces all face up. The yoke's lower-back arm edges are 45°.
- **Gravity loads** [j]: camera centroid 60.7 mm above the tilt axis (camera box centroid [m]), giving at most about 0.08 N·m of gravity torque, under 3 % of stall. Neither servo is near its holding limit in normal use.
- **Cable loop geometry** [m]: tab tie slots 1.8 × 3.2 mm at r 43.7, fine for 2.5 mm ties. The USB cable stub passes 4.7 mm in front of the idler arm's front edge at rest.
- **SO-101 benchmark** [m]: holders and straps use 3.0 mm walls (median wall in the wrist holder: 3.0 mm), the base holder 4–6 mm walls, and both horns are bolted the same way. This design's walls, fits and horn layout match or beat SO-101. Its new parts (bearing, stops, strap preload) are where the risks are.
