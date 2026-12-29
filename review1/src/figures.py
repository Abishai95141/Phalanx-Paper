"""Figures for the Review 1 report, drawn from committed result files and one extracted flight trace.

Usage (repository root):
  .venv-settling/bin/python -I review1/src/figures.py analysis TRACE_NPZ review1/figures
"""
import csv
import json
import os
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

W = 6.27  # text width of the report, inches
NAVY, BLUE, ORANGE, AQUA = "#1f3a5f", "#2a78d6", "#eb6834", "#1baf7a"
INK, INK2, GRID, TINT, WARM = "#16202c", "#52514e", "#dcdfe4", "#eef3f9", "#fdeee6"
RED, INC, PASS = "#d03b3b", "#e3e5e8", "#eaf6ef"
plt.rcParams.update({
    "font.family": "Arial", "font.size": 8.5, "axes.labelsize": 8.5, "axes.titlesize": 9, "xtick.labelsize": 8,
    "ytick.labelsize": 8, "legend.fontsize": 8, "axes.linewidth": 0.6, "axes.edgecolor": INK2, "text.color": INK,
    "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
    "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlelocation": "left", "mathtext.fontset": "stixsans",
})
PARTS = ["B1_fast", "B1_slow", "B2", "B3i", "B3ii", "B4", "B5i", "B5ii", "B5iii"]
NAME = {"B1_fast": "B1 fast", "B1_slow": "B1 slow", "B2": "B2", "B3i": "B3 (i)", "B3ii": "B3 (ii)", "B4": "B4",
        "B5i": "B5 (i)", "B5ii": "B5 (ii)", "B5iii": "B5 (iii)", "B6": "B6"}


def save(fig, out, name):
    fig.savefig(os.path.join(out, name + ".png"), dpi=300, facecolor="white")
    plt.close(fig)


def canvas(h, w=W):
    """Axes in inches, origin at the lower left."""
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, title, body=None, fc="white", ec=NAVY, tc=NAVY, bc=INK, fs=8.5, bs=7.5, lw=0.9, dash=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.06", fc=fc, ec=ec, lw=lw,
                                ls=(0, (3, 2)) if dash else "-"))
    if body is None:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=fs, fontweight="bold", color=tc,
                linespacing=1.25)
    else:
        nt, nb = title.count("\n") + 1, body.count("\n") + 1
        ht, hb = nt * fs * 1.25 / 72, nb * bs * 1.3 / 72
        top = y + h / 2 + (ht + hb + 0.04) / 2
        ax.text(x + w / 2, top, title, ha="center", va="top", fontsize=fs, fontweight="bold", color=tc,
                linespacing=1.2)
        ax.text(x + w / 2, top - ht - 0.04, body, ha="center", va="top", fontsize=bs, color=bc, linespacing=1.25)


def arrow(ax, x0, y0, x1, y1, color=INK2, lw=1.0, cs="arc3"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=8, lw=lw, color=color,
                                 shrinkA=0, shrinkB=0, connectionstyle=cs))


