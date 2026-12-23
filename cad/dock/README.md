# Camera dock, puck and desk stand

The pan-tilt head moves between the robot and the desk. An over-center lever clamp holds it. No tools and no loose parts.
Design: `red_crash_dock.sc`. Print files: one STL and one 3MF per part, already on their print faces.

The clamp is the one proven by `lever_test/lever_clamp_test3.sc`:
- piece 1's hanging over-center lever, with ear cutouts
- strip 4: puck strip 0.45 mm wider than nominal, the best feel of the test strips

![head on the dock](images/robot_head_on_dock.png)

## Parts

- **Puck** (`red_crash_puck`): the pan-tilt Base with its plate thickened from 4 to 7 mm downward, so head heights are unchanged (plate top z 0, bottom z -7).
  - The plate is the clamped strip. It is y +-30 (60 mm wide) over x -37.5..31, with r4 corners.
  - Both long top edges have a 45 deg × 3 mm bevel (`PuckBevelL/R`). The dock's fixed lip bears on one bevel and the jaw nose on the other.
  - The bottom perimeter has a 0.5 mm chamfer (elephant foot).
  - The old M3 mount holes are filled. The rear-right cable notch stays.
  - The bearing cap screws are the servo kit's M2×6 self-tappers, in Ø1.6 pilots (`CapPilot*`, parameter `capPilotD`).
  - The plate under the pan servo is cut away (`ServoOpen*`).
