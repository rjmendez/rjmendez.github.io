"""Part 4 figure: who talks to whom on the robot.

Sources: the running units and their command lines on both computers (mavp2p-proxy, the two
mosquitto brokers, the audio and ESP taps, the arm gates), lspci and /dev/serial/by-id on the Pi,
lsusb on the Jetson, and BRIDGES.md / ETHERNET_SETUP.md of the robot repo. Addresses are left out.
"""
from __future__ import annotations

from hugfig import box, legend, path, save_svg_template, svg, text


def talk_svg() -> str:
    b = f'  <rect class="board" x="20" y="20" width="900" height="418" rx="8"/>\n'
    b += text(34, 40, "ON THE ROBOT", "s")
    b += box(40, 150, 200, 124, "Pixhawk 6X", [
        "ArduPilot Rover, EKF3",
        "UM982 on a serial port",
        "RC receiver",
        "servo outputs to RoboClaws",
    ])
    b += box(330, 56, 270, 216, "Raspberry Pi 5", [
        ("m", "mavp2p: 1 serial, 6 UDP ports"),
        ("m", "mosquitto :1884, brake bus"),
        "AX8850 accelerator on PCIe",
        "Kinect v2, two ToF whiskers",
        "ESP32 microphone boards",
        "two RoboClaws, read only",
        "mLRS receiver",
        "e-paper face",
        "telemetry shards, 60 s each",
    ])
    b += box(680, 56, 220, 216, "Jetson Orin Nano", [
        "stereo camera, 2560 x 720",
        ("m", "mosquitto: telemetry only"),
        "YAMNet on the GPU",
        "voxel map, trail graph",
        "NEO-M8P receiver",
        "Qdrant, Ollama, memory",
        "ROS 2 bridges",
    ])
    b += box(40, 320, 200, 92, "RC transmitter", [
        "mode switch, record switch",
        "arms, selects GUIDED",
    ], cls="warm")
    b += box(330, 320, 270, 92, "Radio and network in", [
        "mLRS: RTCM from the base",
        "Wi-Fi: fleet MQTT, phones, shards out",
    ], cls="warm")
    b += box(680, 320, 220, 92, "Wi-Fi to the Jetson", [
        "RTCM for its own receiver",
        "console, video, map pages",
    ], cls="warm")
    # links
    b += path("M240 196 L326 196", "data", "ar")
    b += path("M326 226 L244 226", "data", "ar")
    b += text(283, 186, "USB", "m", "middle")
    b += text(283, 246, "MAVLink", "m", "middle")
    b += path("M600 120 L676 120", "ctl", "ac")
    b += path("M676 160 L604 160", "ctl", "ac")
    b += text(640, 110, "audio taps", "m", "middle", fill="blue")
    b += text(640, 180, "Ethernet", "m", "middle", fill="blue")
    b += text(640, 196, "MQTT read", "m", "middle", fill="blue")
    b += path("M140 320 L140 278", "rf", "ag")
    b += path("M465 320 L465 276", "rf", "ag")
    b += path("M790 320 L790 276", "rf", "ag")
    b += legend(40, 456, [("data", "MAVLink"), ("ctl", "wired, robot only"), ("rf", "radio")])
    return svg(940, 476, b)


def build():
    return save_svg_template("p04-who-talks", talk_svg())