# ---------------------------------------------------------------------------------- Fig. 1.1
def trace(path, out, name="fig1_1_trace", size=(W, 4.0), fs=None, adj=(0.115, 0.925, 0.88, 0.105)):
    if fs:
        plt.rcParams.update({k: fs for k in ("font.size", "axes.labelsize", "xtick.labelsize", "ytick.labelsize", "legend.fontsize", "axes.titlesize")})
    z = np.load(path)
    t = z["t"] / 60
    on = z["alt"] > 0
    i0 = np.argmax(z["real_N1"] > 60) - 4 * 60          # one minute before take-off power
    i1 = len(t) - np.argmax(z["alt"][::-1] > z["alt"][-1] + 150)
    s = slice(i0, i1)
    tt = t[s] - t[i0]
    fig, ax = plt.subplots(3, 2, figsize=size, gridspec_kw={"width_ratios": [2.5, 1], "wspace": 0.12,
                                                                "hspace": 0.16}, sharex="col")
    zw = (49.0, 53.0)
    for r, (c, lab) in enumerate((("N1", "Fan speed N1\n(% rpm)"), ("EGT", "Exhaust gas\ntemperature (°C)"),
                                  ("FF", "Fuel flow\n(lb/h)")) if fs is None else (
                                 ("N1", "N1 (%)"), ("EGT", "EGT (°C)"), ("FF", "Fuel (lb/h)"))):
        for j in (0, 1):
            a = ax[r, j]
            for k, col, lw, nm in (("g1", ORANGE, 0.8, "G1 grey-box"), ("g2", BLUE, 0.8, "G2 neural network"),
                                   ("real", INK, 0.9, "Recorded flight")):
                a.plot(tt, z[f"{k}_{c}"][s], color=col, lw=lw * (1.7 if fs else 1), label=nm, zorder=3 if k == "real" else 2)
            a.grid(True, color=GRID, lw=0.5)
            a.set_axisbelow(True)
        m = (tt >= zw[0]) & (tt <= zw[1])
        v = np.concatenate([z[f"{k}_{c}"][s][m] for k in ("real", "g1", "g2")])
        pad = 0.08 * (v.max() - v.min())
        ax[r, 1].set_xlim(*zw)
        ax[r, 1].set_ylim(v.min() - pad, v.max() + pad)
        ax[r, 1].yaxis.tick_right()
        ax[r, 1].spines["right"].set_visible(True)
        ax[r, 1].spines["left"].set_visible(False)
        ax[r, 0].axvspan(*zw, color=TINT, zorder=0)
        ax[r, 0].set_ylabel(lab)
        ax[r, 0].yaxis.set_label_coords(-0.115 if fs is None else -0.1, 0.5)
    ax[0, 0].set_xlim(0, tt[-1])
    ax[0, 0].set_title("Whole flight")
    ax[0, 1].set_title("Four minutes, enlarged")
    ax[2, 0].set_xlabel("Minutes from one minute before take-off power")
    ax[2, 1].set_xlabel("Minutes")
    h, lb = ax[0, 0].get_legend_handles_labels()
    fig.legend([h[2], h[0], h[1]], [lb[2], lb[0], lb[1]], loc="upper center", ncol=3, frameon=False,
               bbox_to_anchor=(0.5, 1.005), handlelength=1.6)
    fig.subplots_adjust(left=adj[0], right=adj[1], top=adj[2], bottom=adj[3])
    save(fig, out, name)
    print("trace", z["name"], "flight minutes shown", round(tt[-1], 1), on.sum())


# ---------------------------------------------------------------------------------- Fig. 2.1
def reference(res, out):
    rows = list(csv.DictReader(open(os.path.join(res, "paper_e2", "results", "e2_auc.csv"))))
    G = [("Same aircraft, same period\n(random split)", ("N687", "N652"), AQUA),
         ("Same aircraft, months\nor years apart", ("T687", "E652"), BLUE),
         ("Two different aircraft\nof the same type", ("XS", "XW"), ORANGE)]
    fig, ax = plt.subplots(figsize=(W, 2.35))
    for i, (lab, comps, col) in enumerate(G):
        v = []
        for c in comps:
            for f in ("L0", "L1", "L2", "L3", "D-ENGOFF"):
                for k in ("LR", "GB"):
                    x = [float(r["auc"]) for r in rows if (r["comparison"], r["featset"], r["clf"]) == (c, f, k)]
                    v.append(np.mean(x))
        v = np.array(v)
        y = 2 - i
        ax.plot([v.min(), v.max()], [y, y], color=col, lw=9, alpha=0.22, solid_capstyle="round", zorder=1)
        ax.scatter(v, np.full(v.size, y) + np.linspace(-0.13, 0.13, v.size)[np.argsort(np.argsort(v % 0.013))],
                   s=20, color=col, ec="white", lw=0.5, zorder=3)
        ax.text((v.min() + v.max()) / 2, y + 0.33, f"{v.min():.2f} to {v.max():.2f}", ha="center", fontsize=8.5,
                color=INK, fontweight="bold")
        print("reference", lab.replace("\n", " "), v.size, round(v.min(), 3), round(v.max(), 3))
    ax.axvline(0.5, color=INK2, lw=0.8)
    ax.axvline(0.65, color=RED, lw=0.9, ls=(0, (4, 2)))
    ax.text(0.5, 2.78, "chance", ha="center", fontsize=8, color=INK2)
    ax.text(0.655, 2.78, "fixed limit used when there is no bar, 0.65", ha="left", fontsize=8, color=RED)
    ax.set_yticks([2, 1, 0], [g[0] for g in G], color=INK)
    ax.set_ylim(-0.45, 2.75)
    ax.set_xlim(0.4, 1.02)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.grid(True, axis="x", color=GRID, lw=0.5)
    ax.set_axisbelow(True)
    ax.set_xlabel("Classifier AUC, real flights against real flights (1.00 = told apart every time)")
    fig.subplots_adjust(left=0.235, right=0.985, top=0.9, bottom=0.2)
    save(fig, out, "fig2_1_reference")


