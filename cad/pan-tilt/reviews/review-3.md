# red-crash pan-tilt v2: independent design review (critique 3)

Inputs: the STLs in `critique3/parts/` (world mm, rest pose), the print 3MF, `docs/pan-tilt-design.md` and `cad/pan-tilt/reviews/README.md`. Scripts are in `critique3/scripts/` (`common.py` plus `s01`–`s33`) and figures in `critique3/out/`. Everything was measured with trimesh ray casts, manifold3d booleans and KD-tree surface distances (sample spacing about 0.15–0.2 mm, so a distance is good to about ±0.1 mm). Labels: **[m]** means measured from the meshes, **[j]** means judgement or an assumed load. Load case: 12 V stall 2.94 N·m at either servo [j: datasheet]. Sign conventions are as briefed: tilt = −(rotation about +Y), pan is counter-clockwise from above.

Each item is checked against the owner's rules (R1 keyed, R2 kit hardware only, R3 0.1 mm fits, R4 pan servo firm with push hole, R5 horn recesses, R6 no long screws, R7 yoke openings, R8 usable ties, R9 fewer parts).

---

## A: likely to fail or block assembly

### A1. Two of the four head-to-hub screws can't be installed: the tilt pocket wall and its fillet sit over their counterbores
*Part and location: PanHead and PanHub, the M2×6 screws at (±11.85, 0), counterbores Z 70.5–72.1. Figure: `images/fig_head_screw_blocked.png`.*

- **Measured [m]:**
  - The counterbores are Ø4.4 (X 9.65–14.05 for the +X one), with their floor at Z 70.5. The clearance hole is Ø2.2 from Z 68.6 to 70.5.
  - The tilt pocket's long walls are at X ±12.5, and their R2.4 bottom fillet runs from X ±10.1 at Z 72.0 to X ±12.5 at Z 74.4.
  - So the counterbore runs 1.55 mm in under the wall (X 12.5–14.05) and 1.5 mm in under the fillet. At (11.85, 0), the screw axis itself, the fillet leaves a 0.43 mm skin over the hole at Z 72.1–72.53. The thickness scan finds it as a 0.01–0.34 mm sheet at X 11.1–12.3, Y ±2.
  - The only opening from the pocket into each counterbore is a crescent about 1.4 mm wide, at X 9.65–11.0.
  - The other two screws, at (0, ±11.85), are clear: the fillet at the pocket's Y ends starts at |Y| 14.7.
- **Why it matters:**
  - An M2 pan head is Ø3.5–4.0. It can't get past the wall or the fillet skin to reach its seat, and a screwdriver can't get onto the axis either; the wall face is 0.65 mm from it.
  - The slicer will also print the 0.43 mm skin as a two-layer bridge over a closed cavity.
  - With only the two Y-axis screws, the head-to-hub joint carries twist on 2 × M2 at r 11.85: about 124 N per screw at stall-level twist, or about 33 MPa bearing on 1.9 mm of plate [j], against 62 N and 16 MPa with four.
  - Those two screws also lie on the Y axis, so a front or back knock on the camera (a moment about Y) has no screw on the tension side.
- **Fix:**
  - Move all four pilots (Ø1.6, Z 62.8–68.3), clearance holes (Ø2.2) and Ø4.4 counterbores (floor Z 70.5) to 60°, 120°, 240° and 300° at r 11.85. The centres are **(5.93, 10.26), (−5.93, 10.26), (−5.93, −10.26), (5.93, −10.26)**.
  - Checks [m]:
    - the counterbore edge reaches |X| 8.1 at most (fillet starts at 10.1) and |Y| 12.5 at most (fillet starts at 14.7);
    - pilot to the nearest hub cloverleaf lobe (Ø6.6 at (±5, ±5)) is 1.24 mm of wall;
    - pilot to the bearing seat (r 15) stays 2.35 mm.
  - Move the key-ring notch and the head's bridge from 225° to **180°** (notch centre (−11.85, 0); keep the 19° notch and 15° bridge). At 225° the notch would come within 0.3 mm of the 240° pilot. With the screws on a 2-fold pattern, a notch at 180° still allows only one orientation.

