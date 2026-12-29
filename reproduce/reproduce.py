"""Re-run experiments E0, E2, E3 and E4 from the packed per-flight statistics and compare with the stored results.

Usage:
    python reproduce/reproduce.py            quick check: the first draws of every experiment (about a minute)
    python reproduce/reproduce.py --full     every draw (several minutes on 8 cores)

The estimator, the classifiers, the random draws and the seeds are those of the original programs in analysis/.
Only the file loading is replaced. TSTR is refitted in double precision from per-flight sums and compared with the
corrected values (ERRATA.md); it agrees to rounding, not to the bit.
"""

import argparse
import csv
import os
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(REPO, "analysis", "paper_e4", "src")]
import e4 as E4  # noqa: E402
import perflight as PF  # noqa: E402

E3, E2, E0 = E4.E3, E4.E3.E2, E4.E3.E0
A = os.path.join(REPO, "analysis")
SPLITS = list(csv.DictReader(open(os.path.join(A, "settling_experiment", "results", "splits.csv"))))
FILES = [r["file"] for r in SPLITS]


def flight_set(pack, files):
    P = PF.load_pack(pack)
    out = {}
    for f in files:
        stats, feat = P[f[:-4]]
        out[f] = E3.assemble(stats, feat, f, (pack, f[:-4]))
    return out


def lines(*path):
    return [x.strip() for x in open(os.path.join(A, *path)) if x.strip()]


# ------------------------------------------------------------------ one initialiser per experiment (per worker)
def init(exp):
    warnings.filterwarnings("ignore")
    E3.tstr = lambda train, test: PF.tstr_r2(
        [f["stats"]["_b9_path"] for f in train], [f["stats"]["_b9_path"] for f in test]
    )
    if exp == "E0":
        lists = ("settling_experiment_round2", "results", "holdout_652")
        H, P = lines(*lists, "list_holdout.txt"), lines(*lists, "list_partner.txt")
        packs = [("e0_real_holdout", H), ("e0_real_partner", P), ("e0_S_R2b_prior", H)]
        data = (H, P, *([PF.load_pack(p)[f.replace(".mat", "")][0] for f in fs] for p, fs in packs))
        E0._G["data"] = data
        E0._G["comp"], _ = E0.comparisons(*data)
        return
    real = flight_set("real_491", FILES)
    scale = E0.ref_scale([real[f]["stats"] for f in FILES])
    if exp == "E2":
        F = [{**real[r["file"]], "tail": r["tail"], "year": int(r["year"]), "month": int(r["month"])} for r in SPLITS]
        E2._G.update(F=F, scale=scale)
        E2._G["P"], E2._G["spec"] = E2.pools(F)
        return
    E3._G["scale"] = scale
    tail = {t: [r["file"] for r in SPLITS if r["tail"] == t] for t in ("652", "687")}
    if exp == "E4":
        E4._G.update(real=real, f652=tail["652"], f687=tail["687"])
        E4._G.update(G1=flight_set("G1_greybox", tail["652"]), G2=flight_set("G2_gru", tail["652"]))
        return
    ref, cand = lines("paper_e3", "ref_half.txt"), lines("paper_e3", "cand_half.txt")
    pick = lambda t, ok: [r["file"] for r in SPLITS if r["tail"] == t and ok(r["year"], int(r["month"]))]  # noqa: E731
    pools = {
        "A687": pick("687", lambda y, m: m in (4, 5)),
        "BAR": pick("652", lambda y, m: y == "2003" and m == 7),
        "W652": pick("652", lambda y, m: y == "2010"),
    }
    pert = {f"{d}_{i}": flight_set(f"{d}_{i}", cand) for d in E3.DEFECTS for i in range(1, 5)}
    E3._G.update(real=real, ref=ref, cand=cand, pools=pools, pert=pert)


def job(task):
    kind, arg = task
    if kind == "E0":
        return E0.job(arg)
    if kind == "E2 classifiers":
        return [E2.job_auc(arg)]
    if kind == "E2 battery":
        return E2.job_bat(arg)
    return E3.job((arg, False)) if kind == "E3" else E4.job(arg)


