"""Part 3 figures: the two correction paths, and the byte rate the radio path delivered.

Sources: docs/rtk-surveyor-contract.md of the robot repo (base receiver, RTCM message mix, mLRS
serial rate), the relay script and unit on the Pi (mLRS USB serial at 57600 -> GPS_RTCM_DATA),
hugbot-rtcm-feed.service on the Jetson (RTCM3 into the NEO-M8P at 230400 baud), and
data/h03-mlrs-rate.csv (the relay's own 30-second journal lines; armed windows from the arm-gate
journal on the same machine).
"""
from __future__ import annotations

import csv

from hugfig import DATA, box, legend, path, save_mpl, save_svg_template, svg, text

ARMED = [(23 + 17 / 60, 23 + 45 / 60), (23 + 49 / 60, 23 + 55 / 60), (27.0, 28.5)]  # hours after 12-26 12:00


def path_svg() -> str:
    b = box(30, 150, 210, 124, "Base station", [
        "UM980 receiver, fixed antenna",
        "RTKBase, RTCM3",
        "MSM4 for the radio",
        "MSM7 for the network",
    ])
    b += box(330, 40, 230, 92, "mLRS radio pair", [
        "serial at 57600 baud",
        "MSM4 set: 570 to 890 B/s",
    ], cls="warm")
    b += box(330, 290, 230, 92, "Network", [
        "RTCM over Wi-Fi",
        "about 20 kbit/s to the Jetson",
    ])
    b += box(650, 40, 250, 92, "Raspberry Pi 5", [
        "reassembles RTCM frames",
        ("m", "GPS_RTCM_DATA via mavp2p"),
    ])
    b += box(650, 164, 250, 92, "Pixhawk 6X + UM982", [
        "position and yaw for the EKF",
        "held RTK fixed about 599 s unfed",
    ])
    b += box(650, 290, 250, 92, "Jetson Orin Nano", [
        "NEO-M8P on its own UART",
        "second receiver, 230400 baud",
    ])
    b += path("M240 190 L285 190 L285 86 L326 86", "rf", "ag")
    b += path("M560 86 L646 86", "rf", "ag")
    b += path("M775 132 L775 160", "data", "ar")
    b += path("M240 236 L285 236 L285 336 L326 336", "ctl", "ac")
    b += path("M560 336 L646 336", "ctl", "ac")
    b += f'  <path class="off" d="M560 310 L605 310 L605 210 L646 210"/>\n'
    b += text(596, 258, "MQTT relay to the UM982:", "s", "end", fill="red")
    b += text(596, 274, "stopped when Wi-Fi dropped", "s", "end", fill="red")
    b += legend(30, 420, [("rf", "radio"), ("ctl", "network"), ("data", "MAVLink to the receiver")])
    return svg(930, 440, b)


def _rows():
    with open(DATA / "h03-mlrs-rate.csv", encoding="utf-8") as fh:
        return list(csv.DictReader(r for r in fh if not r.startswith("#")))


def _draw(fig, p, theme):
    rows = _rows()
    ax = fig.add_subplot(111)
    xs = list(range(len(rows)))
    ax.bar([x + 0.5 for x in xs], [float(r["mean_bps"]) for r in rows], width=0.86, color=p["gold"])
    for a, b in ARMED:
        ax.axvspan(a, b, color=p["red"], alpha=0.22, lw=0)
    ax.text(23.2, 925, "armed", color=p["red"], fontsize=10, ha="center")
    ax.text(27.75, 925, "armed", color=p["red"], fontsize=10, ha="center")
    ax.text(27.75, 440, "no RTCM after 15:00", color=p["fg"], fontsize=10, rotation=90, ha="center", va="center")
    ticks = [0, 6, 12, 18, 24, 29]
    ax.set_xticks(ticks)
    ax.set_xticklabels(["Dec 26 12:00", "18:00", "Dec 27 00:00", "06:00", "12:00", "17:00"])
    ax.set_xlim(0, len(rows))
    ax.set_ylim(0, 980)
    ax.set_ylabel("RTCM read from the radio, B/s")
    ax.set_title("Corrections over the mLRS link, hourly mean")
    ax.grid(axis="x", visible=False)


def build():
    out = save_svg_template("p03-corrections-path", path_svg())
    out += save_mpl("p03-mlrs-rate", _draw, figsize=(9, 3.8))
    return out
