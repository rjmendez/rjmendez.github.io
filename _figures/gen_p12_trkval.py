"""Derive the Part 12 figure data from the two-array tracker validation run of 2026-12-07.

Input: a checkout of the firmware repository (its committed docs/trkval_2026-12-07 samples and poses,
and tools/trkval_analyze.py). Output: _figures/data/p12-trkval.json, numbers only.

- levels: for each array, the direction-map peak level minus that array's own median over the
  run (the analysis tool's "loud" test is >= +6 dB), as the maximum in each 10 s bin.
- bearings: 10-degree histogram of each array's direction-map peak, turned into a compass bearing
  with the recorded pose and the local elevation as reported (el >= 0, no mirror), as
  docs/TRKVAL_2026-12-07.md describes them.

    python _figures/gen_p12_trkval.py /path/to/firmware-checkout
"""
import json
import sys
from collections import Counter
from pathlib import Path

fw = Path(sys.argv[1])
sys.path.insert(0, str(fw / "tools"))
import trkval_analyze as ta  # noqa: E402

samples = list(ta.load_samples(str(fw / "docs/trkval_2026-12-07/samples_12580.jsonl.gz")))
units = json.loads((fw / "docs/trkval_2026-12-07/units_poses.json").read_text())
orients = {u["id"]: u["pose"]["orientation"] for u in units["units"]}
med = ta.dirmap_pairs(samples, orients, "bma1", "bma2")["median_dbfs"]

t0 = samples[0]["t"]
BIN = 10.0
levels = {u: {} for u in med}
bear = {u: Counter() for u in med}
loud = Counter()
both = 0
for s in samples:
    hit = []
    for m in s.get("maps", []):
        u = m["unit_id"]
        if u not in med or m.get("status") != "ok" or not m.get("peak") or m.get("peak_dbfs") is None:
            continue
        rel = m["peak_dbfs"] - med[u]
        k = int((s["t"] - t0) // BIN)
        levels[u][k] = max(levels[u].get(k, -99.0), rel)
        if rel >= ta.LOUD_DB:
            loud[u] += 1
            hit.append(u)
        if m["peak"]["el"] < 90:
            b = ta.world(orients[u], m["peak"]["az"], m["peak"]["el"])[0] % 360.0
            bear[u][int(b // 10) * 10] += 1
    both += len(hit) == 2

nbins = int((samples[-1]["t"] - t0) // BIN) + 1
out = {
    "source": "firmware repository docs/trkval_2026-12-07, tools/trkval_analyze.py",
    "polls": len(samples),
    "duration_s": round(samples[-1]["t"] - t0, 1),
    "median_dbfs": med,
    "loud_db": ta.LOUD_DB,
    "loud_polls": dict(loud),
    "both_loud_polls": both,
    "bin_s": BIN,
    "levels": {u: [round(levels[u].get(k, float("nan")), 2) for k in range(nbins)] for u in med},
    "bearing_hist_10deg": {u: [bear[u].get(a, 0) for a in range(0, 360, 10)] for u in med},
}
dst = Path(__file__).parent / "data" / "p12-trkval.json"
dst.write_text(json.dumps(out, separators=(",", ":")) + "\n", encoding="utf-8")
print(dst, out["loud_polls"], out["both_loud_polls"], out["duration_s"])
