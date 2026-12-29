"""One-flight trace for the Review 1 report: recorded channels against both generators (engine 1).

Usage (repository root):
  .venv-settling/bin/python -I review1/src/extract_trace.py REAL_652_DIR G1_652_DIR GRU_WEIGHTS OUT_NPZ
Flight choice is fixed by rule, not by eye: the July 2003 Tail 652 flight whose length is closest to the median
of the July 2003 flights. All of these flights were already used in the E4 study.
"""
import os
import sys

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "analysis", "paper_e4", "src"))
import gen  # noqa: E402
import prep  # noqa: E402

R = gen.R
real, g1, weights, out = sys.argv[1:5]
names = sorted(n for n in os.listdir(g1) if n.startswith("652200307") and n.endswith(".mat"))
lengths = {n: R.load(os.path.join(real, n), with_outputs=True)["n"] for n in names}
med = np.median(list(lengths.values()))
name = min(names, key=lambda n: (abs(lengths[n] - med), n))
d = R.load(os.path.join(real, name))
s = R.load(os.path.join(g1, name))
gen._init(weights)
X, _ = prep.flight_arrays(d)
G = gen.generate(gen._W, X)
n = min(d["n"], s["n"])
o = {"t": np.arange(n) / 4.0, "alt": d["ALT"][:n], "pla": d["PLA"][0, :n], "name": name, "n_flights": len(names)}
for j, f in enumerate(R.FAM):
    o[f"real_{f}"], o[f"g1_{f}"], o[f"g2_{f}"] = d["Y"][f][0, :n], s["Y"][f][0, :n], G[:n, 0, j]
np.savez_compressed(out, **o)
print(name, f"{n / 4 / 60:.1f} min", "of", len(names), "median", med / 240)
for f in R.FAM:
    r = o[f"real_{f}"]
    print(f, "RMS G1 %.2f  G2 %.2f" % tuple(np.sqrt(np.mean((o[f"{g}_{f}"] - r) ** 2)) for g in ("g1", "g2")))