---

## B: should fix before the print

### B1. Tilt horn lips: the driven lip passes 0.20 mm from the servo case at nose-down, and the idler lip passes 0.57 mm over the bus plugs
*Part and location: Yoke, the driven lip (inner face Y 17.2, r 10.1–11.75, 5°–175°) and the idler lip (Y −16.9, r 10.1–11.1). Figure: `images/fig_lips_tilt_m92.png`.*

- **Measured [m], tilt sweep −92 to +46.5 in 0.5° steps, horns split from the case:**
  - From tilt −60° down to the −92° stop, the front part of the driven lip (θ 5°–35° at rest) swings below the axis. There it runs over the case's +Y face at Y 17.0 (r ≥ 11.3, Z < 98.5). The clearance is **0.20 mm** at every angle from −68° to −92°.
  - The point at the stop is (5.8, 17.2, 97.5) against (5.8, 17.0, 97.5). This is inside the software range (−85°).
  - The idler lip's front end comes to **0.57 mm** over the bus-plug envelope (top Z 95.4) at −92°, at (0.6, −16.9, 96.0). The doc only quotes the nose-up 1.36 mm, which was measured at the boss; the sweep gives 1.44 mm there.
  - Trimming the lip arc to 30–150° or 40–140° doesn't help the driven side (still 0.20–0.23 mm), because the case face is there down to θ ≈ −35°.
- **Why it matters:**
  - A 1.5 mm-proud lip printed sideways comes out ±0.1–0.2 mm [j], and the horn has axial play on its spline [j]. The lip will rub the case for the whole lower third of the tilt range, adding drag and possibly stalls near the stop.
  - At 0.57 mm, a slightly proud 5264 plug or its wires get scuffed every nose-down.
- **Fix:**
  - Driven lip height **1.5 → 1.0 mm**, so the inner face is at Y 17.7 and clears the case face by 0.7 mm. It still covers 1.0 of the horn's 2.5 mm rim.
  - Idler lip: start the arc at **θ = 45°** instead of 5°, so its front end is at about (7.8, −17.3, 115.0) at rest. At −92° its lowest point is then Z ≈ 99.1, 3.7 mm over the plugs. Its back end (175°) is fine: about 4.4 mm over the plugs at +46.5°.
  - Re-run the sweep: target ≥ 0.6 mm to the case and ≥ 1.4 mm to the plugs.

### B2. Hub to horn goes on four ways, and nothing marks which one is right (R1)
*Part and location: PanHub floor, 4 × Ø3.3 holes at (±5, ±5) onto the 4-fold horn [m].*

- The hub is free to turn in the bearing, and its hole pattern is 4-fold. When the hub lands on the horn in step 4 it can be bolted at 0°, 90°, 180° or 270° relative to the servo.
- Only one of these puts the stop lug (centre about 50°) opposite the cap tooth (about 230°) with the servo at 2048. The head is keyed to the hub, so a wrong choice turns the camera and both hard stops 90° or 180° away from the servo's centre. The ±155° software limit would then drive into the lug.
- Step 2's "fit its horn so that the camera will face +X" can't be done, because the horn is round with 4-fold holes.
- **Fix:**
  - Engrave an index mark on the cap top: a 1 × 6 mm radial groove, 0.4 mm deep, at 180°, from (−22, 0) to (−28, 0) at Z 65.9.
  - Doc step 2: "Centre the servo (2048) and press the horn on so its holes sit on the diagonals (±1.8° is the best the 25-tooth spline allows)."
  - Doc step 4: "Turn the hub until its key-ring notch points at the mark (and the lug is opposite the tooth), then lower it onto the horn."
  - This uses the A1 notch at 180°. If the notch stays at 225°, put the mark at 225° instead.

