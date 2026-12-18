"""Write cables.json: a SolidCraft batch that adds rough cable routing to the pan-tilt.

Each cable piece is a circle swept along a 3D spline, built inside the assembly
component it is tied to, so it moves with that joint:
  YokeAsm    - USB-C from the camera plug to the tie slots on the idler arm (moves with tilt and pan)
  PanHeadAsm - USB tilt service loop, tilt-servo bus cable to the tab (moves with pan)
  BaseAsm    - the pan service loop down to the base tie slots (static)
The two service loops are drawn at rest pose (tilt 0, pan 0); they cross a joint, so they
can't flex, and they come adrift from their ends as the joints move away from rest.
Points are world mm at rest pose. Run with the batch tool or `solidcraft-cli run`.
"""
import json, sys

USB_R, BUS_R = 1.9, 1.25          # USB-C cable ~3.8 mm, STS3215 3-wire lead ~2.5 mm

# (name, component, occurrence, radius, profile x_dir, y_dir (normal = start tangent), points)
CABLES = [
    ("Cable_USB_yoke", 99, 100, USB_R, [1, 0, 0], [0, 0, 1],
     [[5.1, -30, 131.2], [5.1, -36, 130.5], [3.5, -34.5, 125], [-1, -29, 120],
      [-3.25, -26.1, 117.2], [-3.25, -26.1, 111], [-3.2, -26.4, 105]]),
    ("Cable_USB_tiltloop", 97, 98, USB_R, [1, 0, 0], [0, -1, 0],
     [[-3.2, -26.4, 105], [-3.0, -27.5, 99], [-2.6, -31, 91], [-2.2, -36, 82],
      [-1.9, -41, 75.6], [-1.9, -45, 73.6], [-1.9, -49.5, 73.6]]),
    ("Cable_Bus_tilt", 97, 98, BUS_R, [1, 0, 0], [0, 0, 1],
     [[4.5, -23.05, 93.2], [4.6, -25.5, 91.5], [5.0, -26.8, 86], [5.0, -27, 78],
      [3.5, -30, 74.5], [1.3, -36, 72.9], [1.3, -44, 72.85], [1.3, -49.5, 72.85]]),
    # On the plate the bus lead rides on top of the USB cable (one tie through slots B holds both).
    ("Cable_USB_panloop", 95, 96, USB_R, [1, 0, 0], [0, 0, 1],
     [[-1.9, -49.5, 73.6], [-2, -58, 66], [-3.5, -64, 45], [-6, -60, 22], [-10, -46, 7],
      [-12, -32, 2.6], [-17, -24, 1.9], [-28, -22.3, 1.9], [-42, -22.3, 1.9]]),
    ("Cable_Bus_panloop", 95, 96, BUS_R, [1, 0, 0], [0, 0, 1],
     [[1.3, -49.5, 72.85], [1.2, -58.3, 65.2], [-0.3, -64.5, 44.5], [-3, -61, 22.5], [-7.3, -47, 9],
      [-11, -32.5, 5.8], [-16.8, -24.3, 5.05], [-28, -22.3, 5.05], [-42, -22.3, 5.05]]),
]

steps = []
for name, comp, occ, r, xd, yd, pts in CABLES:
    steps += [
        {"command": "component.activate", "params": {"component": comp, "occurrence": occ}},
        {"command": "sketch.create", "params": {"plane": "XY", "name": name + "_path"}},
        {"command": "sketch.options", "params": {"sketch_3d": True}},
        {"command": "sketch.spline3d", "params": {"points": pts}},
        {"command": "sketch.finish", "params": {}},
        {"command": "sketch.create", "params": {"plane": {"origin": pts[0], "x_dir": xd, "y_dir": yd},
                                                "name": name + "_prof"}},
        {"command": "sketch.circle.center", "params": {"center": [0, 0], "radius": r}},
        {"command": "sketch.finish", "params": {}},
        {"command": "solid.sweep", "params": {"sketch": name + "_prof", "path_sketch": name + "_path",
                                              "path": ["w1"], "operation": "new",
                                              "body_name": name, "name": name}},
        {"command": "appearance.assign", "params": {"bodies": [name],
                                                    "color": "#202020" if "USB" in name else "#c03020"}},
    ]
steps.append({"command": "component.activate", "params": {"component": 0}})

out = sys.argv[1] if len(sys.argv) > 1 else "cables.json"
json.dump({"commands": steps}, open(out, "w"), indent=1)
print(out, len(steps), "steps")
