"""E0: old (plug-in) versus cross-validated squared battery distances against the number of flights.

Usage (from the repository root):
    .venv-settling/bin/python -I analysis/paper_e0/src/e0.py STATS_DIR OUT_DIR [--smoke]

STATS_DIR: research_sources/settling_round2_synthetic/652/_stats (per-flight statistics saved by round 2).
Plan and criteria: analysis/paper_e0/README.md. Development data only.
"""
import argparse
import csv
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
R2 = os.path.join(REPO, "analysis", "settling_experiment_round2")
sys.path.insert(0, os.path.join(R2, "src"))

import battery as BT  # noqa: E402  (round-2 code, unchanged)
import battery_eval as BE  # noqa: E402
from s04_stats import load_stats  # noqa: E402

LN10 = np.log(10.0)
TESTS = ["B1_fast", "B1_slow", "B2", "B3i", "B3ii", "B4", "B5i", "B5ii", "B6"]
TESTS_V2C = TESTS + ["B5iii"]  # E0c variant: E0b objects plus the level statistic, appended last
VEC = {"B1_fast": "b1_fast", "B1_slow": "b1_slow", "B2": "b2", "B4": "b4"}
SIM_ARM = "S_R2b_prior"
SEED = 20261121
N_GRID = [10, 14, 20, 28, 40, 55]
N_CROSS_EXTRA = [110]
N_DRAWS = 50
N_SPLITS = 20


# ------------------------------------------------------------------ group objects
def _ok(S, k):
    return [s for s in S if s is not None and k in s]


LSB16 = np.repeat([0.03125, 0.03125, 0.5, 8.0], 4)  # CH16 order: N1 x4, N2 x4, EGT x4, FF x4 (r2common)
V2_TESTS = ("B2", "B3ii", "B6", "B5iii")
_B5III = {}


def b5iii_constants():
    """Fixed constants of B5 (iii) (analysis/paper_e0c/constants.json, from the 491 real flights pooled)."""
    if not _B5III:
        c = json.load(open(os.path.join(REPO, "analysis", "paper_e0c", "constants.json")))
        _B5III.update(c)
        _B5III["Vx"] = np.vander(np.array(c["x_points"]), 4, increasing=True)
        _B5III["Vq"] = np.vander(np.array(c["xq_points"]), 3, increasing=True)
    return _B5III


def obj_v2(test, S, scale):
    """E0b redesigned group objects (README section E0b): means instead of medians; B6 scaled by the reference
    between-flight SD floored at one recorder step."""
    if test == "B2":
        X = np.array([s["b2"] for s in _ok(S, "b2")])
        return None if len(X) < 2 else [np.nanmean(X, 0).ravel()]
    if test == "B3ii":
        st = [s["b3_steps"] for s in _ok(S, "b3_steps")]
        st = np.vstack(st) if st else np.zeros((0, 3))
        out = []
        for r in range(3):
            for d in range(2):
                v = st[(st[:, 0] == r) & (st[:, 1] == d), 2]
                out.append(float(np.mean(np.log(v))) if v.size >= 3 else np.nan)
        return [np.array(out)]
    if test == "B6":
        X = np.array([s["b6"] for s in _ok(S, "b6")])
        return None if len(X) < 2 else [(np.nanmean(X, 0) / scale["b6_sd"]).ravel()]
    if test == "B5iii":
        c = b5iii_constants()
        M = [BE._b5m(s) for s in _ok(S, "b5_ff_n")]
        if len(M) < 2:
            return None
        bf = np.linalg.solve(sum(m[0]["XtX"] for m in M), sum(m[0]["Xty"] for m in M))
        be = np.linalg.solve(sum(m[1]["XtX"] for m in M), sum(m[1]["Xty"][c["a_grid_index"]] for m in M))
        with np.errstate(invalid="ignore", divide="ignore"):
            return [np.log(c["Vx"] @ bf), np.log(c["Vq"] @ be)]
    raise ValueError(test)