### B3. Step 3 pushes the bearing out of the cap, and nothing above the outer race holds it down
*Part and location: BearingCap bore Ø42.2 with a lower lip at Z 59; PanHub spigot Ø30.0 in the inner race (zero nominal clearance; 0.23 mm³ of facet overlap) [m].*

- **Step 3 as written:** press the bearing into the cap from above, then push the hub up through it from below until its shoulder meets the inner race.
  - That push goes inner race → balls → outer race, and only friction above the outer race resists it. The cap's lip is under the race.
  - Whichever fit is looser slips. If the hub fit is tighter than the bearing-in-cap fit, the bearing walks up out of the cap and the balls take the press load.
- **The doc's claim is wrong:** it says "The head's underside sits 1 mm over both races and stops the bearing if it ever walks up". The head is bolted to the hub, so it rises with the hub and inner race.
  - What actually stops a rising hub is the pan servo hitting the cap underside, 0.6 mm up [m], through its output shaft.
  - An outer race that has walked up more than 1.0 mm touches the turning head (gap 1.0 mm [m]) and drags.
- **Fix (no new parts):**
  - Doc step 3: "Stand the hub on its floor and press the bearing down onto the spigot by its inner race until it meets the shoulder, then press the bearing and hub into the cap from above, pushing on the outer race (r 17.5–21)."
  - Correct the claim in the "Outer race" decision.
  - If more is wanted without a part: three integral snap hooks cut from the cap top ring, each 6 mm wide, freed by 0.6 mm slots. Hook lip 0.4 mm over the race (r 20.6–21.1) at Z 66.0–66.5, under the head plate at 67. The cap prints flat-bottom, so a 0.4 mm hook top is a small overhang.

### B4. The pan servo stands on four hollow 0.5–0.7 mm tubes left over from v1 (R4)
*Part and location: Base, the corner columns at (−33, ±10.5) and (−8.3, ±10.5). Their tops at Z 18.5 are the servo's only floor [m]. Figure: `images/base_cols.png`.*

- **Measured [m]:**
  - The v1 countersink bores run up from the plate bottom (Z −4) to Z 15.4–16.0, and the pilots run on to 18.5.
  - Where these bores meet the cable windows and the pocket, the walls are **0.50–0.70 mm**: X −11.0 to −10.1, Y ±8.7–11.8, Z 0–15.4. Around the rear columns they are 0.41–1.1 mm.
  - The doc and README call these seats unused.
- **Why it matters:**
  - A 0.5 mm wall is one perimeter or none. These four tubes are the vertical seat the hub height chain starts from: servo, then horn at 53.1, then hub recess.
  - A downward knock on the head goes through the horn into them [j].
- **Fix:** delete the v1 countersink and pilot features, so the four columns are solid from the plate (Z 0) to Z 18.5 and the plate under them is closed. The Ø16 push hole at (−24, 0) stays.

### B5. Driven-side yoke counterbores are 3.5 mm deep, not the documented 2.5 mm
*Part and location: Yoke driven arm (+Y), Ø6 counterbores at (±5, Y 21.2–24.7, Z 107.2 ± 5) [m].*

- **Measured [m]:**
  - Arm Y 18.7–24.7, counterbore floor at **Y 21.2**, so 3.5 mm deep with **2.5 mm** of PLA under the head. The idler side matches the doc: floor at −21.2, 2.5 mm deep, 3.5 mm of PLA.
  - The M3×6 tip ends at Y 15.2, 1.0 mm past the horn's back face (16.2) and 0.8 mm from the case face (14.4).
  - The webs to the Ø7 centre hole are 0.15–0.6 mm over the full 3.5 mm depth.
- **Why it matters:**
  - This is the joint that carries tilt torque. Each screw sees 104 N at stall, or 14 MPa bearing on 2.5 mm of PLA [j].
  - The head preload on 2.5 mm creeps, which is review 2's B5 concern again. The doc's numbers (3.5 mm PLA, 2.5 mm into the horn, tip flush) describe the idler side only.
