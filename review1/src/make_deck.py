"""Build the Review 1 presentation on the college sample .pptx (template, banner, logo, footer, title slide kept).

Usage (repository root): python3 -I make_deck.py SAMPLE_PPTX ANALYSIS_DIR FIGURE_DIR CITATIONS_JSON OUT_PPTX
"""
import copy
import csv
import json
import os
import re
import sys

import numpy as np
from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_MARKER_STYLE, XL_TICK_LABEL_POSITION
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import REFS, SUBTITLE, TITLE  # noqa: E402

SAMPLE, RES, FIGS, CITES, OUT = sys.argv[1:6]
ORDER = json.load(open(CITES))
NAVY, BLUE, ORANGE, AQUA, INK, GREY = "1F3A5F", "2A78D6", "EB6834", "1BAF7A", "16202C", "52514E"
TINT, WARM, MINT, RED, REDT, LINE, WHITE = "EAF0F7", "FDEEE6", "E6F5EE", "D03B3B", "FBE6E6", "C9D1DB", "FFFFFF"
L, C, R_ = PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT
prs = Presentation(SAMPLE)
slides = list(prs.slides)
TITLE_SP = copy.deepcopy(next(s for s in slides[2].shapes if s.is_placeholder)._element)
LAYOUT = slides[2].slide_layout


def rgb(h):
    return RGBColor.from_string(h)


def cites(t):
    return re.sub(r"\{([a-z0-9,]+)\}", lambda m: ", ".join(f"[{ORDER.index(k) + 1}]" for k in m.group(1).split(",")), t)


def write(tf, paras, size=16, color=INK, align=L, after=4, bold=False, spacing=None):
    """paras: strings or dicts(t, size, color, bold, bullet, align, after). **bold** inline."""
    paras = [paras] if isinstance(paras, (str, dict)) else paras
    for i, p in enumerate(paras):
        p = {"t": p} if isinstance(p, str) else p
        par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        par.alignment = p.get("align", align)
        par.space_after = Pt(p.get("after", after if i < len(paras) - 1 else 0))
        par.space_before = Pt(0)
        if spacing:
            par.line_spacing = spacing
        ppr = par._p.get_or_add_pPr()
        if p.get("bullet"):
            ppr.set("marL", "228600"), ppr.set("indent", "-228600")
            bf = etree.SubElement(ppr, qn("a:buFont"))
            bf.set("typeface", "Arial")
            etree.SubElement(ppr, qn("a:buChar")).set("char", "•")
        else:
            ppr.set("marL", "0"), ppr.set("indent", "0")
            etree.SubElement(ppr, qn("a:buNone"))
        for part in re.split(r"(\*\*.+?\*\*)", cites(p["t"])):
            if not part:
                continue
            b = p.get("bold", bold)
            if part.startswith("**"):
                part, b = part[2:-2], True
            r = par.add_run()
            r.text = part
            f = r.font
            f.size, f.bold, f.name = Pt(p.get("size", size)), b, "Calibri"
            f.color.rgb = rgb(p.get("color", color))


def text(s, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, name=None, **k):
    sh = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = sh.text_frame
    tf.word_wrap, tf.vertical_anchor = True, anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    write(tf, paras, **k)
    if name:
        sh.name = name
    return sh


def box(s, x, y, w, h, paras=None, fill=WHITE, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, anchor=MSO_ANCHOR.MIDDLE,
        m=0.1, rad=0.08, name=None, lw=1.25, dash=False, **k):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = min(0.5, rad / min(w, h))
    sh.shadow.inherit = False
    sh._element.find(".//" + qn("a:effectRef")).set("idx", "0")
    if fill:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
    else:
        sh.fill.background()
    if line:
        sh.line.color.rgb, sh.line.width = rgb(line), Pt(lw)
    else:
        sh.line.fill.background()
    tf = sh.text_frame
    tf.word_wrap, tf.vertical_anchor = True, anchor
    tf.margin_left = tf.margin_right = Inches(m)
    tf.margin_top = tf.margin_bottom = Inches(min(m, 0.08))
    if paras:
        write(tf, paras, **k)
    if name:
        sh.name = name
    return sh


def badge(s, x, y, d, t, fill=NAVY, size=14):
    sh = box(s, x, y, d, d, {"t": str(t), "bold": True}, fill=fill, shape=MSO_SHAPE.OVAL, m=0, size=size, color=WHITE, align=C)
    return sh


def line(s, x0, y0, x1, y1, color=GREY, w=1.5, head=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x0), Inches(y0), Inches(x1), Inches(y1))
    c.line.color.rgb, c.line.width = rgb(color), Pt(w)
    if head:
        e = etree.SubElement(c.line._get_or_add_ln(), qn("a:tailEnd"))
        e.set("type", "triangle")
    return c


def table(s, x, y, widths, rows, heights, size=12, head=True, align=None, fills=None, colors=None, bold0=True, name="table"):
    gf = s.shapes.add_table(len(rows), len(widths), Inches(x), Inches(y), Inches(sum(widths)), Inches(sum(heights)))
    gf.name = name
    t = gf.table
    tp = t._tbl.tblPr
    for a in ("bandRow", "firstRow"):
        tp.set(a, "0")
    tp.set("firstRow", "1" if head else "0")
    sid = tp.find(qn("a:tableStyleId"))
    if sid is not None:
        sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
    for i, w in enumerate(widths):
        t.columns[i].width = Inches(w)
    for ri, row in enumerate(rows):
        t.rows[ri].height = Inches(heights[ri])
        for ci, v in enumerate(row):
            c = t.cell(ri, ci)
            hd = head and ri == 0
            f = NAVY if hd else (fills or {}).get((ri, ci)) or (WHITE if ri % 2 else "F6F8FB")
            c.fill.solid()
            c.fill.fore_color.rgb = rgb(f)
            c.margin_left = c.margin_right = Inches(0.07)
            c.margin_top = c.margin_bottom = Inches(0.035)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            col = WHITE if hd else (colors or {}).get((ri, ci), INK)
            write(c.text_frame, v if isinstance(v, list) else str(v).split("\n"), size=size, color=col, after=2,
                  align=(align[ci] if align else L), bold=hd or (bold0 and ci == 0))
            tcpr = c._tc.get_or_add_tcPr()
            for k, tag in enumerate(("a:lnL", "a:lnR", "a:lnT", "a:lnB")):
                ln = etree.Element(qn(tag))
                if tag in ("a:lnT", "a:lnB"):
                    ln.set("w", "9525")
                    etree.SubElement(etree.SubElement(ln, qn("a:solidFill")), qn("a:srgbClr")).set("val", LINE)
                else:
                    ln.set("w", "0")
                    etree.SubElement(ln, qn("a:noFill"))
                tcpr.insert(k, ln)
    return t


