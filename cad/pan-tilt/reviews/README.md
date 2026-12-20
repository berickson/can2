# Pan-tilt design reviews and status

The pan-tilt is designed in `../red_crash_pan_tilt.sc` (SolidCraft) and described in `../../../docs/pan-tilt-design.md`.

## Reviews

- **`review-1.md`:** the first critique, which benchmarked the design against the SO-101 printed parts. All of its "likely to fail" items, plus B1 (pan shim gap) and B3 (yoke horn joint), were fixed in the commit "Fix the pan-tilt critique findings and round all edges".
- **`review-2.md`:** an independent second review of that fixed design (2026-12-16). Its scripts are in `review-2-scripts/`.
  - They expect the design exported as STLs in world mm at rest pose (tilt 0, pan 0). The STLs aren't committed (they total about 150 MB).
  - To rerun the scripts, re-export each body with `file.export_stl` and fix the hard-coded paths in `common.py`.
- **`review-3.md`:** an independent review of v2 (2026-12-17), done on STLs exported at rest pose. Its scripts are in `review-3-scripts/` (paths point at a session scratchpad; adapt them as for review 2).

## Status: v5, cable guide rebuilt from measured cable (2026-12-18)

The printed v4 guide didn't fit the real cable: its plug and cable sizes were photo estimates. Measured sizes, now modelled in `Ref_USBplug`:
- a slot collar, 5.6 × 10.8 mm, standing 2 mm off the camera;
- a rigid Ø8 barrel (plug body and strain relief) 38 mm long. Its closed end is 3 mm past the collar, so the strain relief ends at Y −23.6, outboard of the idler arm;
- a Ø4.5 cable, bending comfortably at R16 only after the strain relief.

The camera stays where v4 put it. The old guide (`CableSpine`, `CableArc`, `CableDrop`, `CableInletFlare`, its rounds and the hand-added `Fillet1`) is deleted. New:
- `GuideBlock`: Y −17.7 to −44.1, Z 117.5–139.7, X −22 (bed) to 9.5, with an R20.5 quarter-round top.
- `BarrelChannel`: 0.4 mm round the barrel, a 1.4 mm groove under the sleeve floor and through the block. It's open at the front and bottom, with 6.6 mm extra below for the plug's insertion travel.
- `GuideArcSk`/`GuideArc` (R16 groove, 5.0 mm wide, 4.1 mm 45° snap mouth) and `GuideDropSk`/`GuideDrop` (exit at Z 117.5, Y −39.6).
- `PlugClearanceSk`/`PlugClearance` (added afterwards for a second, unmeasured cable) opens the plug hole by 1.5 mm on every side. The barrel now has 1.9 mm at the sides and +Y end, and 1.5 mm below its insertion travel. Above, the floor is cut through to the camera (2 mm above the barrel), with a 45° slope at the front end. The collar hole falls inside it.
- Rounds: `GuideBotOuterR` (R1.5), `GuideFrontBotR` and `GuideFrontInR` (R1), `GuideArcFrontR`, `GuideExitR` and `GuideExitInR` (R0.8), `GuideSleeveR` (R0.6; R1 runs into the barrel channel).

Checks:
- Interference: only the three declared pairs; the plug doesn't touch the yoke.
- Tilt sweep from −92° to 46.5° at 2.5° steps: no overlaps. Plug to strap 4.6 mm (v4: 2.5), yoke to strap 0.40 mm, bus plugs 1.36 mm.
- 3MF: Yoke still 38.5 mm tall on its back face; other heights unchanged.

The Yoke gains about 6 g. `images/cable_guide.png` shows the yoke from the front with the plug.

## Status: v4, camera raise and USB cable guide (2026-12-18, superseded by v5)

The lowest-profile right-angle USB-C cable available (sized from a photo: 12.5 mm drop, Ø9 body, 16 mm boot) didn't fit under v3's camera, which had room for 8 mm.
- **Camera and sleeve raised 6 mm:**
  - the sleeve features and camera envelope moved up 6 mm;
  - the `OAKD_ref` rigid joint moved up 6 mm;
  - both arm sketches stretched. Each arm's front edge was extended along its original line, so the nose-down stop on the driven side is unchanged.
