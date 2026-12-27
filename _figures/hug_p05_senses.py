"""Part 5 figure: three lanes from sensor to consumer.

Sources: unit descriptions and command lines on both computers (dama-perception,
dama-obstacle-bridge, hugbot-whisker, hugbot-video-ring, hugbot-stereo-recorder,
hugbot-voxel-map, hugbot-trail-graph, hugbot-esp-tap, hugbot-esp-ring-mirror, hugbot-audio-id,
hugbot-audio-ring, hugbot-voice-doa, hugbot-audio-prune) and a few journal lines from each.
"""
from __future__ import annotations

from hugfig import box, path, save_svg_template, svg, text

W, H, Y = 196, 92, (50, 196, 342)
X = (30, 258, 486, 714)


def lanes_svg() -> str:
    b = ""
    lanes = [
        ("BRAKE", [
            ("Kinect v2 depth", ["on the Pi, 5 Hz", "plus two ToF whiskers"]),
            ("Hazard and costmap", ["perception service", "local MQTT, port 1884"]),
            ("Obstacle bridge", ["OBSTACLE_DISTANCE", "stale input: brake"]),
            ("Pixhawk 6X proximity", ["the only lane that", "reaches the wheels"]),
        ]),
        ("MAP", [
            ("Stereo camera", ["on the Jetson", "2560 x 720, 30 fps"]),
            ("Recorder", ["3 frames/s while armed", "25,975 frames, 9.32 GB"]),
            ("5 cm voxel map", ["every 30 minutes", "receiver height only"]),
            ("Trail graph", ["built from recorded drives", "taught routes for replay"]),
        ]),
        ("SOUND", [
            ("Mic boards, Kinect mics", ["ESP32 boards near 48 kHz", "Kinect 4 mics at 16 kHz"]),
            ("Shared-memory rings", ["Pi captures, Jetson", "mirrors over Ethernet"]),
            ("Bearings and YAMNet", ["direction of arrival", "tags above 25 dB contrast"]),
            ("MQTT, advisory", ["nothing drives on it", "audio deleted by 24 h"]),
        ]),
    ]
    for (name, cells), y in zip(lanes, Y):
        b += text(X[0], y - 10, name, "k")
        for i, (title, lines) in enumerate(cells):
            cls = "warm" if (name == "BRAKE" and i == 3) else "chip"
            b += box(X[i], y, W, H, title, lines, cls=cls)
            if i:
                line = "data" if name == "BRAKE" else "flow"
                mk = "ar" if name == "BRAKE" else "af"
                b += path(f"M{X[i - 1] + W} {y + H / 2} L{X[i] - 4} {y + H / 2}", line, mk)
    return svg(940, 454, b)


def build():
    return save_svg_template("p05-three-lanes", lanes_svg())
