"""Build the three supplementary PDFs. Needs matplotlib, pandoc and XeLaTeX with the Libertinus and DejaVu fonts.

Usage (repository root): python supplementary/src/build.py WORK_DIR
"""

import ast, json, os, re, subprocess, sys
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "reproduce"))
W = os.path.abspath(sys.argv[1])
os.makedirs(W, exist_ok=True)
from verify_claims import *  # noqa: E402,F403  (data, checks and claims; also moves to the repository root)

TITLE = "Indistinguishable from Which Aircraft? Judging Synthetic Engine Telemetry Against the Difference Between Real Aircraft"
NAVY, BLUE, ORANGE, AQUA, INK2, GRID, RED = (
    "#1f3a5f",
    "#2a78d6",
    "#eb6834",
    "#1baf7a",
    "#52514e",
    "#dcdfe4",
    "#d03b3b",
)
plt.rcParams.update(
    {
        "font.family": "Arial",
        "font.size": 8,
        "axes.titlesize": 8.5,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.5,
        "pdf.fonttype": 42,
    }
)


# ================================================================= figures
def fig(n, name):
    n.savefig(f"{W}/{name}.pdf", bbox_inches="tight", pad_inches=0.02)
    plt.close(n)


f, ax = plt.subplots(3, 3, figsize=(6.9, 4.3), sharex=True)
for a, t in zip(ax.ravel(), T0):
    for c, lb, col, mk in (
        ("cross", "Two aircraft", ORANGE, "o"),
        ("null_652", "One aircraft (652 split)", BLUE, "s"),
        ("null_687", "One aircraft (687 split)", AQUA, "^"),
    ):
        ns = sorted(k_[1] for k_ in V0 if k_[0] == c and k_[2] == t)
        m = np.array([V0[(c, n_, t)][:, 1].mean() for n_ in ns])
        s = np.array([1.96 * V0[(c, n_, t)][:, 1].std(ddof=1) / 50**0.5 for n_ in ns])
        a.fill_between(ns, m - s, m + s, color=col, alpha=0.2, lw=0)
        a.plot(ns, m, color=col, marker=mk, ms=3, lw=1.1, label=lb)
    a.axhline(0, color=INK2, lw=0.6)
    a.set_xscale("log")
    a.set_xticks([10, 20, 55, 110], ["10", "20", "55", "110"])
    a.minorticks_off()
    a.set_title(NM[t])
    a.grid(axis="y", color=GRID, lw=0.5)
    a.ticklabel_format(axis="y", style="sci", scilimits=(-2, 3))
    a.yaxis.get_offset_text().set_fontsize(6.5)
for a in ax[2]:
    a.set_xlabel("Flights per set")
f.legend(*ax[0, 0].get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.0))
f.tight_layout(rect=(0, 0, 1, 0.96))
fig(f, "f_e0")
f, ax = plt.subplots(2, 3, figsize=(6.9, 3.5))
for a, (d, t) in zip(
    ax.ravel(),
    (("D1", "B1_fast"), ("D2", "B2"), ("D3", "B3i"), ("D4", "B1_fast"), ("D5", "B5iii"), ("D6", "B1_fast")),
):
    b = np.median(E3.g("BAR", "bat_" + t))
    cs = ["L0_same"] + [f"{d}_{i}" for i in range(1, 5)]
    for i, c in enumerate(cs):
        x = E3.g(c, "bat_" + t) / b
        v = E3.v(c, t)
        col = {"FAIL": RED, "PASS": AQUA, "INCONCLUSIVE": "#8b9097"}[v]
        a.plot([i, i], np.percentile(x, [5, 95]), color=col, lw=2)
        a.plot(i, np.median(x), "o", color=col, ms=5, mec="white", mew=0.6)
    a.axhline(1, color=ORANGE, lw=1.2)
    a.set_yscale("symlog", linthresh=1, linscale=0.8)
    a.set_xticks(range(5), ["none"] + DEF[d][1])
    a.set_title(f"{d}, part {NM[t]}")
    a.set_xlabel(DEF[d][0])
    a.grid(axis="y", color=GRID, lw=0.5)
    a.set_axisbelow(True)
for a in ax[:, 0]:
    a.set_ylabel("Distance ÷ median bar")
f.tight_layout()
fig(f, "f_dose")
f, ax = plt.subplots(figsize=(6.9, 2.4))
cs = ["BAR", "L0_same", "D1_1", "D1_2", "D1_3", "D1_4", "D5_1", "D5_2", "D5_3", "D5_4"]
LB = ["bar", "unchanged", "noise 0.5", "1", "2", "4", "EGT +1 %", "+2 %", "+4 %", "+8 %"]
from matplotlib.lines import Line2D

for i, c in enumerate(cs):
    x, o = E3.g(c, "tstr_r2"), E3.old(c)
    xs = i + np.linspace(-0.24, 0.24, 20)
    w = np.abs(x - o) > 0.01
    lo = o < -0.25
    ax.plot(xs[w & ~lo], o[w & ~lo], "x", ms=4, color=RED, mew=0.9)
    ax.plot(xs, x, "o", ms=3.4, color=ORANGE if c == "BAR" else BLUE, alpha=0.7, mec="none")
    ax.plot([i - 0.32, i + 0.32], [np.median(x)] * 2, color="black", lw=1.6)
    if lo.any():
        ax.text(
            i,
            -0.29,
            ", ".join(f"{q:.1f}".replace("-", "−") for q in sorted(o[lo])),
            ha="center",
            va="top",
            fontsize=6.8,
            color=RED,
        )