- **Fix:** driven counterbore floor **Y 21.2 → 22.2** (2.5 deep). That gives 3.5 mm of PLA, the full 2.5 mm into the horn and a tip flush with the horn back (16.2), 1.8 mm from the case. The web problem then exists over 2.5 mm of depth instead of 3.5.

---

## C: minor or nits

- **C1. The −Y tilt-holder screws reach only 1.8 mm into the case** [m].
  - The counterbore floor is at Y −20.1, so 4.1 mm of PLA is under the head. The case face there is −15.9 and the M2×6 tip ends at −14.1. The +Y screws get 3.4 mm.
  - The doc says 3.8 mm (that was for M2×8); the hardware table now says M2×6.
  - They are optional screws. If they are kept, move the floor to **Y −18.6**: 2.6 mm of PLA under the head and 3.3 mm of engagement.
- **C2. Yoke idler counterbores break through the R10.2 boss rim** [m].
  - The lower two, at (±5, −Y, 102.2), leave 0.02–0.4 mm at Y −23.7 to −21.2. The upper front one, at (5, −Y, 112.2), leaves 0.03 mm toward the arm's front edge.
  - The cost is cosmetic: an open counterbore side.
  - Fix: Ø6 → Ø5.8 on the idler side (an M3 head is Ø5.5), or accept the open side.
- **C3. BearingCap rear counterbores break out of the flange edge** [m].
  - These are the Ø7 × 1 mm counterbores at (−33, ±16.85), Z 54–55. They leave a 0.05–0.4 mm feather at Y ±16.6–20.3.
  - Fix: Ø7 → **Ø6.2**.
- **C4. The strap key notch leaves a 0.25–0.8 mm skin on the PanHead +X wall** [m].
  - Location: X 17.8–18.8, Y 3.8–10.2, Z 86.3–88.
  - Fix: notch X 13.5 → **17.3**, and tab X ≤ 17.1. That gives a 1.5 mm skin.
- **C5. Key-ring walls around the head-screw pilots are 0.55 mm** [m] (ring r 10.5–13.2, Ø1.6 pilot at r 11.85).
  - A self-tapper will split the top 1.3 mm.
  - Fix: open the pilot to Ø2.2 through the ring (Z 67–68.3), so the thread forms only in the hub below Z 67. Engagement Z 67 → 64.5 is 2.5 mm; the pilot is 4.2 mm deep below Z 67, so there is room to deepen the thread to 3 mm.
- **C6. Yoke tie slots and channel** [m].
  - Slots are 1.7 (X) × 3.1 (Z) at X −16.0..−14.3 and −8.3..−6.6, Z 121.5–124.6. A 2.5 × 1.0 mm tie fits, and the 6 mm between slots takes a Ø4.5 USB cable.
  - The channel floor is Y −18.8, so it is **1.1 mm** deep, not 1.2. The strap's −Y face is 1.2 mm from the arm face (−17.7 vs −16.5), and the tie runs over that face at every tilt angle.
  - A 1.0–1.1 mm tie bent round the slots' sharp inner corners will stand slightly proud and brush the strap [j].
  - Fix: channel floor **Y −19.1** (1.4 deep) and R0.8 on the four slot-to-channel inner edges.
- **C7. Horn lips print as overhangs** [m/j].
  - In the yoke's print orientation (back face down, world +X up), the lips' inner faces at θ 5°–45° face down at up to 85°. They are 1.5 mm (driven) and 0.8 mm (idler) cantilevers, at 12.8 mm² in the overhang map.
  - Expect 0.1–0.2 mm of sag on the inner radius, where the lip sits only 0.1 mm off the horn.
  - Fix: trial-fit the yoke on a horn. If it's tight, ease the lip inner radius to 10.2 between θ 5° and 45°, or add the 0.4 mm lead-in chamfer there too.
- **C8. Hub horn recess is a 20.4 mm flat bridge, 0.6 mm above the bed** [m].
  - It covers 255 mm², and its ceiling is the horn seating face. The recess has no straight wall: the whole 0.6 mm is a chamfer from r 10.2 to 10.7.
  - Sag lands on the seat face, so the M3 screws pull the hub flat [j]. Check that the horn sits flat; use the slicer's bridge settings.