# ---------------------------------------------------------------------------------- Fig. 2.2
def design(out):
    fig, ax = canvas(3.55)
    cols = [(0.05, 1.82), (2.22, 1.82), (4.4, 1.82)]
    for (x, w), n, t in zip(cols, "123", ("Draw three sets", "Measure both against R", "Compare, 20 times")):
        ax.add_patch(plt.Circle((x + 0.11, 3.38), 0.105, color=NAVY))
        ax.text(x + 0.11, 3.375, n, color="white", ha="center", va="center", fontsize=8.5, fontweight="bold")
        ax.text(x + 0.29, 3.375, t, va="center", fontsize=9.5, fontweight="bold", color=NAVY)
    x, w = cols[0]
    box(ax, x, 2.33, w, 0.8, "Reference R", "40 real flights of the\ntarget aircraft", fc=TINT)
    box(ax, x, 1.31, w, 0.8, "Candidate C", "40 flights: generated,\ndefective or real", fc="white")
    box(ax, x, 0.29, w, 0.8, "Bar B", "40 real flights of\nanother aircraft", fc=WARM, ec=ORANGE, tc="#a33f12")
    x2, w2 = cols[1]
    box(ax, x2, 2.33, w2, 0.8, "Behavioural battery", "nine parts, cross-\nvalidated distance", fc=NAVY, tc="white",
        bc="white")
    box(ax, x2, 1.31, w2, 0.8, "Classifier", "can it tell the two\nsets apart? (AUC)")
    box(ax, x2, 0.29, w2, 0.8, "TSTR", "train on the set,\ntest on R (R²)")
    for yb in (2.73, 1.71, 0.69):
        ax.plot([x + w, x + w + 0.12], [yb, yb], color=INK2, lw=1)
    ax.plot([x + w + 0.12] * 2, [0.69, 2.73], color=INK2, lw=1)
    for yb in (2.73, 1.71, 0.69):
        arrow(ax, x + w + 0.12, yb, x2 - 0.03, yb)
        ax.plot([x2 + w2, x2 + w2 + 0.13], [yb, yb], color=INK2, lw=1)
    ax.plot([x2 + w2 + 0.13] * 2, [0.69, 2.73], color=INK2, lw=1)
    x3, w3 = cols[2]
    arrow(ax, x2 + w2 + 0.13, 1.71, x3 - 0.03, 1.71)
    ax.add_patch(FancyBboxPatch((x3, 0.29), w3, 2.84, boxstyle="round,pad=0,rounding_size=0.06", fc="#f7f8fa",
                                ec=NAVY, lw=0.9))
    cx = x3 + w3 / 2
    ax.text(cx, 2.93, "Difference in each draw", ha="center", fontsize=8.5, fontweight="bold", color=NAVY)
    ax.text(cx, 2.73, "Δ = m(C, R) − m(B, R)", ha="center", fontsize=8.5)
    ax.plot([cx, cx], [0.62, 2.5], color=INK2, lw=0.9)
    ax.text(cx, 0.46, "0", ha="center", va="center", fontsize=8.5, color=INK2)
    ax.text(cx - 0.42, 0.46, "closer", ha="center", va="center", fontsize=7.5, color=INK2)
    ax.text(cx + 0.45, 0.46, "further", ha="center", va="center", fontsize=7.5, color=INK2)
    for yv, a, b, col, lab, sub in ((2.1, 0.12, 0.72, RED, "FAIL", "worse than the bar"),
                                    (1.5, -0.38, 0.38, "#7b8089", "INCONCLUSIVE", "interval spans zero"),
                                    (0.9, -0.72, -0.12, "#0f8a5b", "PASS", "closer than the bar")):
        ax.plot([cx + a, cx + b], [yv, yv], color=col, lw=3.6, solid_capstyle="butt")
        ax.text(cx, yv + 0.19, lab, ha="center", va="center", fontsize=8.5, fontweight="bold", color=col,
                bbox=dict(fc="#f7f8fa", ec="none", pad=1))
        ax.text(cx, yv - 0.13, sub, ha="center", va="center", fontsize=7.2, color=INK2,
                bbox=dict(fc="#f7f8fa", ec="none", pad=0.6))
    ax.text(W / 2, 0.09, "Bars show the 5th to 95th percentile of Δ over the 20 draws. For TSTR the sign is reversed.",
            ha="center", fontsize=7.8, color=INK2)
    save(fig, out, "fig2_2_design")


