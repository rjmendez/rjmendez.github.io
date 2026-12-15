"""Derive the Part 13 figure data from the December 13 walk test.

Input: a checkout of the firmware repository. Output: _figures/data/p13-walk.json, numbers only.

- walk: the per-second bearing of each array's non-steady card tracks during the 170 s walk
  (19:54:00 UTC on), and the bearing of the described walk path, from the committed report
  bench-kit/bma-audiod/acsim/reports/walk_20261213_v2/report.json (units.*.real_series,
  truth_series, port_face). The path is a scenario assumption: there is no GPS of the walker.
  Only bearings and the port-face bearings are kept, no positions.
- sweep: which of 24 simulated points round the arrays (8 bearings x 7, 12, 20 m) the hub's
  tracker places within 3 m with both arrays, folded (the default) and with the mirror prior 0.6,
  as pinned in bench-kit/bma-audiod/hub/test_front_back.py
  (test_sweep_of_the_walk_test_geometry_mirror_fixes_more_sources_than_the_fold).

    python _figures/gen_p13_walk.py /path/to/firmware-checkout
"""
import json
import re
import sys
from pathlib import Path

fw = Path(sys.argv[1]) / "bench-kit" / "bma-audiod"
rep = json.loads((fw / "acsim/reports/walk_20261213_v2/report.json").read_text())

walk = {}
for u in ("bma1", "bma2"):
    U = rep["units"][u]
    walk[u] = {
        "port_face": U["port_face"],
        "real": [[t, b] for t, b, _el in U["real_series"]],
        "path": [[t, b] for t, b in U["truth_series"]],
        "rear_share": U["real_walk"]["rear_share"],
    }

src = (fw / "hub/test_front_back.py").read_text()
m = re.search(r"fold, mirror = _sweep\(TR\.BIRTH_OMEGA_RAD_S\)\s*\n\s*assert fold == (\[.*?\])\s*\n\s*assert mirror == (\[.*?\])", src)
tup = lambda s: [list(map(int, x)) for x in re.findall(r"\((\d+), (\d+)\)", s)]
sweep = {"bearings": list(range(0, 360, 45)), "ranges_m": [7, 12, 20],
         "fold": tup(m.group(1)), "mirror": tup(m.group(2))}

out = {"walk_s": 170, "sweep_s": 80, "walk": walk, "sweep": sweep,
       "source": "bma360dx-firmware acsim/reports/walk_20261213_v2/report.json; hub/test_front_back.py"}
p = Path(__file__).parent / "data" / "p13-walk.json"
p.write_text(json.dumps(out, separators=(",", ":")) + "\n")
print(p, {u: len(walk[u]["real"]) for u in walk}, len(sweep["fold"]), len(sweep["mirror"]))