- **C9. The height chain closes at zero gap through two paths** [m].
  - Path 1: base columns 18.5 → servo → horn top 53.1. Path 2: base 52 → cap lip 59 → bearing → hub shoulder → recess ceiling 53.1.
  - Any mismatch is taken by the hub sliding in the inner race, or the bearing in the cap. That's acceptable with these friction fits, but it is why B3's order matters.
- **C10. Base–cap pins** [m].
  - The pins are Ø2.4 at the root and Ø2.0 at the tip, 1.5 tall. The holes are Ø2.7 × 1.8 deep, so 0.15 mm per side at the root against R3's 0.1. That allows about ±0.6° of cap rotation and moves the pan stop by the same.
  - Fix if wanted: holes Ø2.6.
- **C11. Kit screw count** [j]. The design uses 16 × M3×6 (4 hub, 4 cap, 8 yoke) and 8–12 × M2×6. Count what two STS3215 kits actually contain before printing.
- **C12. Doc corrections** [m]:
  - "Both arms have the same 2.5 mm deep counterbores": the driven side is 3.5 (B5).
  - The tie channel is 1.1 mm deep, not 1.2.
  - −Y holder screw engagement is 1.8 mm with M2×6 (C1).
  - The head doesn't stop the bearing walking up (B3).
  - Step 2's horn orientation (B2).
  - The idler-to-plug figure should quote the nose-down 0.57 mm (B1).

---

## Strength at 12 V stall, a 120 g camera at about 190 mm, and a knock (all [j] from [m] geometry)

- **Pan stop:** 2.94 / 0.017 = 173 N at the lug/tooth (contact r 15.2–19, Z 52.5–58.35 [m]). On about 16 mm² that is 11 MPa in compression.
  - The lug (on the hub) and the tooth (on the cap) are both printed Z-up and loaded in the layer plane. The cap passes the load to the base through 4 × M3 and the 2 pins. Fine.
- **Hub to horn:** 4 × M3×6 at r 7.07, 104 N each, bearing on a 3.5 mm floor: 10 MPa. The tip ends at the horn bottom (50.6), 1.8 mm above the case. Fine.
- **Head to hub:** see A1. With 4 screws it is 62 N each (16 MPa bearing) plus clamp friction (about 2.4 N·m at 200 N preload, μ 0.3), which is enough. With the 2 installable today it is marginal.
- **Knock:** 20 N sideways at the camera top (Z 190) gives about 2.5 N·m at the bearing. The friction-fit races carry it, provided the outer race stays seated (B3).
  - At the head-hub joint, prying about the hub edge (r 15) gives about 85 N per tension-side screw with four screws, which is fine.
- **Tilt (driven arm):** 104 N per screw. That is 14 MPa on 2.5 mm of PLA today, or 10 MPa after B5. The tilt stop block is unchanged from review 2 (3–5 MPa).
- **Gravity:** the camera is 60 mm over the tilt axis, about 0.07 N·m. Negligible.

---

## Checked and fine

- **Pan sweep** [m]:
  - First contact is the lug on the tooth at **±160.5°**. Booleans every 20° from −160° to 160° show no hub, head, cap or base interference.
  - Hub to base 0.50 mm, hub to cap 0.46 mm at rest, head plate 1.0 mm over the bearing and 1.1 mm over the cap.
- **Tilt sweep** [m]: the stops are yoke on block at −92 (0.02 mm at −92, contact by −93) and +46 (0.05 mm at +46, contact by +48), and nothing else touches between them. Minimum clearances over the range:
  - yoke to strap 0.40 (idler lip, constant);
  - horns to strap 0.82;
  - USB plug to strap 0.89 at −92;
  - USB plug to servo ≥ 5.7;
  - camera to strap ≥ 5.3;
  - yoke to head 0.60 at rest;
  - yoke to plugs 1.60 at rest and 1.44 at +46. Only the lips (B1) are tight.
