"""E4: training arrays for the learned generator (G2) from the 687-CAL flights.

Usage (repository root, analysis environment):
    .venv-settling/bin/python -I analysis/paper_e4/src/prep.py OUT_NPZ [--limit N]
Writes concatenated 4 Hz inputs (lever angle per engine, altitude, Mach, total air temperature) and outputs
(N1, N2, EGT, FF per engine) with flight boundaries. Plan: analysis/paper_e4/README.md.
"""
import argparse
import os
import sys

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "analysis", "settling_experiment_round2", "src"))
import r2common as R  # noqa: E402

MAT = os.path.join(REPO, "research_sources", "datasets", "dashlink_tail687", "raw", "mat")


def flight_arrays(d):
    """(n, 4 engines, 4 inputs) and (n, 4 engines, 4 outputs), float32."""
    n = d["n"]
    common = np.stack([d["ALT"][:n], d["MACH"][:n], d["TAT"][:n]], axis=1)       # (n, 3)
    X = np.stack([np.concatenate([d["PLA"][e, :n, None], common], axis=1) for e in range(4)], axis=1)
    Y = np.stack([np.stack([d["Y"][f][e, :n] for f in R.FAM], axis=1) for e in range(4)], axis=1)
    return X.astype(np.float32), Y.astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_npz")
    ap.add_argument("--limit", type=int, default=None)
    a = ap.parse_args()
    files = R.cal_files()
    assert len(files) == 152, len(files)
    if a.limit:
        files = files[: a.limit]
    Xs, Ys, start = [], [], [0]
    for f in files:
        X, Y = flight_arrays(R.load(os.path.join(MAT, f)))
        Xs.append(X)
        Ys.append(Y)
        start.append(start[-1] + len(X))
    np.savez_compressed(a.out_npz, X=np.concatenate(Xs), Y=np.concatenate(Ys), start=np.array(start),
                        files=np.array(files))
    print(f"{len(files)} flights, {start[-1]} samples ({start[-1] / 4 / 3600:.1f} h)")


if __name__ == "__main__":
    main()
