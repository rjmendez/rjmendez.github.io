"""Part 6 figure: how an ant is judged.

Sources: ants/registry.py, ants/shadow.py, ants/judge.py, ants/ride_along.py and
ants/SHADOW_EVAL.md of the robot repo.
"""
from __future__ import annotations

from hugfig import box, path, save_svg_template, svg, text


def loop_svg() -> str:
    b = box(30, 40, 250, 108, "1. Registry", [
        "inputs and label, by source",
        "and time: label must be another",
        "sensor or a later epoch",
    ])
    b += box(340, 40, 250, 108, "2. Shadow", [
        "model value on a shadow topic",
        "live path keeps the rule value",
        ("m", '"live_refused": "registry_disabled"'),
    ])
    b += box(650, 40, 260, 108, "3. Truth", [
        "rover rows at RTK fixed only",
        "lever arm from antenna to phone",
        "phone fix within 350 ms",
    ])
    b += box(650, 216, 260, 124, "4. Judge", [
        "metric from the registry",
        "200 records, 20 covered hours",
        "must beat the rule it replaces",
        "and the best constant",
    ], cls="warm")
    b += box(340, 216, 250, 124, "5. Verdict file", [
        "passed, or a list of blockers",
        "valid for these weights and",
        "this registry entry only",
    ])
    b += box(30, 216, 250, 124, "6. Live gate", [
        "enabled in the registry",
        "environment flag set",
        "valid verdict, healthy variance",
        "fresh features",
    ])
    b += path("M280 94 L336 94")
    b += path("M590 94 L646 94")
    b += path("M780 148 L780 212")
    b += path("M650 278 L594 278")
    b += path("M340 278 L284 278")
    b += f'  <path class="off" d="M155 216 L155 152"/>\n'
    b += text(165, 188, "no ant has passed", "s", fill="red")
    b += f'  <rect x="30" y="372" width="880" height="40" rx="6" fill="{{panel}}" stroke="{{edge}}"/>\n'
    b += text(44, 397, "First run on real drive truth, phone position sigma. Mean negative log-likelihood: shipped 4.79, candidate 2.95, constant 3.08. Gate: fail.", "s")
    return svg(940, 430, b)


def build():
    return save_svg_template("p06-ant-judging", loop_svg())