- **Rest interference** [m]: only the declared pairs. These are the strap ribs into the servo (15.8 mm³), the plugs into their sockets, the OAK-D box into the yoke floor corners, and hub/bearing facets (0.23 mm³). The USB envelope lies on the yoke floor underside (Z 132.2, 0.01 mm), which is fine for a flexible cable.
- **Fits** [m]:
  - pan pocket X −35.3..10.3 and Y ±12.5 around a 45.4 × 24.8 case: **0.1 per side**;
  - tilt pocket X ±12.5 and Y −17.8..17.1 (16.0 at the bumps) around ±12.4 / −17.7..17.0: **0.1 per side**;
  - strap legs X ±12.8 (0.4 gap with 0.15 crush ribs), cap ribs 0.05, flanges X ±18.95 over the tube's ±18.8: 0.15;
  - bearing bore 42.2 / 42.0 and hub 30.0 / 30.0, as tuned from v1;
  - key ring r 10.5–13.2 × 1.3 in a groove r 10.3–13.4 × 1.6, notch 19° against a 15° bridge (0.4 mm arc each side): one position only;
  - yoke lips 0.1 radial on Ø20 horns.
- **Keys** [m]:
  - Base–cap pins at (−30, 13.9) and (−20, −13.9): no rotation or mirror matches.
  - Strap tab Y 4–10, 1.5 tall, in a 1.7-deep notch (Y 3.9–10.1) on +X only. Turned round, the strap sits 1.5 mm high, more than the slot's 0.4 mm play, so it's obvious.
  - Head key: unique (see A1 for the screws).
- **Screws** [m]:
  - cap: Ø3.6 through, 1 mm Ø7 counterbore, 2 mm flange, M3×6 → 4 mm into Ø2.5 × 12 mm pilots;
  - strap: 2.2 × 3.0 slots centred on Ø1.5 × 5 mm pilots at Z 81.5, Y ±7, M2×6 → 2.5 mm in the wall;
  - +Y holder: 2.5 mm under the head, 3.4 mm in the case;
  - idler yoke: 3.5 mm PLA, tip 0.4 past the disc, 0.8 mm from the case.
- **Pan servo (R4)** [m]:
  - It is held 0.1 mm per side over Z 18.5–52 and seated on the column tops at 18.5, with a 0.6 mm trap under the cap.
  - The Ø16 push hole at (−24, 0) reaches the case bottom at Z 16.7, 20.7 mm from the plate bottom: one fingertip. The horn is there to pull by.
- **Assembly access** [m/j]:
  - Hub M3s through Ø6.6 lobes, 10.4 mm deep, are fine for a Ø5.5 head.
  - Cap screws at r ≥ 30 are clear of the bearing.
  - Strap screws from ±X before the yoke goes on are clear.
  - Yoke screws from ±Y are clear (the sleeve starts at Z 132).
  - −Y holder screws pass over the cable tab with a normal-length driver.
  - The yoke drops straight onto the horns: the lips are on the top half only, the idler arm spreads 0.6 mm, and the driven centre screw comes out first.
- **Printability (3MF orientations confirmed: Base, Cap, Hub and Head Z-up; Strap on −Y; Yoke on −X)** [m]:
  - Overhangs are bed chamfers, small horizontal-hole ceilings, tie-slot and USB bridges, the head key groove (a 3.1 mm annular bridge), the hub recess (C8), the lips (C7) and the front band (628 mm²).
  - The front band's straight drop to the bed through the lower back window is clear for Y ±18, Z 137–148. Tree supports reach it, and the corners need branches.
- **R7, R8** [m]: the back windows are 38 × 15.5 and 38 × 11 split by the ¼-20 bar. The yoke ties clear the horn and lips and work with them in place; the tie on the outer face stays above Z 110 at every tilt.
- **Thin walls not listed above:** the hub cloverleaf cusps (0.0–0.4 mm, Z 56.6–67) are intentional and harmless. The idler lip is 1.0 mm wide radially (r 10.1–11.1): two lines, acceptable.
