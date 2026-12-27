"""Part 1 figures: frame and antenna geometry to scale, and the drive chain.

Sources: docs/ROBOT_DIMENSIONS.md of the robot repo (owner's tape measurements, 2026-12-27),
docs/ROBOCLAW_RUNBOOK.md (controller model, firmware, voltage limits, direction bits, servo
functions), config/roboclaw/profile_roboclaw_{a,b}.json.

Scale: 10 px per inch in both views. The two antennas are drawn where "3 in from the corner" and
"36.5 in apart" agree for a point inside the frame: 0.37 in from the end rail and 2.98 in from the
side rail. The direction of each 3 in offset was not recorded; that placement is solved, not measured.
"""
from __future__ import annotations

import math

from hugfig import box, legend, path, save_svg_template, svg, text

PX = 10.0                      # px per inch
L_IN, W_IN = 34.0, 21.0        # frame length, width
BASE_IN, CORNER_IN = 36.5, 3.0
H_ANT, H_DECK, H_MOTOR = 24.5, 20.0, 12.0


def antenna_inset():
    """(along the length, across the width) in inches from the corner, for a point inside the frame."""
    diag = math.hypot(L_IN, W_IN)
    a = (diag ** 2 + 4 * CORNER_IN ** 2 - BASE_IN ** 2) / (4 * diag)   # along the diagonal
    p = math.sqrt(CORNER_IN ** 2 - a ** 2)                            # across it
    ux, uy = L_IN / diag, W_IN / diag
    return a * ux - p * uy, a * uy + p * ux


def frame_svg() -> str:
    dx, dy = antenna_inset()
    x0, y0 = 70.0, 100.0
    x1, y1 = x0 + L_IN * PX, y0 + W_IN * PX
    fr = (x1 - dx * PX, y1 - dy * PX)          # front-right: front is right, robot's right is down
    bl = (x0 + dx * PX, y0 + dy * PX)
    ang = math.degrees(math.atan2(fr[1] - bl[1], fr[0] - bl[0]))
    sep = math.hypot(fr[0] - bl[0], fr[1] - bl[1]) / PX
    assert abs(sep - BASE_IN) < 0.01, sep
    mx, my = (fr[0] + bl[0]) / 2, (fr[1] + bl[1]) / 2
    r = CORNER_IN * PX
    b = text(x0, 40, "plan view, 10 px per inch", "k")
    b += f'  <rect class="chip" x="{x0}" y="{y0}" width="{L_IN * PX}" height="{W_IN * PX}" rx="3"/>\n'
    # length and width dimensions
    b += f'  <path class="dim" d="M{x0} {y0 - 22} L{x1} {y0 - 22} M{x0} {y0 - 27} L{x0} {y0 - 17} M{x1} {y0 - 27} L{x1} {y0 - 17}"/>\n'
    b += text((x0 + x1) / 2, y0 - 30, "34 in (0.864 m)", "d", "middle")
    b += f'  <path class="dim" d="M{x0 - 22} {y0} L{x0 - 22} {y1} M{x0 - 27} {y0} L{x0 - 17} {y0} M{x0 - 27} {y1} L{x0 - 17} {y1}"/>\n'
    b += text(x0 - 30, (y0 + y1) / 2, "21 in (0.533 m)", "d", "middle", rotate=-90)
    # 3 in arcs at the two corners
    b += f'  <path class="dim" stroke-dasharray="3 3" d="M{x1 - r} {y1} A{r} {r} 0 0 1 {x1} {y1 - r}"/>\n'
    b += f'  <path class="dim" stroke-dasharray="3 3" d="M{x0 + r} {y0} A{r} {r} 0 0 1 {x0} {y0 + r}"/>\n'
    # baseline
    b += f'  <line x1="{bl[0]:.1f}" y1="{bl[1]:.1f}" x2="{fr[0]:.1f}" y2="{fr[1]:.1f}" stroke="{{gold}}" stroke-width="2.4"/>\n'
    b += (f'  <text class="d" text-anchor="middle" transform="translate({mx:.1f} {my:.1f}) rotate({ang:.1f})" '
          f'y="-9">36.5 in (0.927 m) between antennas</text>\n')
    for (cx, cy), col in ((fr, "red"), (bl, "blue")):
        b += f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="6.5" fill="{{{col}}}" stroke="{{bg}}" stroke-width="1.5"/>\n'
    b += text(x0 + 46, y0 + 24, "back-left antenna", "s", fill="blue")
    b += text(x1 - 46, y1 - 12, "front-right antenna", "s", "end", fill="red")
    b += text(x1, y1 + 22, "the position fix is this antenna", "s", "end", fill="red")
    b += text(x0, y1 + 42, "each antenna is 3 in from its corner (dashed arcs)", "s")
    # front arrow
    b += path(f"M{x1 + 14} {(y0 + y1) / 2} L{x1 + 50} {(y0 + y1) / 2}", "flow", "af")
    b += text(x1 + 14, (y0 + y1) / 2 - 10, "front", "k")

    # side elevation
    sx0 = 530.0
    sx1 = sx0 + L_IN * PX
    g = 400.0
    b += text(sx0, 40, "heights above ground, same scale", "k")
    b += f'  <line x1="{sx0 - 20}" y1="{g}" x2="{sx1 + 20}" y2="{g}" stroke="{{fg}}" stroke-width="1.6"/>\n'
    b += text(sx0 - 20, g + 18, "ground", "s")
    ya, yd, ym = g - H_ANT * PX, g - H_DECK * PX, g - H_MOTOR * PX
    b += f'  <line x1="{sx0}" y1="{yd}" x2="{sx1}" y2="{yd}" stroke="{{fg}}" stroke-width="3.2"/>\n'
    b += f'  <line class="dim" stroke-dasharray="6 4" x1="{sx0}" y1="{ym}" x2="{sx1}" y2="{ym}"/>\n'
    for ax, col in ((sx1 - dx * PX, "red"), (sx0 + dx * PX, "blue")):
        b += f'  <line x1="{ax:.1f}" y1="{yd}" x2="{ax:.1f}" y2="{ya}" stroke="{{{col}}}" stroke-width="2"/>\n'
        b += f'  <circle cx="{ax:.1f}" cy="{ya}" r="6.5" fill="{{{col}}}" stroke="{{bg}}" stroke-width="1.5"/>\n'
    cx = (sx0 + sx1) / 2
    b += text(cx, ya + 4, "antennas 24.5 in (0.622 m)", "d", "middle")
    b += text(cx, yd - 9, "top deck 20 in (0.508 m)", "d", "middle")
    b += text(cx, ym - 9, "motors 12 in (0.305 m)", "d", "middle")
    # height ticks
    hx = sx1 + 34
    b += f'  <path class="dim" d="M{hx} {g} L{hx} {ya} M{hx - 5} {ya} L{hx + 5} {ya} M{hx - 5} {yd} L{hx + 5} {yd} M{hx - 5} {ym} L{hx + 5} {ym} M{hx - 5} {g} L{hx + 5} {g}"/>\n'
    b += path(f"M{sx1 - 46} {g - 30} L{sx1 - 8} {g - 30}", "flow", "af")
    b += text(sx1 - 46, g - 40, "front", "k")
    return svg(920, 440, b)


