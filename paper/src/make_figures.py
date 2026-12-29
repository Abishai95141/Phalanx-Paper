"""Figures 2-4 of the manuscript, generated only from committed result files (no raw flight data is read).

Usage (repository root):
    .venv-settling/bin/python -I paper/src/make_figures.py analysis paper/figures

Inputs (all under the first argument):
    paper_e0/results/e0_draws.csv            estimator pilot (Fig. 2)
    paper_e0c/results/e3/e3_summary.json     graded defects, battery with B5 (iii) (Fig. 3)
    paper_e0c/results/e4/e4_measures.csv     generators, per-draw values (Fig. 4)
    paper_e0c/results/e4/e4_summary.json     generator verdicts (Fig. 4)
Also prints the numbers quoted in the text so they can be checked against the figures.
"""
import csv
import json
import os
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

TEXTW = 4.803  # LNCS text width, 122 mm, in inches; widths below are tuned so the tight bbox is 122 mm (placed 1:1)
plt.rcParams.update({
    "text.usetex": True,
    "text.latex.preamble": r"\usepackage[T1]{fontenc}\usepackage{amsmath}",
    "font.family": "serif",
    "font.size": 8,
    "axes.labelsize": 8,
    "axes.titlesize": 8,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 7,
    "axes.linewidth": 0.5,
    "xtick.major.width": 0.5,
    "ytick.major.width": 0.5,
    "xtick.major.size": 2.5,
    "ytick.major.size": 2.5,
    "xtick.minor.size": 1.5,
    "ytick.minor.size": 1.5,
    "lines.linewidth": 1.0,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "pdf.fonttype": 42,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.02,
})

# palette: validated categorical slots 1-3 (light surface), neutral inks, verdict fills
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#d9d8d4"
FAIL_FILL, INC_FILL, PASS_FILL = "#d03b3b", "#e2e1dc", "#f4f8f2"

PARTS = ["B1_fast", "B1_slow", "B2", "B3i", "B3ii", "B4", "B5i", "B5ii", "B5iii"]
PART_TEX = {"B1_fast": "B1 fast", "B1_slow": "B1 slow", "B2": "B2", "B3i": "B3 (i)", "B3ii": "B3 (ii)",
            "B4": "B4", "B5i": "B5 (i)", "B5ii": "B5 (ii)", "B5iii": "B5 (iii)", "B6": "B6"}


def grid(ax, axis="y"):
    ax.grid(True, axis=axis, color=GRID, lw=0.4)
    ax.set_axisbelow(True)


