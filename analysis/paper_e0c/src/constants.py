"""E0c step 1: fixed constants of B5 (iii) from the pooled B5 moments of the 491 real flights (E2 build).

Usage: .venv-settling/bin/python -I analysis/paper_e0c/src/constants.py E2_STATS_DIR OUT_JSON
"""
import csv
import json
import os
import sys

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "analysis", "settling_experiment_round2", "src"))
import battery as BT  # noqa: E402
import battery_eval as BE  # noqa: E402


def main():
    sdir, out = sys.argv[1], sys.argv[2]
    rows = list(csv.DictReader(open(os.path.join(REPO, "analysis", "settling_experiment", "results", "splits.csv"))))
    M = []
    for r in rows:
        z = np.load(os.path.join(sdir, r["file"].replace(".mat", ".npz")))
        if "b5_ff_n" in z.files:
            M.append(BE._b5m({k: z[k] for k in z.files}))
    ff = sum(m[0]["XtX"] for m in M)
    eg = sum(m[1]["XtX"] for m in M)
    n, sx, sxx = ff[0, 0], ff[0, 1], ff[1, 1]
    nq, sq_, sqq = eg[0, 0], eg[0, 1], eg[1, 1]
    m, mq = sx / n, sq_ / nq
    s, sq = np.sqrt(sxx / n - m ** 2), np.sqrt(sqq / nq - mq ** 2)
    _, a_star = BT.b5_group(M)
    c = {"n_flights": len(M), "n_samples_ff": float(n), "n_samples_egt": float(nq),
         "m": float(m), "s": float(s), "mq": float(mq), "sq": float(sq), "a_star": float(a_star),
         "a_grid_index": int(np.argmin(np.abs(BT.A_GRID - a_star))),
         "x_points": [float(m - s), float(m), float(m + s)], "xq_points": [float(mq - sq), float(mq), float(mq + sq)],
         "corrected_N2_points_pct": [float(85 + 10 * v) for v in (m - s, m, m + s)],
         "corrected_N1_points_pct": [float(70 + 20 * v) for v in (mq - sq, mq, mq + sq)]}
    json.dump(c, open(out, "w"), indent=1)
    print(json.dumps(c, indent=1))


if __name__ == "__main__":
    main()
