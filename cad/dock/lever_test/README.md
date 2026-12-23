# Lever clamp test pieces

Two versions. Test piece 2 (below) is current; test piece 1 is kept for reference.

## Test piece 1

A short piece of dock with a pivoting jaw printed in place (no spring, no screw), and five test strips that stand in for the puck's edge. The goal is to find out whether a lever clamp in PLA can replace the thumbscrew and tapered rails, which jam.

Design: `lever_clamp_test.sc`. Print files: `lever_test_dock_and_jaw` (one print, jaw already on its pin) and `lever_test_strips` (five strips).

![section](lever_test_section.png)

Cross-section, looking from the end: the strip (green) between the flexible wall (left) and the jaw (brown, right) with its lever hanging down.

## How it works

- **The jaw** swings on a round 5 mm pin that runs along the piece, printed in place in a round 5.7 mm hole (0.35 mm clearance all round). The pin's underside and the top of the hole each print over the 0.35 mm gap, resting on the part below as they sag. Its rounded lip presses down and in on the strip's 45° bevel, which pushes the strip against the fixed lip on the other side.
- **Over-center lock.** As you close it, the lip pushes hardest when it lines up with the pin (dead center). It then goes 12° past that and the lever bottoms out against the dock. Once past center, pressure on the lip holds the lever more firmly shut instead of pushing it open.
- **The spring** is the 2.5 mm wall with the fixed lip, freestanding between two slots 18 mm deep, with fully rounded bottoms so the bend doesn't start a crack. It bends outward a few tenths of a millimeter, which supplies the clamp pressure. The outer slot is 1 mm, so the wall can't be bent far enough to break.

## Printing

- PLA, 0.2 mm layers, **no supports, no brim** (a brim would glue the lever to the dock).
- Dock and jaw print upright, as exported: the lever stands on the bed beside the dock. Strips print flat, with the rib up.
- After printing, work the lever back and forth gently until it swings freely. If it is fused, a thin blade in the 0.4 mm gaps beside the lever usually frees it.
- Expected overhangs: the underside of the lip's rounded tip (about 1.3 mm), and the pin's underside and the top of the jaw's hole, which print over the 0.35 mm gap.

## Testing

1. Open the lever: pull its bottom end away from the dock.
2. Slide a strip in from either end, bevels down into the lips and rib up.
3. Close the lever: push its bottom end toward the dock until it clicks and stops.
4. Try every strip. The notches in the rib count 1 to 5:

| Strip | Extra width | Expected |
|---|---|---|
| 1 | 0 | Loose, or barely snug. |
| 2 | +0.15 mm | Snug with a light click. |
| 3 | +0.30 mm | Firm click and holds tight (the design target). |
| 4 | +0.45 mm | Stiffer click. |
| 5 | +0.60 mm | Stiffest, likely too hard to close. |

Expected values assume the pin takes up its full 0.35 mm clearance; your printer will shift these by a strip or so either way.

## What to tell me

- Did the jaw come off the printer moving freely?
- Which strip gives a clear click, holds with no rattle, and still opens by hand without straining?
- Does a closed lever stay shut when you shake or tap the piece?
- Any whitening or cracks at the bottom of the flexible wall after a dozen cycles on the tight strips?

That tells me how much interference to build into the full dock and puck.

## Main numbers

- Piece: 29 mm long, 47.8 mm wide, 34.8 mm tall. Jaw 20.2 mm wide.
- Strip: 7 mm plate (like the puck), 45° × 3 mm bevels, 30 mm wide plus the extra width on the jaw side.
- Pivot 10 mm from the contact point along the bevel's normal; lip tip radius 1.5 mm; 12° past center at the stop.
- Lip interference at dead center with strip 1, before pin clearance: 0.5 mm (each strip adds 0.106). The press eases by 0.2 mm from dead center to the stop.
- Checks: no overlap between the jaw and the dock at 0, 6, 12, 18, 24, 36, 48 and 60° of opening. With the widest strip, the jaw touches it only at the lip, and the strip clears it from 36° open. No other overhangs.

---

# Test piece 2

Changes after testing piece 1 (all five strips worked; the +0.45 mm strip felt best):

- **The lip now closes from above.** On piece 1 the lip swung up from below and dragged the strip up with it, so you had to hold the strip down. Now the lip comes down onto the bevel and slides down it, so friction pushes the strip into its seat.
- **The lever points up.** Closed, it stands up and out at about 55°, so you can grab its end. Push it toward the dock to close; pull it out and down to open. Fully open, it hangs straight down.
- **End walls** locate the puck lengthwise: 0.15 mm clearance at each end, with a 0.9 mm lead-in at the top.
- **Load from above instead of sliding in from the end.** Open the lever (90° is enough). Set the strip down about 2 mm toward the lever side, slide it sideways under the fixed lip, then close. To remove it, open the lever, slide the strip 2 mm toward the lever and lift it out. The fixed lip itself is unchanged: a 45° lip lets the strip slide in sideways under it, so it doesn't need extra room. The room is needed on the lever side, which is why the pin moved out (see the numbers below).