# ------------------------------------------------------------------ Fig. 2: estimator pilot (E0)
def fig_e0(res, out):
    rows = list(csv.DictReader(open(os.path.join(res, "paper_e0", "results", "e0_draws.csv"))))
    V = {}
    for r in rows:
        V.setdefault((r["comparison"], int(r["n"]), r["test"]), {"old": [], "new": []})
        V[(r["comparison"], int(r["n"]), r["test"])]["old"].append(float(r["old"]))
        V[(r["comparison"], int(r["n"]), r["test"])]["new"].append(float(r["new"]))

    def series(comp, test, est):
        ns = sorted({k[1] for k in V if k[0] == comp and k[2] == test})
        m = np.array([np.mean(V[(comp, n, test)][est]) for n in ns])
        h = np.array([1.96 * np.std(V[(comp, n, test)][est], ddof=1) / np.sqrt(len(V[(comp, n, test)][est]))
                      for n in ns])
        return np.array(ns), m, h

    fig = plt.figure(figsize=(TEXTW + 0.38, 1.8))
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 1.05], wspace=0.62)
    axs = [fig.add_subplot(gs[0, i]) for i in range(3)]
    comps = [("cross", "Tail 687 vs 652", BLUE, "o"), ("null_652", "652 random split", ORANGE, "s"),
             ("null_687", "687 random split", AQUA, "^")]
    test = "B1_fast"
    for j, (est, title) in enumerate((("old", "(a) plug-in"), ("new", "(b) cross-validated"))):
        ax = axs[j]
        for comp, lab, col, mk in comps:
            n, m, h = series(comp, test, est)
            if est == "new":
                m, h = 1e3 * m, 1e3 * h
            ax.fill_between(n, m - h, m + h, color=col, alpha=0.18, lw=0)
            ax.plot(n, m, color=col, marker=mk, ms=2.6, lw=0.9, label=lab)
        ax.set_xscale("log")
        ax.set_xticks([10, 20, 55, 110], ["10", "20", "55", "110"])
        ax.minorticks_off()
        ax.set_xlabel("flights per set, $n$")
        ax.set_title(title, loc="left", pad=3)
        grid(ax)
        if est == "new":
            ax.axhline(0, color=INK2, lw=0.5)
    axs[0].set_ylabel("B1 fast: mean $|\\Delta|$")
    axs[1].set_ylabel("B1 fast: $\\widehat{\\Delta^2}\\;(\\times 10^{-3})$")
    axs[0].set_ylim(0, 0.07)
    axs[1].set_ylim(-0.6, 4.6)
    axs[1].legend(frameon=False, loc="center right", bbox_to_anchor=(1.02, 0.52), handlelength=1.2,
                  borderaxespad=0.1, labelspacing=0.25)

    # (c) share of the old between-aircraft value that is same-tail floor, n = 55
    ax = axs[2]
    parts = ["B1_fast", "B1_slow", "B2", "B3i", "B3ii", "B4", "B5i", "B5ii", "B6"]
    share = [100 * np.mean(V[("null_652", 55, p)]["old"]) / np.mean(V[("cross", 55, p)]["old"]) for p in parts]
    y = np.arange(len(parts))[::-1]
    ax.barh(y, share, height=0.62, color=INK2, lw=0)
    for yi, s in zip(y, share):
        ax.text(s + 2, yi, f"{s:.0f}", va="center", fontsize=6.5, color=INK2)
    ax.set_yticks(y, [PART_TEX[p] for p in parts])
    ax.set_xlim(0, 110)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("floor share (\\%)")
    ax.set_title("(c) plug-in floor, $n = 55$", loc="left", pad=3)
    ax.tick_params(axis="y", length=0)
    grid(ax, "x")
    fig.savefig(os.path.join(out, "fig2_estimator.pdf"))
    plt.close(fig)
    print("Fig2 floor shares (%):", {p: round(s, 1) for p, s in zip(parts, share)})
    for comp, *_ in comps:
        n, m, h = series(comp, test, "new")
        print(f"Fig2 new {comp}:", dict(zip(n.tolist(), np.round(m, 5).tolist())))