def set_title(sp, t):
    """Template title, set at the banner's own 32 pt and centred on the banner."""
    off, ext = sp.find(".//" + qn("a:off")), sp.find(".//" + qn("a:ext"))
    off.set("y", "274638"), ext.set("cy", "584200")
    bp = sp.find(".//" + qn("a:bodyPr"))
    bp.set("tIns", "0"), bp.set("bIns", "0")
    for ch in list(bp):
        bp.remove(ch)
    etree.SubElement(bp, qn("a:noAutofit"))
    rs = sp.findall(".//" + qn("a:r"))
    rs[0].find(qn("a:t")).text = t
    rs[0].find(qn("a:rPr")).set("sz", "3200")
    for r in rs[1:]:
        r.getparent().remove(r)


NEW = []


def slide(title, notes):
    s = prs.slides.add_slide(LAYOUT)
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    sp = copy.deepcopy(TITLE_SP)
    set_title(sp, title)
    s.shapes._spTree.append(sp)
    s.notes_slide.notes_text_frame.text = notes
    NEW.append(s)
    return s


def claim(s, t, y=1.08, size=21):
    text(s, 0.4, y, 9.2, 0.75, {"t": t, "bold": True}, size=size, color=NAVY, anchor=MSO_ANCHOR.MIDDLE, name="Key message")


def axis_style(ch, size=12):
    for ax in (ch.category_axis, ch.value_axis):
        ax.tick_labels.font.size, ax.tick_labels.font.name = Pt(size), "Calibri"
        ax.tick_labels.font.color.rgb = rgb(GREY)
        ax.format.line.color.rgb = rgb(LINE)
    ch.value_axis.major_gridlines.format.line.color.rgb = rgb("DCDFE4")
    ch.value_axis.major_gridlines.format.line.width = Pt(0.75)
    ch.category_axis.has_major_gridlines = False


def legend(ch, pos=XL_LEGEND_POSITION.TOP, size=13):
    ch.has_legend = True
    ch.legend.position, ch.legend.include_in_layout = pos, False
    ch.legend.font.size, ch.legend.font.name = Pt(size), "Calibri"
    ch.legend.font.color.rgb = rgb(INK)


def ax_title(ax, t, size=12):
    ax.has_title = True
    ax.axis_title.text_frame.text = t
    f = ax.axis_title.text_frame.paragraphs[0].runs[0].font
    f.size, f.bold, f.name = Pt(size), False, "Calibri"
    f.color.rgb = rgb(GREY)


# ============================================================ slides 1 and 2: sample format, our text
s1 = slides[0]
tb = [s for s in s1.shapes if s.has_text_frame][1].text_frame
tb.paragraphs[0].runs[0].text = TITLE
tb.paragraphs[1].runs[0].text = SUBTITLE
s1.notes_slide.notes_text_frame.text = ("Project title and team details. The project asks when synthetic aircraft-engine data may be called realistic, and answers: "
                                        "when it is as close to a real aircraft as another real aircraft is.")
s2 = slides[1]
AG = {"Admission without labels, and the instrument that judges it": "Synthetic data are judged against the wrong reference",
      "Measure admission quality and bound the label-free gate": "Use the difference between real aircraft as the bar",
      "Admission calculus → external benchmark → instrument audit": "Three sets → nine statistics → a tested verdict rule"}
hit = 0
for sh in s2.shapes:
    for p in sh.text_frame.paragraphs:
        t = "".join(r.text for r in p.runs).strip()
        if t in AG:
            p.runs[0].text = AG[t]
            for r in p.runs[1:]:
                r.text = ""
            hit += 1
assert hit == 3, hit
set_title(next(s for s in s2.shapes if s.is_placeholder)._element, "Agenda")
s2.notes_slide.notes_text_frame.text = "The agenda follows the Review 1 template: problem, purpose, method, expected results, literature, plan and conclusion."

# ============================================================ 3 Introduction
s = slide("Introduction", "One of the three lines in each panel is a recorded flight; the other two were generated. By eye they are close. Data like these are "
          "proposed for training maintenance models, because real failures are rare and seldom published. The flight was chosen by a fixed rule: the one whose length is closest to the median.")
claim(s, "One of these flights was recorded. The other two were generated.")
s.shapes.add_picture(os.path.join(FIGS, "deck_trace.png"), Inches(0.35), Inches(1.85), width=Inches(9.3)).name = "Flight trace"
NEW[-1].shapes[-1]._element.find(".//" + qn("p:cNvPr")).set("descr", "Fan speed, exhaust gas temperature and fuel flow of one flight: recorded, grey-box model and neural network.")
text(s, 0.4, 6.1, 9.2, 1.1, [
    {"t": "Every public aircraft-engine degradation data set is simulated {mauthe}, so models learn from data like these.", "bullet": True},
    {"t": "The eye cannot judge them. This project asks what a fair test would be.", "bullet": True}], size=17, after=5)

# ============================================================ 4 Problem
s = slide("Statement of the Problem", "All three cards compare real flights with real flights, so a fair test should accept all of them. The usual reference is the first card. "
          "A simulated aircraft is a new aircraft, so the fair reference is the third card. The ranges cover four feature sets plus engine-off readings, with two classifiers.")
claim(s, "Real flights fail the usual realism test")
text(s, 0.4, 1.82, 9.2, 0.6, "Can a classifier tell two sets of **real** flights apart? 0.50 means it is guessing, 1.00 means always.", size=17)
for i, (a, b, rng, t, col, fc) in enumerate((("687", "687", "0.43–0.54", "Same aircraft, same period\n(the usual reference)", "0F7A53", MINT),
                                             ("2001", "2001\u200a+", "0.61–0.94", "Same aircraft,\nmonths or years apart", "1F5FAE", TINT),
                                             ("687", "652", "0.95–1.00", "Two aircraft\nof the same type", "B4461B", WARM))):
    x = 0.4 + i * 3.1
    box(s, x, 2.5, 3.0, 2.35, fill=fc, name=f"Reference {i + 1}")
    text(s, x + 0.1, 2.68, 2.8, 0.75, {"t": rng, "bold": True}, size=34, color=col, align=C)
    text(s, x + 0.1, 3.42, 2.8, 0.3, "classifier AUC", size=14, color=GREY, align=C)
    text(s, x + 0.1, 3.85, 2.8, 0.8, [{"t": q} for q in t.split("\n")], size=17, align=C, after=0)
text(s, 0.4, 5.1, 9.2, 2.1, [
    {"t": "**Wrong reference:** a random split asks if the data could be the same aircraft. A simulated aircraft is a new one.", "bullet": True},
    {"t": "**Noisy bar:** simple distances are above zero even for identical sources, so they partly measure sample size.", "bullet": True},
    {"t": "**One score:** a single number does not say what is wrong with the data.", "bullet": True}], size=17, after=6)