def obj(test, S, scale, variant="v1"):
    """Group object for one test as a list of blocks (1-D arrays); None if not computable."""
    if variant == "v2" and test in V2_TESTS:
        return obj_v2(test, S, scale)
    if test in VEC:
        X = np.array([s[VEC[test]] for s in _ok(S, VEC[test])])
        return None if len(X) < 2 else [np.nanmedian(X, 0).ravel()]
    if test == "B3i":
        Q = _ok(S, "b3_coh")
        if len(Q) < 2:
            return None
        g = np.nanmedian(np.array([s["b3_lgain"] for s in Q]) * LN10, 0).ravel()
        c = np.nanmedian(np.array([s["b3_coh"] for s in Q]), 0).ravel()
        return [g, c]
    if test == "B3ii":
        st = [s["b3_steps"] for s in _ok(S, "b3_steps")]
        st = np.vstack(st) if st else np.zeros((0, 3))
        out = []
        for r in range(3):
            for d in range(2):
                v = st[(st[:, 0] == r) & (st[:, 1] == d), 2]
                out.append(np.log(np.median(v)) if v.size >= 3 else np.nan)
        return [np.array(out)]
    if test in ("B5i", "B5ii"):
        M = [BE._b5m(s) for s in _ok(S, "b5_ff_n")]
        if len(M) < 2:
            return None
        sc, a = BT.b5_group(M)
        return [np.array([sc / scale["b5"]])] if test == "B5i" else [np.array([a])]
    if test == "B6":
        X = np.array([s["b6"] for s in _ok(S, "b6")])
        if len(X) < 2:
            return None
        return [(np.nanmedian(X, 0) / scale["b6_den"]).ravel()]
    raise ValueError(test)


def ref_scale(S):
    """Scales fixed on the full reference tail (README: they must not vary with n)."""
    M = [BE._b5m(s) for s in _ok(S, "b5_ff_n")]
    sc, _ = BT.b5_group(M)
    real = np.array([s["b6"] for s in _ok(S, "b6")])
    iqr = np.nanmedian(real[..., 1], 0)
    cnt = np.sum(np.isfinite(real), 0)
    sd = np.nanstd(real, 0, ddof=1)
    sd = np.maximum(sd, LSB16[None, :, None])
    sd = np.where(cnt >= 10, sd, np.nan)
    return {"b5": sc, "b6_den": np.where(iqr > 0, iqr, np.nan)[..., None], "b6_sd": sd}


def plug_v2(test, A, B, scale):
    """Plug-in mean absolute difference of the redesigned objects (reference column in E0b)."""
    oa, ob = obj(test, A, scale, "v2"), obj(test, B, scale, "v2")
    if oa is None or ob is None:
        return np.nan
    v = [np.nanmean(np.abs(x - y)) for x, y in zip(oa, ob) if np.isfinite(x - y).any()]
    return float(np.sum(v)) if v else np.nan


def cv_dist(test, A, B, scale, rng, n_splits, variant="v1"):
    """Cross-validated squared distance, averaged over random half-splits of A and B."""
    vals = []
    for _ in range(n_splits):
        pa, pb = rng.permutation(len(A)), rng.permutation(len(B))
        ha, hb = len(A) // 2, len(B) // 2
        A1, A2 = [A[i] for i in pa[:ha]], [A[i] for i in pa[ha:2 * ha]]
        B1, B2 = [B[i] for i in pb[:hb]], [B[i] for i in pb[hb:2 * hb]]
        o = [obj(test, X, scale, variant) for X in (A1, A2, B1, B2)]
        if any(x is None for x in o):
            continue
        tot = 0.0
        for blk in range(len(o[0])):
            prod = (o[0][blk] - o[2][blk]) * (o[1][blk] - o[3][blk])
            if not np.isfinite(prod).any():
                tot = np.nan
                break
            tot += float(np.nanmean(prod))
        vals.append(tot)
    vals = np.array(vals, dtype=float)
    return float(np.nanmean(vals)) if np.isfinite(vals).any() else np.nan


# ------------------------------------------------------------------ data and comparisons
def stamp(f):
    return f[3:15]  # YYYYMMDDHHMM after the 3-digit tail number