# ------------------------------------------------------------------ Fig. 3: verdict matrix (E3)
def fig_e3(res, out):
    S = json.load(open(os.path.join(res, "paper_e0c", "results", "e3", "e3_summary.json")))["flags"]
    defects = [("D1", "noise $\\sigma$ (steps)", ["0.5", "1", "2", "4"]),
               ("D2", "FF delay (s)", ["0.25", "0.5", "1", "2"]),
               ("D3", "EGT lag $\\tau$ (s)", ["0.5", "1", "2", "4"]),
               ("D4", "FF decoupling (fraction)", ["0.25", "0.5", "0.75", "1"]),
               ("D5", "EGT gain (+\\%)", ["1", "2", "4", "8"]),
               ("D6", "single lattice (fraction)", ["0.25", "0.5", "0.75", "1"])]
    rows = [("L0_same", "Tail 687, same period (level 0)"), ("A687", "Tail 687, Apr--May 2001"),
            ("W652", "Tail 652, Jan--Mar 2010")]
    groups = [(0, 3)]
    for d, lab, lv in defects:
        start = len(rows)
        for i, l in enumerate(lv, 1):
            rows.append((f"{d}_{i}", f"{d} {lab}: {l}" if i == 1 else l))
        groups.append((start, len(rows)))
    cols = PARTS + ["battery", "auc_L0_GB_ref_flag", "auc_L2_LR_ref_flag", "tstr_ref_flag", "auc_L0_GB_unref_flag"]
    col_tex = [PART_TEX[p] for p in PARTS] + ["battery (any F)", "classifier GB, ref.", "classifier LR, ref.",
                                              "TSTR, ref.", "classifier GB, unref."]
    ypos, y = {}, 0.0
    for gi, (a, b) in enumerate(groups):
        if gi:
            y += 0.4
        for k in range(a, b):
            ypos[k] = y
            y += 1
    xpos, x = {}, 0.0
    for j in range(len(cols)):
        if j in (len(PARTS), len(PARTS) + 1):
            x += 0.4
        xpos[j] = x
        x += 1

    fig, ax = plt.subplots(figsize=(TEXTW - 0.81, 3.5))
    for i, (key, _) in enumerate(rows):
        f = S[key]
        for j, c in enumerate(cols):
            if c in PARTS:
                fill, txt, tcol = {"FAIL": (FAIL_FILL, "F", "white"), "INCONCLUSIVE": (INC_FILL, "I", INK2),
                                   "PASS": (PASS_FILL, "P", INK2)}[f["battery_parts"][c]]
            else:
                flag = f["battery_flag"] if c == "battery" else f[c]
                fill, txt, tcol = (FAIL_FILL, "flag", "white") if flag else (PASS_FILL, "--", INK2)
            ax.add_patch(Rectangle((xpos[j] + 0.04, ypos[i] + 0.06), 0.92, 0.88, facecolor=fill, lw=0))
            ax.text(xpos[j] + 0.5, ypos[i] + 0.55, txt, ha="center", va="center", fontsize=6.4, color=tcol)
    ax.set_xlim(-0.05, x + 0.05)
    ax.set_ylim(y + 0.05, -0.05)
    ax.set_yticks([ypos[i] + 0.5 for i in range(len(rows))], [r[1] for r in rows], fontsize=6.6)
    ax.set_xticks([xpos[j] + 0.5 for j in range(len(cols))], col_tex, fontsize=6.6, rotation=90)
    ax.xaxis.tick_top()
    ax.tick_params(length=0, pad=2)
    for sp in ax.spines.values():
        sp.set_visible(False)
    fig.savefig(os.path.join(out, "fig3_detection.pdf"))
    plt.close(fig)
    first = {}
    for d, _, lv in defects:
        for name in ["battery_flag", "auc_L0_GB_ref_flag", "auc_L2_LR_ref_flag", "tstr_ref_flag", "auc_L0_GB_unref_flag"]:
            hit = [lv[i - 1] for i in range(1, 5) if S[f"{d}_{i}"][name]]
            first[(d, name)] = hit[0] if hit else None
    print("Fig3 smallest flagged level:", first)
    print("Fig3 real rows:", {k: (S[k]["battery_flag"], [p for p, v in S[k]["battery_parts"].items() if v == "FAIL"],
                                   round(S[k]["auc_L0_GB_mean"], 3), round(S[k]["auc_L2_LR_mean"], 3),
                                   round(S[k]["tstr_mean"], 3)) for k in ("L0_same", "A687", "W652", "BAR")})


