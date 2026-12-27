"""Part 2 figures: the antenna baseline against the vehicle's long axis, and where yaw comes from.

Sources: UM982_HEADING_SETUP.md and docs/mb-ofs-sign-resolution.md of the robot repo (GPS1_MB_OFS
values, the 32 in x 15.5 in July measurement, ArduPilot's moving-base rotation and length check),
docs/ROBOT_DIMENSIONS.md (December tape numbers, which antenna the fix refers to),
docs/imu-mag-identification.md (the AK8963 on the Pi's I2C bus), and the flight-controller
parameter change of 2026-12-27 recorded in Loci (EK3_SRC1_YAW 3 -> 2, COMPASS_USE2/3 -> 0).
"""
from __future__ import annotations

import math

from hug_p01_body import L_IN, W_IN, antenna_inset
from hugfig import box, path, save_svg_template, svg, text

OFS_X_M, OFS_Y_M = 0.813, 0.394      # GPS1_MB_OFS on the flight controller
TAPE_M = 0.927                       # December tape, antenna to antenna


def baseline_svg() -> str:
    px = 11.0
    dx, dy = antenna_inset()
    x0, y0 = 60.0, 90.0
    x1, y1 = x0 + L_IN * px, y0 + W_IN * px
    fr = (x1 - dx * px, y1 - dy * px)
    bl = (x0 + dx * px, y0 + dy * px)
    ang_tape = math.degrees(math.atan2(fr[1] - bl[1], fr[0] - bl[0]))
    ang_fc = math.degrees(math.atan2(OFS_Y_M, OFS_X_M))
    len_fc = math.hypot(OFS_X_M, OFS_Y_M)
    b = text(x0, 40, "plan view: what the receiver measures", "k")
    b += f'  <rect class="chip" x="{x0}" y="{y0}" width="{L_IN * px}" height="{W_IN * px}" rx="3"/>\n'
    # vehicle forward axis through the back-left antenna
    b += f'  <line class="dim" stroke-dasharray="6 4" x1="{bl[0]:.1f}" y1="{bl[1]:.1f}" x2="{x1 + 46}" y2="{bl[1]:.1f}"/>\n'
    b += text(x1 - 8, bl[1] - 8, "vehicle forward", "s", "end")
    b += f'  <line x1="{bl[0]:.1f}" y1="{bl[1]:.1f}" x2="{fr[0]:.1f}" y2="{fr[1]:.1f}" stroke="{{gold}}" stroke-width="2.6" marker-end="url(#ag)"/>\n'
    r = 120.0
    ex, ey = bl[0] + r * math.cos(math.radians(ang_tape)), bl[1] + r * math.sin(math.radians(ang_tape))
    b += f'  <path d="M{bl[0] + r:.1f} {bl[1]:.1f} A{r} {r} 0 0 1 {ex:.1f} {ey:.1f}" fill="none" stroke="{{gold}}" stroke-width="1.4"/>\n'
    b += text(bl[0] + r + 10, bl[1] + 32, f"{ang_tape:.1f}&#176;", "t", fill="gold")
    mx, my = (fr[0] + bl[0]) / 2, (fr[1] + bl[1]) / 2
    b += (f'  <text class="d" text-anchor="middle" transform="translate({mx + 40:.1f} {my + 18:.1f}) rotate({ang_tape:.1f})" '
          f'y="18">baseline, back-left to front-right</text>\n')
    for (cx, cy), col in ((fr, "red"), (bl, "blue")):
        b += f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="6.5" fill="{{{col}}}" stroke="{{bg}}" stroke-width="1.5"/>\n'
    b += text(x0, y1 + 24, "The UM982 reports the compass bearing of the gold line.", "s")
    b += text(x0, y1 + 42, "ArduPilot subtracts the angle of GPS1_MB_OFS to get vehicle yaw.", "s")

    bx = 520
    b += box(bx, 70, 370, 92, "Tape, December", [
        ("d", f"36.5 in between antennas = {TAPE_M:.3f} m"),
        ("d", f"geometry of the two 3 in offsets: {ang_tape:.1f}&#176; off the long axis"),
    ])
    b += box(bx, 182, 370, 108, "Flight controller, GPS1_MB_OFS", [
        ("m", f"X +{OFS_X_M:.3f} m   Y +{OFS_Y_M:.3f} m   Z 0"),
        ("d", f"length {len_fc:.3f} m, {ang_fc:.1f}&#176; off the long axis"),
        ("s", "from a July measurement of 32 in by 15.5 in"),
    ])
    b += box(bx, 310, 370, 76, "Difference", [
        ("d", f"{(TAPE_M - len_fc) * 100:.1f} cm in length ({(TAPE_M - len_fc) / TAPE_M * 100:.1f}%), {abs(ang_fc - ang_tape):.1f}&#176; in angle"),
    ], cls="warm")
    return svg(920, 410, b)


def yaw_svg() -> str:
    b = box(30, 40, 250, 108, "UM982, two antennas", [
        "bearing of the antenna baseline",
        "needs both antennas and open sky",
        "no baseline solution: no yaw at all",
    ])
    b += box(30, 196, 250, 108, "Compass in the GPS module", [
        "external magnetometer, rotated 90&#176;",
        "four motors and two 60 A motor",
        "controllers share the frame",
    ])
    b += box(30, 352, 250, 92, "AK8963 on the Pi's I2C bus", [
        "answers with its ID byte only",
        "no field data in any mode",
    ])
    b += box(600, 110, 290, 140, "EKF3 yaw on the Pixhawk 6X", [
        ("m", "EK3_SRC1_YAW  3 -&gt; 2"),
        ("m", "COMPASS_USE2  1 -&gt; 0"),
        ("m", "COMPASS_USE3  1 -&gt; 0"),
        "3: GPS yaw, compass as fallback",
        "2: GPS yaw only",
    ])
    b += path("M280 94 L440 94 L440 160 L596 160", "ok", "an")
    b += text(300, 84, "GPS yaw", "k", fill="green")
    b += f'  <path class="off" d="M280 250 L440 250 L440 200 L560 200"/>\n'
    b += text(300, 240, "fallback, removed", "k", fill="red")
    b += f'  <path d="M566 190 L586 210 M586 190 L566 210" stroke="{{red}}" stroke-width="2.6"/>\n'
    b += f'  <path class="off" d="M280 398 L330 398"/>\n'
    b += text(340, 402, "never reached the flight controller", "s", fill="red")
    b += f'  <rect class="warm" x="330" y="290" width="560" height="62" rx="6"/>\n'
    b += text(344, 314, "On one drive the filter's yaw differed from GPS yaw by more than 40&#176; in about 10% of rows.", "d")
    b += text(344, 334, "For ten seconds it sat about 150&#176; off the direction of travel while GPS yaw matched it.", "d")
    return svg(920, 470, b)


def build():
    out = save_svg_template("p02-antenna-baseline", baseline_svg())
    out += save_svg_template("p02-yaw-sources", yaw_svg())
    return out