# ---------------------------------------------------------------------------------- Fig. 2.3
def e0(res):
    V = {}
    for r in csv.DictReader(open(os.path.join(res, "paper_e0", "results", "e0_draws.csv"))):
        V.setdefault((r["comparison"], int(r["n"]), r["test"]), []).append((float(r["old"]), float(r["new"])))
    return {k: np.array(v) for k, v in V.items()}


def estimator(res, out):
    V = e0(res)
    fig = plt.figure(figsize=(W, 2.55))
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 1.05], wspace=0.5, left=0.085, right=0.985, top=0.76,
                          bottom=0.175)
    axs = [fig.add_subplot(gs[0, i]) for i in range(3)]
    comps = [("cross", "Two aircraft (687 vs 652)", ORANGE, "o"), ("null_652", "Same aircraft, 652 split", BLUE, "s"),
             ("null_687", "Same aircraft, 687 split", AQUA, "^")]
    for j, title in enumerate(("Before: plug-in", "After: cross-validated")):
        ax = axs[j]
        for c, lab, col, mk in comps:
            ns = sorted(k[1] for k in V if k[0] == c and k[2] == "B1_fast")
            m = np.array([V[(c, n, "B1_fast")][:, j].mean() for n in ns]) * (1e3 if j else 1)
            h = np.array([1.96 * V[(c, n, "B1_fast")][:, j].std(ddof=1) / len(V[(c, n, "B1_fast")]) ** 0.5
                          for n in ns]) * (1e3 if j else 1)
            ax.fill_between(ns, m - h, m + h, color=col, alpha=0.2, lw=0)
            ax.plot(ns, m, color=col, marker=mk, ms=3.6, lw=1.3, label=lab)
        ax.set_xscale("log")
        ax.set_xticks([10, 20, 55, 110], ["10", "20", "55", "110"])
        ax.minorticks_off()
        ax.set_xlabel("Flights per set")
        ax.set_title(title, pad=5)
        ax.grid(True, axis="y", color=GRID, lw=0.5)
        ax.set_axisbelow(True)
    axs[0].set_ylim(0, 0.07)
    axs[0].set_ylabel("Distance, B1 fast")
    axs[1].set_ylim(-0.6, 4.6)
    axs[1].axhline(0, color=INK2, lw=0.7)
    axs[1].set_ylabel("Squared distance (thousandths)")
    ax = axs[2]
    parts = ["B1_fast", "B1_slow", "B2", "B3i", "B3ii", "B4", "B5i", "B5ii", "B6"]
    sh = [100 * V[("null_652", 55, p)][:, 0].mean() / V[("cross", 55, p)][:, 0].mean() for p in parts]
    y = np.arange(len(parts))[::-1]
    ax.barh(y, sh, height=0.62, color=NAVY)
    for yi, v in zip(y, sh):
        ax.text(v + 2, yi, f"{v:.0f}", va="center", fontsize=7.8, color=INK)
    ax.set_yticks(y, [NAME[p] for p in parts], color=INK)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, 112)
    ax.set_xticks([0, 50, 100])
    ax.set_xlabel("% of the old bar")
    ax.set_title("Sampling floor, 55 flights", pad=5, x=-0.3)
    ax.grid(True, axis="x", color=GRID, lw=0.5)
    ax.set_axisbelow(True)
    h, lb = axs[0].get_legend_handles_labels()
    fig.legend(h, lb, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.02), columnspacing=1.6,
               handlelength=1.6)
    save(fig, out, "fig2_3_estimator")
    print("floor", {p: round(v, 1) for p, v in zip(parts, sh)})


