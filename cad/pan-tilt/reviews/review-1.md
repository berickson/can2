# red-crash pan-tilt: mechanical critique against the SO-101 printed parts

Reviewer's method: I loaded the STLs in numpy, cut planar sections (X, Y and Z planes through every load path) and measured wall thickness, hole sizes and engagement by ray casting. The scripts are in `scratchpad/critique/` (`stl.py`, `sec.py`, `m1.py`, `m2.py`), and the section images are `s_*.png` and `so_*.png`. All coordinates are world millimetres (X forward, Z up, pan axis at X=Y=0, tilt axis along Y at Z 107.2). Loads: STS3215 12 V stall is 2.9 N·m. "Measured" means taken from the meshes. "Judgement" means an engineering estimate.

SO-101 reference numbers (measured from its meshes): motor holder walls are 3.0 mm (`motor_holder_so101_base/wrist`) and 4.9 mm (`base_motor_holder`). The wrist horn plate is about 9.5 mm thick, with the horn screw heads counterbored, leaving about 3 mm of web, so M3×6 fills the 2.5 mm horn. Servos are screwed at both ends of the case. SO-101 has no purpose-built hard stops.

---

## A. Likely to fail or loosen in use

### A1. Tilt hard-stop teeth are slender posts loaded across their layers (PanHead, X ±11 to ±16, Y 18.9 to 22.6, Z 88 to 101.4)
- **Measured:** each tooth is a free-standing post 5.0 mm (X) × 3.7 mm (Y) on top of the +Y holder wall, which ends at Z ≈ 88. The front tooth (nose-down stop) is 13.4 mm tall (top Z 101.39). The back tooth is 8.0 mm tall (top Z 95.96). Root area is 18.5 mm². Rotating the yoke to the stated stop angles puts first contact at (13.09, 19.5, 101.38) for −92.2°, which is 14.3 mm from the tilt axis, and at (−14.41, 19.2, 95.88) for +46.7°, which is 18.3 mm from the axis. Both contacts sit on the very top of the round domes.
- **Load:** at stall the contact force is 2.9 N·m / 14.3 mm ≈ 200 to 220 N on the front tooth and about 160 to 200 N on the back tooth. Because the arm lands on the apex, most of that force is vertical (compression, which is good). PLA-on-PLA friction (μ ≈ 0.3) still adds about 60 to 67 N sideways at the top of the post. On the front tooth that gives a bending moment of about 900 N·mm on a section modulus of 15.4 mm³: about 58 MPa of bending, or about 46 MPa net tension after the compression. The back tooth gives about 20 MPa net tension. The base prints plate-down, so this tension pulls layers apart. Typical interlayer strength is 15 to 30 MPa for PLA and a bit more for PETG.
- **Judgement:** the front tooth will snap at a layer line the first time the servo is driven into it at full torque. Any edge fillet or slop that moves the contact off the apex makes the force more sideways, which makes it worse. Impact is worse than stall: the 1:345 gearbox reflects the motor rotor's inertia, very roughly 0.01 kg·m² or more at the output. At full speed (about 4.7 rad/s) that is on the order of 0.1 J to absorb in a very stiff post. Treat this as an order-of-magnitude estimate.
- **Compared with SO-101:** where SO-101 parts collide, they collide body to body (for example, wrist against upper arm), never on a 5 mm post.
- **Fix:**
  - Replace each post with a low, long block that merges into the wall: full wall thickness (6.8 mm in Y), at least 12 mm long in X, no more than 5 mm tall, with R2 to R3 root fillets. That gives about 160 mm³ of section modulus, about ten times the present post, and about 3 MPa at the same load.
  - Give the yoke arm a flat landing face that meets a flat on the block, so the force is compression into the wall.
  - Also set the STS3215 `Torque_Limit` and overload protection (for example 40 to 50 %) and a moderate acceleration, so the stops never see full stall or full-speed impact.

### A2. The tilt servo is clamped only at its bottom 16 mm; the strap is a loose cage, and its joint thins the holder wall to two skins (PanHead and TiltStrap, Z 72 to 126)
- **Measured:**
  - The holder tube wraps Z 71.5 to 88 of a case that spans Z 72 to 117.4, so it covers the bottom 35 % of the case.
  - The 4 × M2×8 screws go only into the lower case holes, at (±10.3, +Y, 78.2) and (±10.3, −Y, 74.5). The case's upper holes at Z ≈ 99 are not used.
  - The strap has no Y walls. Its legs sit 0.4 mm off the case's X faces (X ±12.8 against ±12.4), and its cap sits 0.5 mm above the case end (Z 117.9 against 117.4). It does not clamp the servo; it only stops it after 0.4 to 0.5 mm of movement.
  - The strap joint is a 2.0 mm tongue in a 2.3 mm socket, 8 mm deep (Z 80 to 88), held by 2 × M2×5 per side. Those screws thread about 2.0 mm into the tongue plus about 1 mm into the inner skin.
  - The socket splits the "6 mm" X walls into a 1.95 mm inner skin and a 1.75 mm outer skin over Z 80 to 88. That is exactly where the case presses hardest when the servo's torque reaction (about Y) tries to rock it.
