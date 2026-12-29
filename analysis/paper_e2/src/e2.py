"""E2-lite: real-versus-real classifier separability (feature ladder) and battery distances.

Usage (repository root):
    OMP_NUM_THREADS=1 .venv-settling/bin/python -I analysis/paper_e2/src/e2.py BUILD_DIR OUT_DIR [--smoke]

BUILD_DIR: output of build.py (stats/, feat/). Plan and criteria: analysis/paper_e2/README.md.
"""
import argparse
import csv
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "analysis", "paper_e0", "src"))
import e0 as E0  # noqa: E402  (cross-validated estimator and E0b group objects)

SEED = 20261122
N_CLASS = 40
N_DRAWS = 5
N_PERM = 200
N_BAT_DRAWS, N_BAT_NULL_DRAWS, N_SPLITS = 20, 50, 20
BAT_TESTS = ["B1_fast", "B1_slow", "B2", "B3i", "B3ii", "B4", "B5i", "B5ii", "B5iii"]  # B5iii appended last (E0c)
FEATSETS = {
    "L0": ["engoff", "level", "dyn", "xch", "tex"],
    "L1": ["level_rel", "dyn", "xch", "tex"],
    "L2": ["dyn", "xch"],
    "L3": ["bat"],
    "D-ENGOFF": ["engoff"],
    "D-TEX": ["tex"],
}
CLFS = ["LR", "GB"]
COMPS = ["N687", "N652", "T687", "E652", "XS", "XW"]
SIZES = {"engoff": 16, "level": 80, "level_rel": 80, "dyn": 96, "xch": 240, "tex": 320, "bat": 368}


# ------------------------------------------------------------------ data
def load_all(build_dir):
    rows = list(csv.DictReader(open(os.path.join(REPO, "analysis", "settling_experiment", "results", "splits.csv"))))
    flights = []
    for r in rows:
        nm = r["file"].replace(".mat", ".npz")
        st = np.load(os.path.join(build_dir, "stats", nm))
        ft = np.load(os.path.join(build_dir, "feat", nm))
        s = {k: st[k] for k in st.files}
        blocks = {k: ft[k].ravel().astype(float) for k in ("engoff", "level", "level_rel", "dyn", "tex")}

        def g(k, n):
            return s[k].ravel().astype(float) if k in s else np.full(n, np.nan)

        blocks["xch"] = np.concatenate([g("b1_fast", 120), g("b1_slow", 120)])
        blocks["bat"] = np.concatenate([g("b1_fast", 120), g("b1_slow", 120), g("b2", 20), g("b3_coh", 48),
                                        g("b3_lgain", 48), g("b4", 12)])
        for k, n in SIZES.items():
            assert blocks[k].size == n, (nm, k, blocks[k].size)
        flights.append({"file": r["file"], "tail": r["tail"], "year": int(r["year"]), "month": int(r["month"]),
                        "stamp": r["file"][3:15], "stats": s, "blocks": blocks})
    return flights


def pools(F):
    idx = np.arange(len(F))
    t = np.array([f["tail"] for f in F])
    y = np.array([f["year"] for f in F])
    m = np.array([f["month"] for f in F])
    P = {
        "687_all": idx[t == "687"], "652_all": idx[t == "652"],
        "687_AugSep": idx[(t == "687") & np.isin(m, (8, 9))], "687_AprMay": idx[(t == "687") & np.isin(m, (4, 5))],
        "652_2010": idx[(t == "652") & (y == 2010)], "652_2003": idx[(t == "652") & (y == 2003)],
        "652_Jul2003": idx[(t == "652") & (y == 2003) & (m == 7)], "687_Jul": idx[(t == "687") & (m == 7)],
    }
    spec = {"N687": ("687_all", None), "N652": ("652_all", None), "T687": ("687_AugSep", "687_AprMay"),
            "E652": ("652_2010", "652_2003"), "XS": ("652_Jul2003", "687_Jul"), "XW": ("652_2010", "687_AprMay")}
    return P, spec


def draw(P, spec, comp, rng, n=N_CLASS):
    a, b = spec[comp]
    if b is None:
        c = rng.choice(P[a], 2 * n, replace=False)
        return c[:n], c[n:]
    return rng.choice(P[a], n, replace=False), rng.choice(P[b], n, replace=False)


# ------------------------------------------------------------------ classifiers
def matrix(F, ids, fs):
    return np.array([np.concatenate([F[i]["blocks"][k] for k in FEATSETS[fs]]) for i in ids])


def time_folds(F, ids, y, k=5):
    fold = np.empty(len(ids), int)
    for cls in (0, 1):
        pos = np.where(y == cls)[0]
        order = pos[np.argsort([F[ids[p]]["stamp"] for p in pos], kind="stable")]
        for j, blk in enumerate(np.array_split(order, k)):
            fold[blk] = j
    return fold


def make(clf, seed):
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    if clf == "LR":
        return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                             LogisticRegression(C=0.1, max_iter=5000))
    return HistGradientBoostingClassifier(max_iter=200, random_state=seed)


def oof_auc(F, ids, y, fs, clf, seed):
    from sklearn.metrics import roc_auc_score
    X = matrix(F, ids, fs)
    folds = time_folds(F, ids, y)
    p = np.full(len(y), np.nan)
    for j in range(5):
        te = folds == j
        tr = ~te
        keep = ~np.all(np.isnan(X[tr]), axis=0)
        m = make(clf, seed).fit(X[tr][:, keep], y[tr])
        p[te] = m.predict_proba(X[te][:, keep])[:, 1]
    return float(roc_auc_score(y, p))