ax.axhline(np.median(E3.g("BAR", "tstr_r2")), color=ORANGE, lw=0.9, ls=(0, (4, 2)))
ax.set_ylim(-0.42, 1)
ax.set_xticks(range(10), LB)
ax.set_ylabel("TSTR R²")
ax.grid(axis="y", color=GRID, lw=0.5)
ax.set_axisbelow(True)
ax.legend(
    [
        Line2D([], [], color=BLUE, marker="o", ls="", ms=4),
        Line2D([], [], color="black", lw=1.6),
        Line2D([], [], marker="x", ls="", color=RED),
    ],
    ["corrected draw", "median", "value behind the paper, where it was wrong"],
    ncol=3,
    frameon=False,
    loc="lower center",
    bbox_to_anchor=(0.5, 1.0),
)
f.tight_layout()
fig(f, "f_tstr")
f, ax = plt.subplots(1, 9, figsize=(6.9, 2.5))
for a, t in zip(ax, P9):
    e_ = int(np.floor(np.log10(max(np.abs(E4.g(c_, "bat_" + t)).max() for c_ in ("real652", "G1", "G2", "BAR")))))
    for i, (c, col) in enumerate((("real652", INK2), ("G1", ORANGE), ("G2", BLUE), ("BAR", "#9aa3af"))):
        x = E4.g(c, "bat_" + t) / 10.0**e_
        a.plot(i + np.linspace(-0.22, 0.22, 20), x, "o", ms=2, color=col, mec="none", alpha=0.7)
        a.plot([i - 0.35, i + 0.35], [np.median(x)] * 2, color="black", lw=1)
        if c != "BAR":
            a.text(
                i,
                1.01,
                E4.v(c, t)[0],
                transform=a.get_xaxis_transform(),
                ha="center",
                fontsize=7,
                fontweight="bold",
                color=RED if E4.v(c, t) == "FAIL" else INK2,
            )
    a.axhline(0, color=INK2, lw=0.5)
    a.set_title(NM[t] + (f"\n$\\times 10^{{{e_}}}$" if e_ else "\n "), pad=11, fontsize=7.2)
    a.set_xticks(range(4), ["real", "G1", "G2", "bar"], rotation=90)
    a.tick_params(labelsize=6.2, length=2, pad=1.5)
f.tight_layout(w_pad=0.25)
fig(f, "f_e4")


# ================================================================= LaTeX helpers
def tx_(s):
    s = str(s)
    for a_, b_ in (
        ("\\", "\\textbackslash{}"),
        ("&", "\\&"),
        ("%", "\\%"),
        ("#", "\\#"),
        ("_", "\\_"),
        ("$", "\\$"),
        ("^", "\\textasciicircum{}"),
        ("~", "\\textasciitilde{}"),
    ):
        s = s.replace(a_, b_)
    return re.sub(r"(\d) (\\%|h\b|s\b|lb/h)", r"\1~\2", s)


HEAD = r"""\documentclass[10pt,a4paper]{article}
\usepackage[margin=2cm,top=2.2cm,bottom=2.1cm,headheight=14pt]{geometry}
\usepackage{fontspec,amsmath,booktabs,longtable,array,graphicx,xcolor,colortbl,fvextra,enumitem,titlesec,fancyhdr,calc,microtype,needspace,pdflscape,float}
\setmainfont{LibertinusSerif}[Extension=.otf,UprightFont=*-Regular,BoldFont=*-Bold,ItalicFont=*-Italic,BoldItalicFont=*-BoldItalic]
\setsansfont{LibertinusSans}[Extension=.otf,UprightFont=*-Regular,BoldFont=*-Bold,ItalicFont=*-Italic]
\setmonofont{DejaVuSansMono}[Extension=.ttf,Scale=0.82,BoldFont=DejaVuSansMono-Bold.ttf,ItalicFont=DejaVuSansMono-Oblique.ttf]
\definecolor{navy}{HTML}{1F3A5F}\definecolor{tint}{HTML}{EAF0F7}\definecolor{warm}{HTML}{FDEEE6}\definecolor{ink}{HTML}{52514E}
\usepackage[hidelinks,pdfusetitle=false]{hyperref}
\titleformat{\section}{\Large\bfseries\color{navy}}{\thesection}{0.7em}{}\titleformat{\subsection}{\large\bfseries\color{navy}}{\thesubsection}{0.7em}{}\titleformat{\subsubsection}{\normalsize\bfseries}{\thesubsubsection}{0.6em}{}
\titlespacing*{\section}{0pt}{16pt plus 3pt}{6pt}\titlespacing*{\subsection}{0pt}{12pt plus 2pt}{4pt}\titlespacing*{\subsubsection}{0pt}{9pt plus 2pt}{3pt}
\setlength{\parindent}{0pt}\setlength{\parskip}{5pt plus 1pt}\setlist{itemsep=2pt,topsep=2pt,parsep=0pt}\renewcommand{\arraystretch}{1.12}\setlength{\emergencystretch}{3em}
\usepackage[font=small,labelfont=bf,skip=4pt]{caption}
\providecommand{\tightlist}{}\newcounter{none}\providecommand{\pandocbounded}[1]{#1}
\newcommand{\callout}[2]{\par\smallskip\fcolorbox{tint}{tint}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule}{\textbf{\color{navy}#1}\enspace #2}}\par\smallskip}
\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0.4pt}\fancyfoot[C]{\small\thepage}
"""
JOBS = []