- **Why it matters:** SO-101 screws each servo at both ends of the case into continuous 3 mm walls, so the case is a stiff member of the structure. Here, side and fore-aft loads at the tilt shaft (Z 107.2, 19 mm above the tube) and at the camera (about 55 mm higher again) are carried by four M2 screws close to the floor, with a short lever. The strap only takes load after the gaps close.
- **Judgement:** expect slow fretting and loosening of the four case screws under driving vibration, and audible rattle of the upper case inside the strap.
- **Fix, choose one:**
  - Make the strap a real clamp: add vertical M2 or M2.5 screws from the strap feet down into bosses on the tube's wall tops, and give the cap 0.2 mm crush ribs, so tightening preloads the servo end.
  - Or move the joint outside the tube: let the strap legs lap over the outside of the tube by 10 to 12 mm, with two through-screws per side. That keeps the 6 mm wall solid.
  - Either way, consider using the upper case holes, even with a 2 mm flange.

### A3. The −Y servo screws sit on a 0.4 mm ledge (PanHead −Y wall, at (±10.3, −18.5, 74.5))
- **Measured:** the −Y holder wall is only 2.9 mm thick (Y −21.0 to −18.1). The Ø4.2 counterbore floor is at Y −18.5. On the inboard half of each hole (|X| < 9.2), the pocket recess for the case bump comes out to Y −18.1, so the screw head bears on 0.4 mm of plastic there and 2.2 mm on the outer half. This is probably the "0.6 mm ledge" mentioned in the design note. The +Y wall, by contrast, leaves 2.2 mm under every head.
- **Why it matters:** half of the head's bearing face crushes when the screw is tightened, so the screw tilts and loses preload. These are two of the only four screws holding the tilt servo (see A2).
- **Fix:** thicken the −Y wall outward to about 5 mm (there is room: the cable tab already projects from it) so at least 2 mm remains under the head everywhere. Or drop the counterbore on that face and let the pan-head screw sit proud.

### A4. Pan-horn screw heads collide with the tilt servo, and the clamp under them is thin and hidden (PanHead floor, (±4.95, ±4.95, 67 to 72))
- **Measured:** the counterbores are Ø6.0, from Z 69 to 71.5, leaving 2.0 mm of plate under each M3 head (Z 67 to 69). An M3 socket head is 3.0 mm tall, so its top is at Z 72.0. The pocket floor is at Z 71.5, but the tilt-servo holes are positioned for a case bottom at Z 72.0 (the modelled servo floats 0.5 mm = `fitL`). A real servo therefore sits on the four screw heads, or meets them with 0.5 mm interference if it settles to the floor.
- **Also:** these four screws carry the whole head (tilt servo, yoke, camera) to the pan horn, clamp only 2 mm of PLA under the heads (which creeps), and cannot be reached or re-tightened without removing the yoke, strap and tilt servo.
- **Compared with SO-101:** SO-101 horn joints have about 3 mm of web under counterbored heads and stay reachable.
- **Fix:**
  - Deepen the counterbores so the heads end at least 0.5 mm below the floor, using low-head M3 (DIN 7984, head height 2 mm) or a thicker plate. Keep at least 3 mm under the head.
  - Use washers and threadlocker where the horn thread is metal.
  - Pick one datum for the tilt servo: put the pocket floor at the case bottom (Z 72), and put all of the `fitL` end clearance at the strap cap.

### A5. Race-clamp screw pilots leave 0.85 mm to the bearing seat (PanHub, r 13.3, Z 59 to 65.1)
- **Measured:** the Ø1.6 M2 pilots are centred at r ≈ 13.3 (hole r 12.5 to 14.1). The hub's bearing seat is at r 14.95 (0.05 mm radial slip in the 30 mm bore), so the wall between them is 0.85 mm: two perimeters. Each pilot is 6.1 mm deep, giving 4 mm of thread for the M2×6.
- **Why it matters:** a self-tapping M2 pushes plastic outward. It will either bulge the seat into the inner race, locking or misaligning the bearing, or split the thin wall along the layers. Then the clamp, which takes the bearing's moment in one direction, loosens.
- **Fix:** move the clamp bolt circle to r ≈ 12.0. That leaves 2.15 mm to the seat and about 2.5 mm to the Ø3.3 horn-screw holes at r 7, and still lands inside the clamp ring (r 11.1 to 16.5).