# ------------------------------------------------------------------ Fig. 4: generator profiles (E4)
def fig_e4(res, out):
    rows = list(csv.DictReader(open(os.path.join(res, "paper_e0c", "results", "e4", "e4_measures.csv"))))
    S = json.load(open(os.path.join(res, "paper_e0c", "results", "e4", "e4_summary.json")))["results"]
    V = {}
    for r in rows:
        for k, v in r.items():
            if k.startswith("bat_") or k.startswith("auc_") or k == "tstr_r2":
                V.setdefault((r["candidate"], k), {})[int(r["draw"])] = float(v)
    draws = sorted(V[("BAR", "tstr_r2")])

    def arr(c, k):
        return np.array([V[(c, k)][d] for d in draws])

    resolved = ["B1_fast", "B2", "B3i", "B4", "B5i", "B5iii"]
    order = resolved + ["B1_slow", "B3ii", "B5ii"]
    cands = [("real652", "real Tail 652", INK2, "o"), ("G1", "G1 grey-box", ORANGE, "s"),
             ("G2", "G2 GRU", BLUE, "D")]
    fig, ax = plt.subplots(figsize=(TEXTW + 0.71, 2.1))
    YTOP = 1500
    for i, p in enumerate(resolved):          # bar: 5-95 % band of D(bar, R) / median D(bar, R)
        b = arr("BAR", f"bat_{p}")
        r = b / np.median(b)
        ax.add_patch(Rectangle((i - 0.42, np.percentile(r, 5)), 0.84, np.percentile(r, 95) - np.percentile(r, 5),
                               facecolor="#ebeae6", lw=0, zorder=0))
    ax.axhline(1.0, color=INK, lw=0.6, zorder=1)
    for j, (c, lab, col, mk) in enumerate(cands):
        for i, p in enumerate(order):
            xi = i + (j - 1) * 0.25
            v = S[c]["parts"][p][0]
            if p in resolved:
                r = arr(c, f"bat_{p}") / np.median(arr("BAR", f"bat_{p}"))
                med, lo, hi = np.median(r), np.percentile(r, 5), np.percentile(r, 95)
                ax.plot([xi, xi], [lo, hi], color=col, lw=0.8, zorder=2)
                ax.plot([xi], [med], marker=mk, ms=3.6, color=col, mec="white", mew=0.4, ls="none", zorder=3,
                        label=lab if i == 0 else None)
            ax.text(xi, YTOP * 0.55, v, ha="center", va="center", fontsize=6.4, color=col,
                    fontweight="bold" if v == "F" else "normal", zorder=4)
    ax.set_yscale("symlog", linthresh=0.1, linscale=0.45)
    ax.set_ylim(-1.5, YTOP)
    ax.set_yticks([-1, -0.1, 0, 0.1, 1, 10, 100], ["$-1$", "$-0.1$", "0", "0.1", "1", "10", "100"])
    ax.axhline(YTOP * 0.24, color=GRID, lw=0.5)
    ax.text(-0.62, YTOP * 0.55, "verdict", ha="right", va="center", fontsize=6.4, color=INK2)
    ax.axvline(len(resolved) - 0.5, color=GRID, lw=0.6)
    ax.text(len(resolved) + 1.0, 3.0, "bar $\\approx 0$:\\\\ratio undefined,\\\\verdict only",
            ha="center", va="center", fontsize=6.3, color=INK2, linespacing=1.0)
    ax.set_xticks(range(len(order)), [PART_TEX[p] for p in order])
    ax.tick_params(axis="x", length=0)
    ax.set_xlim(-0.6, len(order) - 0.4)
    ax.set_ylabel(r"$D(\mathrm{cand},R)\,/\,\mathrm{median}\,D(\mathrm{bar},R)$", fontsize=7)
    grid(ax)
    h, lab = ax.get_legend_handles_labels()
    h.append(Rectangle((0, 0), 1, 1, facecolor="#ebeae6", lw=0))
    lab.append("bar: Tail 687, 5--95\\%")
    ax.legend(h, lab, frameon=False, ncol=4, loc="lower left", bbox_to_anchor=(0.0, 1.0), handlelength=1.0,
              columnspacing=1.2, borderaxespad=0.1)
    fig.savefig(os.path.join(out, "fig4_generators.pdf"))
    plt.close(fig)
    for c, *_ in cands + [("BAR",)]:
        print(f"Fig4 {c}: verdicts", {p: S[c]["parts"][p][0] for p in order},
              "median per-draw ratio", {p: round(float(np.median(arr(c, f'bat_{p}') / arr('BAR', f'bat_{p}'))), 3)
                                        for p in resolved},
              "median/median", {p: round(float(np.median(arr(c, f'bat_{p}')) / np.median(arr('BAR', f'bat_{p}'))), 3)
                                for p in resolved},
              "AUC", round(float(arr(c, "auc_L0_GB").mean()), 3), round(float(arr(c, "auc_L2_LR").mean()), 3),
              "TSTR median", round(float(np.median(arr(c, "tstr_r2"))), 3), "mean", round(float(arr(c, "tstr_r2").mean()), 3))


def main():
    res, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    fig_e0(res, out)
    fig_e3(res, out)
    fig_e4(res, out)


if __name__ == "__main__":
    main()
