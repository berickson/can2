# Camera dock, puck and desk stand

The pan-tilt head moves between the robot and the desk without tools apart from one M4 thumbscrew.
Design: `red_crash_dock.sc`. Print files: one STL and one 3MF per part.

## Parts

- **Puck** (`red_crash_puck`): the pan-tilt Base with its plate thickened 4 -> 7 mm downward, so head heights are unchanged.
  The old M3 mount holes are filled. It has a pin hole at (24, -17), a pin slot at (-31, 18), the thumbscrew hole at (18, 0) and a rear-right cable notch.
  Prints plate-down.
- **Dock** (`red_crash_dock`): goes on the goBILDA tower channel. A spigot fits into the channel, held by 3 side M4 screws that thread into 3.5 mm pilot holes.
  On top: 3 pads, 2 tapered printed pins (6 and 5 mm, unequal so the puck can't seat turned 180 deg), and an M4 nut slot loaded from the front for the thumbscrew.
  A 16 x 9 mm cable passage and zip-tie tunnels route the cables.
- **Desk stand** (`red_crash_stand_column` + `red_crash_stand_foot`): the same dock interface on a column with a foot, at the same head height as on the robot.

## Hardware (metric)

- 1 x M4 thumbscrew + M4 nut (puck to dock)
- 3 x M4 screws (dock to channel, into the printed pilots)

## Checks (all passed)

- Interference: 0 overlaps between puck, dock, channel and stand. The puck clears the pan cap and the pan servo.
- Rebuilds after changing parameters (fit 0.25, head base 200, pin clearance 0.15).

## Images

- `images/robot_head_on_dock.png`: the pan-tilt on the dock on the tower channel
- `images/dock_on_channel.png`
- `images/puck_underside.png`
