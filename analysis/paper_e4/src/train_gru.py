"""E4: train the learned free-run generator G2 (one GRU shared by the four engines) with JAX.

Usage (repository root, build environment used read-only; it has JAX):
    .venv-build/bin/python -I analysis/paper_e4/src/train_gru.py TRAIN_NPZ OUT_NPZ [--steps N] [--smoke]
Hyper-parameters are fixed by analysis/paper_e4/README.md. Adam is written out (no optimiser library).
"""
import argparse
import json
import time

import jax
import jax.numpy as jnp
import numpy as np

SEED = 20261122
H = 64
WIN, BURN = 1440, 240
BATCH = 32
LR, B1, B2, EPS = 1e-3, 0.9, 0.999, 1e-8
CLIP = 1.0
N_VAL = 30


def init(key, nin, nout, h=H):
    ks = jax.random.split(key, 4)
    s = 1.0 / np.sqrt(h)
    return {"Wx": jax.random.uniform(ks[0], (nin, 3 * h), minval=-s, maxval=s),
            "Wh": jax.random.uniform(ks[1], (h, 3 * h), minval=-s, maxval=s),
            "bx": jnp.zeros(3 * h), "bh": jnp.zeros(3 * h),
            "Wo": jax.random.uniform(ks[2], (h, nout), minval=-s, maxval=s), "bo": jnp.zeros(nout)}


def cell(p, h, x):
    gx = x @ p["Wx"] + p["bx"]
    gh = h @ p["Wh"] + p["bh"]
    n = h.shape[-1]
    z = jax.nn.sigmoid(gx[..., :n] + gh[..., :n])
    r = jax.nn.sigmoid(gx[..., n:2 * n] + gh[..., n:2 * n])
    c = jnp.tanh(gx[..., 2 * n:] + r * gh[..., 2 * n:])
    return (1 - z) * c + z * h


def run(p, xs):
    """xs: (T, B, nin) -> (T, B, nout), zero initial state."""
    h0 = jnp.zeros((xs.shape[1], p["Wh"].shape[0]))

    def step(h, x):
        h = cell(p, h, x)
        return h, h @ p["Wo"] + p["bo"]

    _, ys = jax.lax.scan(step, h0, xs)
    return ys


def loss(p, xs, ys):
    return jnp.mean((run(p, xs)[BURN:] - ys[BURN:]) ** 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("train_npz")
    ap.add_argument("out_npz")
    ap.add_argument("--steps", type=int, default=4000)
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    z = np.load(a.train_npz)
    X, Y, start = z["X"], z["Y"], z["start"]
    nf = len(start) - 1
    rng = np.random.default_rng(SEED)
    order = rng.permutation(nf)
    n_val = 1 if a.smoke else N_VAL
    val, tr = order[:n_val], order[n_val:]
    trmask = np.zeros(len(X), bool)
    for i in tr:
        trmask[start[i]:start[i + 1]] = True
    Xt, Yt = X[trmask].reshape(-1, X.shape[-1]), Y[trmask].reshape(-1, Y.shape[-1])
    xm, xs_ = Xt.mean(0), Xt.std(0) + 1e-6
    ym, ys_ = Yt.mean(0), Yt.std(0) + 1e-6
    Xn, Yn = (X - xm) / xs_, (Y - ym) / ys_                      # (N, 4 eng, 4)

    def windows(idx_flights, b, r):
        out_x, out_y = [], []
        for _ in range(b):
            f = idx_flights[r.integers(len(idx_flights))]
            s0, s1 = start[f], start[f + 1]
            t = r.integers(s0, max(s0 + 1, s1 - WIN))
            e = r.integers(4)
            out_x.append(Xn[t:t + WIN, e])
            out_y.append(Yn[t:t + WIN, e])
        return jnp.asarray(np.stack(out_x, 1)), jnp.asarray(np.stack(out_y, 1))

    vr = np.random.default_rng(SEED + 1)
    VX, VY = windows(val, 256 if not a.smoke else 8, vr)        # fixed validation windows
    p = init(jax.random.PRNGKey(SEED), X.shape[-1], Y.shape[-1])
    m = jax.tree_util.tree_map(jnp.zeros_like, p)
    v = jax.tree_util.tree_map(jnp.zeros_like, p)
    vg = jax.jit(jax.value_and_grad(loss))
    vl = jax.jit(loss)

    @jax.jit
    def update(p, m, v, g, t):
        gn = jnp.sqrt(sum(jnp.sum(x ** 2) for x in jax.tree_util.tree_leaves(g)))
        sc = jnp.minimum(1.0, CLIP / (gn + 1e-12))
        g = jax.tree_util.tree_map(lambda x: x * sc, g)
        m = jax.tree_util.tree_map(lambda a_, b_: B1 * a_ + (1 - B1) * b_, m, g)
        v = jax.tree_util.tree_map(lambda a_, b_: B2 * a_ + (1 - B2) * b_ ** 2, v, g)
        mh = jax.tree_util.tree_map(lambda a_: a_ / (1 - B1 ** t), m)
        vh = jax.tree_util.tree_map(lambda a_: a_ / (1 - B2 ** t), v)
        p = jax.tree_util.tree_map(lambda a_, b_, c_: a_ - LR * b_ / (jnp.sqrt(c_) + EPS), p, mh, vh)
        return p, m, v, gn

    best, best_p, hist = np.inf, p, []
    t0 = time.time()
    tr_rng = np.random.default_rng(SEED + 2)
    for step in range(1, a.steps + 1):
        bx, by = windows(tr, BATCH, tr_rng)
        lval, g = vg(p, bx, by)
        p, m, v, gn = update(p, m, v, g, step)
        if step % 100 == 0 or step == a.steps or (a.smoke and step % 10 == 0):
            val_loss = float(vl(p, VX, VY))
            hist.append({"step": step, "train": float(lval), "val": val_loss, "grad_norm": float(gn),
                         "s": round(time.time() - t0, 1)})
            print(hist[-1], flush=True)
            if val_loss < best:
                best, best_p = val_loss, p
    out = {k: np.asarray(x) for k, x in best_p.items()}
    np.savez(a.out_npz, **out, xm=xm, xs=xs_, ym=ym, ys=ys_, val_flights=np.array(val), best_val=best,
             hist=json.dumps(hist))
    print(f"best validation loss {best:.4f}; saved {a.out_npz}")


if __name__ == "__main__":
    main()