def doc(*a):
    JOBS.append(a)


def compile_(name, short, sub, body):
    t = (
        HEAD
        + "\\hypersetup{pdftitle={%s},pdfauthor={},pdfsubject={},pdfkeywords={}}\n\\fancyhead[L]{\\small\\color{ink} Supplementary material %s}\\fancyhead[R]{\\small\\color{ink} Indistinguishable from Which Aircraft?}\n\\begin{document}\\thispagestyle{plain}\n"
        % (short, name[:2])
        + "{\\small\\color{ink} Supplementary material %s of 3}\\\\[3pt]{\\LARGE\\bfseries\\color{navy} %s\\par}\\vspace{3pt}{\\normalsize for the paper \\textit{%s}\\par}\\vspace{6pt}{\\color{navy}\\hrule height 0.8pt}\\vspace{8pt}\n"
        % (name[1], short, tx_(TITLE))
        + sub
        + body
        + "\n\\end{document}\n"
    )
    open(f"{W}/{name}.tex", "w").write(t)
    for _ in range(3):
        r = subprocess.run(
            ["xelatex", "-interaction=nonstopmode", "-halt-on-error", name + ".tex"],
            cwd=W,
            capture_output=True,
            text=True,
            errors="replace",
        )
        if r.returncode:
            raise SystemExit(name + "\n" + r.stdout[-2500:])
    log = open(f"{W}/{name}.log", errors="replace").read()
    print(
        name,
        "pages",
        re.search(r"\((\d+) pages", log).group(1),
        "missing glyphs",
        sorted(set(re.findall(r"Missing character: There is no (\S+)", log))),
        "overfull>5pt",
        [x for x in re.findall(r"Overfull \\hbox \((\d+)", log) if int(x) > 5][:12],
    )


def tab(cols, head, rows, cap, size="\\small", long=False, pre=""):
    H = " & ".join("\\textbf{%s}" % h for h in head) + " \\\\"
    b = "\n".join(
        r if isinstance(r, str) else " & ".join(tx_(c) if not str(c).startswith("\\") else c for c in r) + " \\\\"
        for r in rows
    )
    if long:
        return (
            "{%s%s\\begin{longtable}{@{}%s@{}}\\caption{%s}\\\\\\toprule %s\\midrule\\endfirsthead\\toprule %s\\midrule\\endhead\\bottomrule\\endfoot\n%s\n\\end{longtable}}\n"
            % (size, pre, cols, cap, H, H, b)
        )
    return (
        "\\begin{table}[H]\\centering%s%s\\caption{%s}\\begin{tabular}{@{}%s@{}}\\toprule %s\\midrule\n%s\n\\bottomrule\\end{tabular}\\end{table}\n"
        % (size, pre, cap, cols, H, b)
    )


def figure(p, cap, w="\\linewidth"):
    return "\\begin{figure}[H]\\centering\\includegraphics[width=%s]{%s}\\caption{%s}\\end{figure}\n" % (w, p, cap)


X = lambda w: ">{\\raggedright\\arraybackslash}p{%scm}" % w
sg = lambda x: (f"{x:.2g}" if abs(x) >= 1e-3 else f"{x:.1e}").replace("-", "−")