# ============================================================ 5 Purpose
s = slide("Purpose of the project", "The purpose is a tested acceptance rule, not a better generator. The generators are test cases for the rule.")
claim(s, "Accept synthetic data only if they are as close to a real aircraft as another real aircraft is")
text(s, 0.4, 1.95, 9.2, 0.35, "The project aims to achieve the following objectives", size=17, color=GREY)
for i, (h, b) in enumerate((("Build a bar that is not noise", "Replace distances that shrink with sample size by an estimator that reads zero when nothing differs."),
                            ("Measure how real aircraft differ", "Compare two aircraft, and one aircraft across months and years, with sensor offsets removed."),
                            ("Test the tests", "Inject six faults of known size into real flights and see which measures notice."),
                            ("Judge two generators", "Apply the same rule to a physics-based model and a neural network."))):
    x, y = 0.4 + (i % 2) * 4.7, 2.5 + (i // 2) * 2.3
    box(s, x, y, 4.5, 2.1, fill=TINT, name=f"Objective {i + 1}")
    badge(s, x + 0.2, y + 0.22, 0.5, i + 1, size=18)
    text(s, x + 0.85, y + 0.22, 3.5, 0.5, {"t": h, "bold": True}, size=19, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.85, y + 0.85, 3.45, 1.15, b, size=16)

# ============================================================ 6 Methodology: design
s = slide("Proposed Methodology", "Three sets of 40 flights are drawn, 20 times. Candidate and bar are measured against the same reference. The verdict is read from the "
          "5th to 95th percentile of the difference: above zero is FAIL, below zero is PASS, and anything else is INCONCLUSIVE.")
claim(s, "Ask one question: is the candidate closer to the reference than another real aircraft is?", size=20)
for x, n, t in ((0.4, 1, "Draw three sets"), (3.6, 2, "Measure against R"), (6.8, 3, "Compare, 20 times")):
    badge(s, x, 1.97, 0.4, n, size=15)
    text(s, x + 0.5, 1.97, 2.4, 0.4, {"t": t, "bold": True}, size=17, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
ys = (2.55, 3.85, 5.15)
for y, (t, b, f, ln, tc) in zip(ys, (("Reference R", "40 real flights of the target aircraft", TINT, NAVY, NAVY),
                                     ("Candidate C", "40 flights: generated, faulty or real", WHITE, NAVY, NAVY),
                                     ("Bar B", "40 real flights of another aircraft", WARM, ORANGE, "A33F12"))):
    box(s, 0.4, y, 2.65, 1.1, [{"t": t, "bold": True, "size": 17, "color": tc}, b], fill=f, line=ln, size=14, align=C, after=2, name=t)
for y, (t, b, f, tc, bc) in zip(ys, (("Behavioural battery", "nine parts, one per mechanism", NAVY, WHITE, WHITE),
                                     ("Classifier", "can it tell the sets apart?", WHITE, NAVY, INK),
                                     ("TSTR", "train on the set, test on R", WHITE, NAVY, INK))):
    box(s, 3.6, y, 2.65, 1.1, [{"t": t, "bold": True, "size": 17, "color": tc}, {"t": b, "color": bc}], fill=f, line=NAVY, size=14, align=C, after=2, name=t)
for x in (3.05, 6.25):
    for y in ys:
        line(s, x, y + 0.55, x + 0.18, y + 0.55)
    line(s, x + 0.18, ys[0] + 0.55, x + 0.18, ys[2] + 0.55)
for y in ys:
    line(s, 3.23, y + 0.55, 3.6, y + 0.55, head=True)
line(s, 6.43, ys[1] + 0.55, 6.8, ys[1] + 0.55, head=True)
box(s, 6.8, 2.55, 2.8, 3.7, fill="F6F8FB", line=NAVY, name="Verdict panel")
text(s, 6.9, 2.66, 2.6, 0.35, "distance of C minus distance of B", size=13, color=GREY, align=C)
line(s, 8.2, 3.05, 8.2, 5.92, w=1.25)
for y, a, b, col, t in ((3.12, 0.12, 1.15, RED, "FAIL"), (4.08, -0.6, 0.6, "747A83", "INCONCLUSIVE"), (5.04, -1.15, -0.12, "0F8A5B", "PASS")):
    box(s, 8.2 + a, y + 0.42, b - a, 0.12, fill=col, shape=MSO_SHAPE.RECTANGLE, name=t + " interval")
    box(s, 8.2 - 0.78, y + 0.02, 1.56, 0.32, {"t": t, "bold": True}, fill="F6F8FB", shape=MSO_SHAPE.RECTANGLE, m=0, size=15, color=col, align=C, name=t)
text(s, 6.9, 5.93, 2.6, 0.28, "closer    0    further", size=13, color=GREY, align=C)
text(s, 0.4, 6.45, 9.2, 0.75, "Data: 491 public NASA flight recordings {dashlink} of two regional jets, Tail 687 (2001) and Tail 652 (2003 and 2010), with four channels per engine at 4 Hz.", size=15, color=GREY)

# ============================================================ 7 Methodology: battery
s = slide("Proposed Methodology", "Each part of the battery covers one mechanism, so a failure points to a cause. The level part was added after a first run had missed a temperature gain, and we say so.")
claim(s, "Nine statistics, each aimed at one engine mechanism")
table(s, 0.4, 1.9, [1.15, 5.0, 3.05], [["Part", "What is measured in each flight", "Mechanism"],
      ["B1 fast", "Correlation of 16 channels, changes faster than 5 s", "Channels move together"],
      ["B1 slow", "The same, changes slower than 5 s", "Channels move together"],
      ["B2", "Time lag between pairs of channels", "Which channel moves first"],
      ["B3 (i)", "Response from lever to fuel, and fuel to the rest", "Dynamic response"],
      ["B3 (ii)", "Time constant after a lever step", "Speed of response"],
      ["B4", "Which channel helps to predict which", "Direction of cause"],
      ["B5 (i)", "Scatter of corrected fuel flow about its curve", "Corrected fuel-flow law"],
      ["B5 (ii)", "Temperature exponent that aligns the EGT curve", "Corrected EGT law"],
      ["B5 (iii)", "Corrected fuel flow and EGT at fixed speeds", "Level of the readings"]], [0.42] + [0.435] * 9, size=15)
box(s, 0.4, 6.42, 9.2, 0.7, "Distances are cross-validated: each set is split in two, and only a difference that shows in both halves counts {walther}.", fill=TINT, size=15, m=0.18)

# ============================================================ 8 Results: estimator
V = {}
for r in csv.DictReader(open(os.path.join(RES, "paper_e0", "results", "e0_draws.csv"))):
    V.setdefault((r["comparison"], int(r["n"]), r["test"]), []).append((float(r["old"]), float(r["new"])))
V = {k: np.array(v) for k, v in V.items()}
s = slide("Expected Results and Implications", "Left: the simple distance falls as flights are added, even for two halves of the same aircraft. Right: the cross-validated distance is flat for "
          "two aircraft and sits at zero for one aircraft. In the old method, 7 to 96 percent of the bar was noise at 55 flights per set.")
claim(s, "The old bar partly measured sample size; the new one does not")
for j, (t, x) in enumerate((("Before: simple distance", 0.35), ("After: cross-validated (×1000)", 5.05))):
    text(s, x + 0.1, 1.88, 4.4, 0.35, {"t": t, "bold": True}, size=16, color=NAVY)
    cd = XyChartData()
    for c, lab in (("cross", "Two aircraft"), ("null_652", "Same aircraft (652)"), ("null_687", "Same aircraft (687)")):
        se = cd.add_series(lab)
        for n in sorted(k[1] for k in V if k[0] == c and k[2] == "B1_fast"):
            se.add_data_point(n, round(float(V[(c, n, "B1_fast")][:, j].mean()) * (1000 if j else 1), 5))
    gf = s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES_NO_MARKERS, Inches(x), Inches(2.2), Inches(4.6), Inches(3.2), cd)
    gf.name = t
    ch = gf.chart
    axis_style(ch)
    legend(ch, XL_LEGEND_POSITION.BOTTOM, 12)
    ch.category_axis.minimum_scale, ch.category_axis.maximum_scale, ch.category_axis.major_unit = 0, 120, 20
    ch.value_axis.minimum_scale, ch.value_axis.maximum_scale = (0, 0.07) if j == 0 else (-1, 5)
    ch.value_axis.major_unit = 0.02 if j == 0 else 1
    ch.value_axis.tick_labels.number_format, ch.value_axis.tick_labels.number_format_is_linked = "0.00" if j == 0 else "0", False
    ch.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    ax_title(ch.category_axis, "Flights per set")
    for se, col in zip(ch.plots[0].series, (ORANGE, BLUE, AQUA)):
        se.format.line.color.rgb, se.format.line.width, se.smooth = rgb(col), Pt(2.5), False
        se.marker.style, se.marker.size = XL_MARKER_STYLE.CIRCLE, 7
        se.marker.format.fill.solid()
        se.marker.format.fill.fore_color.rgb = rgb(col)
        se.marker.format.line.color.rgb = rgb(WHITE)
for x, a, b in ((0.4, "7–96 %", "of the old bar was sampling noise at 55 flights per set, depending on the part"),
                (5.1, "5 of 108", "intervals for identical sources exclude zero; chance alone gives 5.4")):
    box(s, x, 5.62, 4.5, 1.45, fill=TINT)
    text(s, x + 0.15, 5.62, 1.75, 1.45, {"t": a, "bold": True}, size=27, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 1.95, 5.62, 2.45, 1.45, b, size=15, anchor=MSO_ANCHOR.MIDDLE)

# ============================================================ 9 Results: separability
A = {}
for r in csv.DictReader(open(os.path.join(RES, "paper_e2", "results", "e2_auc.csv"))):
    A.setdefault((r["comparison"], r["featset"], r["clf"]), []).append(float(r["auc"]))
s = slide("Expected Results and Implications", "Gradient boosting, mean of five draws of 40 against 40 flights. Taking away sensor offsets and then levels lowers the score between periods, but two aircraft stay "
          "separable at about 0.99. So the difference lies in the dynamics, not only in the sensors.")
claim(s, "Two real aircraft stay separable even without sensor offsets and levels")
cd = CategoryChartData()
cd.categories = ["All features", "Offsets removed", "Dynamics only", "Battery statistics"]
for c, lab in (("N687", "687 random split"), ("T687", "687 summer vs spring 2001"), ("E652", "652 in 2010 vs 2003"), ("XS", "652 vs 687, same month")):
    cd.add_series(lab, [round(float(np.mean(A[(c, f, "GB")])), 2) for f in ("L0", "L1", "L2", "L3")])
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.35), Inches(1.85), Inches(9.3), Inches(4.0), cd)
gf.name = "AUC by feature set"
ch = gf.chart
axis_style(ch, 14)
legend(ch, size=13)
ch.value_axis.minimum_scale, ch.value_axis.maximum_scale, ch.value_axis.major_unit = 0, 1.1, 0.25
ch.value_axis.tick_labels.number_format, ch.value_axis.tick_labels.number_format_is_linked = "0.00", False
ax_title(ch.value_axis, "Classifier AUC (0.5 = guessing)", 13)
pl = ch.plots[0]
pl.gap_width, pl.overlap = 55, -6
for se, col in zip(pl.series, (AQUA, "8DB8EA", BLUE, ORANGE)):
    se.format.fill.solid()
    se.format.fill.fore_color.rgb = rgb(col)
    dl = se.data_labels
    dl.show_value, dl.position, dl.number_format, dl.number_format_is_linked = True, XL_LABEL_POSITION.OUTSIDE_END, "0.00", False
    dl.font.size, dl.font.name = Pt(12), "Calibri"
    dl.font.color.rgb = rgb(INK)
