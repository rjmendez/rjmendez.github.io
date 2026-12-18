"""Derive the Part 14 figure data: the first trained ants against ant 0 on a held-out day.

Input: a checkout of the firmware repository. Output: _figures/data/p14-ants.json, numbers only.

- gate: the promotion gate's own result for map_logit_v1, vehicle head, from the committed
  zynq/ants/model/map_ant_v1.gate.json (AUC and 95 % track-bootstrap intervals, verdict).
- slow: the held-out table ("all" rows) of bench-kit/bma-audiod/docs/flybrain_slow_tier_20261215.md:
  ant 0, map_logit_v1 and the mushroom-body scorer mbslow_map_v1, per head, AUC against unlabelled
  windows with 95 % intervals; plus the paired difference of the mushroom body to ant 0.

Test day for both: bma1, 2026-12-15 (UTC), trained on bma2 plus bma1 up to 2026-12-14.

    python _figures/gen_p14_ants.py /path/to/firmware-checkout
"""
import json
import re
import sys
from pathlib import Path

fw = Path(sys.argv[1])
g = json.loads((fw / "zynq/ants/model/map_ant_v1.gate.json").read_text())
gate = {
    "head": g["head"], "verdict": g["verdict"], "reason": g["reason"], "records": g["records"],
    "n_pos": g["n_pos"], "n_pos_tracks": g["n_pos_tracks"], "n_neg": g["n_neg"], "n_neg_tracks": g["n_neg_tracks"],
    "candidate": [round(g["auc"]["candidate"], 3)] + [round(x, 3) for x in g["auc_ci95"]["candidate"]],
    "ant0": [round(g["auc"]["ant0"], 3)] + [round(x, 3) for x in g["auc_ci95"]["ant0"]],
    "delta": [round(g["delta"], 3)] + [round(x, 3) for x in g["delta_ci95"]],
}

doc = (fw / "bench-kit/bma-audiod/docs/flybrain_slow_tier_20261215.md").read_text()
num = r"([0-9.]+) \[([0-9.]+), ([0-9.]+)\]"
row = re.compile(r"^\| all \| (\w+) \((\d+), (\d+)\) \| " + num + r" \| " + num + r" \| " + num
                 + r", d ([+-]?[0-9.]+) \[([+-]?[0-9.]+), ([+-]?[0-9.]+)\] \|$", re.M)
slow = {}
for m in row.finditer(doc):
    v = m.groups()
    f = [float(x) for x in v[3:]]
    slow[v[0]] = {"positives": int(v[1]), "tracks": int(v[2]),
                  "ant0": f[0:3], "map_logit_v1": f[3:6], "mushroom_body": f[6:9], "mb_minus_ant0": f[9:12]}
assert set(slow) == {"vehicle", "other", "bird"}, slow.keys()

out = {"gate": gate, "slow": slow, "test": "bma1 2026-12-15",
       "source": "bma360dx-firmware zynq/ants/model/map_ant_v1.gate.json; "
                 "bench-kit/bma-audiod/docs/flybrain_slow_tier_20261215.md"}
p = Path(__file__).parent / "data" / "p14-ants.json"
p.write_text(json.dumps(out, separators=(",", ":")) + "\n")
print(p, json.dumps(out, indent=1))