def load(stats_dir):
    H = [x.strip() for x in open(os.path.join(R2, "results", "holdout_652", "list_holdout.txt")) if x.strip()]
    P = [x.strip() for x in open(os.path.join(R2, "results", "holdout_652", "list_partner.txt")) if x.strip()]
    SH, SP = load_stats(stats_dir, "real_holdout", H), load_stats(stats_dir, "real_partner", P)
    SS = load_stats(stats_dir, SIM_ARM, H)
    return H, P, SH, SP, SS


def comparisons(H, P, SH, SP, SS):
    """name -> (sampler, reference-scale group, n grid). A sampler(rng, n) returns (A, B) lists of stat dicts."""
    iH, iP = np.arange(len(H)), np.arange(len(P))
    dP = np.array([stamp(f) for f in P])
    med = np.sort(dP)[len(dP) // 2]
    P_early, P_late = iP[dP < med], iP[dP >= med]
    yH = np.array([stamp(f)[:4] for f in H])
    H03, H10 = iH[yH == "2003"], iH[yH == "2010"]

    def split_same(S, idx):
        def f(rng, n):
            c = rng.choice(idx, 2 * n, replace=False)
            return [S[i] for i in c[:n]], [S[i] for i in c[n:]]
        return f

    def two_pools(SA, ia, SB, ib):
        def f(rng, n):
            return [SA[i] for i in rng.choice(ia, n, replace=False)], [SB[i] for i in rng.choice(ib, n, replace=False)]
        return f

    def sim(rng, n):
        c = rng.choice(iH, 2 * n, replace=False)
        return [SS[i] for i in c[:n]], [SH[i] for i in c[n:]]

    return {
        "null_652": (split_same(SH, iH), SH, N_GRID),
        "null_687": (split_same(SP, iP), SP, N_GRID),
        "temp_687": (two_pools(SP, P_late, SP, P_early), SP, [n for n in N_GRID if n <= min(len(P_early), len(P_late))]),
        "era_652": (two_pools(SH, H10, SH, H03), SH, [n for n in N_GRID if n <= min(len(H10), len(H03))]),
        "cross": (two_pools(SP, iP, SH, iH), SH, N_GRID + N_CROSS_EXTRA),
        "sim_652": (sim, SH, N_GRID),
    }, {"P_split_date": str(med), "n_P_early": int(P_early.size), "n_P_late": int(P_late.size),
        "n_H_2003": int(H03.size), "n_H_2010": int(H10.size)}


# ------------------------------------------------------------------ worker
_G = {}


def _init(stats_dir, seed=None):
    global SEED
    if seed is not None:
        SEED = seed
    _G["data"] = load(stats_dir)
    _G["comp"], _ = comparisons(*_G["data"])


def job(args):
    name, n, n_draws, n_splits, key, variant = args
    sampler, refS, _ = _G["comp"][name]
    scale = ref_scale(refS)
    rng = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=key))
    rows = []
    obj_variant = "v2" if variant == "v2c" else variant
    for d in range(n_draws):
        A, B = sampler(rng, n)
        for t in (TESTS_V2C if variant == "v2c" else TESTS):
            if obj_variant == "v2" and t in V2_TESTS:
                old = plug_v2(t, A, B, scale)
            else:
                old = BE.stat_value(t, A, B, real_is_B=True)
            new = cv_dist(t, A, B, scale, rng, n_splits, obj_variant)
            rows.append({"comparison": name, "n": n, "draw": d, "test": t, "old": old, "new": new})
    return rows