text(s, 0.4, 6.0, 9.2, 1.2, [
    {"t": "“A classifier can tell them apart” is true of real aircraft, so it cannot prove that data are unrealistic.", "bullet": True},
    {"t": "One aircraft also drifts: its corrected levels moved about 2 % between 2003 and 2010, against about 1 % between the two aircraft.", "bullet": True}], size=16, after=5)

# ============================================================ 10 Results: defects
s = slide("Expected Results and Implications", "Six faults were injected at four strengths, 24 candidates in all. Against the bar, the classifier and TSTR flag none. Without a bar, the classifier flags all 24 but also real flights. "
          "The battery flags 17 of 24, on the mechanism each fault disturbs, and passes texture. The level part that catches the gain was added after a first run, so that row is not a blind test.")
claim(s, "Only the battery accepts the same aircraft and still catches the faults", size=20)
rows = [["Candidate", "Battery flags it from", "Parts that fail first", "Classifier\nvs bar", "TSTR\nvs bar", "Classifier,\nno bar"],
        ["Real 687, same period", "never", "", "accepts", "accepts", "accepts"],
        ["Real 687, earlier in 2001", "never", "", "accepts", "accepts", "rejects"],
        ["Real 652, in 2010", "flagged", "B1 slow, B2", "accepts", "accepts", "rejects"],
        ["Noise", "0.5 recorder steps", "B1 fast, B3 (i), B4", "accepts", "accepts", "rejects"],
        ["Fuel flow delayed", "0.25 s", "B1 fast, B2, B4", "accepts", "accepts", "rejects"],
        ["Temperature lag", "0.5 s", "B1 fast, B3 (i)", "accepts", "accepts", "rejects"],
        ["Fuel flow decoupled", "half of the signal", "B1 fast, B3 (i), B4", "accepts", "accepts", "rejects"],
        ["Temperature gain", "+4 % (about 20 °C)", "B5 (iii)", "accepts", "accepts", "rejects"],
        ["Recorder texture only", "never", "", "accepts", "accepts", "rejects"]]
