"""Redraw the verdict grid with the corrected TSTR verdicts (ERRATA.md). Usage: python assets/make_verdicts.py"""

import csv
import json
import os
import shutil
import sys
import tempfile

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "review1", "src"))
import figures  # noqa: E402

E3 = os.path.join(ROOT, "analysis", "paper_e0c", "results", "e3", "e3_summary.json")
rows = list(csv.DictReader(open(os.path.join(ROOT, "analysis/paper_e3/results/tstr_double_precision.csv"))))


def tstr(c):
    return np.array([float(r["double_precision"]) for r in rows if (r["experiment"], r["candidate"]) == ("E3", c)])


summary = json.load(open(E3))
for c, f in summary["flags"].items():
    f["tstr_ref_flag"] = bool(c != "BAR" and np.percentile(tstr(c) - tstr("BAR"), 95) < 0)
with tempfile.TemporaryDirectory() as tmp:
    d = os.path.join(tmp, "paper_e0c", "results", "e3")
    os.makedirs(d)
    json.dump(summary, open(os.path.join(d, "e3_summary.json"), "w"))
    figures.verdicts(tmp, tmp)
    shutil.move(os.path.join(tmp, "fig2_4_verdicts.png"), os.path.join(ROOT, "assets", "fig2_4_verdicts.png"))