# ---------------------------------------------------------------------------------- Fig. 2.4
def verdicts(res, out):
    S = json.load(open(os.path.join(res, "paper_e0c", "results", "e3", "e3_summary.json")))["flags"]
    blocks = [("Real flights", [("L0_same", "687, same period"), ("A687", "687, Apr–May 2001"),
                                ("W652", "652, Jan–Mar 2010")])]
    for d, lab, lv in (("D1", "D1  Noise (recorder steps)", "0.5 1 2 4"), ("D2", "D2  Fuel-flow delay (s)", "0.25 0.5 1 2"),
                       ("D3", "D3  EGT lag (s)", "0.5 1 2 4"), ("D4", "D4  Fuel-flow decoupling", "0.25 0.5 0.75 1"),
                       ("D5", "D5  EGT gain (%)", "+1 +2 +4 +8"), ("D6", "D6  Texture only", "0.25 0.5 0.75 1")):
        blocks.append((lab, [(f"{d}_{i}", x) for i, x in enumerate(lv.split(), 1)]))
    cols = PARTS + ["battery", "auc_L0_GB_ref_flag", "auc_L2_LR_ref_flag", "tstr_ref_flag", "auc_L0_GB_unref_flag"]
    heads = [NAME[p] for p in PARTS] + ["Battery\noverall", "Boosting", "Logistic", "TSTR", "Boosting"]
    cw, ch, x0 = 0.302, 0.152, 1.72
    xp, x = [], x0
    for j in range(len(cols)):
        if j in (9, 10, 13):
            x += 0.07
        xp.append(x)
        x += cw
    H = 0.86 + sum(ch * len(b[1]) + 0.055 for b in blocks) + 0.28
    fig, ax = canvas(H)
    y = H - 0.86
    for j, h in enumerate(heads):
        ax.text(xp[j] + cw / 2, y + 0.05, h, rotation=90, ha="center", va="bottom", fontsize=7.6, linespacing=1.0)
    for a, b, t in ((0, 8, "Behavioural battery, part by part"), (10, 12, "Against the bar"), (13, 13, "No bar")):
        xa, xb = xp[a], xp[b] + cw
        ax.text((xa + xb) / 2, H - 0.1, t, ha="center", va="center", fontsize=8, fontweight="bold", color=NAVY)
        ax.plot([xa + 0.03, xb - 0.03], [H - 0.2] * 2, color=NAVY, lw=0.8)
    for lab, rows in blocks:
        ax.text(0.04, y - ch * 0.5, lab, va="center", fontsize=7.8, fontweight="bold", color=NAVY)
        for i, (k, lv) in enumerate(rows):
            f = S[k]
            yy = y - ch * (i + 1)
            if lab == "Real flights":
                if i == 0:
                    ax.texts[-1].set_text("")
                ax.text(x0 - 0.06, yy + ch / 2, "Real " + lv, ha="right", va="center", fontsize=7.6)
            else:
                ax.text(x0 - 0.06, yy + ch / 2, lv, ha="right", va="center", fontsize=7.6)
            for j, c in enumerate(cols):
                if c in PARTS:
                    fc, t, tc = {"FAIL": (RED, "F", "white"), "INCONCLUSIVE": (INC, "I", INK2),
                                 "PASS": (PASS, "P", "#2c6b4c")}[f["battery_parts"][c]]
                else:
                    flag = f["battery_flag"] if c == "battery" else f[c]
                    fc, t, tc = (RED, "flag", "white") if flag else (PASS, "–", "#2c6b4c")
                ax.add_patch(Rectangle((xp[j] + 0.008, yy + 0.006), cw - 0.016, ch - 0.012, fc=fc, lw=0))
                ax.text(xp[j] + cw / 2, yy + ch / 2 - 0.004, t, ha="center", va="center", fontsize=7, color=tc,
                        fontweight="bold" if fc == RED else "normal")
        y -= ch * len(rows) + 0.055
    xk = 0.95
    for fc, t, tc, d in ((RED, "F", "white", "FAIL / flagged"), (INC, "I", INK2, "INCONCLUSIVE"),
                         (PASS, "P", "#2c6b4c", "PASS / not flagged")):
        ax.add_patch(Rectangle((xk, 0.06), 0.2, 0.15, fc=fc, lw=0))
        ax.text(xk + 0.1, 0.13, t, ha="center", va="center", fontsize=7, color=tc)
        ax.text(xk + 0.27, 0.13, d, va="center", fontsize=8)
        xk += 1.65
    save(fig, out, "fig2_4_verdicts")