def drive_svg() -> str:
    b = box(30, 120, 250, 140, "Pixhawk 6X", [
        "ArduPilot Rover, skid steer",
        ("m", "SERVO2, SERVO4  ThrottleLeft"),
        ("m", "SERVO1, SERVO3  ThrottleRight"),
        "trim 1500 us, RC pulse out",
        "no wheel-speed feedback",
    ])
    b += box(370, 30, 250, 108, "RoboClaw 2x60A, roboclaw_a", [
        "firmware v4.4.8",
        "main voltage 20.0 to 32.8 V",
        "M1 left, M2 right; M2 reversed",
        "front or rear: not established",
    ])
    b += box(370, 290, 250, 108, "RoboClaw 2x60A, roboclaw_b", [
        "firmware v4.4.8",
        "main voltage 20.0 to 32.8 V",
        "M1 left, M2 right; M1 reversed",
        "front or rear: not established",
    ])
    b += box(370, 176, 250, 76, "Raspberry Pi 5", [
        "telemetry_logger: current, pack",
        "voltage, status word, 20 Hz",
    ])
    for y, lab in ((40, "left motor"), (92, "right motor"), (300, "left motor"), (352, "right motor")):
        b += f'  <rect class="chip" x="720" y="{y}" width="170" height="38" rx="5"/>\n'
        b += text(732, y + 24, lab, "t")
    # drive
    b += path("M280 160 L325 160 L325 84 L366 84", "data", "ar")
    b += path("M280 220 L325 220 L325 344 L366 344", "data", "ar")
    for y in (59, 111, 319, 371):
        b += path(f"M620 {y} L716 {y}", "data", "ar")
    # usb telemetry
    b += path("M495 138 L495 172", "ctl", "ac")
    b += path("M495 290 L495 256", "ctl", "ac")
    b += text(505, 160, "USB serial", "m", fill="blue")
    b += text(505, 278, "USB serial", "m", fill="blue")
    # encoders
    b += f'  <path class="off" d="M805 130 L805 150 L650 150 L650 111"/>\n'
    b += f'  <path class="off" d="M805 300 L805 272 L650 272 L650 319"/>\n'
    b += text(805, 216, "encoders: not wired", "d", "middle", fill="red")
    b += f'  <rect x="30" y="418" width="860" height="40" rx="6" fill="{{panel}}" stroke="{{edge}}"/>\n'
    b += text(44, 443, "8S LiFePO4 pack, 29.2 V full. No logic battery, no E-stop pin. Max current 120 A per channel. PWM-mode register (cmd 149): no reply.", "s")
    b += legend(30, 300, [("data", "drive"), ("ctl", "telemetry")])
    return svg(920, 470, b)


def build():
    out = save_svg_template("p01-frame-geometry", frame_svg())
    out += save_svg_template("p01-drive-chain", drive_svg())
    return out
