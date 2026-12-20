# Turntable status (newest first)

## 2026-12-20: minor ticks every 5°

- The minor ticks were every 10°, so the 45° marks fell between two ticks. They are now every 5° (72 top ticks and 72 side grooves), so each 45° mark falls on a tick, 9 steps apart. Each tick also matches one 5° scan stop. No overlaps. Platter STL, 3MF, .sc and pictures re-exported.

## 2026-12-20: zero pointer and side ticks

- Base: the floor index line is replaced by a zero pointer at −X: 8 x 10 mm post up to the platter top, rib to the cradle, pointed nose 1.5 mm from the platter edge, engraved line on its top and outer face. Follows platD (checked at Ø115).
- Platter: every tick runs out over the rim and down the side as a 0.6 mm groove (0.8 / 1.2 / 2.0 mm wide for minor / 45° / 0°).
- No overlaps; platter to base now 1.5 mm (the nose). Base STL, platter STL, 3MF, .sc and pictures re-exported.

## 2026-12-20: 45° marks and labels

- Platter: larger ticks every 45° (8.5 x 1.2 mm), the 0° tick widened to 2 mm, and engraved labels 0-315 (5 mm, Liberation Sans) increasing clockwise seen from above. The tick and label positions follow platD (checked at Ø115). No overlaps. Platter STL, 3MF, .sc and pictures re-exported.

## 2026-12-20: platter screws recessed

- platT 6 → 7 mm, so the M2 counterbores in the centring boss are 2.9 mm deep (floor still 2.0 mm over the key groove). Heads up to 2.9 mm sit below the boss top (74.0) and the rim (74.5); a flat object on the platter never touches them. Ref_Can moved up 1 mm onto the new recess floor (72.0).
- Re-checked: no overlaps, platter 1.5 mm over the bearing, 1.6 over the cap. Platter STL, 3MF, .sc and pictures re-exported.

## 2026-12-20: done

- Print faces set on all four parts; no overhang past 45° except short bridges (foot pockets, tie channel, cap sockets, platter key groove). Exported the STLs and 3MF laid on their print faces, plus screenshots. README written with the check table.
- Open: stability fails the 5 N test (tips at 2.4 N). The can's standing-ring size behind the centring boss is an estimate to check on a real can.

## 2026-12-20: parts built, checks run

- Built in a new SolidCraft tab (`can_turntable`): Base, BearingCap, Hub, Platter, with Ref_Servo (the pan-tilt's STS3215 model, exported as STEP), Ref_Bearing6806 and Ref_Can (approximate 12 oz profile).
- Every feature was checked against a hand-computed volume change. No overlaps (7 pairs checked). Platter clears the bearing by 1.5 mm and the cap by 1.6. Pocket 0.1 mm per side. Everything is concentric to 1e-14 mm.
- Rebuilds with fitL/fitW 0.3, recessD 68, recessDepth 3, ringD 49.5, ringH 2.5, keyGap 0.1, bearingBore 42.4, hubD 29.8: no failing features.
- Stability: tips at a 2.4 N push at the can top (full can, about 687 g in all). A 5 N push needs about 750 g of ballast. The can itself tips out at about 0.8 N.
- Next: screenshots, print faces, STL/3MF export, README.

## 2026-12-20: started

- Read the brief, docs/pan-tilt-design.md and the pan stage in red_crash_pan_tilt.sc (pocket, columns, pads, windows, cap, hub, bearing; read only).
- Plan: world Z 0 = floor top (the pan-tilt's plate top). The servo stands on 4 pads at Z 18.5 with its rim, like the pan servo; the 15 mm under it is for the bus plugs, which leave through the side windows. Horn 53.1, hub bottom 53.1, bearing 59-66, cap top 65.9, platter 67.5-73.5.
- Base: 170 x 170 rounded square, 4 mm floor, the pan cradle in the middle. Platter Ø105 keyed and screwed to the hub like the pan head. The pan stop lug and tooth are dropped: nothing on the platter has a cable.