- **`Ref_USBplug`** now models the measured plug (`EnvPlugCollar/Body/Boot`).
- **Cable guide on the idler arm:**
  - `CableSpine` thickens the arm outboard above the horn.
  - `CableArcSk`/`CableArc`, `CableDropSk`/`CableDrop` and `CableInletFlare` cut a groove open to the front: 5.4 mm wide, an R9 bend, and an exit 11.6 mm from the tilt axis. The 4.4 mm snap mouth is a pair of 45° ridges with a 45° lead-in, so nothing in the groove overhangs when the yoke prints on its back face.
  - Rounds: `SpineOuterR` (R2), `SpineTopR` and `SpineFrontBotR` (R1.2), `SpineFrontInR` and `SpineArmJoinR` (R1.5), `CableExitR` and `FlareR1/2` (R0.8). The exit's outer edge stays sharp: only 0.4 mm of flat face is left there between the groove and the R2 outer round.
  - The old tie slots (`TieSlotArm1/2`, `TieChannelInner`) were deleted.

Checks:
- Interference: only the three declared pairs.
- Tilt sweep at 2.5° steps: no overlaps. The plug clears the strap and pan head by 2.5 mm, yoke to strap is 0.40 mm, and the bus plugs clear by 1.36 mm.
- 3MF: the Yoke is still 38.5 mm tall on its back face, and the other heights are unchanged.

Not checked on real parts: the plug size and the 5 mm cable diameter are photo estimates.


## Status: v3 from the second print (2026-12-17)

The second print assembled much better, and the 0.1 mm friction fits fixed the servo wobble. Two problems remained:
- **PanHub bottom.** The 0.6 mm horn recess printed as a sagging bridge. `HubHornRecess` and its chamfer are deleted, and `HubFlatBottom` cuts the hub flat at Z 53.1, the horn's top. The bearing centres the hub; the hub is now 15.2 mm tall.
- **Cap screws were hard to start**, likely from misalignment. The tapered pins (`CapKeyPin1/2`, `CapKeyHole1/2`) are gone.
  - Each base screw pilot now runs up through a 1 mm Ø5 spigot (`CapSpigot*`, 0.4 chamfer) that drops into a Ø5.2 × 1.1 socket under the cap's screw hole (`CapSocket*`, 0.4 lead-in).
  - The 4-hole pattern only fits one way.
  - The cap counterbores are 0.8 deep, which leaves a 1.2 mm floor over the sockets.

Checks:
- Interference: only the three declared pairs.
- Pan sweep ±160°: no overlaps.
- 3MF: Base 57.0 mm and PanHub 15.2 mm tall, all on Z 0.

Not yet tried on the real parts: the right-angle USB routing and powered servo runs.

Exporting v3: print faces aren't saved in the `.sc`. Before exporting, drive pan and tilt to 0, then set each with `body.print_face`: Base (−5,20,−4), BearingCap (0,24,52), PanHub (0,−12,53.1), PanHead (10,10,67), TiltStrap (0,−16.5,122), Yoke (−22,22,170). Expected 3MF heights: Base 57.0, BearingCap 13.9, PanHub 15.2, PanHead 36.05, TiltStrap 33, Yoke 38.5. (The 2026-12-16 list further down is for v1.)

## Status: critique 3 applied (2026-12-17)