fills, cols = {}, {}
good = "0F6B48"
for i, r in enumerate(rows[1:], 1):
    real = i <= 3
    tex = i == 9
    bflag = r[1] != "never"
    ok = (not bflag) if (real or tex) else bflag
    if i != 3:
        fills[(i, 1)], cols[(i, 1)] = (MINT, good) if ok else (REDT, "A52A2A")
    for c in (3, 4, 5):
        ok = (r[c] == "accepts") if (real or tex) else (r[c] == "rejects")
        if i != 3:
            fills[(i, c)], cols[(i, c)] = (MINT, good) if ok else (REDT, "A52A2A")
table(s, 0.3, 1.88, [2.2, 1.85, 2.05, 1.1, 1.05, 1.15], rows, [0.6] + [0.425] * 9, size=14, align=[L, L, L, C, C, C], fills=fills, colors=cols)
box(s, 0.32, 6.5, 0.24, 0.24, fill=MINT, line=good, lw=0.75, shape=MSO_SHAPE.RECTANGLE, name="key right")
text(s, 0.65, 6.46, 1.9, 0.32, "wanted outcome", size=14, anchor=MSO_ANCHOR.MIDDLE)
box(s, 2.42, 6.5, 0.24, 0.24, fill=REDT, line="A52A2A", lw=0.75, shape=MSO_SHAPE.RECTANGLE, name="key wrong")
text(s, 2.75, 6.46, 2.0, 0.32, "unwanted outcome", size=14, anchor=MSO_ANCHOR.MIDDLE)
text(s, 4.75, 6.4, 4.9, 0.8, "The 2010 flights are left unmarked: seven years of change is a real difference, so either outcome can be defended.", size=13, color=GREY)

# ============================================================ 11 Results: generators
s = slide("Expected Results and Implications", "Ratios are medians over 20 draws, on a log scale. The line at 1 is the distance between two real aircraft. Both generators get a classifier AUC of 1.000, so the classifier cannot rank them. "
          "The grey-box fails eight of nine parts and the network five. G2 was trained once and had not fully converged.")
claim(s, "The battery shows how two generators differ; the classifier scores both 1.000", size=20)
D = {}
for r in csv.DictReader(open(os.path.join(RES, "paper_e0c", "results", "e4", "e4_measures.csv"))):
    for k, v in r.items():
        if k.startswith("bat_"):
            D.setdefault((r["candidate"], k[4:]), {})[int(r["draw"])] = float(v)
P = ["B1_fast", "B2", "B3i", "B4", "B5i", "B5iii"]
ratio = lambda g, p: float(np.median([D[(g, p)][d] / D[("BAR", p)][d] for d in sorted(D[(g, p)])]))  # noqa: E731
cd = CategoryChartData()
cd.categories = ["Coupling (B1 fast)", "Lead–lag (B2)", "Dynamics (B3 i)", "Cause (B4)", "Fuel law (B5 i)", "Level (B5 iii)"]
G = {g: [ratio(g, p) for p in P] for g in ("G1", "G2")}
print("generator ratios", {g: [round(v, 2) for v in G[g]] for g in G})
for g, lab in (("G1", "G1 grey-box (physics)"), ("G2", "G2 neural network")):
    cd.add_series(lab, [round(v, 3) for v in G[g]])
text(s, 0.4, 1.85, 9.2, 0.35, "Distance from real flights, as a multiple of the distance between two real aircraft (log scale)", size=15, color=GREY)
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.35), Inches(2.2), Inches(9.3), Inches(3.35), cd)
gf.name = "Generator profile"
ch = gf.chart
axis_style(ch, 13)
legend(ch)
va = ch.value_axis
va.minimum_scale, va.maximum_scale = 0.1, 100
sc = va._element.find(qn("c:scaling"))
lb = etree.Element(qn("c:logBase"))
lb.set("val", "10")
sc.insert(0, lb)
ca = ch.category_axis
for old in ca._element.findall(qn("c:crosses")):
    cr = etree.Element(qn("c:crossesAt"))
    cr.set("val", "1")
    ca._element.replace(old, cr)
# the position at which the category axis meets the value axis is stored on the category axis' partner
for old in va._element.findall(qn("c:crosses")):
    old.set("val", "autoZero")
ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW
ca.format.line.color.rgb, ca.format.line.width = rgb(INK), Pt(1.5)
va.tick_labels.number_format, va.tick_labels.number_format_is_linked = "General", False
pl = ch.plots[0]
pl.gap_width, pl.overlap = 60, -5
for se, col, g in zip(pl.series, (ORANGE, BLUE), ("G1", "G2")):
    se.format.fill.solid()
    se.format.fill.fore_color.rgb, se.invert_if_negative = rgb(col), False
    for i, v in enumerate(G[g]):
        dl = se.points[i].data_label
        dl.position = XL_LABEL_POSITION.OUTSIDE_END
        dl.has_text_frame = True
        dl.text_frame.text = f"{v:.2f}" if v < 0.95 else (f"{v:.1f}" if v < 9.5 else f"{v:.0f}")
        f = dl.text_frame.paragraphs[0].runs[0].font
        f.size, f.bold, f.name = Pt(13), True, "Calibri"
        f.color.rgb = rgb(INK)
for x, t, b, col, fc in ((0.4, "G1 grey-box: fails 8 of 9 parts", "Order of events almost right. Readings sit at the wrong level.", "A33F12", WARM),
                         (5.1, "G2 neural network: fails 5 of 9 parts", "Fuel-flow law right. Channels do not move together as in a real engine.", "1F5FAE", TINT)):
    box(s, x, 5.75, 4.5, 1.35, [{"t": t, "bold": True, "size": 17, "color": col}, b], fill=fc, size=15, m=0.18, after=3)

