"""Part 7 figure: the other bodies and what each one gives the robot.

Sources: phone_logger.py, ants/ride_along.py, perception/tagged_human_fusion.py and
docs/rtk-surveyor-contract.md of the robot repo; the running hugbot-tagged-fusion,
dama-phonelogger and hugbot-teach-repeat units on the Pi; ants/truth_hardware/README.md for the
carried rover's receiver; the flight controller's dataflash log of 2026-12-27 for the follow test; Loci investigation bma360-geopulse-calibration-2026-12 for the array
headings fitted from the robot's RTK track.
"""
from __future__ import annotations

from hugfig import box, legend, path, save_svg_template, svg, text


def bodies_svg() -> str:
    b = box(350, 150, 240, 124, "The robot", [
        "UM982 antenna, RTK fixed",
        "the one position the others",
        "are measured against",
        "also a moving sound source",
    ], cls="warm")
    b += box(30, 40, 250, 92, "Phone on the robot", [
        "own GNSS, own fused pose",
        "known lever arm to the antenna",
    ])
    b += box(30, 292, 250, 92, "Carried phone", [
        "own GNSS, own fused pose",
        "the beacon the follow chain tracks",
    ])
    b += box(660, 40, 250, 92, "Carried RTK rover", [
        "GeoPulse, Quectel LC29H-DR",
        "the target on December 27",
    ])
    b += box(660, 292, 250, 92, "Two BMA360 arrays", [
        "direction maps of the drive",
        "headings refitted to the track",
    ])
    b += box(350, 40, 240, 76, "Base station", [
        "RTCM to the robot by radio",
    ])
    b += path("M280 86 L315 86 L315 180 L346 180", "ctl", "ac")
    b += text(40, 150, "truth for the phone:", "s")
    b += text(40, 166, "antenna position + lever arm", "s")
    b += path("M280 338 L315 338 L315 244 L346 244", "ctl", "ac")
    b += text(40, 262, "fused_pose over fleet MQTT", "m", fill="blue")
    b += text(40, 278, "becomes tagged_target", "m", fill="blue")
    b += path("M470 116 L470 146", "rf", "ag")
    b += path("M590 244 L625 244 L625 338 L656 338", "flow", "af")
    b += text(668, 262, "motor and wheel noise", "s")
    b += text(668, 278, "RTK track as the answer", "s")
    b += path("M700 132 L700 196 L594 196", "ctl", "ac")
    b += text(712, 160, "position via the pool server,", "s")
    b += text(712, 176, "GUIDED targets from the Pi", "s")
    b += legend(30, 420, [("ctl", "position reports"), ("rf", "corrections"), ("flow", "sound")])
    return svg(940, 440, b)


def build():
    return save_svg_template("p07-other-bodies", bodies_svg())