What changed:
- **A1, head-to-hub screws.** The M2 screws at 0° and 180° sat half under the tilt pocket's ±X walls and fillets, so no head or driver could reach them. All four now sit at 60°, 120°, 240° and 300° (r 11.85), with a clear Ø4.2 path straight up. The key notch and bridge moved from 225° to 180°.
- **B1, lips.** The driven lip is 1.0 mm tall (inner face Y 17.7, 0.7 mm off the case). The idler lip is its own revolve (`IdlerLipSk`/`IdlerLip`), 45° to 175°, so it clears the bus plugs at nose-down. `HornLipCh` was redone at the end of the timeline.
- **B2, hub orientation.** `CapIndexMark` is a 6 × 1 × 0.4 mm groove on the cap top at −X. In the doc, step 2 says how to fit the horn and step 4 points the hub's notch at the mark.
- **B3, bearing order.** The doc's claim that the head stops the bearing walking up was wrong. Step 3 now presses the bearing onto the hub first, then the pair into the cap.
- **B4, base columns.** `ScrewFL/FR/BL/BR` (v1's servo seats) were deleted, so the four columns are solid. `EdgeConvexBase_0p8` and `EdgeBedBase_0p5` lost their picks on those holes and were re-picked.
- **B5, driven counterbores.** These are now really 2.5 mm deep (floor Y 22.2, was 21.2).
- **Smaller fixes:**
  - −Y holder counterbores are 4.5 deep;
  - idler counterbores are Ø5.8;
  - the cap's rear counterbores are Ø6.2;
  - the strap key tab and notch are 0.5 mm narrower;
  - the hub key ring is cut through at each screw (`HubRingSplit1-4`);
  - the tie channel is 1.4 deep;
  - the cap pin holes are Ø2.6.
- **Not done:**
  - optional snap hooks for the outer race;
  - R0.8 rounds on the tie slots.
  - The print-quality items (lip overhang, horn-recess bridge) are now checklist items in the doc.

Checks:
- Interference: only the three declared pairs.
- Tilt sweep at 2° steps: no overlaps. Yoke to strap is 0.40 mm; the bus plugs clear by 1.36 mm (was 0.57).
- Loose-fit rebuild: clean.
- 3MF: 6 parts on Z 0, heights unchanged.

## Status: v2 from the first print's assembly notes (2026-12-17)

Brian printed v1 and assembled it. His notes, and what changed (details in the design doc):
- **Everything keyed:**
  - hub to head: C-ring and groove with one bridge;
  - cap to base: two tapered pins;
  - strap to head: a tab under the +X leg and a notch in the wall;
  - yoke to horns: 170° lips that land on the horns;
  - hub to horn: a 0.6 mm recess.
- **Only servo-kit hardware** (plus the bearing and the ¼-20):
  - The race clamp, race retainer, dowel, shims and M3×18s are gone.
  - The hub screws to the horn with M3×6 through a 3.5 mm floor, driven from above before the head goes on.
  - The head screws to the hub with 4 × M2×6 self-tappers.
  - Every counterbore is sized for ×6 screws.
- **Friction fits at 0.1 mm per side** (the bearing-in-cap clearance):
  - `fitL` and `fitW` are 0.1, and the tilt pocket sketch was moved in 0.3 mm.
  - `hubD` 30.0 for the hub in the bearing; v1's hub was 29.9 and loose.
- **Pan servo:** no screws, since the cap traps it. There's a Ø16 push hole in the base plate.
- **Cable windows:** 5 mm taller (`CableWindowsTall`).
- **Yoke:** a back window split by the ¼-20 bar, for heat-sink air and for supports to reach the bed under the front band. Both arms have 2.5 mm counterbores; v1 had a counterbore on one side only, so the kit screws didn't fit on the other.
- **Yoke tie slots moved** (after a look at the v2 yoke): the horn disc covered the old slots beside the horn. They're filled, and two new slots sit higher on the idler arm, 17.5–22 mm from the tilt axis, with a 1.2 mm channel on the inner face. The idler lip is whole.
- **8 printed parts became 6:** Base, BearingCap, PanHub, PanHead, TiltStrap, Yoke.

Checks on v2:
- Full interference: only the three declared pairs (strap ribs/servo, bus plugs/servo, OAK-D/yoke).
- Pan sweep: the lug stops on the tooth at ±160°; hub to base 0.5 mm.
- Tilt sweep: no overlaps from −92° to 46.5°. The idler lip was cut to 0.8 mm after it touched the strap's −Y face; it now clears by 0.4 mm. The bus plugs clear by 0.57 mm.
- Loose-fit rebuild (fitL/fitW 0.6, bearingBore 42.4, lipGap 0.8, hubD 29.7): clean.
- The 3MF has 6 parts, all on Z 0.

Not done:
- **`red_crash_pan_tilt_cables.sc` is still v1.** Regenerate it with `tools/make_cables.py` before using it.
- **The 4 tilt-holder side screws** are kept as optional.
- **Pan joint drift:** the pan joint was found at −29.7° partway through the edit, and world-coordinate features made in that state landed turned. They were re-placed in local coordinates. Always check that pan and tilt are at 0 before adding features in PanHeadAsm or YokeAsm.

## Status before v2: review 2 done, fillets cleaned up, exports fresh

**A1 (race clamp), done 2026-12-16:**
- The clamp ring is now 4 mm thick (Z 55–59, was Z 57–59), so the lug joins its full thickness and hangs 2.5 mm below it.
- The screws are M2×8 pan heads, the holes go through 4 mm, and the pilots in the hub are unchanged.
- `HubHeadRelief1-3`: Ø4.6 reliefs in the hub at each screw, Z 52.9–55.3, so the heads sit flat (0.3 mm clearance).
- The tooth's inner step (`PanStopToothInner`) is cut down to 2.4 mm tall (Z 52–54.4) to clear the thicker ring.
- I took the three R0.8 head-side hole fillets out of `EdgeConvexRaceClamp_0p8`; they left a pan head almost nothing to sit on.
- `LugOverhangCh`: a 45° revolved cut on the lug's outer top edge (C1, the print overhang).
- Checked:
  - full interference: clean;
  - the pan sweep still stops at ±160.0°, lug on tooth;
  - the M2 heads clear the tooth's inner step by 0.6 mm.
- **Not done:**
  - **The R1 lug-root fillet.** It can't be built at any size, because the tangent chain runs into a face that narrows to a point where the edge pass's lug-top R0.5 fillet meets the ring.
  - **Moving the screws to r 12.8 (0.6 mm wall to the bore).** I didn't do it, because it would bring the heads within 0.2 mm of the tooth. The holes are open into the bore instead.
  - **4 mm radial overlap at the stop.** I didn't widen it either. Nominal contact is now about 16 mm², which is fine in compression; the weak point was the ring, not the faces.

**A2 (bearing outer race), done:**
- `RaceRetainer` (BaseAsm): a 1.5 mm ring, r 19.6–26, Z 65.9–67.4, held on the cap with 3 × M2×6 countersunk (Ø2.2 holes with 90° seats; `RetainerPilot1-3` Ø1.6 in the cap). `CapRing` is 10.9 tall (cap top Z 65.9), so the ring presses the outer race down 0.1 mm.
- `HeadRetainerRelief`: a 1 mm groove (r 18.9–27.5) in the pan head's underside for the ring to turn in, closed on the outside by `HeadGrooveRim` (see the groove fix below).
- The review's own fix (lower the stack and add a top lip) doesn't work: the cap already has a lower lip, so a top lip would trap the bearing.
- Checked: interference clean (RaceRetainer/Ref_Bearing6806 declared as the 0.1 mm clamp); pan sweep ±160, PanHead to retainer ≥ 0.60 mm.

**B2 (pan head orientation), done:** `HubDowelHole` and `HeadDowelHole`, Ø3.1 × 3.1 deep at (−12.4, 0), for a Ø3×5 dowel.

**B3 (idler boss), partly done:** the boss is R10.2 (the sketch keeps its tangent lines and the 45° print edge). The clearance to the bus plugs at the +46.5° stop is now **1.36 mm** (was 0.51), not the 1.5 the review wanted: R10.0 would leave a 1.28 mm wall at the hole, and a steeper back edge would break the 45° rule. I also took the R0.8 idler-horn hole fillets out of `EdgeConvexYoke_0p8`; they broke after the boss change and were wrong under the M3 heads anyway.

**B1 (strap preload), done:**
- The cap ribs are 0.05 mm (`CapRibM/C/P` height 0.95).
- The flange holes are vertical slots 2.2 × 3.0 (`LapHole*` moved up 0.4 mm plus `LapHole*Lo` and `LapHole*Slot`).
- `FlangeReliefPos/Neg`: 0.15 mm cut on the flange inside faces (to X ±18.95). It's a separate cut at the end of the timeline, because shrinking the `StrapLapPos/Neg` boxes broke a pick in `EdgeConvexTiltStrap_0p8`.
- The legs' 0.15 mm side ribs are unchanged.

**B4 (camera roll), done:** `SleeveRib_P/N_147/153`: two ribs per sleeve side, inner face Y ±24.65, so 0.2 mm off the detailed mesh's widest point. The doc adds a nylon washer and the thread-depth check.

**B5 (driven-side counterbores), done:** `TiltHornDCb1-4` are 1 mm deep; the screws are M3×8.

**B6, B7:** doc only. Holder screws M2×6 (+Y) and M2×8 (−Y); pan-horn screws M3×18. No access holes were added for the pan-horn screws.

**Doc:** `docs/pan-tilt-design.md` has all of the above, the C3 assembly order (take out the driven horn's centre screw before fitting the yoke) and the C9 number corrections.

**Checks after B1–B5 (2026-12-16):**
- full interference: clean, with RaceRetainer/Ref_Bearing6806, Ref_OAKD/Yoke, Ref_BusPlugs/servo and TiltStrap/servo declared;
- tilt sweep −92..46.5: yoke to plugs 1.36 mm, USB plug to strap 0.89 mm, yoke to strap 1.20 mm; the stop block is the only contact;
- pan sweep: not re-run after B1–B5, which changed nothing that faces the base (it was re-run after A2);
- the loose-fit rebuild: no failing features.

**Camera follows the joints:** the `oakd` mesh occurrence (`OAKD_ref:1`) is rigid-grouped to `YokeAsm:1`, so it tilts and pans with the yoke.

**Cable routing:** `../red_crash_pan_tilt_cables.sc` is a copy of the design with rough cables added by `../tools/make_cables.py`, which writes the batch JSON. The render is in `images/cables_front.png`.
- Each piece is built in the component it is tied to:
  - USB from the camera plug to the idler-arm ties is in YokeAsm (it follows tilt and pan);
  - the tilt service loop and the tilt-servo bus lead are in PanHeadAsm (they follow pan);
  - the pan service loop down to the base ties is in BaseAsm (static).
- The two service loops are drawn at rest pose and can't flex, so they come apart from their ends as the joints move.
- The pan servo's own lead isn't drawn.
- Keep the main `.sc` free of cables, so the print export doesn't pick them up.

**Fillet cleanup, done 2026-12-16:**
- Deleted the small outside-round tiers from the edge pass: `EdgeConvex{Base,PanHead,TiltStrap}_0p5/_0p3`, `EdgeConvex{PanHub,RaceClamp,Yoke}_0p5` (9 features, 70 faces). Nothing else broke. The joins (R2/R1/R0.5), the R0.8 outside rounds and the bed chamfers stay.
- `LugRootR`: an R0.45 fillet at the pan stop lug's root, now possible because the lug-top R0.5 is gone. R1 is impossible: a neighbouring face caps it at 0.499.
- `tools/edgepass.py` is retired: don't re-run it. A new fillet should be its own named feature, placed right after the feature it rounds.
- Checked: interference clean; the pan stop still lands lug-on-tooth at ±160 (head to retainer 0.60 mm); the tilt sweep numbers are unchanged; the loose-fit rebuild is clean.

**PanHead groove fix, 2026-12-17:** the slicer flagged floating regions on PanHead. The A2 retainer groove (r 18.9–27.5) is wider than the plate (X ±18.8), so it broke out of the sides and +Y edge and its ceiling hung 1 mm above the bed with nothing on the outside. `HeadGrooveRim` (revolved U profile) adds a 2 mm rim at r 27.5–29.5, Z 67–69, so the ceiling is one closed 1253.6 mm² annulus, a bridge anchored on both sides. The rim is 1.1 mm above the cap top. Checked: interference clean, pan and tilt sweeps unchanged, loose-fit rebuild clean, cables clear. Exports redone.

**Exports, redone 2026-12-16** after the cleanup: `red_crash_pan_tilt_print.3mf` (8 parts, RaceRetainer added, each laid on its print face; checked that every part sits at Z 0 in the doc's print orientation), `red_crash_pan_tilt_assembly.step`, `docs/images/pan-tilt-iso.png` and `pan-tilt-tilted.png`. Print faces aren't saved in the `.sc`; set them with `body.print_face` before exporting (points: Base (−5,20,−4), BearingCap (0,24,52), PanHub (0,14,67), RaceClamp (0,−14,59), RaceRetainer (22.5,5,65.9), PanHead (10,10,67), TiltStrap (0,−16.5,122), Yoke (−22,15,170)).

Nothing from review 2 is left open except B3's 1.5 mm target (1.36 mm reached) and the access holes over the pan-horn screws (not added).

**Next idea:** SolidCraft has `route.body` (a cable swept along a route between placed parts, rebuilt as the joints move). It could replace the static cables in `red_crash_pan_tilt_cables.sc`.

After any change, rerun the following:
- full `inspect.interference` (declared pairs: RaceRetainer/Ref_Bearing6806, Ref_OAKD/Yoke, Ref_BusPlugs/servo, TiltStrap/servo crush ribs; in the cables file also the cable-to-cable joints and Cable_USB_yoke/Ref_USBplug, plus a 7 mm³ bundle touch between the two pan loops);
- `joint.sweep` on both joints (widen the limits first, then restore them to tilt −92..46.5 and pan ±160);
- the loose-fit rebuild: fitL 0.7, fitW 0.6, bearingBore 42.4, lipGap 0.8 in one `coalesce_parameters` dry run;
- re-export the 3MF, the STEP file and the two renders in `docs/images/`;
- re-run `tools/make_cables.py` into `red_crash_pan_tilt_cables.sc` if the parts the cables pass have moved.

## Tools

- **`../tools/edgepass.py`:** the script that rounded the edges. Retired (slow, and its point picks break when geometry moves); kept for reference.
  - It sorts every remaining sharp edge into concave, convex or on the bed, then tries the larger fillet or chamfer sizes before smaller ones in headless dry runs.
  - The exclusion boxes (`EXCL`, `EXCL_CONVEX`) are in world coordinates and must be updated when the geometry moves.
  - Its `D` path points at an old scratch folder; change it before running.

## SolidCraft notes

- The PanHeadAsm and YokeAsm local Z is world Z − 13.9. Feature definitions and fillet picks are stored in local coordinates.
- Assembly occurrences: BaseAsm:1 = 96, PanHeadAsm:1 = 98, YokeAsm:1 = 100. `joint.sweep` uses occurrences [98, 100] for tilt and [96, 98] for pan.
- `joint.find_limits` runs out of budget on this design; use `joint.sweep` instead.
- The `oakd` mesh occurrence is rigid-grouped to `YokeAsm:1` (joint 393), so it follows both joints.
- The SolidCraft MCP server can only open files in its own temp folder: copy the `.sc` file in, work on it, and copy it back.
- Creation commands (`solid.cylinder` base, sketch planes) take world coordinates even when a component is active. `timeline.edit` takes the stored local ones (world Z − 13.9 in PanHeadAsm and YokeAsm).
- An already-open tab doesn't reload when the file under it changes, and `doc.open` on it just switches to it. Use `document.list`, `document.activate`, then `file.revert_saved`. A batch's `document` argument picks a tab by name, so a stale tab with the same name gets the commands.
- `timeline.edit` takes `{feature, set: {...}}`; a centred box is edited through `center`, not `corner`.
