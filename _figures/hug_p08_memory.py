"""Part 8 figures: the memory stack on the Jetson, and what was written to it month by month.

Sources, all read on the Jetson on 2026-12-27: docker ps (the three containers), the Qdrant
collection list and point counts, the SQLite memory database opened read-only, the unit list
(loci-reranker, loci-reranker-armgate, loci-context-bridge, placeenrich, mapserve), and
data/h08-memory-months.csv.
"""
from __future__ import annotations

import csv

from hugfig import DATA, box, path, save_mpl, save_svg_template, svg, text


def stack_svg() -> str:
    b = box(30, 40, 270, 124, "Place index", [
        ("m", "hugbot_places       2,737"),
        ("m", "hugbot_places_ir       83"),
        "384-number DINOv3 embeddings",
        "July 22 to August 18",
    ])
    b += box(335, 40, 270, 124, "Memory database", [
        ("m", "memories            4,822"),
        "SQLite, first row July 21",
        "last row October 24",
        "4,686 are broadcasts from peers",
    ], cls="warm")
    b += box(640, 40, 270, 124, "Documents", [
        ("m", "hugbot5000_docs       348"),
        "chunks of the robot's own docs",
        "768-number embeddings",
    ])
    b += box(30, 220, 270, 108, "Qdrant", [
        "vector store, one container",
        "six collections, one empty",
    ])
    b += box(335, 220, 270, 108, "Peer server and bridge", [
        "one container, version 0.2.4",
        "bridge timer: 0 memories to send",
    ])
    b += box(640, 220, 270, 108, "Models", [
        "nomic-embed-text in Ollama",
        "bge-reranker-v2-m3 on the GPU,",
        "stopped while the robot is armed",
    ])
    b += path("M165 164 L165 216")
    b += path("M470 164 L470 216")
    b += path("M775 164 L775 216")
    b += f'  <rect x="30" y="356" width="880" height="40" rx="6" fill="{{panel}}" stroke="{{edge}}"/>\n'
    b += text(44, 381, "Still on timers: place enrichment and the context bridge. Still served: the place-map page and the map viewer.", "s")
    return svg(940, 414, b)


def _draw(fig, p, theme):
    with open(DATA / "h08-memory-months.csv", encoding="utf-8") as fh:
        rows = list(csv.DictReader(r for r in fh if not r.startswith("#")))
    labels = ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    ax = fig.add_subplot(111)
    xs = range(len(rows))
    w = 0.38
    m = [int(r["memories"]) for r in rows]
    pl = [int(r["places"]) for r in rows]
    ax.bar([x - w / 2 for x in xs], m, width=w, color=p["gold"], label="memory rows")
    ax.bar([x + w / 2 for x in xs], pl, width=w, color=p["blue"], label="places indexed")
    for x, v in zip(xs, m):
        ax.text(x - w / 2, v + 40, f"{v:,}", ha="center", fontsize=10, color=p["fg"])
    for x, v in zip(xs, pl):
        ax.text(x + w / 2, v + 40, f"{v:,}", ha="center", fontsize=10, color=p["fg"])
    ax.set_xticks(list(xs))
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 2700)
    ax.set_ylabel("rows written in the month")
    ax.set_title("What the robot's memory received, 2026")
    ax.legend(loc="upper left")
    ax.grid(axis="x", visible=False)


def build():
    out = save_svg_template("p08-memory-stack", stack_svg())
    out += save_mpl("p08-memory-months", _draw, figsize=(9, 3.6))
    return out
