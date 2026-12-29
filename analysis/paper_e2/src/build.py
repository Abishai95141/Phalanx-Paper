"""E2 per-flight builder: battery statistics (airborne rule v2) and classifier feature families.

Usage (repository root):
    .venv-settling/bin/python -I analysis/paper_e2/src/build.py FLIGHT_LIST OUT_DIR [--mask v1|v2] [--workers N]

FLIGHT_LIST: text file of absolute .mat paths (untrusted data, parsed only by the round-1 loader via
r2common.load). Writes OUT_DIR/stats/<flight>.npz (same keys as round-2 s04_stats) and, with --mask v2,
OUT_DIR/feat/<flight>.npz. Plan: analysis/paper_e2/README.md.

Airborne rule: v1 = all four N1 > 25 % (round 2, unchanged); v2 = v1 and weight-on-wheels channel == 1 (in this
dataset WOW reads 1 in climb, cruise and descent). The round-2 battery module is imported unchanged; only its
airborne rule is replaced at run time (air_mask, and the inline copy in b1_stats).
"""
import argparse
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "analysis", "settling_experiment_round2", "src"))

import r2common as R  # noqa: E402
import battery as BT  # noqa: E402
import s04_stats as S04  # noqa: E402

_AIR = {}
_ORIG_B1 = BT.b1_stats
_ORIG_AIR = BT.air_mask
FAM = R.FAM
G1_P = S04.G1_P


def _air_v2(Y):
    return _AIR["mask"][: Y["N1"].shape[1]]


def _b1_v2(Y, fc=0.2):
    """round-2 b1_stats with the airborne rule taken from _air_v2 (body otherwise identical)."""
    X = BT.X16(Y)
    air = _air_v2(Y)
    if air.sum() < 600:
        return None
    slow = np.vstack([BT.lowpass(x, R.RATE, fc) for x in X])
    fast = X - slow
    s, f = slow[:, air], fast[:, air]
    if not ((s.std(1) > 0) & (f.std(1) > 0)).all():
        return None
    return np.corrcoef(s)[BT.IU], np.corrcoef(f)[BT.IU]


def set_mask(mode):
    if mode == "v2":
        BT.air_mask = _air_v2
        BT.b1_stats = _b1_v2
    else:
        BT.air_mask = _ORIG_AIR
        BT.b1_stats = _ORIG_B1


def pack_stats(st, Y):
    """Same packing as round-2 s04_stats.job."""
    z = {"air_frac": np.array(st["air_frac"])}
    for k in ("b1_slow", "b1_fast", "b1h_slow", "b1h_fast", "b2", "b3_coh", "b3_lgain", "b4", "b6"):
        if st[k] is not None:
            z[k] = np.asarray(st[k], float)
    z["b3_steps"] = np.array([(S04.RESP[g], S04.DIRS[dr], t) for g, dr, t in st["b3_steps"]], float).reshape(-1, 3)
    if st["b5"] is not None:
        mf, me = st["b5"]
        for k, v in mf.items():
            z[f"b5_ff_{k}"] = np.asarray(v, float)
        for k, v in me.items():
            z[f"b5_egt_{k}"] = np.asarray(v, float)
    if st["b9"] is not None:
        z["b9_X"], z["b9_y"] = st["b9"]
    z.update(S04.g1_counts(Y))
    return z


def longest_run(mask):
    best, cur, end = 0, 0, 0
    for i, v in enumerate(mask):
        cur = cur + 1 if v else 0
        if cur > best:
            best, end = cur, i + 1
    return end - best, end