- **Dock** (`red_crash_dock`): goes on the goBILDA 48x48 tower channel. It is 74.5 mm long (x -37.5..37) and 77 mm wide including the lever (y -36.1..+41.1). It reaches from z -39 to +10.6 (the channel top is z -15).
  - **Spigot and skirts.** A spigot fits inside the channel. Skirts wrap the outside of both side walls and the front wall. The dock now reaches 24 mm down the channel (it was 20).
  - **Fixed side (robot right, -y).** From the inside out:
    - the 45 deg lip, which hangs over the puck bevel
    - a 1 mm slot
    - a 1.9 mm thick, full-length spring wall carrying the lip
    - a 1 mm slot
    - a 3 mm outer wall
    The slots go down to z -21.2 with r0.49 bottoms, as in the test.
  - **Jaw side (robot left, +y).**
    - A 20.2 mm wide jaw sits centered at x 0 between two 4 mm ears.
    - It turns on a Ø5 pin through its Ø5.7 bore. The pin axis is at y 35.62, z 5.07.
    - The jaw has a hub, a nose arm with an r1.5 nose, and a lever that hangs 44 mm down the outside of the dock to the bed.
    - The ear underside is cut at 45 deg (the test's ear cutout), so the lever can swing out.
  - **Front stop.** A wall at x 31.3..37 is the front stop. The puck front (x 31) comes to rest 0.3 mm from it.
  - **Inserts.** 3 M4 heat-set inserts (5.6 × 8.5 mm) in the spigot sides take the channel screws:
    - FL (x +16) and BL (x -16) on the jaw side, at the 8 mm-below-top hole row (z -23)
    - FR (x +16) on the fixed side, at the 16 mm row (z -31), so its counterbore passes under the spring wall's root
    Each has an 8 mm teardrop counterbore through the skirt or the fixed-side block, so the screw head sits on the channel wall.
  - **Kept:** the 16 × 9 mm cable passage, the zip-tie tunnels and the rear cable entry groove.
- **Desk stand** (`red_crash_stand_column` + `red_crash_stand_foot`): the same dock on a column with a foot, at the same head height as on the robot.
  - The column has a new Ø4.4 hole at the front-right, 16 mm below its top (x 16, z -31), for the moved FR screw. If you already printed a column, drill that one hole instead of reprinting.
  - The foot is unchanged.

## Lengthwise location

The puck slides in from the rear until it reaches the front stop, so forward is positive.
Nothing positive holds it rearward. That is the clamp's friction: the jaw nose and the fixed lip press the bevels down and inward with the strip-4 preload.

This keeps the puck a plain plate with no tiny features, and it can still go in either way (slide from the rear, or tilt in under the fixed lip). If it ever walks backward, a rear stop is a small addition.

## Mounting the head

1. Fit the 3 inserts in the dock spigot through the skirt counterbores, with the iron through the 8 mm hole.
2. Set the dock on the tower channel.
   - The jaw side (lever) goes to the robot's LEFT.
   - Fit 3 × M4 × 10 screws through the counterbores and the channel holes into the inserts: two in the upper row on the left, one in the lower row on the right front.
3. Feed the cables down through the dock's cable passage. Lay them in the rear groove.
4. Open the lever: pull its bottom end out, away from the dock (about 40 deg).
5. Slide the puck in from the REAR, under the fixed lip, until it touches the front stop. Or tilt it in under the fixed lip and lower the jaw side.
6. Push the lever back against the dock. It goes over center (about 12 deg before closed) and snaps onto its stop, and the puck is clamped.

To remove, pull the lever out and lift or slide the puck out.

## Hardware (metric)

- 4 × M2 × 6 self-tapping screws from the servo kit (bearing cap to puck)
- 3 × M4 heat-set inserts, M4 × 8.1 type (dock spigot)
- 3 × M4 × 10 screws, socket or button head (dock to channel). The stand uses the same 3.

The thumbscrew and the puck insert are no longer used.

## Print orientation and settings (no supports)

- **Dock with jaw:** one print, upright, spigot down.
  - The jaw prints in place on the pin, lever standing on the bed, exactly as test piece 3 printed.
  - `red_crash_dock.stl` / `.3mf` hold both as one object at z 0.
  - PLA, 0.2 mm layers, 3 walls or more, no supports. Keep the jaw/ear gaps (0.4 mm) and the bore gap (0.35 mm) free: don't use a seam or "fuzzy skin" setting that fills them.
  - After printing, work the lever a few times to free it.
- **Puck:** plate down (as exported). The bevels face up.
- **Column:** on its front face (as exported). **Foot:** flat side down (unchanged file).

Downward faces in the dock print are either 45 deg or short bridges:
- 45 deg: the lips, the ear cutouts, the teardrops, the bed chamfers
- bridges: 2.8 mm over the channel walls, the 2 mm tie-tunnel roofs and the side wall reliefs
- hole tops: Ø5.6 insert holes and the Ø5 pin
- the jaw's bore top and the nose underside, as in the test

## Tuning parameters

| Parameter | Value | What it does |
|---|---|---|
| `clampExtra` | 0 mm | Extra clamp: moves the ears, pin and jaw inward. 0 = test strip 4. Each +0.15 mm = one test strip tighter, negative = looser. |
| `springT` | 1.9 mm | Spring wall thickness. The test used 2.5 mm over 29 mm. Over this 74.5 mm wall, 1.9 mm gives about the same total stiffness. Raise it for a stiffer clamp. |
| `insD`, `insL` | 5.6 / 8.5 mm | Heat-set insert hole diameter and depth. |
| `fit` | 0.15 mm | Spigot-to-channel clearance per side. |
| `fwGap`, `fwT` | 0.3 / 5.7 mm | Gap from the puck front to the stop wall, and the stop wall thickness. |

## Checks (all passed)

- **Head position unchanged.**
  - Puck bbox x -37.5..31, z -7..53, as before; y is +-30.
  - The pan-tilt Base, bearing cap, pan hub and servo bodies are untouched.
- **Clamp interference matches strip 4.** Lip overlap with the puck bevel: 0.818 mm at dead center (12 deg open) and 0.622 mm at the closed stop.
- **Jaw travel.** The jaw rotated about the pin to 0, 6, 12, 24, 36, 48 and 60 deg never touches the dock.
  - It touches the puck only at the nose, up to 24 deg: 19.6 / 28.9 / 31.6 / 12.6 mm³ at 0 / 6 / 12 / 24 deg. That is the clamp.
  - It is clear of the puck from 36 deg.
- **Interference.**
  - No overlaps between dock, jaw, puck, channel, the stand column and foot, the stand's dock and puck copies, and the pan-tilt bodies, apart from the intended jaw nose on the puck.
  - Two overlaps were already there in the pan-tilt reference model (tilt strap with servo, OAK-D with yoke).
  - Puck vs Base couldn't be computed (kernel), and is intended: the Base is the puck's source.
- **Walls.**
  - Inserts FL/BL: 2.56 mm to the spigot front, 5.2 mm above, 13.2 mm below.
  - Insert FR: 2.55 mm to the spigot front, 5.2 mm to the bed.
  - FR teardrop top: 3.9 mm below the spring-slot roots.
  - FL/BL teardrops: 2.1 mm below the ear cutouts.
- **Overhang** (45 deg, +Z, print orientations): only the bridges and hole tops listed above.
- **Rebuild:** these all rebuild with no errors:
  - springT 1.6 / 2.2 / 2.5
  - clampExtra 0.15 / 0.3
  - fit 0.1 / 0.25
  - headBase 200
  - insD 5.4

## Images

- `images/robot_head_on_dock.png`: the pan-tilt on the dock on the tower channel
- `images/lever_dock_iso.png`: the dock with its lever
- `images/lever_section_x0.png`: section at x 0, seen from the rear: lever, jaw and nose on the left, puck, fixed lip and spring wall on the right
- Older images (`dovetail_*`, `front_screw_section.png`) show the previous dovetail design.