# ------------------------------------------------------------------ workers
_G = {}


def _init(build_dir):
    import warnings
    warnings.filterwarnings("ignore")
    _G["F"] = load_all(build_dir)
    _G["P"], _G["spec"] = pools(_G["F"])


def ids_for(comp, d):
    ci = COMPS.index(comp)
    rng = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(1, ci, d)))
    a, b = draw(_G["P"], _G["spec"], comp, rng)
    ids = np.concatenate([a, b])
    y = np.r_[np.ones(len(a), int), np.zeros(len(b), int)]
    return ids, y


def job_auc(args):
    comp, d, fs, clf = args
    ids, y = ids_for(comp, d)
    return {"comparison": comp, "draw": d, "featset": fs, "clf": clf,
            "auc": oof_auc(_G["F"], ids, y, fs, clf, SEED + d)}


def job_perm(args):
    comp, fs, clf, b0, b1 = args
    ids, y = ids_for(comp, 0)
    ci = COMPS.index(comp)
    out = []
    for b in range(b0, b1):
        rng = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(2, ci, b)))
        out.append(oof_auc(_G["F"], ids, rng.permutation(y), fs, clf, SEED))
    return comp, fs, clf, out


def job_bat(args):
    comp, d = args
    ci = COMPS.index(comp)
    rng = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(3, ci, d)))
    a, b = draw(_G["P"], _G["spec"], comp, rng)
    F = _G["F"]
    A, B = [F[i]["stats"] for i in a], [F[i]["stats"] for i in b]
    if "scale" not in _G:
        _G["scale"] = E0.ref_scale([f["stats"] for f in F])
    return [{"comparison": comp, "draw": d, "test": t,
             "D": E0.cv_dist(t, A, B, _G["scale"], rng, N_SPLITS, "v2")} for t in BAT_TESTS]


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    t0 = time.time()
    F = load_all(a.build_dir)
    P, spec = pools(F)
    checks = {
        "n_flights": len(F), "pool_sizes": {k: int(v.size) for k, v in P.items()},
        "wow1_in_ph456_min": float(min(f["stats"]["chk_wow1_in_ph456"] for f in F)),
        "ph456_wow1_min": float(min(f["stats"]["chk_ph456_wow1"] for f in F)),
        "taxi_share_under_v1_rule": {
            t: [float(np.percentile([f["stats"]["chk_taxi_share_v1"] for f in F if f["tail"] == t], q))
                for q in (5, 50, 95)] for t in ("687", "652")},
        "missing_share_by_block": {k: float(np.mean([np.isnan(f["blocks"][k]).mean() for f in F])) for k in SIZES},
        "flights_without_engoff": int(sum(np.isnan(f["blocks"]["engoff"]).all() for f in F)),
    }
    print(json.dumps(checks), flush=True)
    if a.smoke:
        auc_jobs = [("N652", 0, "L0", "LR"), ("XS", 0, "L0", "LR")]
        perm_jobs = [("N652", "L0", "LR", 0, 10)]
        bat_jobs = [("N652", 0), ("XS", 0)]
    else:
        auc_jobs = [(c, d, fs, clf) for c in COMPS for d in range(N_DRAWS) for fs in FEATSETS for clf in CLFS]
        perm_jobs = [(c, fs, clf, b, b + 25) for c in COMPS for fs in FEATSETS for clf in CLFS
                     for b in range(0, N_PERM, 25)]
        bat_jobs = [(c, d) for c in COMPS for d in range(N_BAT_NULL_DRAWS if c.startswith("N") else N_BAT_DRAWS)]
    with ProcessPoolExecutor(max_workers=a.workers, initializer=_init, initargs=(a.build_dir,)) as ex:
        auc = list(ex.map(job_auc, auc_jobs))
        print(f"auc done ({time.time() - t0:.0f} s)", flush=True)
        bat = [r for rr in ex.map(job_bat, bat_jobs) for r in rr]
        print(f"battery done ({time.time() - t0:.0f} s)", flush=True)
        perm = {}
        for comp, fs, clf, vals in ex.map(job_perm, perm_jobs):
            perm.setdefault(f"{comp}|{fs}|{clf}", []).extend(vals)
        print(f"permutations done ({time.time() - t0:.0f} s)", flush=True)
    with open(os.path.join(a.out_dir, "e2_auc.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["comparison", "draw", "featset", "clf", "auc"])
        w.writeheader()
        w.writerows(auc)
    with open(os.path.join(a.out_dir, "e2_battery.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["comparison", "draw", "test", "D"])
        w.writeheader()
        w.writerows(bat)
    obs = {(r["comparison"], r["featset"], r["clf"]): r["auc"] for r in auc if r["draw"] == 0}
    perm_out = {}
    for k, vals in perm.items():
        comp, fs, clf = k.split("|")
        a0 = obs.get((comp, fs, clf))
        v = np.array(vals)
        perm_out[k] = {"auc_draw0": a0, "n_perm": int(v.size), "p": float((np.sum(v >= a0) + 1) / (v.size + 1)),
                       "null_mean": float(v.mean()), "null_p95": float(np.percentile(v, 95))}
    json.dump({"checks": checks, "perm": perm_out, "seed": SEED, "n_class": N_CLASS, "n_draws": N_DRAWS,
               "smoke": a.smoke, "wall_s": time.time() - t0},
              open(os.path.join(a.out_dir, "e2_summary.json"), "w"), indent=1)
    print(f"wrote {a.out_dir} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
