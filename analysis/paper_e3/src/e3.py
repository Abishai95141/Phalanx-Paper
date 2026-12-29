"""E3-lite evaluation: battery, classifier and TSTR on graded defects and real candidates, against a
between-aircraft bar (Tail 652 Jul 2003 vs the Tail 687 reference set).

Usage (repository root):
    OMP_NUM_THREADS=1 .venv-settling/bin/python -I analysis/paper_e3/src/e3.py E2_BUILD E3_ROOT OUT_DIR [--smoke]
Plan and readings: analysis/paper_e3/README.md.
"""
import argparse
import csv
import json
import os
import sys
import time
import zlib
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "analysis", "paper_e2", "src"))
import e2 as E2  # noqa: E402

E0 = E2.E0
SEED = 20261122
N, N_DRAWS, N_SPLITS = 40, 20, 20
DEFECTS = ["D1", "D2", "D3", "D4", "D5", "D6"]
REAL = {"L0_same": "level 0 (same aircraft and period)", "A687": "Tail 687 Apr–May 2001",
        "BAR": "Tail 652 Jul 2003 (bar)", "W652": "Tail 652 Jan–Mar 2010"}
CLF_SETS = [("L0", "GB"), ("L2", "LR")]


def assemble(st, ft, file, path):
    s = {k: st[k] for k in st.files if not k.startswith("b9_")}
    s["_b9_path"] = path
    blocks = {k: ft[k].ravel().astype(float) for k in ("engoff", "level", "level_rel", "dyn", "tex")}

    def g(k, n):
        return s[k].ravel().astype(float) if k in s else np.full(n, np.nan)

    blocks["xch"] = np.concatenate([g("b1_fast", 120), g("b1_slow", 120)])
    blocks["bat"] = np.concatenate([g("b1_fast", 120), g("b1_slow", 120), g("b2", 20), g("b3_coh", 48),
                                    g("b3_lgain", 48), g("b4", 12)])
    return {"file": file, "stamp": file[3:15], "stats": s, "blocks": blocks}


def load_set(root, files):
    out = {}
    for f in files:
        nm = f.replace(".mat", ".npz")
        sp = os.path.join(root, "stats", nm)
        out[f] = assemble(np.load(sp), np.load(os.path.join(root, "feat", nm)), f, sp)
    return out


_G = {}


def _init(e2_build, e3_root):
    import warnings
    warnings.filterwarnings("ignore")
    rows = list(csv.DictReader(open(os.path.join(REPO, "analysis", "settling_experiment", "results", "splits.csv"))))
    allf = [r["file"] for r in rows]
    meta = {r["file"]: r for r in rows}
    real = load_set(e2_build, allf)
    ref = [x.strip() for x in open(os.path.join(REPO, "analysis", "paper_e3", "ref_half.txt")) if x.strip()]
    cand = [x.strip() for x in open(os.path.join(REPO, "analysis", "paper_e3", "cand_half.txt")) if x.strip()]
    pools = {
        "A687": [f for f in allf if meta[f]["tail"] == "687" and int(meta[f]["month"]) in (4, 5)],
        "BAR": [f for f in allf if meta[f]["tail"] == "652" and meta[f]["year"] == "2003" and meta[f]["month"] == "7"],
        "W652": [f for f in allf if meta[f]["tail"] == "652" and meta[f]["year"] == "2010"],
    }
    pert = {}
    for dd in DEFECTS:
        for li in range(1, 5):
            p = os.path.join(e3_root, f"{dd}_{li}")
            if os.path.isdir(p):
                pert[f"{dd}_{li}"] = load_set(p, cand)
    _G.update(real=real, ref=ref, cand=cand, pools=pools, pert=pert,
              scale=E0.ref_scale([real[f]["stats"] for f in allf]))


def b9(flights):
    X, y = [], []
    for f in flights:
        z = np.load(f["stats"]["_b9_path"])
        if "b9_X" in z.files:
            X.append(z["b9_X"])
            y.append(z["b9_y"])
    return np.vstack(X), np.concatenate(y)


def tstr(train, test):
    from sklearn.linear_model import Ridge
    from sklearn.metrics import r2_score
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    Xtr, ytr = b9(train)
    Xte, yte = b9(test)
    m = make_pipeline(StandardScaler(), Ridge(alpha=1.0)).fit(Xtr, ytr)
    return float(r2_score(yte, m.predict(Xte)))


def evaluate(C, Rr, rng, seed):
    out = {}
    for t in E2.BAT_TESTS:
        out[f"bat_{t}"] = E0.cv_dist(t, [c["stats"] for c in C], [r["stats"] for r in Rr], _G["scale"], rng, N_SPLITS, "v2")
    comb = C + Rr
    y = np.r_[np.ones(len(C), int), np.zeros(len(Rr), int)]
    for fs, clf in CLF_SETS:
        out[f"auc_{fs}_{clf}"] = E2.oof_auc(comb, np.arange(len(comb)), y, fs, clf, seed)
    out["tstr_r2"] = tstr(C, Rr)
    return out


def job(args):
    d, smoke = args
    rng = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(5, d)))
    real = _G["real"]
    Rr = [real[f] for f in rng.choice(_G["ref"], N, replace=False)]
    cidx = rng.choice(len(_G["cand"]), N, replace=False)
    cands = {"L0_same": [real[_G["cand"][i]] for i in cidx]}
    for k in ("A687", "BAR", "W652"):
        cands[k] = [real[f] for f in rng.choice(_G["pools"][k], N, replace=False)]
    for key, S in _G["pert"].items():
        cands[key] = [S[_G["cand"][i]] for i in cidx]
    if smoke:
        cands = {k: v for k, v in cands.items() if k in ("L0_same", "BAR", "D2_4")}
    rows = []
    for k, C in cands.items():
        r = evaluate(C, Rr, np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(6, d, zlib.crc32(k.encode())))), SEED + d)
        rows.append({"candidate": k, "draw": d, **r})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("e2_build")
    ap.add_argument("e3_root")
    ap.add_argument("out_dir")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    t0 = time.time()
    draws = [0] if a.smoke else list(range(N_DRAWS))
    with ProcessPoolExecutor(max_workers=a.workers, initializer=_init, initargs=(a.e2_build, a.e3_root)) as ex:
        rows = [r for rr in ex.map(job, [(d, a.smoke) for d in draws]) for r in rr]
    keys = list(rows[0].keys())
    with open(os.path.join(a.out_dir, "e3_measures.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    json.dump({"seed": SEED, "n": N, "n_draws": len(draws), "smoke": a.smoke, "wall_s": time.time() - t0},
              open(os.path.join(a.out_dir, "e3_run.json"), "w"), indent=1)
    print(f"wrote {len(rows)} rows in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
