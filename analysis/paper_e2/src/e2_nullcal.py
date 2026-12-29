"""E2 post hoc check (DEVIATIONS D2): permutation p-values of the random-split nulls on draws 1-4.

In a random split the class labels are exchangeable, so each p-value is exactly uniform if the pipeline does not
leak. This run measures the share of p <= 0.05 over all random-split cells (draws 0-4) to tell leakage from chance.

Usage: OMP_NUM_THREADS=1 .venv-settling/bin/python -I analysis/paper_e2/src/e2_nullcal.py BUILD_DIR RESULTS_DIR
"""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e2 as E  # noqa: E402


def job(args):
    comp, d, fs, clf = args
    ids, y = E.ids_for(comp, d)
    obs = E.oof_auc(E._G["F"], ids, y, fs, clf, E.SEED + d)
    ci = E.COMPS.index(comp)
    vals = []
    for b in range(E.N_PERM):
        rng = np.random.default_rng(np.random.SeedSequence(E.SEED, spawn_key=(4, ci, d, b)))
        vals.append(E.oof_auc(E._G["F"], ids, rng.permutation(y), fs, clf, E.SEED))
    v = np.array(vals)
    return {"comparison": comp, "draw": d, "featset": fs, "clf": clf, "auc": obs,
            "p": float((np.sum(v >= obs) + 1) / (v.size + 1)), "null_mean": float(v.mean())}


def main():
    build, res = sys.argv[1], sys.argv[2]
    t0 = time.time()
    jobs = [(c, d, fs, clf) for c in ("N687", "N652") for d in range(1, 5) for fs in E.FEATSETS for clf in E.CLFS]
    with ProcessPoolExecutor(max_workers=8, initializer=E._init, initargs=(build,)) as ex:
        out = list(ex.map(job, jobs))
    S = json.load(open(os.path.join(res, "e2_summary.json")))
    d0 = [{"comparison": k.split("|")[0], "draw": 0, "featset": k.split("|")[1], "clf": k.split("|")[2],
           "auc": v["auc_draw0"], "p": v["p"], "null_mean": v["null_mean"]}
          for k, v in S["perm"].items() if k.startswith("N")]
    allp = np.array([r["p"] for r in out + d0])
    summ = {"n_cells": int(allp.size), "share_p_le_0.05": float(np.mean(allp <= 0.05)),
            "share_p_le_0.10": float(np.mean(allp <= 0.10)), "n_p_le_0.05": int(np.sum(allp <= 0.05)),
            "mean_auc_random_split": float(np.mean([r["auc"] for r in out + d0])),
            "mean_null_auc": float(np.mean([r["null_mean"] for r in out + d0])),
            "wall_s": time.time() - t0}
    json.dump({"summary": summ, "cells": out + d0}, open(os.path.join(res, "e2_nullcal.json"), "w"), indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