Design: `lever_clamp_test2.sc`. Print files: `lever_test2_dock_and_jaw` (one print, jaw already on its pin) and `lever_test2_strips` (three strips).

![as printed](lever_test2_section_as_printed.png)

As printed (cut through the middle, looking from the end): the jaw is fully open, its lever standing on the bed beside the dock and its arm pointing up. Behind the cut you can see an end wall with its lead-in and the stop pad.

![closed](lever_test2_section_closed.png)

Closed on the widest strip (green): the lip presses down and in on the bevel, and the arm rests on the stop pads on top of the end walls.

## How it works (changes from piece 1)

- The over-center lock and the spring wall work the same as on piece 1. The jaw goes 10° past center, and the press eases by 0.2 mm, the same as before.
- **Stop:** the arm lands on pads on top of the two end walls, outside the strip's length, so the strip never touches them.
- **Print-in-place:** the jaw prints fully open, so the lever stands on the bed (no supports, and nothing floating over a gap). The pin and the jaw's hole are the same as on piece 1: a round 5 mm pin in a round 5.7 mm hole. Flanks at 45° join the hub to the lever.

## Printing

- PLA, 0.2 mm layers, **no supports, no brim**. Print it as exported: dock upright, lever on the bed.
- Free the jaw by swinging the lever up gently. If it's stuck, run a thin blade through the 0.4 mm gaps at the lever's ends and the 0.5 mm gap beside its foot.
- Expected overhangs: the pin's underside and the top of the jaw's hole (they print over the 0.35 mm gap), plus the 0.6 mm chamfer at the lever's foot. There are no other overhangs.

## Testing

1. Open the lever all the way (it hangs down).
2. Load a strip as described above, bevels down and rib up, between the end walls.
3. Close: push the lever up toward the dock until it clicks onto the stop. **Don't hold the strip down.** That's the point of this test.
4. Try each strip. Count the notches in the rib:

| Strip | Extra width | Lip interference before pin slack (at dead center / at stop) | Expected |
|---|---|---|---|
| 1 | +0.30 mm | 0.71 / 0.51 mm | Snug |
| 2 | +0.45 mm | 0.82 / 0.62 mm | Same geometry as piece 1's best strip |
| 3 | +0.60 mm | 0.92 / 0.72 mm | Stiffest |

The lever ratio is a bit lower than on piece 1 (pivot 13 mm from the lip, lever 33 mm, compared with 9 and 29). Expect about 25 to 30% more push to close the same strip.

## What to tell me

- Does the strip stay down when you close without holding it?
- Is the lever easy to grab and push closed, and to pull open? Is it too long?
- Does loading work: set it down, slide it under the lip, close? And does it come out the same way?
- Does the strip have any play lengthwise between the end walls?
- Which strip is best? Does a closed lever stay shut when you shake or tap it?
- Any whitening at the bottom of the spring wall?

## Main numbers

- Piece: 42.1 mm long (29 mm strip between end walls), about 50 mm wide, 47.7 mm tall as printed.
- Pivot 13 mm from the lip center along the bevel's normal, 18.8 mm above the deck. Lip radius 1.5 mm. 10° past center at the stop.
- Lever 33 mm from the pin. Closed, its tip is about 36 mm above the top of the strip. It has to reach the bed in the print pose, so its length is set by the pin's height above the bed. A shorter dock gives a shorter lever.
- Checks in CAD:
  - The jaw never touches the dock or the end walls, at 0, 1, 3, 6, 10, 15, 20, 30, 45, 60, 90, 120° or fully open (145°).
  - With the widest strip, the jaw touches it only at the lip, and clears it from 20° open.
  - A 2D motion search finds a loading path for the widest strip with the jaw open 90° or more: 2 mm sideways and straight up, no tilt.
- Not parametric: the profiles were computed outside SolidCraft and entered as coordinates.

---

# Test piece 3

Piece 2's standing lever worked, but it's too easy to knock open. Keep that design in mind for quick-release attachments. For the camera mount we're going back to **piece 1** (lever hanging down) with one change: the ears beside the lever's ends are cut away so you can get your fingers on the lever.

- Outward of the stop wall, the ears are removed from the bed up 7.5 mm. Above that, the cut-out's underside rises outward at 45° (prints without supports) to the ear's outer edge, 15.5 mm above the bed and about 11 mm below the pin, so a solid web carries the pin. (The first try cleared 15 mm and ran the 45° up to 3.8 mm below the pin; that left too thin a neck to the hinge, so the 45° moved halfway down.)
- Under the middle of the lever there's about 10 mm of finger room above the bed.
- Everything else is exactly piece 1: jaw, pin, spring wall, stop. Use piece 1's strips (`lever_test_strips`); strip 4 (+0.45 mm) was best.

Design: `lever_clamp_test3.sc`. Print file: `lever_test3_dock_and_jaw` (print it the same way as piece 1).

![end view](lever_test3_end_view.png)

End view: the lever (left) hangs to the bed with the ear cut back beside it.

Checks: the dock lost 730.4 mm³, matching the hand calculation (about 732). The jaw still doesn't touch the dock. No new overhangs.