# ---------------------------------------------------------------------------------- Fig. 2.5
def generators(res, out):
    rows = list(csv.DictReader(open(os.path.join(res, "paper_e0c", "results", "e4", "e4_measures.csv"))))
    S = json.load(open(os.path.join(res, "paper_e0c", "results", "e4", "e4_summary.json")))["results"]

    def arr(c, k):
        return np.array([float(r[k]) for r in sorted((r for r in rows if r["candidate"] == c),
                                                     key=lambda r: int(r["draw"]))])
    parts = ["B1_fast", "B2", "B3i", "B4", "B5i", "B5iii"]
    desc = ["coupling", "lead–lag", "dynamics", "causal order", "fuel-flow law", "level"]
    fig, ax = plt.subplots(figsize=(W, 2.95))
    for i, p in enumerate(parts):
        b = arr("BAR", f"bat_{p}")
        r = b / np.median(b)
        lo, hi = np.percentile(r, [5, 95])
        ax.add_patch(Rectangle((i - 0.43, lo), 0.86, hi - lo, fc="#e9ecf1", lw=0, zorder=0))
    ax.axhline(1, color=INK, lw=0.9, zorder=1)
    for j, (c, lab, col, mk) in enumerate((("real652", "Real Tail 652", INK2, "o"), ("G1", "G1 grey-box", ORANGE, "s"),
                                           ("G2", "G2 neural network", BLUE, "D"))):
        for i, p in enumerate(parts):
            r = arr(c, f"bat_{p}") / np.median(arr("BAR", f"bat_{p}"))
            xi, med = i + (j - 1) * 0.27, np.median(r)
            lo, hi = np.percentile(r, [5, 95])
            ax.plot([xi, xi], [lo, hi], color=col, lw=1.3, zorder=2)
            ax.plot(xi, med, marker=mk, ms=6, color=col, mec="white", mew=0.6, ls="none", zorder=3,
                    label=lab if i == 0 else None)
            v = S[c]["parts"][p][0]
            ax.text(xi, 700, v, ha="center", va="center", fontsize=8, color="white" if v == "F" else INK2,
                    fontweight="bold", bbox=dict(boxstyle="round,pad=0.2", fc={"F": RED, "P": PASS, "I": INC}[v],
                                                 ec="none"))
    ax.set_yscale("symlog", linthresh=0.1, linscale=0.45)
    ax.set_ylim(-1.5, 1500)
    ax.set_yticks([-0.1, 0, 0.1, 1, 10, 100], ["−0.1", "0", "0.1", "1", "10", "100"])
    ax.set_xticks(range(6), [f"{NAME[p]}\n{d}" for p, d in zip(parts, desc)], color=INK)
    ax.tick_params(axis="x", length=0)
    ax.set_xlim(-0.5, 5.5)
    ax.set_ylabel("Distance ÷ distance\nbetween real aircraft")
    ax.grid(True, axis="y", color=GRID, lw=0.5)
    ax.set_axisbelow(True)
    h, lb = ax.get_legend_handles_labels()
    h.append(Rectangle((0, 0), 1, 1, fc="#e9ecf1"))
    lb.append("Spread of the bar")
    fig.legend(h, lb, ncol=4, frameon=False, loc="upper center", bbox_to_anchor=(0.53, 1.01), columnspacing=1.5,
               handlelength=1.2)
    fig.subplots_adjust(left=0.115, right=0.99, top=0.89, bottom=0.14)
    save(fig, out, "fig2_5_generators")