# ================================================================= S1 evidence
med = lambda E, c: np.median(E.g(c, "tstr_r2"))
b = "\\callout{How to read this document.}{Section 1 lists the main quantitative claims of the paper next to the value recomputed from the stored results. Section 2 corrects a numerical error in one of the comparison measures and clarifies two phrases. Sections 3 to 6 give the full results behind each experiment, including those that do not favour the method. S2 holds the analysis plans and deviations, S3 the core code and per-draw values.}\n"
b += (
    "\\section{Claims and evidence}\nA script recomputed all %d entries of Table~1 from the stored per-draw results and compared them with the numbers printed in the paper. All but four agree. The four, set in bold, are TSTR values affected by a numerical error, which Section~2 corrects. “Sect.” is the section of the paper.\n"
    % len(CL)
)
b += tab(
    "l" + X(4.7) + X(2.9) + X(3.0) + X(4.35),
    ["Sect.", "Claim", "Paper", "Recomputed", "Basis and remarks"],
    [(s, t, p, g, bs + (". " + nt + "." if nt else ".")) for s, t, p, g, bs, nt in CL],
    "Main quantitative claims, recomputed",
    "\\footnotesize",
    True,
    "\\setlength{\\tabcolsep}{4pt}",
)
b += (
    "\\subsection*{Re-run from per-flight statistics}\nWe also ran the original programs again for experiments E0, E2, E3 and E4, starting from the stored per-flight statistics with the original seeds. "
    + "All %s values came out identical to the stored ones, to the last printed digit. That includes the TSTR values, so the re-run repeated their error and did not reveal it. The permutation tests, the network training and the step from raw recordings to per-flight statistics were not repeated.\n"
    % f"{sum(x['values'] for x in RR.values()):,}"
)
b += tab(
    "lrr",
    ["Experiment", "Values compared", "Identical"],
    [(k_, f"{x['values']:,}", f"{x['identical']:,}") for k_, x in RR.items()],
    "Re-run against stored results",
)
chg = sum(abs(float(r["double_precision"]) - float(r["single_precision_as_published"])) > 0.01 for r in TD)
b += "\\section{Correction and clarifications}\n"
b += (
    "\\subsection*{Correction: TSTR was computed in single precision}\nThe regression behind TSTR was solved in single precision. For some draws the equations are too ill-conditioned for that, and $R^2$ came out far too low: −8.70 instead of 0.67 in one bar draw. We found this after writing the paper. Recomputed in double precision with the same draws and data, %d of the 640 TSTR values change by more than 0.01 (Fig.~1). Two independent calculations agree on the corrected values to eight digits. The battery and the classifiers were computed in double precision and are not affected.\n\nThe correction changes one verdict and five statements:\n\\begin{itemize}\n"
    % chg
)
b += (
    "\\item \\textbf{TSTR flags one defect set, not none} (abstract, Sect. 5.3, Fig. 3). Read against the bar, it rejects the EGT gain of +8~\\%%, which scores below the bar in %d of 20 draws. The referenced classifiers still flag none of the 24, and the battery flags 17.\n"
    % (E3.dl("D5_4", "tstr_r2") < 0).sum()
)
b += (
    "\\item \\textbf{The bar scores %.3f, not 0.012} (Sect. 5.3). “No candidate can do worse than the bar” holds for the classifiers, whose AUC is at its ceiling, but not for TSTR.\n"
    % E3.g("BAR", "tstr_r2").mean()
)
b += (
    "\\item \\textbf{TSTR does not swing with noise} (Sect. 5.3). At 0.5, 1, 2 and 4 steps the means are %s. TSTR does not penalise the noise at all, which supports the paper's point that it tests only one relation.\n"
    % ", ".join(f"{E3.g(f'D1_{i}', 'tstr_r2').mean():.2f}" for i in range(1, 5))
)
b += "\\item \\textbf{The bar does not score below every defect} (Sect. 6). It scores above the EGT gain of +8~\\%.\n"
b += (
    "\\item \\textbf{Medians for the generators} (Sect. 5.4) become %s for real flights, G1, G2 and the bar. TSTR still flags neither generator.\n\\end{itemize}\n"
    % ", ".join(f"{np.median(E4.g(c, 'tstr_r2')):.3f}" for c in cs4)
)
b += "The paper's main conclusion for classifiers is unchanged. For TSTR it becomes: read against another real aircraft, it catches only the strongest EGT gain and misses every defect in timing, coupling and noise.\n\n"
b += figure(
    "f_tstr.pdf",
    "TSTR in every draw of E3, double precision. Red crosses and red numbers: the single-precision values behind the paper, where they differ by more than 0.01. The dashed line is the median of the bar.",
)
b += "\\subsection*{Clarifications}\n"
b += (
    "\\textbf{“Flags everything, real flights included” (abstract).} Without a bar, the classifier flags all 24 defect sets, and real flights from another period (Tail 687, April–May 2001) and from the bar aircraft in 2003 and 2010. It does not flag same-period flights of the reference aircraft (mean AUC %.2f), as Sect.~5.3 and Fig.~3 of the paper show.\n\n"
    % E3.g("L0_same", "auc_L0_GB").mean()
)
b += (
    "\\textbf{The range 7–96~\\%% (abstract, Sect. 5.1).} It uses the random split of Tail 652 as the floor. With the random split of Tail 687, the range is %.0f–%.0f~\\%%. Table~3 gives both. Of the nine parts in this first version, one (B6) was later dropped, and two (B2 and B3 (ii)) were redefined.\n"
    % (min(floor["null_687"].values()), max(floor["null_687"].values()))
)
b += "\\section{Experiment E0: the estimator}\nFigure~2 repeats Fig.~2b of the paper for all nine parts as first defined. The blue and green curves compare flights of one aircraft and should lie on zero. The orange curve should be flat. B2, B3 (ii) and B6 are not flat for at least one comparison, which is why they were redefined or dropped.\n"
b += figure(
    "f_e0.pdf",
    "Cross-validated distance against the number of flights, all parts as first defined. Bands: 95\\% intervals of the mean of 50 draws.",
)
b += tab(
    "lrrrrrr",
    [
        "Part",
        "Plug-in bar",
        "Floor 652 (\\%)",
        "Floor 687 (\\%)",
        "CV, two aircraft",
        "CV, 652 split",
        "CV, 687 split",
    ],
    [
        (
            NM[t],
            sg(V0[("cross", 55, t)][:, 0].mean()),
            f"{floor['null_652'][t]:.0f}" if t != "B5ii" else "96.5",
            f"{floor['null_687'][t]:.0f}",
        )
        + tuple(sg(V0[(c, 55, t)][:, 1].mean()) for c in ("cross", "null_652", "null_687"))
        for t in T0
    ],
    "Plug-in and cross-validated (CV) distances at 55 flights per set, mean of 50 draws. Floor: random-split value of one aircraft as a share of the plug-in bar",
    "\\footnotesize",
)
b += "\\section{Experiment E2: how far apart are real flights?}\n"
rows = []
for c in CN:
    for k_ in ("LR", "GB"):
        rows.append(
            (CN[c] if k_ == "LR" else "", k_)
            + tuple(
                f"{np.mean(U[(c, f_, k_)]):.2f} [{min(U[(c, f_, k_)]):.2f}, {max(U[(c, f_, k_)]):.2f}]" for f_ in FS
            )
        )