# ============================================================ 12 Implications
s = slide("Expected Results and Implications", "What the project makes possible, and its limits. The limits are part of the result: one aircraft pair, recorded in different years, and flights already used in development.")
claim(s, "What can be accomplished?")
for i, (h, b) in enumerate((("Name the real reference", "Say which real difference the data are compared with: another unit, or another period."),
                            ("Use a distance that can be zero", "Cross-validate it, and always state the number of flights."),
                            ("Report a profile, not a score", "One verdict per mechanism tells the modeller what to repair."))):
    y = 1.9 + i * 1.05
    box(s, 0.4, y, 9.2, 0.92, fill=TINT)
    badge(s, 0.6, y + 0.2, 0.52, i + 1, size=18)
    text(s, 1.35, y, 3.0, 0.92, {"t": h, "bold": True}, size=18, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 4.4, y, 5.05, 0.92, b, size=16, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.4, 5.2, 9.2, 0.35, {"t": "Read with care", "bold": True}, size=18, color=NAVY)
text(s, 0.4, 5.6, 9.2, 1.6, [
    {"t": "Exploratory: one pair of aircraft, and flights already used in development.", "bullet": True},
    {"t": "The two aircraft were recorded in different years, so aircraft and year cannot be separated.", "bullet": True},
    {"t": "A pass means “as close as another aircraft”. It does not prove the data fit for a given use {oberkampf}.", "bullet": True}], size=16, after=5)


# ============================================================ 13-15 papers
def paper(n, title, src, cells, notes):
    s = slide(f"Literature Review-Reference Paper {n}", notes)
    box(s, 0.4, 1.12, 9.2, 1.05, [{"t": title, "bold": True, "size": 18, "color": WHITE}, {"t": src, "color": "DCE6F2"}], fill=NAVY, size=14, m=0.2, after=2, name="Paper title")
    G_ = [(0.4, 2.35, 4.5, 1.7), (5.1, 2.35, 4.5, 1.7), (0.4, 4.2, 4.5, 1.6), (5.1, 4.2, 4.5, 1.6), (0.4, 5.95, 9.2, 1.15)]
    for (h, b), (x, y, w, hh), (fc, hc) in zip(cells, G_, ((TINT, NAVY), (TINT, NAVY), (MINT, "0F6B48"), (REDT, "A52A2A"), (WARM, "A33F12"))):
        box(s, x, y, w, hh, [{"t": h, "bold": True, "size": 17, "color": hc}, b], fill=fc, size=15, anchor=MSO_ANCHOR.TOP, m=0.18, after=3, name=h)


paper(1, "Revisiting Classifier Two-Sample Tests", "D. Lopez-Paz and M. Oquab, International Conference on Learning Representations (ICLR), 2017 {c2st}",
      [("Problem statement", "Decide whether two samples come from the same distribution."),
       ("Problem approach", "Train a classifier to separate the two samples. If it does no better than chance on held-out data, they match."),
       ("Advantages", "The result is in familiar units, its null distribution is simple, and it learns which features matter."),
       ("Drawbacks", "It detects every difference, harmless ones included, so it also separates two real aircraft."),
       ("Future Scope", "Read the score against a second real unit. We do this, and find that the score saturates at 1.00.")],
      "The standard classifier test, and the main measure we compare the battery with.")
paper(2, "Aircraft Engine Run-to-Failure Dataset under Real Flight Conditions", "M. Arias Chao, C. Kulkarni, K. Goebel and O. Fink, Data, 6(1):5, 2021 {arias}",
      [("Problem statement", "Public run-to-failure data are scarce, and earlier sets used only a few fixed operating points."),
       ("Problem approach", "Recorded flight conditions drive the NASA C-MAPSS engine model, with wear imposed on five components."),
       ("Advantages", "Whole flights with real conditions; wear follows use; fault classes included."),
       ("Drawbacks", "No comparison with the recorded engine channels is reported, although the recordings contain them."),
       ("Future Scope", "Judge the engine channels against real recordings. Our method and data make that comparison possible.")],
      "Known as N-CMAPSS. Its flights come from Tail 687, one of our two aircraft, which makes the gap concrete.")
paper(3, "Uncertainty Quantification for Full-Flight Data Based Engine Fault Detection", "M. Weiss, S. Staudacher, J. Mathes, D. Becchio and C. Keller, Machines, 10(10):846, 2022 {weiss}",
      [("Problem statement", "Detect engine faults within one flight, without too many false alarms."),
       ("Problem approach", "A neural network predicts healthy readings and its own uncertainty; readings outside the range signal a fault."),
       ("Advantages", "True detections improve 2.8 times when few false alarms are allowed."),
       ("Drawbacks", "It uses one engine only, because engines differ through production scatter and wear."),
       ("Future Scope", "Measure the difference between engines instead of avoiding it. That difference is our bar.")],
      "Uses the same recordings as we do, and avoids exactly the difference that we measure.")


# ============================================================ 16-17 summary tables
def summary(rows, notes):
    s = slide("Summary of Literature Review", notes)
    table(s, 0.25, 1.15, [1.4, 1.45, 1.5, 1.05, 2.5, 1.6], [["Research", "Technique", "Features Used", "Domain", "Disadvantage / Advantage", "Future Direction"]] + rows,
          [0.45] + [1.8] * 3, size=14, name="literature-summary")


adv = lambda a, b: [{"t": f"**Advantage:** {a}"}, {"t": f"**Drawback:** {b}"}]  # noqa: E731
summary([["Lopez-Paz and Oquab 2017 {c2st}", "Classifier two-sample test", "Any features; accuracy on held-out data", "Machine learning", adv("familiar units, simple null distribution.", "detects every difference, harmless ones included."), "Read the score against another real unit."],
         ["Esteban et al. 2017 {esteban}", "Recurrent conditional GAN; TSTR", "Multichannel patient records", "Health care", adv("measures usefulness directly.", "tests one prediction task only."), "Pair it with tests of separate mechanisms."],
         ["Arias Chao et al. 2021 {arias}", "Simulation driven by recorded flights", "Altitude, Mach number, throttle, inlet temperature", "Aircraft engines", adv("realistic flight conditions.", "outputs not compared with recorded engines."), "Compare engine channels with the recordings."]],
        "The measures in use today, and the engine data set that shows the gap.")
summary([["Weiss et al. 2022 {weiss}", "Neural network with uncertainty", "N1, N2, EGT and fuel flow", "Aircraft engines", adv("detects faults within one flight.", "limited to a single engine."), "Measure the difference between engines."],
         ["Platzer and Reutterer 2021 {platzer}", "Distance to a real holdout", "Marginal distributions", "Tabular data", adv("provides a real-to-real reference.", "the holdout is a random split."), "Use a holdout from another unit."],
         ["Dahmen and Cook 2019 {dahmen}", "Synthetic smart-home data", "Sensor event sequences", "Smart homes", adv("compares with another home and another period.", "has no acceptance rule."), "Turn the comparison into a tested rule."]],
        "Real-to-real references exist, mostly from random splits. The closest to ours compares smart homes, without an acceptance rule.")
