# Turntable CAD brief

Paths are relative to the repo root. Run from a fresh `git pull`; commit only cad/turntable/.

Design a printable servo turntable for scanning soda-can labels, in SolidCraft (the mcp__solidcraft__* tools; they're deferred, so load them with ToolSearch). The user has the SolidCraft WINDOW OPEN to watch, so drive it; no headless session. First run `skill_reference {"skill":"solidcraft-modeling"}` and its SKILL.md, plus `skill_reference {"skill":"solidcraft-checking","file":"reference/check-loop.md"}`. Follow them and the server instructions: name every feature, write the checks with expected numbers before building, and verify with measurements.

## Purpose
A can (standard 12 oz: body Ø66 mm, height 122 mm; its base has a standing ring of about Ø50 mm with a domed centre) stands on a platter turned by one STS3215 servo (ID 13 on the pan-tilt's nerd-servo-buddy bus). Software (detector/label_capture.py) steps it 5° at a time over ~350° while the OAK-D photographs it, then unwraps the label. The can must sit centred on the rotation axis and not wobble or slide.

## Borrow from the pan-tilt (read docs/pan-tilt-design.md and cad/pan-tilt/red_crash_pan_tilt.sc)
Reuse the proven pan-stage design elements, copying or adapting features (don't modify the pan-tilt file):
- the STS3215 standing upright in a friction-fit pocket (0.1 mm per side fit, `fitL`/`fitW`-style parameters), horn up, with a finger push-out hole underneath
- a 6806ZZ bearing (30 x 42 x 7 mm) in a cap screwed to the base (M3 servo-kit screws into pilots, located by spigots/sockets so it goes on one way only)
- a hub screwed to the servo horn (4 x M3 on the 14 mm horn bolt circle) and friction-fit in the bearing's inner race, so the bearing takes the load and the servo only turns it
- the servo bus cable exits through a side window

## New parts
1. **Base:** low and wide for stability: about Ø160-180 mm footprint, or a rounded triangle/square of similar size. Overall height as low as the servo allows. Pockets for 4 rubber bump feet (Ø10-12 x 3 mm). A cable exit with a zip-tie strain-relief point. Style: rounded outside corners R4-R8, fillets R2-R3, R0.3-R1 edge breaks; chamfers only on bed edges.
2. **Platter:** about Ø100-110 mm, bolted or keyed onto the hub (removable; keyed so it goes on one way).
   - A shallow centring recess for the can, Ø66.6 mm, 2-3 mm deep, with a 0.5 mm lead-in chamfer. Optionally a raised centring ring that fits inside the can's standing ring (Ø48-49 mm), if that centres better. Make both diameters parameters.
   - 36 index ticks around the rim (every 10°, a longer tick at 0°), engraved 0.6 mm, for a visual angle check.
   - Flat, matte top. The platter must clear the base and cap by ≥ 1 mm at all angles.
3. Everything prints without supports where possible: report each part's print face and any support needed.

## Checks (report each with numbers)
- Servo pocket fit and the horn/hub/bearing stack heights match the pan-tilt's (pan horn 53.1 mm above the plate top, hub flat on the horn, bearing 59-66 mm): document the equivalent heights here.
- `inspect.interference`: no unintended overlaps between base, cap, hub, platter, servo and bearing models. Platter-to-cap/base clearance ≥ 1 mm.
- The platter axis is concentric with the servo output (hub/horn), and the can recess is concentric with the platter (body_topology cylinder origins).
- Stability: the base footprint vs the centre of mass of can + platter + servo with the can full (~385 g can): the tipping margin with a 5 N side push at the can top.
- Minimum wall ≥ 2 mm (inspect.thickness). The design rebuilds after changing the fit and recess parameters (check_parameters).

## Outputs
- A new design file: cad/turntable/can_turntable.sc. STL per part and a 3MF with the parts on their print faces in cad/turntable/. Screenshots in cad/turntable/images/.
- cad/turntable/README.md: parts, hardware (STS3215, 6806ZZ, M3/M2 servo-kit screws, rubber feet), print settings and orientation, fit parameters to tune, and the check results. Note that the servo must be set to ID 13 before use, and that the label tool's turntable mode is `label_capture.py record NAME`, then `s`.
- Keep cad/turntable/STATUS.md (newest first), updated at each milestone and at least every ~15 minutes.
- Commit and push to main when done (git pull --rebase if rejected). No Co-Authored-By or attribution lines. Leave scratch files untracked.
- Don't touch the camera, servos, ~/can_data, detector/ code, or cad/dock and cad/layout.

Final message: the parts, the check table, the hardware list, and anything the user must verify on the real print.