def features(Y, d, air):
    """Classifier feature families (README); NaN where undefined."""
    from scipy.signal import welch
    X = BT.X16(Y)                                   # (16, n): N1 x4, N2 x4, EGT x4, FF x4
    n = X.shape[1]
    off = np.all(Y["N1"] < 10.0, axis=0)[: min(n, int(120 * R.RATE))]
    engoff = np.full(16, np.nan)
    if off.sum() >= 8:
        engoff = np.median(X[:, : off.size][:, off], axis=1)
    lev = np.full((16, 5), np.nan)
    dyn = np.full((16, 6), np.nan)
    if air.sum() >= 600:
        lev = np.percentile(X[:, air], [5, 25, 50, 75, 95], axis=1).T
        fast = X - np.vstack([BT.lowpass(x, R.RATE, 0.2) for x in X])
        a0, a1 = longest_run(air)
        for c in range(16):
            dx = np.diff(X[c])[air[1:]]
            dyn[c, 0] = dx.std()
            dyn[c, 1] = fast[c, air].std()
            dyn[c, 2] = np.corrcoef(dx[:-1], dx[1:])[0, 1] if dx.std() > 0 else np.nan
            if a1 - a0 >= int(600 * R.RATE):
                f, p = welch(np.diff(X[c, a0:a1]), fs=R.RATE, nperseg=1024)
                for j, (lo, hi) in enumerate(((0.01, 0.05), (0.05, 0.2), (0.2, 2.0))):
                    m = (f >= lo) & (f < hi)
                    dyn[c, 3 + j] = np.log(p[m].mean() + 1e-30)
    tex = []
    for fam in FAM:
        P = G1_P[fam]
        for k in range(4):
            c = np.rint(Y[fam][k][air] / R.LSB_REC[fam]).astype(np.int64)
            h = np.bincount(c % P, minlength=P).astype(float)
            tex.append(h / h.sum() if h.sum() > 0 else np.full(P, np.nan))
    return {"engoff": engoff, "level": lev, "level_rel": lev - engoff[:, None], "dyn": dyn,
            "tex": np.concatenate(tex)}


def job(args):
    path, out_dir, mode = args
    name = os.path.basename(path).replace(".mat", ".npz")
    sp, fp = os.path.join(out_dir, "stats", name), os.path.join(out_dir, "feat", name)
    if os.path.exists(sp) and (mode == "v1" or os.path.exists(fp)):
        return name, None
    set_mask(mode)
    d = R.load(path)
    n = d["n"]
    Y = {f: np.asarray(d["Y"][f][:, :n], float) for f in FAM}
    air_v1 = np.all(Y["N1"] > 25.0, axis=0)
    air = air_v1 & (d["WOW"][:n] == 1) if mode == "v2" else air_v1
    _AIR["mask"] = air
    st = BT.flight_stats(d["Y"], d)
    z = pack_stats(st, {f: d["Y"][f] for f in FAM})
    ph = d["PH"][:n]
    wow1 = d["WOW"][:n] == 1
    z["chk_wow1_in_ph456"] = np.array(np.mean(np.isin(ph[wow1], (4, 5, 6))) if wow1.any() else np.nan)
    z["chk_ph456_wow1"] = np.array(np.mean(wow1[np.isin(ph, (4, 5, 6))]) if np.isin(ph, (4, 5, 6)).any() else np.nan)
    z["chk_taxi_share_v1"] = np.array(np.mean(np.isin(ph[air_v1], (2, 7))) if air_v1.any() else np.nan)
    tmp = sp + ".tmp.npz"
    np.savez_compressed(tmp, **z)
    os.replace(tmp, sp)
    if mode == "v2":
        ft = features(Y, d, air)
        tmp = fp + ".tmp.npz"
        np.savez_compressed(tmp, **ft)
        os.replace(tmp, fp)
    return name, float(air.mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("flight_list")
    ap.add_argument("out_dir")
    ap.add_argument("--mask", choices=["v1", "v2"], default="v2")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    for sub in ("stats", "feat"):
        os.makedirs(os.path.join(a.out_dir, sub), exist_ok=True)
    files = [x.strip() for x in open(a.flight_list) if x.strip()]
    t0 = time.time()
    with Pool(a.workers) as pool:
        for i, (nm, af) in enumerate(pool.imap_unordered(job, [(f, a.out_dir, a.mask) for f in files], chunksize=1)):
            if (i + 1) % 25 == 0 or i + 1 == len(files):
                print(f"{i + 1}/{len(files)} ({time.time() - t0:.0f} s)", flush=True)
    print(f"built {len(files)} flights, mask {a.mask}, in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