b += tab(
    "llcccccc",
    ["Comparison", "", "L0", "L1", "L2", "L3", "engine-off", "texture"],
    rows,
    "Flight-level AUC: mean [lowest, highest] of five draws. LR: logistic regression; GB: gradient boosting. L0: all features; L1: offsets removed; L2: dynamics only; L3: battery statistics only",
    "\\scriptsize",
    pre="\\setlength{\\tabcolsep}{3pt}",
)
b += tab(
    "lrrrrr",
    ["Part", "Null 95th pct.", "687, months", "652, 2010/2003", "Aircraft, July", "Aircraft, other era"],
    [
        (NM[t], sg(q95[t]))
        + tuple(
            ("\\textbf{%s}" % sg(np.mean(BB[(c, t)]))) if cls[t][c] else sg(np.mean(BB[(c, t)]))
            for c in ("T687", "E652", "XS", "XW")
        )
        for t in P9
    ],
    "Battery distance between sets of real flights, mean of 20 draws. Bold: above the 95th percentile of 100 random-split draws",
    "\\footnotesize",
)
b += "\\section{Experiment E3: graded defects}\nFigure~3 shows, for each defect, the part aimed at it. A verdict is FAIL (red) when the paired difference from the bar is positive in at least 95~\\% of the draws. The texture-only change D6 is the control and stays at the level of unchanged flights.\n"
b += figure(
    "f_dose.pdf",
    "Response of the targeted part to defect strength. Dots: median of 20 draws; lines: 5th to 95th percentile; orange: the bar. Red FAIL, grey INCONCLUSIVE, green PASS.",
)
rows = []
for c, lb in [
    ("L0_same", "687, same period"),
    ("A687", "687, Apr–May 2001"),
    ("W652", "652, Jan–Mar 2010"),
    ("BAR", "Bar: 652, July 2003"),
] + [
    (f"{d}_{i}", f"{d} {DEF[d][0].split(' (')[0]}, {DEF[d][1][i - 1]}{' %' if d == 'D5' else ''}")
    for d in DEF
    for i in range(1, 5)
]:
    z = E3.g(c, "tstr_r2")
    rows.append(
        (
            lb,
            "–" if c == "BAR" else fp(c),
            f"{E3.g(c, 'auc_L0_GB').mean():.3f}",
            f"{E3.g(c, 'auc_L2_LR').mean():.3f}",
            f"{z.mean():.2f}".replace("-", "−"),
            f"{np.median(z):.2f}",
            "–" if c == "BAR" else str(int((E3.dl(c, "tstr_r2") < 0).sum())),
        )
    )
b += tab(
    "l" + X(4.6) + "rrrrr",
    ["Candidate", "Battery parts that FAIL", "AUC GB", "AUC LR", "TSTR mean", "TSTR median", "Below bar"],
    rows,
    "All candidates of E3. AUC GB: boosting on all features; AUC LR: logistic regression on dynamics; “below bar”: draws of 20 in which TSTR is lower than the bar's. TSTR in double precision",
    "\\scriptsize",
    True,
)
b += (
    "\\section{Experiment E4: two generators}\nBoth generators reproduce the flights of Tail 652 from the recorded inputs. Figure~4 shows all nine parts, including the three that the paper gives as verdicts only, because the bar is close to zero there. Table~7 gives the medians. Figure~5 shows that both generated flights look plausible to the eye.\n"
    + figure(
        "f_e4.pdf",
        "Battery distance in every draw for real Tail 652 flights, the grey-box model G1, the recurrent network G2 and the bar (Tail 687). Letters: verdicts. Black lines: medians.",
    )
)
b += tab(
    "lrrrrrr",
    ["Part", "Real 652", "", "G1", "", "G2", ""],
    [
        (NM[t],) + sum(((sg(np.median(E4.g(c, "bat_" + t))), E4.v(c, t)[0]) for c in ("real652", "G1", "G2")), ())
        for t in P9
    ],
    "Median distance and verdict (P, I, F) per part, 20 draws",
    "\\footnotesize",
)
b += figure(
    os.path.abspath("assets/fig1_1_trace.png"),
    "One recorded flight of Tail 652 and its two generated versions, engine 1. The flight was chosen by rule: of the 46 flights of July 2003, the one whose length is closest to the median.",
    "0.86\\linewidth",
)
b += "\\section{Results that do not favour the method}\n\\begin{itemize}\n\\item \\textbf{One comparison measure had a numerical error.} Section~2 gives the correction, which costs the paper its statement that TSTR flags nothing.\n\\item \\textbf{Two parts resolve nothing at 40 flights.} B1 slow and B3 (ii) are INCONCLUSIVE for nearly every candidate, unchanged flights included.\n\\item \\textbf{Mild defects pass.} The battery flags 17 of the 24 defect sets. It misses decoupling at 0.25, EGT gains of 1 and 2~\\%, and by design the four texture-only sets.\n\\item \\textbf{The level part was added later.} B5 (iii) was designed after a first run had missed EGT gains up to 8~\\%. Its result on D5 is not a blind test.\n\\item \\textbf{The bar aircraft itself fails in another era.} Real Tail 652 flights from 2010 fail B1 slow and B2.\n\\item \\textbf{A pre-stated check failed as written.} Four of 24 random-split tests gave p ≤ 0.05 on the first draw. A later check on five draws found 4 of 120. S2 gives both readings.\n\\item \\textbf{One pair of aircraft.} The two were recorded in different years, all flights had been used in development, and G2 is a single training run that had not fully converged.\n\\end{itemize}\n"
doc("S1_Claims_and_Evidence", "Claims and Evidence", "", b)

