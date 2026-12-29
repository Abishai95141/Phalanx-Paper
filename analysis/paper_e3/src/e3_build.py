"""E3 builder: graded defects applied to recorded channels, then E2 statistics (airborne rule v2) and features.

Usage (repository root):
    .venv-settling/bin/python -I analysis/paper_e3/src/e3_build.py FLIGHT_LIST OUT_ROOT [--only D2:4] [--workers N]

Writes OUT_ROOT/<defect>_<level>/{stats,feat}/<flight>.npz. Plan: analysis/paper_e3/README.md.
"""
import argparse
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "analysis", "paper_e2", "src"))
import build as B  # noqa: E402  (E2 builder; imports round-2 code unchanged)

R, BT = B.R, B.BT
SEED = 20261122
LEVELS = {"D1": [0.5, 1, 2, 4], "D2": [0.25, 0.5, 1, 2], "D3": [0.5, 1, 2, 4], "D4": [0.25, 0.5, 0.75, 1.0],
          "D5": [0.01, 0.02, 0.04, 0.08], "D6": [0.25, 0.5, 0.75, 1.0]}
DCODE = {k: i for i, k in enumerate(LEVELS)}
D6_HALF_WIDTH = 0.64   # recorder steps; DEVIATIONS D1 (native step 1.28 recorder steps for N1/N2)


def _round(x, fam):
    q = R.LSB_REC[fam]
    return np.rint(x / q) * q


def engoff(Y):
    off = np.all(Y["N1"] < 10.0, axis=0)[: int(120 * R.RATE)]
    return off


def perturb(Y, defect, level, rng, d6_half=D6_HALF_WIDTH):
    """Return a perturbed copy of Y (dict fam -> (4, n) float arrays)."""
    Y = {f: Y[f].copy() for f in Y}
    n = Y["N1"].shape[1]
    if defect == "D1":
        for f in Y:
            Y[f] = _round(Y[f] + rng.normal(0.0, level * R.LSB_REC[f], Y[f].shape), f)
    elif defect == "D2":
        k = int(round(level * R.RATE))
        Y["FF"][:, k:] = Y["FF"][:, :n - k].copy()
        Y["FF"][:, :k] = Y["FF"][:, [0]]
    elif defect == "D3":
        a = np.exp(-(1.0 / R.RATE) / level)
        x = Y["EGT"]
        y = np.empty_like(x)
        y[:, 0] = x[:, 0]
        for t in range(1, n):
            y[:, t] = a * y[:, t - 1] + (1 - a) * x[:, t]
        Y["EGT"] = _round(y, "EGT")
    elif defect == "D4":
        out = np.empty_like(Y["FF"])
        for e in range(4):
            x = Y["FF"][e]
            slow = BT.lowpass(x, R.RATE, 0.2)
            fast = x - slow
            F = np.fft.rfft(fast)
            ph = rng.uniform(0, 2 * np.pi, F.size)
            ph[0] = 0.0
            pr = np.fft.irfft(np.abs(F) * np.exp(1j * ph), n=fast.size)
            out[e] = slow + (1 - level) * fast + level * pr
        Y["FF"] = _round(out, "FF")
    elif defect == "D5":
        off = engoff(Y)
        for e in range(4):
            x = Y["EGT"][e]
            base = np.median(x[: off.size][off]) if off.sum() >= 8 else np.min(x)
            Y["EGT"][e] = _round(base + (x - base) * (1 + level), "EGT")
    elif defect == "D6":
        for f in ("N1", "N2"):
            q = R.LSB_REC[f]
            m = rng.random(Y[f].shape) < level
            jit = rng.uniform(-d6_half, d6_half, Y[f].shape)
            Y[f] = np.where(m, np.rint(Y[f] / q + jit) * q, Y[f])
    else:
        raise ValueError(defect)
    return Y


def job(args):
    path, root, defect, li = args
    level = LEVELS[defect][li]
    od = os.path.join(root, f"{defect}_{li + 1}")
    name = os.path.basename(path).replace(".mat", ".npz")
    sp, fp = os.path.join(od, "stats", name), os.path.join(od, "feat", name)
    if os.path.exists(sp) and os.path.exists(fp):
        return
    B.set_mask("v2")
    d = R.load(path)
    n = d["n"]
    fid = int(name[:15])
    rng = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(DCODE[defect], li, fid)))
    Yp = perturb({f: np.asarray(d["Y"][f][:, :n], float) for f in B.FAM}, defect, level, rng)
    d["Y"] = Yp
    air = np.all(Yp["N1"] > 25.0, axis=0) & (d["WOW"][:n] == 1)
    B._AIR["mask"] = air
    st = BT.flight_stats(d["Y"], d)
    z = B.pack_stats(st, d["Y"])
    for p, obj in ((sp, z), (fp, B.features(Yp, d, air))):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        tmp = p + ".tmp.npz"
        np.savez_compressed(tmp, **obj)
        os.replace(tmp, p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("flight_list")
    ap.add_argument("out_root")
    ap.add_argument("--only", default=None, help="e.g. D2:4 (defect:level 1-4)")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    files = [x.strip() for x in open(a.flight_list) if x.strip()]
    if a.only:
        dd, ll = a.only.split(":")
        combos = [(dd, int(ll) - 1)]
    else:
        combos = [(dd, li) for dd in LEVELS for li in range(4)]
    jobs = [(f, a.out_root, dd, li) for dd, li in combos for f in files]
    t0 = time.time()
    with Pool(a.workers) as pool:
        for i, _ in enumerate(pool.imap_unordered(job, jobs, chunksize=4)):
            if (i + 1) % 400 == 0 or i + 1 == len(jobs):
                print(f"{i + 1}/{len(jobs)} ({time.time() - t0:.0f} s)", flush=True)


if __name__ == "__main__":
    main()