# ------------------------------------------------------------------ tasks and comparison
def tasks(full):
    if full:
        grid = {c: E0.N_GRID for c in ("null_652", "null_687", "temp_687", "sim_652")}
        grid |= {"era_652": E0.N_GRID[:-1], "cross": E0.N_GRID + E0.N_CROSS_EXTRA}
    else:
        grid = {"null_652": [10], "cross": [10]}
    names = ["null_652", "null_687", "temp_687", "era_652", "cross", "sim_652"]
    draws = E0.N_DRAWS if full else 5
    e0 = [("E0", (c, n, draws, E0.N_SPLITS, (names.index(c), n), "v1")) for c in names for n in grid.get(c, [])]
    auc = [
        ("E2 classifiers", (c, d, f, k))
        for c in E2.COMPS
        for d in range(E2.N_DRAWS if full else 1)
        for f in E2.FEATSETS
        for k in E2.CLFS
    ]
    bat = [
        ("E2 battery", (c, d))
        for c in E2.COMPS
        for d in range((E2.N_BAT_NULL_DRAWS if c[0] == "N" else E2.N_BAT_DRAWS) if full else 2)
    ]
    n = E3.N_DRAWS if full else 1
    return {"E0": e0, "E2": auc + bat, "E3": [("E3", d) for d in range(n)], "E4": [("E4", d) for d in range(max(n, 2))]}


STORED = {
    "E0": ("paper_e0/results/e0_draws.csv", ("comparison", "n", "draw", "test")),
    "E2 classifiers": ("paper_e2/results/e2_auc.csv", ("comparison", "draw", "featset", "clf")),
    "E2 battery": ("paper_e0c/results/e2_battery.csv", ("comparison", "draw", "test")),
    "E3": ("paper_e0c/results/e3/e3_measures.csv", ("candidate", "draw")),
    "E4": ("paper_e0c/results/e4/e4_measures.csv", ("candidate", "draw")),
}


CORRECTED = os.path.join(A, "paper_e3", "results", "tstr_double_precision.csv")


def compare(kind, rows):
    path, keys = STORED[kind]
    stored = {tuple(r[k] for k in keys): r for r in csv.DictReader(open(os.path.join(A, path)))}
    for r in csv.DictReader(open(CORRECTED)):
        if r["experiment"] == kind:
            stored[(r["candidate"], r["draw"])]["tstr_r2"] = r["double_precision"]
    res = {"values": 0, "identical": 0, "max": 0.0, "tstr": 0, "tstr_max": 0.0}
    for r in rows:
        ref = stored[tuple(str(r[k]) for k in keys)]
        for k, v in r.items():
            if k in keys:
                continue
            old = float(ref[k])
            diff = 0.0 if (np.isnan(old) and np.isnan(v)) else abs(old - v)
            if k == "tstr_r2":
                res["tstr"] += 1
                res["tstr_max"] = max(res["tstr_max"], diff / max(1.0, abs(old)))
            else:
                res["values"] += 1
                res["identical"] += diff == 0
                res["max"] = max(res["max"], diff)
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--full", action="store_true", help="every draw instead of the first ones")
    ap.add_argument("--workers", type=int, default=max(1, min(8, (os.cpu_count() or 2) - 1)))
    a = ap.parse_args()
    t0, bad = time.time(), False
    print(f"{'experiment':<16}{'values':>9}{'identical':>11}{'largest gap':>13}{'TSTR values':>13}{'largest gap':>13}")
    for exp, todo in tasks(a.full).items():
        got = {}
        with ProcessPoolExecutor(min(a.workers, len(todo)), initializer=init, initargs=(exp,)) as ex:
            for (kind, _), rows in zip(todo, ex.map(job, todo)):
                got.setdefault(kind, []).extend(rows)
        for kind, rows in got.items():
            r = compare(kind, rows)
            bad |= r["max"] > 1e-6 or r["tstr_max"] > 1e-6
            t = f"{r['tstr']:>13,}{r['tstr_max']:>13.1e}" if r["tstr"] else ""
            print(f"{kind:<16}{r['values']:>9,}{r['identical']:>11,}{r['max']:>13.1e}{t}", flush=True)
    print(("DIFFERENCES FOUND" if bad else "All values agree with the stored results") + f" ({time.time() - t0:.0f} s)")
    sys.exit(bad)


if __name__ == "__main__":
    main()