# ================================================================= S2 plans
TL = json.load(open("plans/timeline.json"))


def fit(t):
    """Set pipe-table column widths from the longest cell (layout only; text untouched)."""
    L = t.split("\n")
    i = 0
    while i < len(L):
        if re.match(r"\|[-|: ]+\|$", L[i]):
            k = i - 1
            e = i + 1
            while e < len(L) and L[e].startswith("|"):
                e += 1
            R_ = [[c.strip() for c in L[q].strip().strip("|").split("|")] for q in [k, *range(i + 1, e)]]
            L[i] = (
                "|"
                + "|".join(
                    "-" * max(4, min(60, max(len(r[c]) if c < len(r) else 0 for r in R_))) for c in range(len(R_[0]))
                )
                + "|"
            )
            i = e
        i += 1
    return "\n".join(L)


def md(t, shift=1):
    t = fit(t)
    t = re.sub(r"\A# .*\n", "", t)
    o = subprocess.run(
        [
            "pandoc",
            "-f",
            "markdown-implicit_figures-fancy_lists+pipe_tables",
            "-t",
            "latex",
            f"--shift-heading-level-by={shift}",
            "--columns=100",
        ],
        input=t,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    o = re.sub(
        r"\\texttt\{([^{}]*)\}",
        lambda m: "\\texttt{" + m.group(1).replace("/", "/\\allowbreak{}").replace("\\_", "\\_\\allowbreak{}") + "}",
        o,
    )
    return (
        o.replace("\\begin{longtable}", "{\\footnotesize\\begin{longtable}")
        .replace("\\end{longtable}", "\\end{longtable}}")
        .replace("\\begin{verbatim}", "\\begin{Verbatim}[fontsize=\\scriptsize,breaklines]")
        .replace("\\end{verbatim}", "\\end{Verbatim}")
    )


b = "\\callout{What this is.}{The analysis plans exactly as they were committed to version control, before the results of each experiment were computed, followed by the logs of deviations. The plans are working documents. We have not edited their wording, only typeset it.}\n"
b += "\\section{Order of events}\n" + tab(
    "llllll",
    ["Code", "Experiment", "Plan committed", "Commit", "Results committed", "Commit"],
    [(x["code"], x["title"], x["plan"], x["plan_commit"], x["results"], x["results_commit"]) for x in TL],
    "Plans and results in the order they were committed (local time, UTC+5:30)",
    "\\footnotesize",
)
b += "\\textbf{How strong is this record?} The times come from the project's own repository, not from a public registry, so they show our order of work but are not independent proof of it. Plans and runs are close together because the programs run in minutes and were prepared with an AI assistant, as the paper states. All flights had been used in earlier development, so the study is exploratory even where a plan came first.\n\nThree entries need care. The E2 plan was committed after the per-flight statistics had been built, but before any comparison (E2 deviation D1). The E0b plan was written after seeing E0, and the E0c plan after seeing E3 and E4.\n\n\\textbf{Terms used in the plans.}\n\\begin{description}[style=nextline,leftmargin=1.2cm,itemsep=1pt]\n"
for a_, b_ in (
    (
        "round 1, round 2",
        "Earlier development experiments of the project. Round 2 produced the first battery and the grey-box model G1.",
    ),
    (
        "archive 1, archive 8, archive 2",
        "Parts of the public recordings of Tail 687 and Tail 652. Tail 687 archive 2 was kept aside and never read.",
    ),
    (
        "687-CAL, 687-TEST",
        "152 flights of Tail 687 used to fit the generators, and 110 others used as a comparison set.",
    ),
    ("S\\_R2b\\_prior", "The version of G1 used in the paper."),
    (
        "old, plug-in; new",
        "The mean absolute difference; the cross-validated squared distance of Eq. (1) in the paper.",
    ),
    ("LR, GB; L0 to L3", "Logistic regression and gradient boosting; the feature sets of Table 3 in the paper."),
    ("era, season; H2, claim 3", "Recording period; labels of an internal paper plan."),
    ("units (fuel flow)", "lb/h."),
):
    b += "\\item[%s] %s\n" % (a_, b_)
b += "\\end{description}\n"
for x in TL:
    c, t, p = x["code"], x["title"], x["plan_commit"]
    s = open(f"plans/{c}_plan.md").read()
    if c == "E0b":
        s = "# x\n" + s[s.index("\n", s.index("## E0b")) + 1 :]
    s = re.split(r"\n## Results\s*\n", s)[0]
    b += "\\needspace{10\\baselineskip}\\section{Plan %s: %s}\n{\\small\\color{ink} As committed on %s (%s).}\n\n" % (
        c,
        t,
        x["plan"],
        p,
    ) + md(s, 0)
b += "\\section{Deviations}\nThese logs were written when each deviation was found. They give the result under the plan as written and under the reading we used. E0c has none, and E3 deviation D2 also covers the TSTR values of E4.\n"
for c, d_ in (("E0", "paper_e0"), ("E2", "paper_e2"), ("E3", "paper_e3")):
    b += "\\subsection{%s}\n" % c + md(open(f"{A}{d_}/DEVIATIONS.md").read(), 1)
doc("S2_Plans_and_Deviations", "Analysis Plans and Deviations", "", b)


# ================================================================= S3 code and data
def src(path, names):
    s = open(A + path).read()
    L = s.split("\n")
    out = []
    for nd in ast.parse(s).body:
        nm = getattr(nd, "name", None) or (
            nd.targets[0].id if isinstance(nd, ast.Assign) and isinstance(nd.targets[0], ast.Name) else None
        )
        if nm in names:
            out.append((nm, "\n".join(L[nd.lineno - 1 : nd.end_lineno])))
    assert {n_ for n_, _ in out} == set(names), (path, set(names) - {n_ for n_, _ in out})
    return (
        "\\begin{Verbatim}[fontsize=\\fontsize{7.6}{9.1}\\selectfont,breaklines,breakanywhere,frame=leftline,framesep=6pt,rulecolor=\\color{tint},framerule=2pt]\n"
        + "\n\n".join(t for _, t in out)
        + "\n\\end{Verbatim}\n"
    )


b = "\\callout{What this is.}{The functions that define the method, copied unchanged from the analysis code, and the per-draw values behind the tables of the paper. TSTR values are the corrected ones (S1, Section 2). File reading, plotting and job control are left out.}\n"
b += "\\section{Core code}\nPython 3.14.6 with NumPy 2.3.5, SciPy 1.17.1 and scikit-learn 1.9.1; the network was trained with JAX 0.11.2. In the listings, \\texttt{R.RATE} is 4~Hz, \\texttt{R.LSB\\_REC} the recorder step of each channel, \\texttt{R.FAM} the four channels N1, N2, EGT and FF, and \\texttt{lowpass} a zero-phase fourth-order Butterworth filter.\n"
for h, t, p, n_ in (
    (
        "Cross-validated distance (Eq. 1)",
        "Groups of flights are turned into group objects, then compared. \\texttt{v2} selects the redefined parts used in the paper.",
        "paper_e0/src/e0.py",
        ["obj_v2", "obj", "cv_dist"],
    ),
    (
        "Battery statistics per flight",
        "\\texttt{air\\_mask} is the first airborne rule. For the results of Sects. 5.2 to 5.4 it was replaced by that rule combined with the weight-on-wheels signal.",
        "settling_experiment_round2/src/battery.py",
        [
            "LAG_PAIRS",
            "B3_PAIRS",
            "B3_BANDS",
            "VAR_CH",
            "air_mask",
            "b1_stats",
            "_lag",
            "b2_stats",
            "b3_spectral",
            "b3_steps",
            "b4_granger",
            "b5_moments",
            "b5_group",
            "b9_rows",
        ],
    ),
    ("Defects D1 to D6", "", "paper_e3/src/e3_build.py", ["LEVELS", "D6_HALF_WIDTH", "_round", "engoff", "perturb"]),
    (
        "Classifiers",
        "Folds follow the calendar: flights are sorted by date and cut into five blocks.",
        "paper_e2/src/e2.py",
        ["FEATSETS", "time_folds", "make", "oof_auc"],
    ),
    (
        "TSTR and evaluation of one candidate",
        "This is the code as run for the paper. The rows arrive in single precision, which caused the error described in S1. The corrected values cast \\texttt{Xtr}, \\texttt{ytr}, \\texttt{Xte} and \\texttt{yte} to double precision and change nothing else.",
        "paper_e3/src/e3.py",
        ["tstr", "evaluate"],
    ),
    (
        "Recurrent generator G2",
        "The training loss skips the first 240 steps of each 1,440-step window.",
        "paper_e4/src/train_gru.py",
        ["H", "BATCH", "CLIP", "N_VAL", "cell", "run", "loss"],
    ),
):
    b += "\\needspace{8\\baselineskip}\\subsection{%s}\n%s\n" % (h, t) + src(p, n_)
b += (
    "\\needspace{8\\baselineskip}\\subsection{Verdict rule}\n\\texttt{dl} holds the 20 paired differences between candidate and bar.\n"
    + "\\begin{Verbatim}[fontsize=\\fontsize{7.6}{9.1}\\selectfont,frame=leftline,framesep=6pt,rulecolor=\\color{tint},framerule=2pt]\n"
    + "\n".join(
        x.strip()
        for x in open(A + "paper_e3/src/e3_report.py").read().split("\n")
        if re.search(r'parts\[t\] =|"battery_flag"\] =|_ref_flag"\] =|_unref_flag"\] =', x)
    )
    + "\n\\end{Verbatim}\n"
)
b += "\\clearpage\\section{Per-draw values}\n"
b += tab(
    "ll" + "l" * 6,
    ["Comparison", "", "L0", "L1", "L2", "L3", "engine-off", "texture"],
    [
        (CN[c] if k_ == "LR" else "", k_)
        + tuple(" ".join(f"{x:.2f}".replace("0.", ".", 1) for x in U[(c, f_, k_)]) for f_ in FS)
        for c in CN
        for k_ in ("LR", "GB")
    ],
    "E2: flight-level AUC in draws 1 to 5",
    "\\fontsize{6.4}{8}\\selectfont",
    pre="\\setlength{\\tabcolsep}{3pt}",
)
lab = dict(
    [("L0_same", "687 same period"), ("A687", "687 Apr–May"), ("W652", "652 2010")]
    + [(f"{d}_{i}", f"{d} at {DEF[d][1][i - 1]}") for d in DEF for i in range(1, 5)]
)
mb = {t: np.median(E3.g("BAR", "bat_" + t)) for t in P9}
b += tab(
    "l" + "r" * 9,
    ["Candidate"] + [NM[t] for t in P9],
    [
        (lab[c],)
        + tuple(", ".join(sg(x / abs(mb[t])) for x in np.percentile(E3.dl(c, "bat_" + t), [5, 95])) for t in P9)
        for c in lab
    ],
    "E3: 5th and 95th percentile of the paired difference from the bar, over 20 draws, in units of the median bar distance. Both above zero: FAIL; both below: PASS",
    "\\fontsize{6.4}{8}\\selectfont",
    pre="\\setlength{\\tabcolsep}{3.2pt}",
)
b += "\\begin{landscape}\n" + tab(
    "l" + "r" * 20,
    ["Candidate"] + [str(i + 1) for i in range(20)],
    [
        (l_,) + tuple(f"{x:.2f}".replace("-", "−") for x in E3.g(c, "tstr_r2"))
        for c, l_ in [("BAR", "bar")] + list(lab.items())
    ],
    "E3: TSTR $R^2$ in each of the 20 draws, double precision",
    "\\fontsize{7}{8.6}\\selectfont",
    pre="\\setlength{\\tabcolsep}{4pt}",
)
b += (
    tab(
        "lr" + "r" * 12,
        ["Set", "Draw"] + [NM[t] for t in P9] + ["AUC GB", "AUC LR", "TSTR"],
        [
            (n_ if i == 0 else "", str(i + 1))
            + tuple(sg(E4.g(c, "bat_" + t)[i]) for t in P9)
            + tuple(f"{E4.g(c, k_)[i]:.3f}".replace("-", "−") for k_ in ("auc_L0_GB", "auc_L2_LR", "tstr_r2"))
            for c, n_ in (("real652", "real 652"), ("G1", "G1"), ("G2", "G2"), ("BAR", "bar"))
            for i in range(20)
        ],
        "E4: every measure in every draw (TSTR in double precision)",
        "\\fontsize{7}{8.6}\\selectfont",
        True,
    )
    + "\\end{landscape}\n"
)
ref, cand = ({x.strip() for x in open(A + f"paper_e3/{h}_half.txt") if x.strip()} for h in ("ref", "cand"))


def mark(r):
    m = (
        ("c" if r["set"] == "687-CAL" else "")
        + ("r" if r["file"] in ref else "")
        + ("k" if r["file"] in cand else "")
    )
    return r["file"][:-4] + ("\\,%s" % m if m else "")


ids = [mark(r) for r in sorted(SPL, key=lambda r: r["file"])]
nc = 8
nr = -(-len(ids) // nc)
ids += [""] * (nr * nc - len(ids))
b += (
    "\\clearpage\\section{Flights}\n"
    + "The recordings are public (NASA DASHlink, Sample Flight Data). Table~5 names the 491 flights used, so the pools can be rebuilt. A name is the tail number followed by the start time, YYYYMMDDHHMM. Marks: c, used to fit both generators; r, reference half of E3; k, candidate half of E3.\n"
)
b += (
    "{\\captionof{table}{The 491 eligible flights}\\centering\\fontsize{6.3}{7.9}\\selectfont\\ttfamily\\setlength{\\tabcolsep}{3pt}\\renewcommand{\\arraystretch}{1}\\begin{tabular}{@{}"
    + "l" * nc
    + "@{}}\\toprule\n"
    + "\n".join(" & ".join(ids[i + j * nr] for j in range(nc)) + " \\\\" for i in range(nr))
    + "\n\\bottomrule\\end{tabular}\\par}\n"
)
doc("S3_Code_and_Data", "Core Code and Per-Draw Data", "", b)
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(3) as ex:
    list(ex.map(lambda a: compile_(*a), JOBS))
print(len(CL), "claims checked,", sum(c[3].startswith("\\textbf") for c in CL), "corrected")