# ------------------------------------------------------------------ summary
def summarise(rows, n_boot=1000, seed=SEED):
    rng = np.random.default_rng(seed + 1)
    out = {}
    keys = sorted({(r["comparison"], r["test"]) for r in rows})
    for comp, t in keys:
        R = [r for r in rows if r["comparison"] == comp and r["test"] == t]
        ns = sorted({r["n"] for r in R})
        res = {}
        for est in ("old", "new"):
            per = {n: np.array([r[est] for r in R if r["n"] == n], dtype=float) for n in ns}
            per = {n: v[np.isfinite(v)] for n, v in per.items()}
            mean = {n: float(v.mean()) if v.size else np.nan for n, v in per.items()}
            sd = {n: float(v.std(ddof=1)) if v.size > 1 else np.nan for n, v in per.items()}
            ci = {n: [float(v.mean() - 1.96 * v.std(ddof=1) / np.sqrt(v.size)),
                      float(v.mean() + 1.96 * v.std(ddof=1) / np.sqrt(v.size))] if v.size > 1 else [np.nan, np.nan]
                  for n, v in per.items()}
            x = np.array([1.0 / n for n in ns])

            def fit(means):
                y = np.array([means[n] for n in ns])
                ok = np.isfinite(y)
                if ok.sum() < 3:
                    return np.nan, np.nan
                b, a = np.polyfit(x[ok], y[ok], 1)
                return float(b), float(a)

            slope, icpt = fit(mean)
            bs = []
            for _ in range(n_boot):
                m = {n: (float(rng.choice(v, v.size).mean()) if v.size else np.nan) for n, v in per.items()}
                bs.append(fit(m)[0])
            bs = np.array(bs)
            fitted_change = slope * (x.max() - x.min()) if np.isfinite(slope) else np.nan
            res[est] = {
                "n": ns, "mean": [mean[n] for n in ns], "sd": [sd[n] for n in ns], "ci95_mean": [ci[n] for n in ns],
                "p95": [float(np.percentile(per[n], 95)) if per[n].size else np.nan for n in ns],
                "slope_1_over_n": slope, "slope_ci95": [float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))],
                "intercept": icpt, "fitted_change_small_to_large_n": fitted_change,
                "ratio_smallest_to_largest_n": (mean[ns[0]] / mean[ns[-1]]) if mean[ns[-1]] not in (0, np.nan) else np.nan,
            }
        out[f"{comp}|{t}"] = res
    return out


def main():
    global SEED
    ap = argparse.ArgumentParser()
    ap.add_argument("stats_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--variant", choices=["v1", "v2", "v2c"], default="v1")
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--prefix", default="e0")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    t0 = time.time()
    data = load(a.stats_dir)
    comp, meta = comparisons(*data)
    H, P, SH, SP, SS = data
    meta.update({"n_holdout": len(H), "n_partner": len(P),
                 "missing": {"real_holdout": sum(s is None for s in SH), "real_partner": sum(s is None for s in SP),
                             SIM_ARM: sum(s is None for s in SS)}})

    # Reproduction check: old estimator on the full sets must equal battery.json D_tail.
    bj = json.load(open(os.path.join(R2, "results", "holdout_652", "battery.json")))
    repro = {}
    for t in TESTS:
        mine = BE.stat_value(t, SP, SH, real_is_B=True)
        ref = bj["D_tail"][t]["D"]
        repro[t] = {"recomputed": mine, "battery_json": ref, "equal": bool(np.isclose(mine, ref, rtol=0, atol=1e-12))}
    meta["reproduction_D_tail"] = repro
    print("reproduction:", {t: v["equal"] for t, v in repro.items()}, flush=True)

    if a.smoke:
        jobs = [("cross", 10, 3, 3, (5, 10), a.variant)]
    else:
        names = list(comp)
        jobs = [(nm, n, N_DRAWS, N_SPLITS, (ci, n), a.variant) for ci, nm in enumerate(names) for n in comp[nm][2]]
    rows = []
    SEED = a.seed
    with ProcessPoolExecutor(max_workers=a.workers, initializer=_init, initargs=(a.stats_dir, a.seed)) as ex:
        for r in ex.map(job, jobs):
            rows += r
            print(f"done {r[0]['comparison']} n={r[0]['n']} ({time.time() - t0:.0f} s)", flush=True)
    with open(os.path.join(a.out_dir, f"{a.prefix}_draws.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["comparison", "n", "draw", "test", "old", "new"])
        w.writeheader()
        w.writerows(rows)
    summ = summarise(rows, seed=a.seed)
    meta.update({"seed": a.seed, "variant": a.variant, "n_draws": jobs[0][2], "n_splits": jobs[0][3], "sim_arm": SIM_ARM,
                 "smoke": a.smoke, "wall_s": time.time() - t0})
    json.dump({"meta": meta, "summary": summ}, open(os.path.join(a.out_dir, f"{a.prefix}_summary.json"), "w"), indent=1,
              default=float)
    print(f"wrote {a.out_dir} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
