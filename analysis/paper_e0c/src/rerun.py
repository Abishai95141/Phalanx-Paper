"""E0c steps 3-4: re-run the E2 battery comparisons and the E3/E4 evaluations with B5 (iii) appended, and check
that every previously reported column reproduces exactly.

Usage (repository root):
    OMP_NUM_THREADS=1 .venv-settling/bin/python -I analysis/paper_e0c/src/rerun.py OUT_DIR
"""
import csv
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "analysis", "paper_e2", "src"))
import e2 as E2  # noqa: E402

PY = os.path.join(REPO, ".venv-settling", "bin", "python")
E2B = os.path.join(REPO, "research_sources", "paper_e2")


def compare(old_csv, new_csv, keys):
    old = list(csv.DictReader(open(old_csv)))
    new = list(csv.DictReader(open(new_csv)))
    idx = {tuple(r[k] for k in keys): r for r in new}
    bad = 0
    for r in old:
        n = idx[tuple(r[k] for k in keys)]
        for k, v in r.items():
            if v != n[k]:
                bad += 1
    return {"rows_old": len(old), "rows_new": len(new), "mismatched_cells": bad}


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    env = dict(os.environ, OMP_NUM_THREADS="1")
    rep = {}
    # step 3: E2 battery comparisons (same draws; B5iii appended last)
    jobs = [(c, d) for c in E2.COMPS for d in range(E2.N_BAT_NULL_DRAWS if c.startswith("N") else E2.N_BAT_DRAWS)]
    with ProcessPoolExecutor(max_workers=8, initializer=E2._init, initargs=(E2B,)) as ex:
        rows = [r for rr in ex.map(E2.job_bat, jobs) for r in rr]
    p = os.path.join(out, "e2_battery.csv")
    with open(p, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["comparison", "draw", "test", "D"])
        w.writeheader()
        w.writerows(rows)
    old = list(csv.DictReader(open(os.path.join(REPO, "analysis", "paper_e2", "results", "e2_battery.csv"))))
    newk = {(r["comparison"], str(r["draw"]), r["test"]): repr(r["D"]) for r in rows}
    rep["e2_battery"] = {"rows_old": len(old), "mismatched": sum(newk[(r["comparison"], r["draw"], r["test"])] != r["D"]
                                                                  for r in old)}
    b = {}
    for r in rows:
        if r["test"] == "B5iii":
            b.setdefault(r["comparison"], []).append(r["D"])
    null = np.r_[b["N687"], b["N652"]]
    rep["e2_B5iii"] = {c: {"mean": float(np.mean(v)), "differs": bool(not c.startswith("N") and np.mean(v) > np.percentile(null, 95))}
                       for c, v in b.items()}
    rep["e2_B5iii"]["null_p95"] = float(np.percentile(null, 95))
    # step 4: E3 and E4 re-evaluation
    e3o, e4o = os.path.join(out, "e3"), os.path.join(out, "e4")
    subprocess.run([PY, "-I", "-W", "ignore", os.path.join(REPO, "analysis", "paper_e3", "src", "e3.py"), E2B,
                    os.path.join(REPO, "research_sources", "paper_e3"), e3o, "--workers", "7"], check=True, env=env)
    subprocess.run([PY, "-I", "-W", "ignore", os.path.join(REPO, "analysis", "paper_e4", "src", "e4.py"), E2B,
                    os.path.join(REPO, "research_sources", "paper_e4"), e4o, e4o, "--workers", "7"], check=True, env=env)
    rep["e3_old_columns"] = compare(os.path.join(REPO, "analysis", "paper_e3", "results", "e3_measures.csv"),
                                    os.path.join(e3o, "e3_measures.csv"), ["candidate", "draw"])
    rep["e4_old_columns"] = compare(os.path.join(REPO, "analysis", "paper_e4", "results", "e4_measures.csv"),
                                    os.path.join(e4o, "e4_measures.csv"), ["candidate", "draw"])
    json.dump(rep, open(os.path.join(out, "rerun_checks.json"), "w"), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