# ---------------------------------------------------------------------------------- Fig. 3.1
def architecture(out):
    fig, ax = canvas(4.15)
    layers = [
        ("Data", TINT, NAVY, [("Flight archive", "NASA recordings,\nTails 687 and 652"), ("Eligibility filter", "duration, phases,\nduplicates"),
                              ("Airborne mask", "N1 above 25 % and\nwheels off ground"), ("Flight pools", "491 flights in\nfive pools")]),
        ("Candidates", WARM, "#a33f12", [("Real flights", "same period, other\nperiod, other tail"), ("Defect injector", "D1 to D6, four\nlevels each"),
                                         ("G1 grey-box", "physics-structured\nmodel"), ("G2 GRU", "learned recurrent\nnetwork")]),
        ("Statistics", TINT, NAVY, [("Battery statistics", "nine parts per\nflight"), ("Classifier features", "levels, dynamics,\ntexture"),
                                    ("Relation model", "EGT ten seconds\nahead"), ("Set sampler", "40 flights per set,\n20 draws")]),
        ("Verdict", "#eaf6ef", "#0f6b48", [("Distance estimator", "zero when nothing\ndiffers"), ("Bar comparison", "paired difference\nper draw"),
                                           ("Verdict rule", "PASS, FAIL or\nINCONCLUSIVE"), ("Report builder", "tables and figures\nfrom result files")]),
    ]
    x0, w, g, h, pitch = 1.08, 1.17, 0.12, 0.66, 1.02
    for i, (nm, fc, ec, bx) in enumerate(layers):
        y = 4.15 - 0.1 - 0.86 - i * pitch
        ax.add_patch(FancyBboxPatch((0.05, y), W - 0.1, 0.86, boxstyle="round,pad=0,rounding_size=0.08", fc=fc, lw=0))
        ax.text(0.16, y + 0.43, nm, va="center", fontsize=9.5, fontweight="bold", color=ec)
        for j, (t, b) in enumerate(bx):
            box(ax, x0 + j * (w + g), y + 0.1, w, h, t, b, ec=ec, tc=ec, fs=8, bs=7.2, lw=0.8)
        if i < 3:
            arrow(ax, W / 2 + 0.5, y, W / 2 + 0.5, y - (pitch - 0.86), lw=1.4)
    save(fig, out, "fig3_1_architecture")


def main():
    res, tr, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    trace(tr, out)
    reference(res, out)
    design(out)
    estimator(res, out)
    verdicts(res, out)
    generators(res, out)
    architecture(out)
    trace(tr, out, "deck_trace", (9.3, 4.15), 11, (0.105, 0.935, 0.86, 0.125))


if __name__ == "__main__":
    main()