### A6. The pan hard stop engages only 2.1 mm, on an outrigger (RaceClamp lug and BearingCap tooth, about r 17 to 19, Z 53.5 to 57; lug at 50° to 70°, tooth at −130° to −110°)
- **Measured:**
  - The lug spans r 11.6 to 19.0 and Z 53.5 to 57.0, hanging from a 2.0 mm ring (Z 57 to 59, r 11.1 to 16.5).
  - The cap tooth spans r 16.9 to 19.5 and Z 52 to 58.5.
  - The radial overlap is therefore 2.1 mm and the height overlap 3.5 mm, about 7 mm² of face. All of it is on the part of the lug outboard of the ring's OD.
  - At stall, the force at r ≈ 18 is about 160 N, a nominal 22 MPa on that face.
- **Concerns:**
  - The R0.3 to R1 edge pass still to run will round both faces' edges and could cut the engagement to about 1 mm, roughly doubling the contact stress. That approaches PLA's compressive yield, with edge crushing.
  - The lug is a cantilever in Z, printed lug-up, so its root is in layer tension: about 11 MPa at stall (judgement), more on impact.
  - The tooth itself is fine: it is backed along its full height by the cavity wall and loaded within its layers.
- **Fix:** increase the radial overlap to at least 4 mm and the height to at least 5 mm. For example, extend the lug to r 19.2, step the tooth tip inward to r 15.5 below Z 57 where the ring is absent, and lengthen the lug downward if the base wall allows. Make the stop faces flat and radial, with fillets only on the edges that don't touch. Add the same servo torque limit as in A1.

---

## B. Worth improving

