"""E4: generate G2 (learned free-run GRU) engine channels for real flights and build E2 statistics/features.

Usage (repository root, analysis environment):
    .venv-settling/bin/python -I analysis/paper_e4/src/gen.py WEIGHTS_NPZ FLIGHT_LIST OUT_DIR [--workers N]
Writes OUT_DIR/{stats,feat}/<flight>.npz (airborne rule v2, as E2). The forward pass is plain numpy and
mirrors train_gru.cell exactly. Plan: analysis/paper_e4/README.md.
"""
import argparse
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "analysis", "paper_e2", "src"))
sys.path.insert(0, HERE)
import build as B  # noqa: E402
import prep  # noqa: E402

R, BT = B.R, B.BT
_W = {}


def _sig(x):
    return 1.0 / (1.0 + np.exp(-x))


def generate(W, X):
    """X: (n, 4 engines, 4 inputs) raw -> (n, 4, 4) outputs in engineering units, rounded to the recorder step."""
    Xn = ((X - W["xm"]) / W["xs"]).astype(np.float64)
    n, E, _ = Xn.shape
    h = np.zeros((E, W["Wh"].shape[0]))
    nh = h.shape[1]
    gx_all = Xn @ W["Wx"] + W["bx"]                     # (n, E, 3h)
    out = np.empty((n, E, W["Wo"].shape[1]))
    for t in range(n):
        gx = gx_all[t]
        gh = h @ W["Wh"] + W["bh"]
        z = _sig(gx[:, :nh] + gh[:, :nh])
        r = _sig(gx[:, nh:2 * nh] + gh[:, nh:2 * nh])
        c = np.tanh(gx[:, 2 * nh:] + r * gh[:, 2 * nh:])
        h = (1 - z) * c + z * h
        out[t] = h @ W["Wo"] + W["bo"]
    Y = out * W["ys"] + W["ym"]
    for j, f in enumerate(R.FAM):
        q = R.LSB_REC[f]
        Y[..., j] = np.rint(Y[..., j] / q) * q
    return Y


def _init(wpath):
    z = np.load(wpath)
    _W.update({k: z[k].astype(np.float64) for k in ("Wx", "Wh", "bx", "bh", "Wo", "bo", "xm", "xs", "ym", "ys")})


def job(args):
    path, out_dir = args
    name = os.path.basename(path).replace(".mat", ".npz")
    sp, fp = os.path.join(out_dir, "stats", name), os.path.join(out_dir, "feat", name)
    if os.path.exists(sp) and os.path.exists(fp):
        return name
    B.set_mask("v2")
    d = R.load(path)
    n = d["n"]
    X, _ = prep.flight_arrays(d)
    G = generate(_W, X)                                 # (n, 4, 4)
    d["Y"] = {f: G[:, :, j].T.copy() for j, f in enumerate(R.FAM)}
    air = np.all(d["Y"]["N1"] > 25.0, axis=0) & (d["WOW"][:n] == 1)
    B._AIR["mask"] = air
    st = BT.flight_stats(d["Y"], d)
    z = B.pack_stats(st, d["Y"])
    for p, obj in ((sp, z), (fp, B.features(d["Y"], d, air))):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        tmp = p + ".tmp.npz"
        np.savez_compressed(tmp, **obj)
        os.replace(tmp, p)
    return name


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("weights")
    ap.add_argument("flight_list")
    ap.add_argument("out_dir")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    files = [x.strip() for x in open(a.flight_list) if x.strip()]
    t0 = time.time()
    with Pool(a.workers, initializer=_init, initargs=(a.weights,)) as pool:
        for i, _ in enumerate(pool.imap_unordered(job, [(f, a.out_dir) for f in files])):
            if (i + 1) % 20 == 0 or i + 1 == len(files):
                print(f"{i + 1}/{len(files)} ({time.time() - t0:.0f} s)", flush=True)


if __name__ == "__main__":
    main()
