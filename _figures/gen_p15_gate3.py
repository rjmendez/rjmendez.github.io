"""Derive the Part 15 figure data: real bma1 beam audio against the simulator (GATE3 bmba_ants).

Input: a checkout of the firmware repository. Output: _figures/data/p15-gate3.json, numbers only.

From the committed report bench-kit/bma-audiod/acsim/reports/bmbaref_20261215/report.json:
- per ant (activity, bird, mech): each discriminator's AUC for telling real-plus-simulated audio from
  real audio (sim), and the pass line, the higher of the two real-against-real references (ref_hi);
  the verdict.
- per ant, the features that fall outside tolerance, with the real and simulated medians.
- beam-1 levels: per real block (background only) and per simulated footstep block (source only), RMS
  in LSB of 2^18. No audio, no cells, no positions.

    python _figures/gen_p15_gate3.py /path/to/firmware-checkout
"""
import json
import statistics as st
import sys
from pathlib import Path

rep = json.loads((Path(sys.argv[1]) / "bench-kit/bma-audiod/acsim/reports/bmbaref_20261215/report.json").read_text())

ants = {}
for a in ("activity", "bird", "mech"):
    A = rep["ants"][a]
    ants[a] = {
        "disc": {k: [v["auc_sim"], v["ref_hi"], v["pass"]] for k, v in A["pass"]["by_discriminator"].items()},
        "pass": A["pass"]["pass"],
        "n_sim": A["n"]["sim"], "n_real": A["n"]["real"],
        "out_of_tol": {f: [v["real_median"], v["sim_median"], v["ks"], round(max(v["ks_tol"], v["ks_null"]), 4)]
                       for f, v in A["feature_tests"].items() if not v["within_tolerance"]},
        "in_tol": sum(1 for f, v in A["feature_tests"].items() if v["within_tolerance"] and f != "valid"),
        "features": sum(1 for f in A["feature_tests"] if f != "valid"),
    }

cap = rep["capture"]
real = [v["rms_lsb"] for v in cap["real_beam_levels"].values()]
sim = [v["rms_lsb"] for v in rep["render"]["levels"].values()]
levels = {"real_rms": sorted(round(x) for x in real), "sim_rms": sorted(round(x) for x in sim),
          "real_median": round(st.median(real)), "sim_median": round(st.median(sim))}

idx = cap["index"]["streams"][0]
out = {"ants": ants, "levels": levels, "verdict": rep["verdict"],
       "capture": {"start_utc": cap["start_utc"], "end_utc": cap["end_utc"], "seconds": round(idx["seconds"], 1),
                   "datagrams": cap["index"]["counts"]["datagrams"], "speech_windows": cap["speech"]["windows"],
                   "speech_dropped": cap["speech"]["dropped"], "raw_deleted_utc": cap["raw_deleted_utc"]},
       "render": {"events": rep["render"]["events"], "rendered": rep["render"]["rendered"],
                  "render_runtime_s": rep["render"]["seconds"]},  # wall time of the render step, not audio length
       "segments": rep["segments"],
       "source": "bma360dx-firmware bench-kit/bma-audiod/acsim/reports/bmbaref_20261215/report.json"}
p = Path(__file__).parent / "data" / "p15-gate3.json"
p.write_text(json.dumps(out, separators=(",", ":")) + "\n")
print(p, json.dumps(out, indent=1))
