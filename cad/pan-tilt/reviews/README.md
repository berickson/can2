# Pan-tilt design reviews and status

The pan-tilt is designed in `../red_crash_pan_tilt.sc` (SolidCraft) and described in `../../../docs/pan-tilt-design.md`.

## Reviews

- **`review-1.md`:** the first critique, which benchmarked the design against the SO-101 printed parts. All of its "likely to fail" items, plus B1 (pan shim gap) and B3 (yoke horn joint), were fixed in the commit "Fix the pan-tilt critique findings and round all edges".
- **`review-2.md`:** an independent second review of that fixed design (2026-12-16). Its scripts are in `review-2-scripts/`.
  - They expect the design exported as STLs in world mm at rest pose (tilt 0, pan 0). The STLs aren't committed (they total about 150 MB).
  - To rerun the scripts, re-export each body with `file.export_stl` and fix the hard-coded paths in `common.py`.

## Status: review 2 is not yet acted on

One finding is confirmed independently: **A1, the race-clamp M2 heads hit the hub.**
- The screws are at r 12.4, so a Ø3.5–4 head reaches r 10.4–10.6.
- The PanHub's lower part extends 11 mm from the pan axis, down to Z 54, and the clamp ring is only 2 mm thick (Z 57–59) at the screws.
- The pan joint can't be assembled until this is fixed. See `images/fig_clamp_head.png`.

The other review-2 findings have not been checked yet.

Suggested order of work:
1. **A1, race clamp:**
   - a Ø4.6 relief in the hub at each screw (or move the screws);
   - a 4 mm clamp ring;
   - an R1 fillet at the lug root;
   - a full 4 mm of radial stop overlap.
2. **A2, bearing outer race:**
   - nothing holds it from above (the cap ends at Z 66), and the bore is a 0.1 mm clearance fit;
   - lower the stack about 1.2 mm and add a 1 mm top lip (ID about 38.5), with the bearing inserted from below.
3. **B2:** a Ø3 dowel so the pan head can't go on 90° off.
4. **B3:** idler boss R11 → R10.2, for at least 1.5 mm of clearance to the bus plugs at the +46.8° stop.
5. Then the rest of section B:
   - strap crush-rib preload (slotted flange holes);
   - camera roll (ribs and a washer);
   - yoke driven-side counterbores (1 mm, M3×8);
   - tilt-holder screw length (measure a real servo);
   - pan-horn screws M3×18.
6. Correct the numbers the review lists in `docs/pan-tilt-design.md`.

After any change, rerun the following:
- full `inspect.interference` (declared pairs: Ref_OAKD/Yoke, Ref_BusPlugs/servo, TiltStrap/servo crush ribs);
- `joint.sweep` on both joints (widen the limits first, then restore them to tilt −92..46.5 and pan ±160);
- the loose-fit rebuild: fitL 0.7, fitW 0.6, bearingBore 42.4, lipGap 0.8 in one `coalesce_parameters` dry run;
- re-export the 3MF, the STEP file and the two renders in `docs/images/`.

## Tools

- **`../tools/edgepass.py`:** the script that rounded the edges.
  - It sorts every remaining sharp edge into concave, convex or on the bed, then tries the larger fillet or chamfer sizes before smaller ones in headless dry runs.
  - The exclusion boxes (`EXCL`, `EXCL_CONVEX`) are in world coordinates and must be updated when the geometry moves.
  - Its `D` path points at an old scratch folder; change it before running.

## SolidCraft notes

- The PanHeadAsm and YokeAsm local Z is world Z − 13.9. Feature definitions and fillet picks are stored in local coordinates.
- Assembly occurrences: BaseAsm:1 = 96, PanHeadAsm:1 = 98, YokeAsm:1 = 100. `joint.sweep` uses occurrences [98, 100] for tilt and [96, 98] for pan.
- `joint.find_limits` runs out of budget on this design; use `joint.sweep` instead.
- The `oakd` mesh is at the root, so it does not follow the tilt. Hide it for tilted renders.
