"""Draw the red-crash block diagrams in docs/images as SVG (edit the boxes and links here, then run it).

    python3 docs/images/make_block_diagrams.py

Writes hardware-block-diagram.svg and control-block-diagram.svg next to this file. Plain SVG, no dependencies.
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent
FONT = "Inter, 'Segoe UI', Ubuntu, Roboto, Helvetica, Arial, sans-serif"
INK, SUB, LINE, BOX, HI_FILL, HI_LINE, GROUP = "#1f1f1f", "#555555", "#c3c3b9", "#d7d7cf", "#e6f0fb", "#2f7fd8", "#eeeeec"
BW, BH = 354, 126  # box size


class Diagram:
    def __init__(self, w, h, title, subtitle):
        self.w, self.h, self.parts, self.boxes = w, h, [], {}
        self.parts.append(f'<rect width="{w}" height="{h}" fill="white"/>')
        self.text(42, 54, title, 26, INK, weight=600, anchor="start")
        self.text(42, 90, subtitle, 19, SUB, anchor="start")

    def text(self, x, y, s, size, color, weight=400, anchor="middle"):
        self.parts.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
                          f'fill="{color}" text-anchor="{anchor}">{escape(s)}</text>')

    def group(self, x, y, w, h, label):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{GROUP}" stroke="{BOX}" stroke-width="2"/>')
        self.text(x + 28, y + 40, label, 22, INK, weight=600, anchor="start")

    def box(self, key, x, y, title, lines, hi=False, dashed=False, w=BW, h=BH):
        fill, stroke, sw = (HI_FILL, HI_LINE, 3) if hi else ("white", BOX, 2)
        dash = ' stroke-dasharray="8 6"' if dashed else ""
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}" '
                          f'stroke-width="{sw}"{dash}/>')
        cx = x + w / 2
        self.text(cx, y + 42, title, 23, INK, weight=600)
        for i, s in enumerate(lines):
            self.text(cx, y + 72 + 28 * i, s, 19, SUB)
        self.boxes[key] = (x, y, w, h)

    def side(self, key, where, frac=0.5):
        x, y, w, h = self.boxes[key]
        return {"top": (x + w * frac, y), "bottom": (x + w * frac, y + h),
                "left": (x, y + h * frac), "right": (x + w, y + h * frac)}[where]

    def link(self, pts, label=None, at=None, head_end=True, head_start=False, dashed=False, anchor="start"):
        """pts: polyline points; arrowheads at the end (and start if head_start). label drawn at `at`."""
        d = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts)
        dash = ' stroke-dasharray="7 6"' if dashed else ""
        ends = (' marker-end="url(#arrow)"' if head_end else "") + (' marker-start="url(#arrow)"' if head_start else "")
        self.parts.append(f'<polyline points="{d}" fill="none" stroke="{LINE}" stroke-width="2.5"{dash}{ends}/>')
        if label:
            self.text(at[0], at[1], label, 19, SUB, anchor=anchor)

    def save(self, name):
        defs = (f'<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5.5" markerHeight="5.5" '
                f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{LINE}"/></marker></defs>')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
               f'viewBox="0 0 {self.w} {self.h}">{defs}' + "".join(self.parts) + "</svg>\n")
        (OUT / name).write_text(svg)
        print("wrote", OUT / name)


C1, C2, C3 = 42, 494, 946  # three columns
R1, R2, R3, R4 = 170, 396, 594, 792  # rows


def hardware():
    d = Diagram(1340, 1010, "Everything on red-crash hangs off the Orange Pi 5B", "Dashed lines and boxes are not confirmed yet")
    d.group(28, 112, 820, 214, "Head, on the tower dock")
    d.box("pt", C1, R1, "Pan-tilt head", ["2x STS3215 12 V", "pan ID 11, tilt ID 12"])
    d.box("oak", C2 - 14, R1, "OAK-D camera", ["RGB, stereo depth, IMU", "runs the can detector"])
    d.box("audio", C3, R1, "Audio", ["ReSpeaker mic + speaker", "colors and end signal"])
    d.box("nsb_h", C1, R2, "nerd-servo-buddy #2", ["head board, same firmware", "and driver as the arm"])
    d.box("pi", C2, R2, "Orange Pi 5B", ["ROS 2 Jazzy in Docker", "perception, mission, MoveIt"], hi=True)
    d.box("nsb_a", C3, R2, "nerd-servo-buddy #1", ["Waveshare ESP32 driver", "framed serial, about 100 Hz"])
    d.box("pad", C1, R3, "8BitDo Pro 3", ["2.4 GHz USB receiver", "hold B or A to drive"])
    d.box("rc", C2, R3, "RoboClaw", ["USB, address 128", "speed PID, odometry"])
    d.box("arm", C3, R3, "SO-101 follower arm", ["6x STS3215 12 V, 1:345", "printed, bench tested"])
    d.box("bat", C1, R4, "Fused 3S battery", ["12.6 V at full charge", "VBAT, Pi buck, 12 V rail"])
    d.box("mot", C2, R4, "Two drive motors", ["drive the base", "quadrature encoders"])

    ox, _ = d.side("oak", "bottom")
    d.link([(ox, R1 + BH), (ox, R2)], "USB 3", (ox + 14, R1 + BH + 50))
    py = R2 + BH / 2
    d.link([(C2, py), (C1 + BW, py)], "USB", (C1 + BW + 20, py - 12))
    d.link([(C2 + BW, py), (C3, py)], "USB", (C2 + BW + 26, py - 12))
    hx = C1 + BW / 2
    d.link([(hx, R2), (hx, R1 + BH)], "servo bus", (hx + 14, R2 - 26))
    ax = C3 + BW / 2
    d.link([(ax, R2 + BH), (ax, R3)], "servo bus", (ax + 14, R2 + BH + 44))
    d.link([(C2 + BW * 0.88, R2), (C2 + BW * 0.88, 344), (C3 + BW / 2, 344), (C3 + BW / 2, R1 + BH)],
           "existing link", (C2 + BW + 60, 334))
    d.link([(C1 + BW, R3 + BH / 2), (C1 + BW + 20, R3 + BH / 2), (C1 + BW + 20, R2 + BH * 0.76), (C2, R2 + BH * 0.76)],
           "USB", (C1 + BW + 12, R3 - 30), anchor="end")
    rx = C2 + BW / 2
    d.link([(rx, R2 + BH), (rx, R3)], "USB", (rx + 14, R2 + BH + 44))
    d.link([(rx, R3 + BH), (rx, R4)], "power, encoders", (rx + 14, R3 + BH + 44))
    # power from the pack: 5 V buck to the Pi, fused VBAT to the RoboClaw's motor supply
    d.link([(C1 + BW, R4 + BH * 0.22), (C1 + BW + 40, R4 + BH * 0.22), (C1 + BW + 40, R2 + BH * 0.97), (C2, R2 + BH * 0.97)],
           "buck", (C1 + BW + 48, R2 + BH * 0.97 - 8))
    d.link([(C1 + BW, R4 + BH * 0.7), (C1 + BW + 76, R4 + BH * 0.7), (C1 + BW + 76, R3 + BH * 0.88), (C2, R3 + BH * 0.88)],
           "VBAT", (C1 + BW + 84, R3 + BH + 50))
    # 12 V rail: battery to the arm (bottom) and to the head servos (left margin)
    bx = C1 + BW / 2
    d.link([(bx, R4 + BH), (bx, 970), (ax, 970), (ax, R3 + BH)], "12 V rail, direct, fused", (ax - 270, 958))
    d.link([(C1 + 40, R4 + BH), (C1 + 40, 952), (14, 952), (14, R2 + BH / 2), (C1, R2 + BH / 2)], head_end=True)
    d.text(24, R3 - 6, "12 V to head", 17, SUB, anchor="start")
    d.save("hardware-block-diagram.svg")


def control():
    d = Diagram(1340, 960, "One mission node runs the contest; each device has one driver node",
                "Everything runs in ROS 2 on the Orange Pi 5B except the ESP32 firmware")
    r1, r2, r3, r4 = 112, 340, 566, 792
    d.box("op", 42, r1, "Operator station", ["Steam Deck or Quest", "monitor, teleop, stop"])
    d.box("mission", 494, r1, "Mission state machine", ["search, approach, grasp,", "carry, drop, repeat x3"], hi=True)
    d.box("audio", 946, r1, "Audio", ["ReSpeaker mic + speaker", "colors and end signal"])
    d.box("perc", 42, r2, "Perception", ["can + bin detection", "floor position, color check"])
    d.box("nav", 494, r2, "Navigation", ["odometry pose", "drive to approach pose"])
    d.box("manip", 946, r2, "Manipulation", ["scripted pick and drop", "MoveIt for planning"])
    w4 = 284
    xs = [42, 368, 693, 1018]
    d.box("oak", xs[0], r3, "OAK-D node", ["depthai-ros", "detector on chip"], w=w4)
    d.box("pt", xs[1], r3, "Pan-tilt node", ["nerd-servo-buddy driver", "same as the arm"], w=w4)
    d.box("rc", xs[2], r3, "RoboClaw driver", ["ros2_roboclaw_driver", "odom from encoders"], w=w4)
    d.box("so", xs[3], r3, "so-arm plugin", ["ros2_control", "about 100 Hz"], w=w4)
    d.box("esp_h", xs[1], r4, "ESP32 firmware", ["head board", "link-loss hold"], w=w4)
    d.box("joy", xs[2], r4, "Joystick teleop", ["8BitDo Pro 3", "teleop_twist_joy"], w=w4)
    d.box("esp_a", xs[3], r4, "ESP32 firmware", ["arm board", "link-loss hold"], w=w4)

    d.link([(42 + BW, r1 + 64), (494, r1 + 64)])
    d.link([(494 + BW, r1 + 64), (946, r1 + 64)], "say", (494 + BW + 36, r1 + 52))
    d.link([(42 + BW, r2 + 34), (42 + BW + 50, r2 + 34), (42 + BW + 50, r1 + 92), (494, r1 + 92)], "cans, bin",
           (42 + BW + 40, r2 - 50), anchor="end")
    d.link([(42 + BW, r2 + 84), (494, r2 + 84)], "can pose", (42 + BW + 8, r2 + 74))
    d.link([(494 + BW / 2, r1 + BH), (494 + BW / 2, r2)], "goal pose", (494 + BW / 2 + 14, r2 - 24))
    d.link([(494 + BW * 0.8, r1 + BH), (494 + BW * 0.8, r1 + BH + 50), (946 + BW / 2, r1 + BH + 50), (946 + BW / 2, r2)],
           "pick or drop", (946 + BW / 2 - 194, r1 + BH + 38))
    d.link([(xs[0] + w4 / 2, r3), (xs[0] + w4 / 2, r2 + BH)], "detections", (xs[0] + w4 / 2 + 14, r3 - 42))
    d.link([(42 + BW * 0.88, r2 + BH), (42 + BW * 0.88, r2 + BH + 50), (xs[1] + w4 / 2, r2 + BH + 50), (xs[1] + w4 / 2, r3)],
           "aim head", (42 + BW * 0.88 + 34, r2 + BH + 38))
    d.link([(xs[2] + w4 / 2, r3), (xs[2] + w4 / 2, r2 + BH)], "cmd_vel, odom", (xs[2] + w4 / 2 + 14, r3 - 42),
           head_start=True)
    d.link([(xs[3] + w4 / 2, r3), (xs[3] + w4 / 2, r2 + BH)], "joints", (xs[3] + w4 / 2 - 14, r3 - 42), head_start=True,
           anchor="end")
    d.link([(xs[1] + w4 / 2, r3 + BH), (xs[1] + w4 / 2, r4)], "USB serial", (xs[1] + w4 / 2 + 14, r3 + BH + 52),
           head_start=True)
    d.link([(xs[2] + w4 / 2, r4), (xs[2] + w4 / 2, r3 + BH)], "cmd_vel", (xs[2] + w4 / 2 + 14, r3 + BH + 52))
    d.link([(xs[3] + w4 / 2, r3 + BH), (xs[3] + w4 / 2, r4)], "USB serial", (xs[3] + w4 / 2 - 14, r3 + BH + 52),
           head_start=True, anchor="end")
    d.save("control-block-diagram.svg")


if __name__ == "__main__":
    hardware()
    control()