s = slide("Summary of Literature Review", "The principle of scaling a tolerance by real variation is not new. It is used for crash dummies and generic drugs. What we add is its use for fleet sensor data, with a tested rule.")
claim(s, "The gap: we found no test of engine data that uses a second real aircraft as its bar", size=20)
for i, (h, items, hc, fc) in enumerate((("What exists", ["Classifier tests and TSTR {c2st,esteban}", "Real references from random splits {platzer,bischoff}", "Tolerances from real spread, for crash dummies and generic drugs {rhule,davit}"], "5B6B80", "F1F3F6"),
                                        ("What is missing", ["A reference from another real aircraft", "A distance that does not mistake sample size for difference", "Evidence that the test itself works"], "B4461B", WARM),
                                        ("This project", ["Bar from two real aircraft, 491 flights", "Cross-validated estimator, zero when nothing differs", "Six known faults and real flights as controls"], NAVY, TINT))):
    x = 0.4 + i * 3.12
    box(s, x, 1.95, 2.96, 0.62, {"t": h, "bold": True}, fill=hc, size=19, color=WHITE, align=C)
    box(s, x, 2.68, 2.96, 3.5, [{"t": t, "bullet": True} for t in items], fill=fc, size=17, anchor=MSO_ANCHOR.TOP, m=0.18, after=10, name=h + " list")
text(s, 0.4, 6.4, 9.2, 0.75, "Scaling a tolerance by real variation is an established idea. Our contribution is to apply it to fleet sensor data and to test the rule.", size=15, color=GREY)


# ============================================================ 19-22 requirements
def reqs(title, items, notes, col=NAVY, fc=TINT):
    s = slide(title, notes)
    for i, (no, h, b) in enumerate(items):
        y = 1.15 + i * 1.2
        box(s, 0.4, y, 9.2, 1.08, fill=fc if i % 2 == 0 else "F6F8FB", name=no)
        box(s, 0.55, y + 0.27, 0.95, 0.54, {"t": no, "bold": True}, fill=col, size=15, color=WHITE, align=C, m=0.02)
        text(s, 1.7, y, 2.55, 1.08, {"t": h, "bold": True}, size=18, color=col, anchor=MSO_ANCHOR.MIDDLE)
        text(s, 4.3, y, 5.15, 1.08, b, size=16, anchor=MSO_ANCHOR.MIDDLE)


reqs("Functional Requirements", [
    ("FR1", "Flight Ingestion", "Read N1, N2, EGT and fuel flow of four engines at 4 Hz, with the recorded flight conditions."),
    ("FR2", "Eligibility and Airborne Mask", "Keep complete flights, and use only samples in the air."),
    ("FR3", "Set Sampling", "Draw separate sets of 40 flights, 20 times, with fixed seeds."),
    ("FR4", "Behavioural Battery", "Compute nine statistics per flight, each tied to one mechanism."),
    ("FR5", "Distance Estimation", "Return zero on average when two sets share one source.")], "What the system must do, from reading a flight to measuring a distance.")
reqs("Functional Requirements", [
    ("FR6", "Defect Injection", "Apply six faults at four levels to recorded channels, before any statistic is computed."),
    ("FR7", "Generator Interface", "Accept any model that maps recorded inputs to the four engine channels."),
    ("FR8", "Comparison Measures", "Compute classifier AUC and TSTR, with and without the bar."),
    ("FR9", "Verdict Rule", "Give PASS, FAIL or INCONCLUSIVE for each part from the paired differences."),
    ("FR10", "Report Generation", "Build every table and figure from stored result files.")], "From candidates to verdicts and the report.")
reqs("Non-Functional Requirements", [
    ("NFR1", "Soundness", "Real flights of the same aircraft and period must pass. Met: no measure flags them."),
    ("NFR2", "Sensitivity", "Each fault must fail the part that targets its mechanism. Met for five faults; the sixth changes texture only."),
    ("NFR3", "Stability", "A verdict must not depend on sample size. Two parts were redefined and one dropped."),
    ("NFR4", "Reproducibility", "Same seeds, same numbers. A re-run reproduced every earlier value."),
    ("NFR5", "Traceability", "Plans are committed before computing. Two deviations are reported, with both readings.")], "Qualities of the test itself, with their status.")
reqs("Non-Functional Requirements", [
    ("NFR6", "Honesty", "State the sample size and spread, and never count INCONCLUSIVE as a pass."),
    ("NFR7", "Performance", "Run on a multi-core computer: the network trained in 9.8 min and its evaluation took 33 s."),
    ("NFR8", "Extensibility", "A new generator needs one adapter, and a new statistic one function."),
    ("NFR9", "Legal Compliance", "Use only public, de-identified recordings, and do not redistribute them."),
    ("NFR10", "Documentation and Ethics", "Keep plans, code and results together, and use no personal data.")], "Qualities of the implementation and of how we work.")


# ============================================================ 23-24 SDG (official goal colours)
def sdg(items, notes):
    s = slide("SDG goals", notes)
    for i, (n, col, h, g, b) in enumerate(items):
        y = 1.2 + i * 1.98
        box(s, 0.4, y, 9.2, 1.78, fill="F6F8FB", name=f"SDG {n}")
        box(s, 0.6, y + 0.29, 1.2, 1.2, [{"t": "SDG", "size": 13, "bold": True}, {"t": str(n), "size": 32, "bold": True}], fill=col, color=WHITE, align=C, m=0, after=0)
        text(s, 2.05, y + 0.14, 7.35, 1.55, [{"t": h, "bold": True, "size": 19, "color": NAVY}, {"t": g, "bold": True, "size": 14, "color": GREY}, b], size=16, after=3, anchor=MSO_ANCHOR.MIDDLE)
    return s


sdg([(9, "FD6925", "Synthetic data that industry can trust", "SDG 9: Industry, Innovation and Infrastructure", "A tested acceptance rule shows when simulated engine data may stand in for real recordings, and when not."),
     (12, "A6761D", "Parts replaced when they need it", "SDG 12: Responsible Consumption and Production", "Condition-based maintenance avoids early replacement, but only if its models learn from data that behave like real engines."),
     (8, "A21942", "Fewer surprises for maintenance crews", "SDG 8: Decent Work and Economic Growth", "Finding unrealistic training data early lowers the risk of false alarms and missed faults in daily work.")],
    "Three of the five goals. The project supports them indirectly, by making the data behind maintenance models checkable.")
s = sdg([(17, "19486A", "Built on shared data", "SDG 17: Partnerships for the Goals", "The study rests on recordings that NASA made public, and states its method so that others can repeat it."),
         (4, "C5192D", "A checklist for students and engineers", "SDG 4: Quality Education", "Name the reference, use a distance that can be zero, and test the test. It applies to any synthetic sensor data.")],
        "Two more goals, and the five side by side.")