### B1. The pan joint is over-constrained axially (Base, BearingCap, PanHub, PanServo, Z 48.8 to 67)
The hub is located both by the bearing (inner race clamped between the hub's 1 mm lip at Z 66 to 67 and the race clamp) and by the servo horn (4 × M3×18). The servo is held only by its 4 bottom M2 screws: the case top at Z 48.8 is 3.2 mm below the cap, so nothing holds the top end. Any mismatch in the stack (base floor → servo → horn, against base wall top → cap ledge → bearing) becomes axial preload on the servo output, and on the four M2 screws in its case.

Radial alignment is handled well: the cap holes are Ø3.6 over Ø2.5 pilots, which allows ±0.55 mm, and the cap screws are tightened last. Assembly step 5's "shim if there's a gap" is the right idea, but make it a designed, measurable gap: for example a nominal 0.3 mm hub-to-horn gap, filled with a shim chosen by feeler gauge. Or shim under the cap flange instead.

### B2. Pan-servo base walls are thinner than SO-101 (Base, Z 0 to 52)
- **Measured:** the pocket side walls (Y) are 2.5 mm and the end walls (X) are 1.8 mm, 52 mm tall. The cap columns are Ø7.5 to 8 with Ø2.5 pilots 12 mm deep. The front columns at X 26 stand 14 mm forward of the pocket, tied to it only by 3.0 mm webs (|Y| 12 to 15).
- **SO-101:** 3.0 mm walls on its motor holders and 4.9 mm on its base holder.
- **Why it matters:** the plate is a placeholder, but this is the part that carries the servo's stall reaction and every knock to the head, with the columns loaded in tension across their layers. When the real mount is drawn, use walls of at least 3 mm (4 mm for the servo pocket), and tie the front columns in with full-height ribs at least 4 mm thick.

### B3. Yoke horn joints: heads stand proud, threads are short, the ligament is thin (Yoke arms, Y +18.7 to +24.7 and −17.7 to −23.7, about Z 96 to 118)
- **Measured:**
  - The arms are 6.0 mm flat plates sitting line-to-line on the horn faces (arm inner faces at +18.7 and −17.7 equal the horn faces).
  - The M3×8 button heads sit on the outer face with no counterbore.
  - The horns are 2.5 mm thick (driven) and 2.1 mm (idler), so the M3×8 engages 2.0 mm. Behind each horn there is 1.8 mm of space before the case.
  - Around the Ø3.3 holes on the 14 mm bolt circle, the R11 boss leaves a 2.35 mm outer ligament. At the bottom of the boss (Z ≈ 96 to 100) the fibres in that ligament run in X, which is across the layers for a part printed back-face-down.
- **Compared with SO-101:** about 9.5 mm plates with counterbored heads and about 3 mm of web, so the screw fills the horn.
- **Fix:** counterbore Ø6.5 × 3 mm, leaving a 3 mm web, and use M3×6 on the driven side (2.5 mm of thread, with the tip still clear of the case) and M3×5 on the idler side. Enlarge the boss to R12.5. The driven arm takes all of the tilt torque: the idler horn is free, and the stop is on this arm. So this is where the margin counts.

### B4. Hidden screws: anti-loosening and service
- The M3×18 pan-horn screws (see A4) and the M2 race-clamp screws can't be reached once the head is built up.
- Every servo screw is a self-tapping M2 into the servo's own case, as on SO-101. That's acceptable, but nothing in the design resists vibration loosening.
- Use threadlocker only on metal-to-metal threads (check whether the horns are aluminium). Use washers under every head on PLA. Write a "re-torque after the first hour of driving" step that covers the screws you can reach.

### B5. The camera can rattle in the sleeve (Yoke sleeve, Z 132 to 183)
- **Measured:** the back plate is 5 mm, and the floor, sides and front band are 3 mm. The ¼-20 engages 7.7 mm of the camera's 13 mm thread.
- The design note says the sides touch the bulge only at its widest points, with a `lipGap` of 0.8 mm, so roll about the screw axis is held only by the screw's friction.
- **Fix:** add 2 or 3 crush ribs (0.3 mm interference) on each sleeve side and on the front band.

### B6. The 51 mm bridge on the front band faces the camera
The band's bridged underside faces the camera's front. Bridge sag of 0.3 to 0.5 mm uses up part of the 0.8 mm `lipGap`. Either print it as is and test-fit, or give the band a 45° roof on the outside so it builds without a long bridge.

---

## C. Minor

- **RaceClamp elephant foot:** the clamp prints bearing-face-down, and its ID (r 11.1) has only 0.1 mm clearance on the hub spigot (r 11.0). Elephant foot will make it tight. Chamfer the bed-side ID edge 0.4 mm. The design note says bed edges are chamfered; confirm this edge is one of them.
- **Strap tongues:** the strap tongues fit with 0.15 mm per side, and the M2×5 screws pull each tongue against the outer skin, leaving 0.3 mm on the inner side, which can then flex. This goes away if A2 is fixed.
- **Cable tab:** 4.5 × 12 mm, cantilevered 26 mm out at Y −24 to −50, with only zip ties at the end. A tug on the cable while the robot is among cans loads it in bending. Add a fillet of at least R3 where it meets the holder and consider making it 6 mm thick.
- **Idler-side plug clearance:** about 0.8 mm per the design note. This is a cable-rub point; run the bus cable through a guide instead of past the boss.
- **Yoke fit on the horns:** the arms sit line-to-line on the horn faces, so with normal FDM over-size, sliding the yoke on will be a scrape fit. That is acceptable, and the bolted joint then clamps it, but expect to sand or to tune the arm spacing.

---

## D. As good as or better than SO-101

- **Bearing-supported pan:** a 6806ZZ takes the head's weight and tipping moment, with the inner race clamped on both faces. SO-101's shoulder pan puts everything on the servo output. This is clearly better.
- **Yoke on both horns** (driven and idler), with an Ø7 locating hole on the idler hub. This matches SO-101's wrist and elbow practice.
- **Pocket fits match SO-101:** 0.4 mm per side and 0.5 mm per end, the same gaps measured around SO-101's 45.4 × 28.8 mm case.
- **Tilt-holder walls are thicker than SO-101's 3 mm**, below the socket: the X walls are 6.0 mm, the +Y wall 6.8 mm, and the pan-head plate 4.5 mm.
- **Yoke print orientation (back face down) is well chosen.** Arm bending (arms 23 to 29 mm wide × 6 mm), back-plate bending (5 mm) and the floor spanning between the arms (3 mm) all keep their fibres within the layers. The weak direction is only at the bottom of the horn boss (B3).
- **Strap prints with its whole arch profile in the bed plane,** so the arch and legs are loaded within their layers.
- **BearingCap:**
  - The press-fit bore is printed vertical and starts 7 mm above the bed, so there is no elephant foot on the fit.
  - The wall around the bearing is 4.4 mm (r 21.1 to 25.5), and the ledge under the outer race spans r 19.5 to 21.1, clear of the shield and inner race.
  - The pan stop tooth is backed along its full height and loaded within its layers.
- **The tilt stops are on the driven-side arm,** so stop loads go horn → arm → pan head and never twist the yoke through the camera sleeve or idler. SO-101 has no designed stops at all, so having stops is an improvement once A1 and A6 are fixed.
- **Pan stops sit inside the cap,** away from the cable loop. The clamp's 0°/110°/240° screw pattern prevents assembling it rotated.
- **Printability:**
  - The base's countersunk screw seats are cones and its windows have pointed tops, so nothing needs a bridge.
  - The hub's steps get smaller going up.
  - The horizontal holes are small: Ø1.6 to Ø3.3, plus Ø7.
  - Apart from the front band, I found no unsupported overhang past 45° in the sections.

## Priority order for the next revision
A1 (tilt teeth) → A4 (screw heads under the tilt servo) → A2 and A3 (tilt-servo retention) → A5 (hub pilots) → A6 (pan stop engagement), plus the servo torque limit → B1 to B3.
