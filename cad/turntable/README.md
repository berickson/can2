# Can turntable

A printed turntable for scanning soda-can labels. A 12 oz can stands on a platter turned by one STS3215 servo (ID 13 on the pan-tilt's nerd-servo-buddy bus). `detector/label_capture.py` steps it 5° at a time over about 350° while the OAK-D photographs it, then unwraps the label.

![Turntable with a reference can](images/assembly_iso.png)

| File | What |
|---|---|
| `can_turntable.sc` | SolidCraft design: the four parts, fit parameters, and reference models (servo, bearing, can) |
| `turntable_base.stl`, `turntable_bearing_cap.stl`, `turntable_hub.stl`, `turntable_platter.stl` | one STL per part, lying on its print face |
| `can_turntable_print.3mf` | all four parts on their print faces |
| `images/` | `assembly_iso.png`, `turntable_iso.png` (no can), `platter_top.png` (angle marks from above), `zero_pointer.png` (the pointer and the side ticks), `section_xz.png` (section through the axis) |
| `BRIEF.md`, `STATUS.md` | the design brief and the work log |

The pan stage of the pan-tilt head ([docs/pan-tilt-design.md](../../docs/pan-tilt-design.md)) is copied here: the upright servo in a friction-fit pocket, the 6806ZZ bearing in a cap screwed to the base, and the hub screwed to the horn and pressed into the bearing's inner race. The bearing takes the can's weight and any side load; the servo only turns it. The pan-tilt file was not changed.

## Parts

Heights are from the top of the base floor (Z 0), the same datum as the pan-tilt's "plate top". The table is about 2 mm below the floor's underside, on the rubber feet.

| Height | What |
|---|---|
| −4 to 0 | base floor |
| 18.5 | servo rim on its four pads (the 15 mm below is for the bus plugs) |
| 53.1 | horn top = hub bottom (same as the pan-tilt) |
| 59–66 | bearing (same as the pan-tilt) |
| 65.9 | cap top |
| 67.5–74.5 | platter (0.5 mm higher than the pan head, for ≥ 1 mm clearance over the bearing) |
| 72.0 | recess floor, where the can stands |
| 74.0 | centring boss top |
| 194 | can top (200 above the table) |

- **Base.** A 170 × 170 mm rounded square (R8 corners), 4 mm floor. The servo stands in the middle in the pan-tilt's pocket, columns and pads, with its horn on the turntable axis. Same features as the pan-tilt base:
  - 0.1 mm friction-fit pocket (`fitL`, `fitW`), 3 mm chamfers at the front corners, R2.1 at the back;
  - Ø16 finger push-out hole under the servo;
  - cable windows in both side walls, 10 mm wide, Z 3–14 with a 45° peak to 19 (the sill was raised from 2 to 3 so the R2.5 wall-to-floor fillet fits);
  - four cap screw columns with Ø2.5 pilots, each standing up through a 1 mm Ø5 spigot.

  New on this base:
  - four Ø12.5 × 1 mm pockets for the rubber feet at (±72, ±72);
  - two zip-tie slots (1.8 × 3.2 mm, 10 mm apart) at the −Y edge, with a 1.4 mm channel underneath so the tie lies flush;
  - a **zero pointer** at −X: an 8 × 10 mm post from the floor up to the platter's top (Z 74.5), tied to the cradle's back wall by a 4 mm rib (Z 0–45). At platter height a pointed nose (0.8 mm tip) reaches to 1.5 mm from the platter's edge, so you line a tick on the platter's side up with it directly. A line is engraved along the post's top and 40 mm down its outer face. The post and nose follow `platD`;
  - style: R8 plan corners, R2.5 wall-to-floor fillets on the long runs, R4 cradle corners, R1 on the floor's top edge, 0.5 mm chamfer on the bed edge.
- **Bearing cap.** The pan-tilt cap without the pan-stop tooth:
  - 42.2 mm bearing bore (`bearingBore`) with a 0.5 mm lead-in;
  - the outer race sits on a Ø39 lip;
  - four Ø5.2 sockets that drop over the base spigots (they aren't symmetric, so the cap only goes on one way);
  - 4 × M3 holes in 0.8 mm counterbores;
  - a 6 × 1 mm index mark on top at −X.
- **Hub.** The pan-tilt hub without the stop lug:
  - flat 3.5 mm floor on the horn, 4 × Ø3.4 horn-screw holes on the 14 mm circle with screwdriver access from above;
  - a 45° cone up to the race shoulder, and the `hubD` 30.0 spigot that presses into the inner race;
  - a key ring on top (r 10.5–13.2, 1.3 mm tall) with a notch at −X;
  - four Ø1.6 pilots for the platter screws, with the ring cut through at each one.
- **Platter.** Ø105 × 7 mm, flat top. Underneath:
  - a key groove fits over the hub's ring with `keyGap` 0.2 per side;
  - a bridge at −X fills the ring's notch, so the platter goes on one way only.

  On top:
  - 4 × M2 holes in Ø4.4 counterbores 2.9 mm deep in the boss, with 2 mm of plastic under the heads. Any head up to 2.9 mm tall sits below the boss top (a 1.6 mm pan head ends 1.3 mm below it and 1.8 mm below the rim), so a flat object laid on the platter, or on the boss inside the recess, never touches a screw;
  - a Ø66.6 can recess (`recessD`), 2.5 mm deep (`recessDepth`), with a 0.5 mm lead-in chamfer;
  - a Ø48.5 centring boss (`ringD`), 2 mm tall (`ringH`) with a 0.8 mm lead-in, standing in the recess. It fits inside the can's standing ring and does the centring: a can's bottom tapers in for its lowest 8–10 mm, so the 2.5 mm recess alone barely touches it;
  - angle marks, all engraved 0.6 mm deep: 72 ticks every 5° (0.8 wide, 7 mm on the top; 4.6 mm apart at the rim, one tick per 5° `label_capture` scan stop, 9 steps per 45°), larger ticks every 45° (1.2 wide, 11.5 mm on the top) and a 2 mm wide tick at 0°. Every tick runs out over the rim and straight down the platter's side, so from the side the platter has vertical guide lines to match against the zero pointer;
  - the 45° marks are labelled 0, 45, 90 … 315 (5 mm numbers, built-in Liberation Sans) between the recess and the ticks. Each number's top points at the centre, so it reads upright from outside the platter at that spot. The numbers increase **clockwise seen from above**, so the label at the zero pointer is how far the platter has turned counter-clockwise from 0 (positive about +Z). If the servo's positive direction turns out to be clockwise, the reading is the negative of the servo angle.
  - The 0° tick sits at −X over the hub's key notch, so with the servo centred (2048, `zero_tick` in head/calibration.yaml) it lines up with the zero pointer on the base.

There are no hard stops. Nothing on the platter has a cable, and `calibration.yaml` limits the turntable to ±179°, inside the servo's single turn.

## Hardware

| Qty | Part | Where |
|---|---|---|
| 1 | STS3215 servo with its horn | base pocket; **set its ID to 13 before it goes on the bus** (a new STS3215 ships as ID 1) |
| 1 | 6806ZZ bearing, 30 × 42 × 7 | bearing cap |
| 4 | M3×6 (servo kit horn screws) | hub to horn, from above through the hub |
| 4 | M3×6 (servo kit) | cap to base, into the Ø2.5 pilots |
| 4 | M2×6 self-tapping (servo kit) | platter to hub, from the top of the centring boss |
| 4 | rubber bump feet, Ø10–12 × 3 mm | foot pockets |
| 1 | 2.5 mm zip tie | bus cable at the −Y edge |
| 1 | 5264 3-pin servo cable, long enough to reach the head's bus | servo to bus |

Count the screws in one STS3215 kit before ordering: the turntable needs 8 × M3×6 and 4 × M2×6.

## Print

PLA, 0.2 mm layers, 3 walls (the 0.1 mm fits were tuned on the pan-tilt print at these settings), 15–20 % infill. No supports on any part.

| Part | Print face | Height | Notes |
|---|---|---|---|
| Base | floor underside | 78.5 mm (the zero pointer) | foot pockets (Ø12.5, 1 mm) and the tie channel bridge; window tops are 45°; the pointer's nose overhangs 2.1 mm at its underside (no support needed). Print it with dense infill (40 % or more) if you want it heavier; see Stability |
| Bearing cap | flat bottom | 13.9 mm | the socket ceilings bridge (as on the pan-tilt cap) |
| Hub | flat bottom (horn side) | 15.7 mm | the cone carries the race shoulder at 45° |
| Platter | bottom | 7 mm | the key groove prints as a 3.1 mm annular bridge (as on the pan head); the top is the last layer, so it is the flat matte face. The labels' strokes are about 0.65 mm wide: fine with a 0.4 mm nozzle; paint or fill them with a marker for contrast |

About 224 cm³ of parts in all (base 147, platter 55, cap 13, hub 8).

## Assembly

1. Set the servo's ID to 13 and centre it (2048) on the bench.
2. Thread the servo's cable out through a side window, along the floor to the −Y edge, and press the servo into its pocket, horn up. Tie the cable through the two slots. To take the servo out later, push it up through the hole in the floor.
3. Press the horn on with its screw holes on the diagonals (45°, 135°, 225°, 315°), as near as the spline allows.
4. Press the bearing onto the hub's spigot from above, pushing on the inner race only, until it sits on the shoulder. Lower the pair into the cap and press the outer race down onto the lip. (Pushing the hub up into a bearing already in the cap pushes the bearing out of its bore.)
5. Set the cap on the base: the spigots drop into its sockets, one way only. Turn the hub until the notch in its ring points at the cap's index mark (−X). Drive 4 × M3×6 through the hub into the horn, then 4 × M3×6 through the cap into the base.
6. Lay the platter on the hub and turn it until the key drops into the groove (one position only). Drive 4 × M2×6 through the boss into the hub. The 0° tick and its groove down the platter's side should now line up with the zero pointer's nose.
7. Stick the four feet into their pockets.

Use: connect the servo to the head's bus, then run `label_capture.py record NAME`, stand the can on the platter (its standing ring around the boss) and press `s`. The scan steps 5° at a time over about 350°, and `label_capture.py unwrap NAME` builds the texture.

## Fit parameters

Change these in `can_turntable.sc` (Parameters) and re-export the part:

| Parameter | Now | What |
|---|---|---|
| `fitL`, `fitW` | 0.1 mm | servo pocket, per side |
| `bearingBore` | 42.2 mm | bearing in the cap |
| `hubD` | 30.0 mm | hub spigot in the inner race |
| `keyGap` | 0.2 mm | hub key ring in the platter groove, per side (sets how well the platter centres) |
| `recessD`, `recessDepth` | 66.6, 2.5 mm | can recess |
| `ringD`, `ringH` | 48.5, 2 mm | centring boss inside the can's standing ring |
| `platZ` | 67.5 mm | spigot top = platter bottom (moves the hub top and platter together) |
| `platD`, `platT` | 105, 7 mm | platter size (the screw counterbores keep a 2 mm floor; a thicker platter makes them deeper) |
| `baseW`, `floorT`, `footD`, `footDepth`, `footInset` | 170, 4, 12.5, 1, 13 mm | base plate and feet |

Ref_Can stands on the recess floor at the default values (Z 72.0); it doesn't follow `platZ`, `platT` or `recessDepth` (its sketch plane is moved by hand: `CanSk` origin Z = recess floor − 71).

## Checks

Run in SolidCraft on the design as committed. Every feature was also built against a hand-computed volume change.

| Check | Expected | Measured | Result |
|---|---|---|---|
| Servo pocket fit | 0.1 mm per side | 0.1 on all four sides (servo 10.2 / −35.2 / ±12.4, walls 10.3 / −35.3 / ±12.5) | pass |
| Stack heights vs the pan-tilt | horn 53.1, hub bottom 53.1, bearing 59–66 | horn top 53.1, hub 53.1–68.8, bearing 59.0–66.0 | pass |
| Interference (base, cap, hub, platter, servo, bearing, can) | no overlaps | 0 overlaps, 7 pairs checked, none unchecked | pass |
| Platter to bearing / cap / base | ≥ 1 mm | 1.5 / 1.6 / 1.5 mm (the zero pointer's nose; 1.62 at 0°, where it faces the 2 mm groove) | pass |
| Other clearances | — | cap to servo top 0.6 mm (the servo's float, as on the pan-tilt); base to hub 1.1 mm | as designed |
| Concentric: servo output, hub, platter, recess, boss | same axis | horn r10, hub spigot r15, platter rim r52.5, recess r33.3, boss r24.25 and key groove all on (0, 0) to 1e-14 mm; platter screw holes on the hub pilots, hub horn holes on the horn's holes (4.950 vs 4.9497) | pass |
| Rebuild after parameter changes | no failing features | fitL/fitW 0.3, recessD 68, recessDepth 3, ringD 49.5, ringH 2.5, keyGap 0.1, bearingBore 42.4, hubD 29.8 at once: 125 features, none failing; pocket walls moved to 0.3 per side | pass |
| Platter screws below the flat faces | head top below the boss top (74.0) and rim (74.5) | counterbore floor 71.1, 2.9 mm under the boss top; 2.0 mm of plastic over the key groove (ceiling 69.1) | pass |
| Minimum wall | ≥ 2 mm | see below | pass, with three small spots inherited from the pan-tilt |
| Stability with a 5 N push at the can top | doesn't tip | tips at 2.4 N | **fail**: see below |

**Walls.** SolidCraft's thickness analysis can't sample these parts within its time budget (it measured only the platter: thinnest 1.9 mm, the lip between the tick ends and the R1 rim round). From the dimensions:
- **Base:** floor 4 mm (3 under the feet, 2.6 under the tie channel); cradle side walls 2.8; pocket end walls 2.2; cap columns 2.25 round their pilots.
- **Cap:** plate 3; bore wall 4.4.
- **Hub:** floor 3.5; 2.35 from each platter pilot to the bearing seat.
- **Platter:** 4.5 under the recess; 2.0 between the counterbores and the key groove.

Under 2 mm, all copied unchanged from the printed pan-tilt:
- the cap's 1.2 mm floor over each socket;
- 1.35 mm between each hub pilot and the nearest horn-screw access hole;
- the 1 mm tall spigot rings round the cap pilots (1.25 mm).

**Stability.** The full can (385 g) and the parts come to about 697 g, assuming the printed parts at about 85 % of solid PLA, the servo 55 g and the bearing 20 g. The centre of mass is 1.3 mm toward −X (from the servo) and 93 mm above the table.
- The feet are 72 mm out along each axis, so the centre of mass is at least 70.7 mm inside the edge of the support square.
- A push at the can top acts 200 mm above the table. It tips the turntable at 6.84 N × 70.7 / 200 = 2.4 N, not 5 N.
- At rest it's stable: it has to lean 37° before it falls.
- The can itself tips off the platter well before the base goes. Pivoting on its standing ring (r ≈ 25.5), it goes at about 3.78 N × 25.5 / 122 = 0.8 N at the top. The boss centres the can but can't hold it up.

So a 5 N push would knock the can over long before it reached the base. For the base alone to survive 5 N, the whole thing must weigh about 1.44 kg, which means about 750 g of ballast on the axis (steel washers or a bag of shot on the floor), or the base screwed or clamped down.

## Still to check on the printed parts

- [ ] **The can's standing ring.** The boss (Ø48.5 × 2) and Ref_Can's ring (inner Ø49.6, outer Ø52.4) are estimates. Measure a real can's ring: the can should drop over the boss and sit flat on the recess floor without rocking. Adjust `ringD` (and `ringH` if the dome is shallow).
- [ ] Platter centring on the hub (`keyGap` 0.2): check the run-out at the platter rim with the platter screwed down. Go to 0.1 if it's loose.
- [ ] Friction fits as on the pan-tilt: servo in the pocket (`fitL`/`fitW`), bearing in the cap (`bearingBore`), hub in the bearing (`hubD`).
- [ ] The servo cable fits through the window and lies flat under the floor-level tie, and the tie slots take a 2.5 mm tie.
- [ ] Screw count in one servo kit (8 × M3×6, 4 × M2×6).
- [ ] With the servo at 2048 and the hub and platter fitted as in steps 5–6, the 0° groove lines up with the zero pointer.
- [ ] Does it get pushed over in use? See Stability: add ballast if it does.
