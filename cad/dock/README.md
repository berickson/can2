# Camera dock, puck and desk stand

The pan-tilt head moves between the robot and the desk without tools apart from one M4 thumbscrew.
Design: `red_crash_dock.sc`. Print files: one STL and one 3MF per part.

## Parts

- **Puck** (`red_crash_puck`): the pan-tilt Base with its plate thickened 4 -> 7 mm downward, so head heights are unchanged.
  The old M3 mount holes are filled. It has a pin hole at (24, -17), a pin slot at (-31, 18), the thumbscrew hole at (18, 0) and a rear-right cable notch.
  Prints plate-down.
- **Dock** (`red_crash_dock`): goes on the goBILDA tower channel. A spigot fits into the channel, held by 3 side M4 screws that thread into 3.5 mm pilot holes.
  On top: a flat seat for the puck, 2 sockets for the locating pins, and an M4 nut slot loaded from the front for the thumbscrew.
  **Prints upside down (top face on the bed) with no support.** In that orientation the channel-wall slots open upward, and what's left is short bridges: the 7 mm nut slot, the socket floors, the tie tunnels and the side screw holes. The top edges are 45° chamfers, not rounds, so nothing overhangs at the bed.
- **Locating pins** (`red_crash_dock_pin_a.stl` Ø6, `red_crash_dock_pin_b.stl` Ø5, both in `red_crash_dock_pins.3mf`): separate tapered pins, printed standing up, glued into the dock's sockets with CA (socket clearance 0.1 mm per side, 6 mm deep). They stand 5 mm proud, as the integral pins did. The two diameters differ so the puck can't seat turned 180°. Metal dowels (6 and 5 mm) also fit but have no taper. In the 3MF both pins sit at the origin, so press Arrange in the slicer.
  A 16 x 9 mm cable passage and zip-tie tunnels route the cables.
- **Desk stand** (`red_crash_stand_column` + `red_crash_stand_foot`): the same dock interface on a column with a foot, at the same head height as on the robot.

## Hardware (metric)

- 1 x M4 thumbscrew + M4 nut (puck to dock)
- 3 x M4 screws (dock to channel, into the printed pilots)
- CA glue for the two pins

## Checks (all passed)

- Interference: 0 overlaps between puck, dock, channel and stand. The puck clears the pan cap and the pan servo.
- Rebuilds after changing parameters (fit 0.25, head base 200, pin clearance 0.15).

## Changes

- 2026-12-20: the dock now prints upside down without support. The integral pins and the 0.5 mm pads were removed, and the cap is 0.5 mm taller, so the puck sits at the same height. Pin sockets and separate pins were added, and the top rounds became chamfers.

## Images

- `images/dock_top_print_face.png`: the dock with its glued-in pins (grey)

- `images/robot_head_on_dock.png`: the pan-tilt on the dock on the tower channel
- `images/dock_on_channel.png`
- `images/puck_underside.png`
