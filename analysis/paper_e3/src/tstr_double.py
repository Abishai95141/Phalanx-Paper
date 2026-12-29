"""TSTR of E3 and E4 in double precision (DEVIATIONS D2): same draws, rows and model, arrays cast to float64.

The per-flight TSTR rows are stored as float32, and scikit-learn then solves the ridge system in float32, where it
is too ill-conditioned (rcond about 3e-8) for some draws. Results: ../results/tstr_double_precision.csv.

Usage (repository root):
    OMP_NUM_THREADS=1 .venv-settling/bin/python -I analysis/paper_e3/src/tstr_double.py E2_BUILD E3_ROOT E4_ROOT OUT_CSV
"""
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SEED, N, N_DRAWS = 20261122, 40, 20
A = os.path.join(REPO, "analysis")
S = list(csv.DictReader(open(os.path.join(A, "settling_experiment", "results", "splits.csv"))))


def lines(name):
    return [x.strip() for x in open(os.path.join(A, "paper_e3", name)) if x.strip()]


def rows(root, files):
    z = [np.load(os.path.join(root, "stats", f.replace(".mat", ".npz"))) for f in files]
    z = [(q["b9_X"], q["b9_y"]) for q in z if "b9_X" in q.files]
    return np.vstack([q[0] for q in z]).astype(np.float64), np.concatenate([q[1] for q in z]).astype(np.float64)


def score(train, test):
    from sklearn.linear_model import Ridge
    from sklearn.metrics import r2_score
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    m = make_pipeline(StandardScaler(), Ridge(alpha=1.0)).fit(*train)
    return float(r2_score(test[1], m.predict(test[0])))


def job(a):
    exp, d, e2, e3, e4 = a
    out = []
    if exp == "E3":
        rng = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(5, d)))
        ref, cand = lines("ref_half.txt"), lines("cand_half.txt")
        test = rows(e2, rng.choice(ref, N, replace=False))
        half = [cand[i] for i in rng.choice(len(cand), N, replace=False)]
        pools = {"A687": [r["file"] for r in S if r["tail"] == "687" and int(r["month"]) in (4, 5)],
                 "BAR": [r["file"] for r in S if r["tail"] == "652" and r["year"] == "2003" and r["month"] == "7"],
                 "W652": [r["file"] for r in S if r["tail"] == "652" and r["year"] == "2010"]}
        sets = {"L0_same": (e2, half)}
        sets.update({k: (e2, list(rng.choice(pools[k], N, replace=False))) for k in ("A687", "BAR", "W652")})
        sets.update({f"D{i}_{j}": (os.path.join(e3, f"D{i}_{j}"), half) for i in range(1, 7) for j in range(1, 5)})
    else:
        rng = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(7, d)))
        f652 = [r["file"] for r in S if r["tail"] == "652"]
        p = rng.permutation(len(f652))
        c = [f652[i] for i in p[:N]]
        test = rows(e2, [f652[i] for i in p[N:2 * N]])
        bar = list(rng.choice([r["file"] for r in S if r["tail"] == "687"], N, replace=False))
        sets = {"real652": (e2, c), "G1": (os.path.join(e4, "G1"), c), "G2": (os.path.join(e4, "G2"), c), "BAR": (e2, bar)}
    for k, (root, files) in sets.items():
        out.append((exp, k, d, score(rows(root, files), test)))
    return out


def main():
    e2, e3, e4, path = sys.argv[1:5]
    stored = {}
    for exp, p in (("E3", "e3/e3_measures.csv"), ("E4", "e4/e4_measures.csv")):
        for r in csv.DictReader(open(os.path.join(A, "paper_e0c", "results", p))):
            stored[(exp, r["candidate"], int(r["draw"]))] = r["tstr_r2"]
    todo = [(x, d, e2, e3, e4) for x in ("E3", "E4") for d in range(N_DRAWS)]
    with ProcessPoolExecutor(7) as ex:
        R = [r for rr in ex.map(job, todo) for r in rr]
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["experiment", "candidate", "draw", "single_precision_as_published", "double_precision"])
        w.writerows((*r[:3], stored[r[:3]], r[3]) for r in R)
    print(len(R), "values")


if __name__ == "__main__":
    main()