text(s, 0.4, 5.3, 9.2, 0.35, {"t": "Alignment at a glance", "bold": True}, size=17, color=NAVY)
for i, (n, col, t) in enumerate(((9, "FD6925", "Infrastructure"), (12, "A6761D", "Production"), (8, "A21942", "Work"), (17, "19486A", "Partnerships"), (4, "C5192D", "Education"))):
    x = 0.4 + i * 1.86
    box(s, x, 5.78, 1.76, 1.2, [{"t": str(n), "size": 26, "bold": True}, {"t": t, "size": 14}], fill=col, color=WHITE, align=C, m=0.03, after=0)


# ============================================================ 25-26 plan
def plan(rows, notes):
    s = slide("Project Plan", notes)
    f = {(i, c): "DDE6F1" for i, r in enumerate(rows, 1) if r[2] == "" for c in range(5)}
    n = len(rows)
    h = min(0.5, 5.55 / n)
    table(s, 0.3, 1.15, [1.3, 4.45, 1.35, 1.15, 1.15], [["WBS NUMBER", "TASK TITLE", "TASK OWNER", "START DATE", "DUE DATE"]] + rows, [0.42] + [h] * n, size=13,
          align=[L, L, L, C, C], fills=f, name="project-plan")
    return s


T = "[Team member]"
p1 = plan([["1", "**Project Conception and Initiation**", "", "", ""],
      ["1.1", "Project Charter: research questions and evidence base", T, "14/10/26", "14/10/26"],
      ["1.1.1", "Project Charter Revisions: audit of earlier experiments", T, "21/11/26", "21/11/26"],
      ["2", "**Project Definition and Planning**", "", "", ""],
      ["2.1", "Scope and Goal Setting: paper plan, then lean scope", T, "21/11/26", "22/11/26"],
      ["2.2", "Literature Review: evaluation, engines, validation practice", T, "21/11/26", "22/11/26"],
      ["2.3", "Gantt Chart Preparation: plan committed before each run", T, "21/11/26", "22/11/26"]],
     "Work breakdown with dates taken from the project's commit history. Task owners are to be filled in. The timeline shows the main milestones.")
text(p1, 0.4, 5.25, 9.2, 0.35, {"t": "Milestones", "bold": True}, size=17, color=NAVY)
line(p1, 1.3, 5.95, 8.7, 5.95, color=NAVY, w=2.5)
for i, (d, t, c) in enumerate((("14 Oct 2026", "First battery and bar", NAVY), ("21 Nov 2026", "New estimator", NAVY), ("22 Nov 2026", "Faults and generators judged", NAVY),
                               ("23 Nov 2026", "Manuscript drafted", NAVY), ("18 Dec 2026", "Review 1", ORANGE))):
    x = 1.3 + i * 1.85
    box(p1, x - 0.13, 5.82, 0.26, 0.26, fill=c, line=WHITE, shape=MSO_SHAPE.OVAL, name="Milestone " + d)
    text(p1, x - 0.88, 6.2, 1.76, 0.95, [{"t": d, "bold": True, "color": c if c == NAVY else "B4461B"}, t], size=14, align=C, after=1)
plan([["3", "**Project Design and Execution**", "", "", ""],
      ["3.1", "Project Design: behavioural battery and first real-aircraft bar", T, "14/10/26", "14/10/26"],
      ["3.2", "Collection of Data: NASA recordings, 491 eligible flights", T, "14/10/26", "22/11/26"],
      ["3.2.1", "Coding module 1: cross-validated distance estimator", T, "21/11/26", "22/11/26"],
      ["3.2.2", "Coding module 2: flight statistics and classifiers", T, "22/11/26", "22/11/26"],
      ["3.2.3", "Coding module 3: fault injection at four levels", T, "22/11/26", "22/11/26"],
      ["3.2.4", "Project Integration: generators, bar and verdict rule", T, "22/11/26", "22/11/26"],
      ["4", "**Project Testing**", "", "", ""],
      ["4.1", "Project Testing: zero checks, known faults, deviation log", T, "21/11/26", "22/11/26"],
      ["4.2", "Project Delivery: manuscript and Review 1 documents", T, "22/11/26", "18/12/26"],
      ["4.3", "Next phase: fleet study with many aircraft", T, "[to be set]", "[to be set]"]],
     "Execution and testing ran side by side: each analysis was planned, run on a small sample, then run in full. The fleet study is the next phase and has no dates yet.")

# ============================================================ 27 conclusion
s = slide("Conclusion", "A classifier that separates two real aircraft cannot serve as an acceptance test for synthetic ones. Statistics tied to mechanisms, read against the difference between real aircraft, can. The next step is a fleet study.")
claim(s, "Synthetic engine data should be judged against another real aircraft, one mechanism at a time")
text(s, 0.4, 1.98, 9.2, 2.3, [
    {"t": "Two real aircraft are told apart at an AUC of 0.95 to 1.00. Read against that bar, a classifier accepts every fault; without it, the classifier rejects real flights.", "bullet": True},
    {"t": "The battery passes real flights of the same aircraft, flags five of six kinds of fault, and ignores a change in recorder texture.", "bullet": True},
    {"t": "It also shows where two generators fail, which the classifier scores the same.", "bullet": True}], size=18, after=8)
text(s, 0.4, 4.62, 9.2, 0.35, {"t": "What comes next", "bold": True}, size=18, color=NAVY)
for i, (h, b) in enumerate((("Many aircraft", "recorded in the same period"), ("Aircraft as the unit", "of statistical inference"), ("An agreed margin", "fixed before the data are seen"))):
    x = 0.4 + i * 3.12
    box(s, x, 5.1, 2.96, 1.9, fill=TINT, name=h)
    badge(s, x + 1.23, 5.25, 0.5, i + 1, size=18)
    text(s, x + 0.1, 5.85, 2.76, 1.05, [{"t": h, "bold": True, "size": 18, "color": NAVY}, b], size=15, align=C, after=2)

# ============================================================ 28-29 references
half = 10
for k in (0, 1):
    s = slide("References", "Reference numbers match the project report.")
    part = list(enumerate(ORDER, 1))[k * half:(k + 1) * half]
    rows = [[f"[{n}]", REFS[key]] for n, key in part]
    h = 5.85 / half
    table(s, 0.4, 1.15, [0.6, 8.6], rows, [h] * len(rows), size=12, head=False)

# ============================================================ remove the sample's slides 3 onwards, keep 1 and 2
ids = prs.slides._sldIdLst
for sid in list(ids)[2:len(slides)]:
    prs.part.drop_rel(sid.get(qn("r:id")))
    ids.remove(sid)
prs.core_properties.title = TITLE
prs.core_properties.subject = "Projectwork1 Review 1"
prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
