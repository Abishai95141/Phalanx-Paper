"""Build the Review 1 report on top of the college sample .docx (cover, styles, footer, signature block kept).

Usage (repository root):
  python3 -I review1/src/make_report.py SAMPLE_DOCX FIGURE_DIR OUT_DOCX CITATIONS_JSON [PAGES_JSON]
PAGES_JSON maps each contents row to its page number (measured on the rendered file).
"""
import copy
import json
import os
import re
import subprocess
import sys
import tempfile

from docx import Document
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import REFS  # noqa: E402

NAVY, TINT, ZEBRA, RULE, INK2 = "1F3A5F", "EAF0F7", "F6F8FB", "C9D1DB", "52514E"
SAMPLE, FIGS, OUT, CITES = sys.argv[1:5]
PAGES = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else {}
doc = Document(SAMPLE)
body = doc.element.body
order = []          # reference keys in order of first citation


def cite(m):
    out = []
    for k in m.group(1).split(","):
        assert k in REFS, k
        if k not in order:
            order.append(k)
        out.append(f"[{order.index(k) + 1}]")
    return ", ".join(out)


def clean(s):
    s = re.sub(r"\{([a-z0-9,]+)\}", cite, s)
    s = re.sub(r"(\d) (%|°C|Hz|lb/h|h\b|s\b|min\b)", "\\1\u00a0\\2", s)
    return re.sub(r"(Figure|Table|Tail|Tails|Equation) (\d)", "\\1\u00a0\\2", s)


def rpr(size, b=False, i=False, color=None):
    f = "Times New Roman"
    return (f'<w:rPr><w:rFonts w:ascii="{f}" w:cs="{f}" w:eastAsia="{f}" w:hAnsi="{f}"/>'
            + ("<w:b/><w:bCs/>" if b else "") + ("<w:i/><w:iCs/>" if i else "")
            + (f'<w:color w:val="{color}"/>' if color else "")
            + f'<w:sz w:val="{int(size * 2)}"/><w:szCs w:val="{int(size * 2)}"/></w:rPr>')


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def runs(text, size, b=False, i=False, color=None):
    """**bold**, *italic*, {citation keys}."""
    out = []
    for part in re.split(r"(\*\*.+?\*\*|\*.+?\*)", clean(text)):
        if not part:
            continue
        bb, ii = b, i
        if part.startswith("**"):
            part, bb = part[2:-2], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, ii = part[1:-1], True
        out.append(f'<w:r>{rpr(size, bb, ii, color)}<w:t xml:space="preserve">{esc(part)}</w:t></w:r>')
    return "".join(out)


def para_xml(text, size=12, jc="both", before=0, after=120, line=360, b=False, i=False, color=None, keep=False,
             newpage=False, outline=None, ind=None, raw=""):
    return (f'<w:p {nsdecls("w")}><w:pPr>' + ("<w:keepNext/>" if keep else "")
            + ("<w:pageBreakBefore/>" if newpage else "")
            + f'<w:spacing w:before="{before}" w:after="{after}" w:line="{line}" w:lineRule="auto"/>'
            + (ind or "") + f'<w:jc w:val="{jc}"/>'
            + (f'<w:outlineLvl w:val="{outline}"/>' if outline is not None else "") + rpr(size, b, i, color)
            + f'</w:pPr>{raw}{runs(text, size, b, i, color)}</w:p>')


class Flow:
    """Inserts blocks one after another in front of the signature table."""

    def __init__(self, anchor):
        self.anchor = anchor
        self.bm = 100

    def add(self, xml):
        el = parse_xml(xml) if isinstance(xml, str) else xml
        self.anchor.addprevious(el)
        return el

    def p(self, text, **k):
        return self.add(para_xml(text, **k))

    def h(self, text, level=0, key=None, newpage=True):
        """Section heading in the sample's format: 14 pt bold, centred for chapters and 2.x, left for 2.1.x."""
        el = self.add(para_xml(text, size=14, jc="left" if level == 2 else "center", after=200 if level == 2 else 240,
                               b=True, keep=True, newpage=newpage, outline=level))
        if key:
            self.bm += 1
            s, e = OxmlElement("w:bookmarkStart"), OxmlElement("w:bookmarkEnd")
            s.set(qn("w:id"), str(self.bm)), s.set(qn("w:name"), key), e.set(qn("w:id"), str(self.bm))
            el.insert(1, s), el.append(e)
        return el

    def sub(self, text, newpage=False):
        return self.p(text, size=13, jc="left", before=120, after=80, b=True, keep=True, newpage=newpage)

    def fig(self, name, no, caption, alt, width=6.27):
        par = doc.add_paragraph()
        par.add_run().add_picture(os.path.join(FIGS, name + ".png"), width=Inches(width))
        el = par._p
        el.insert(0, parse_xml(f'<w:pPr {nsdecls("w")}><w:keepNext/><w:spacing w:before="160" w:after="60" '
                               f'w:line="240" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr>'))
        for d in el.iter("{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr"):
            d.set("descr", alt), d.set("name", f"Figure {no}")
        self.add(el)
        self.p(f"Figure {no}: {caption}", size=11, jc="center", before=60, after=200, line=240, i=True)

    def caption(self, no, text):
        self.p(f"Table {no}: {text}", size=11, jc="center", before=120, after=100, line=240, i=True, keep=True)

    def table(self, widths, head, rows, size=10, align=None, bold_first=True, zebra=True, after=160, fills=None,
              split=False):
        n = len(widths)
        align = align or ["left"] * n
        tot = sum(widths)
        x = [f'<w:tbl {nsdecls("w")}><w:tblPr><w:tblW w:w="{tot}" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>'
             f'<w:top w:val="single" w:sz="8" w:space="0" w:color="{NAVY}"/>'
             f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="{NAVY}"/>'
             f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{RULE}"/></w:tblBorders>'
             '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="60" w:type="dxa"/><w:left w:w="90" w:type="dxa"/>'
             '<w:bottom w:w="60" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>'
             + "".join(f'<w:gridCol w:w="{w}"/>' for w in widths) + "</w:tblGrid>"]
        allrows = ([head] if head else []) + rows
        for ri, r in enumerate(allrows):
            hd = bool(head) and ri == 0
            x.append("<w:tr><w:trPr><w:cantSplit/>" + ("<w:tblHeader/>" if hd else "") + "</w:trPr>")
            for ci, c in enumerate(r):
                fill = NAVY if hd else (fills or {}).get((ri - bool(head), ci)) or (
                    ZEBRA if zebra and ri % 2 == 0 else None)
                x.append(f'<w:tc><w:tcPr><w:tcW w:w="{widths[ci]}" w:type="dxa"/>'
                         + (f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>' if fill else "")
                         + f'<w:vAlign w:val="{"center" if hd else "top"}"/></w:tcPr>')
                lines = str(c).split("\n")
                for li, t in enumerate(lines):
                    xml = para_xml(t, size=size, jc=align[ci], after=40 if li < len(lines) - 1 else 0, line=252,
                                   b=hd or (bold_first and ci == 0), color="FFFFFF" if hd else None,
                                   keep=(not split) and ri < len(allrows) - 1)
                    x.append(xml.replace(" " + nsdecls("w"), "", 1))
                x.append("</w:tc>")
            x.append("</w:tr>")
        x.append("</w:tbl>")
        self.add("".join(x))
        self.p("", size=4, after=after, line=240)

    def panel(self, cells, fill=TINT, after=160):
        """Row of tinted cells; each cell is a list of (text, size, bold, colour)."""
        tot, n = 9020, len(cells)
        w = tot // n
        x = [f'<w:tbl {nsdecls("w")}><w:tblPr><w:tblW w:w="{w * n}" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>'
             '<w:insideV w:val="single" w:sz="48" w:space="0" w:color="FFFFFF"/></w:tblBorders>'
             '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="120" w:type="dxa"/><w:left w:w="150" w:type="dxa"/>'
             '<w:bottom w:w="120" w:type="dxa"/><w:right w:w="150" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>'
             + f'<w:gridCol w:w="{w}"/>' * n + '</w:tblGrid><w:tr><w:trPr><w:cantSplit/></w:trPr>']
        for c in cells:
            x.append(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/><w:shd w:val="clear" w:color="auto" '
                     f'w:fill="{fill}"/></w:tcPr>')
            for k, (t, s, b, col) in enumerate(c):
                x.append(para_xml(t, size=s, jc="center" if n > 1 else "left", after=40 if k < len(c) - 1 else 0,
                                  line=264, b=b, color=col).replace(" " + nsdecls("w"), "", 1))
            x.append("</w:tc>")
        x.append("</w:tr></w:tbl>")
        self.add("".join(x))
        self.p("", size=4, after=after, line=240)

    def note(self, title, text):
        self.panel([[(title, 11, True, NAVY), (text, 11.5, False, None)]])


def set_text(p, text):
    """Replace the text of a sample paragraph, keeping the first run's formatting."""
    ts = list(p.iter(qn("w:t")))
    ts[0].text = text
    ts[0].set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    for t in ts[1:]:
        t.text = ""


els = list(body)
texts = {i: "".join(t.text or "" for t in e.iter(qn("w:t"))) for i, e in enumerate(els)}
ix = lambda s: next(i for i, t in texts.items() if t.strip().startswith(s))  # noqa: E731

# ------------------------------------------------------------------ front pages: text only, format untouched
set_text(els[0], "INDISTINGUISHABLE FROM WHICH AIRCRAFT?")
set_text(els[1], "JUDGING SYNTHETIC ENGINE TELEMETRY")

ABSTRACT = [
    "Predictive maintenance needs data from engines that wear out and fail, and real fleets rarely share such data. Most public engine data are therefore simulated, and before anyone trains on them, someone has to decide whether they behave like the real thing. The usual answer is a single score: can a classifier tell the synthetic data from real data, or does a model trained on the synthetic data work on real data? The score is read against a random split of one real data set. This project shows that for aircraft that reference is the wrong one, because two real aircraft of the same type already differ.",
    "We judge every measure against the difference between two real aircraft, which we call the bar. Using 491 public flight recordings from two regional jets, we find that 7 to 96 % of our own earlier bars was sample-size noise, and we replace the distance estimator with a cross-validated one that reads zero when nothing differs. A classifier separates the two real aircraft with an area under the curve (AUC) of 0.95 to 1.00, so a classifier read against the bar accepts every fault, and one read without it rejects real flights.",
    "In their place we use a battery of nine statistics, each aimed at one engine mechanism. On six kinds of fault injected into real flights, the battery flags five, each on the mechanism it disturbs, ignores the sixth, which changes only the recorder's texture, and passes real flights of the same aircraft. It also separates a physics-based and a learned generator that the classifier scores identically. The study is exploratory and covers one pair of aircraft. This report sets out the problem, the existing work, the scope, the proposed system and its requirements.",
]
a = ix("ABSTRACT")
for k in range(3):
    set_text(els[a + 1 + k], clean(ABSTRACT[k]))
ab = ix("LIST OF ABBREVIATIONS")
ABBR = ["AUC - Area Under the (Receiver Operating Characteristic) Curve", "B1 to B5 - Parts of the behavioural battery (Table 2.4)",
        "C-MAPSS - Commercial Modular Aero-Propulsion System Simulation", "D1 to D6 - Kinds of injected fault (Figure 2.4)",
        "EGT - Exhaust Gas Temperature", "FF - Fuel Flow", "FR, NFR - Functional and Non-Functional Requirement", "GAN - Generative Adversarial Network",
        "GRU - Gated Recurrent Unit", "N1, N2 - Fan Speed and Core Speed (% of rated rpm)", "PHM - Prognostics and Health Management",
        "R² - Coefficient of Determination", "TSTR - Train on Synthetic, Test on Real"]
toc_h = ix("TABLE OF CONTENTS")
old = els[ab + 1: toc_h]
for t in ABBR:
    c = copy.deepcopy(old[0])
    set_text(c, t)
    old[0].addprevious(c)
for e in old:
    body.remove(e)
TOC = [("1", "Introduction", "intro"), ("2", "Problem Definition", "problem"), ("2.1", "Existing System", "existing"),
       ("2.1.1", "Revisiting Classifier Two-Sample Tests", "p1"), ("2.1.2", "Time Series Generation with Recurrent Conditional GANs", "p2"),
       ("2.1.3", "Run-to-Failure Dataset under Real Flight Conditions", "p3"), ("2.1.4", "Engine Fault Detection with Full-Flight Data", "p4"),
       ("2.1.5", "Literature Survey Summary", "survey"), ("2.2", "Scope of the Project", "scope"), ("2.3", "Proposed System", "proposed"),
       ("3", "System Analysis and Design", "design"), ("", "References", "refs")]
toc = next(e for e in els[toc_h:] if e.tag == qn("w:tbl"))
trs = toc.findall(qn("w:tr"))
assert len(trs) == len(TOC) + 1, len(trs)
for tr, (no, title, key) in zip(trs[1:], TOC):
    tcs = tr.findall(qn("w:tc"))
    if no:
        set_text(tcs[0], no)
    set_text(tcs[1], title)
    t = next(tcs[2].iter(qn("w:t")))
    t.text = str(PAGES.get(key, "0"))
    r = t.getparent()                              # live page number: PAGEREF field around the sample's own run
    for typ, after_ in (("begin", False), ("instr", False), ("separate", False), ("end", True)):
        n = copy.deepcopy(r)
        for ch in list(n):
            if ch.tag != qn("w:rPr"):
                n.remove(ch)
        if typ == "instr":
            it = OxmlElement("w:instrText")
            it.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            it.text = f" PAGEREF {key} "
            n.append(it)
        else:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), typ)
            n.append(fc)
        r.addnext(n) if after_ else r.addprevious(n)

# ------------------------------------------------------------------ body: sample text out, ours in
i1 = ix("1. INTRODUCTION")
sig = [e for e in els if e.tag == qn("w:tbl")][-1]
for e in els[i1: els.index(sig)]:
    body.remove(e)
F = Flow(sig)

F.h("1. INTRODUCTION", 0, "intro", newpage=False)
F.p("Predictive maintenance learns from engines that deteriorate and fail. Airlines and air forces rarely publish such records, so the field works with simulated ones: a recent survey found that every public aircraft-engine degradation data set is simulated {mauthe}, and the two most used come from the same family of NASA simulators {saxena,arias}. Virtual fleets and learned generators are now proposed to fill the gap. Before their output is used, someone has to answer one question: does it behave like the data a real fleet would record?")
F.p("The usual answer is a score. A classifier is trained to separate synthetic from real data {c2st}, or a model is trained on synthetic data and tested on real data {esteban}, and the score is read against a random split of one real data set {platzer}. Figure 1.1 shows why that is hard to trust. Both generated flights follow the recorded one closely enough to convince the eye, yet both generators fail our tests, for different reasons.")
F.fig("fig1_1_trace", "1.1", "One recorded flight and two generated versions of it (engine 1)",
      "Line charts of fan speed, exhaust gas temperature and fuel flow over one flight of Tail 652, with a four-minute enlargement. The grey-box model is noisier than the recording; the neural network is smoother.")
F.p("The random split also hides a fact about fleets. Two aircraft of the same type differ through sensor offsets, engine wear, configuration and routes {gorinevsky,weiss}. A simulated aircraft is a new aircraft, so it should differ from any given real one about as much as another real aircraft does. “Indistinguishable from real” therefore has to say *which* real aircraft.")
F.p("This project makes four contributions:", after=60, keep=True)
for n, t in enumerate(["it shows that simple distances used as realism bars are in large part sample-size noise, and replaces them with a cross-validated estimator;",
                       "it measures how far apart real flights are, between two aircraft and within one aircraft over time;",
                       "it tests three kinds of measure on six graded faults whose true size is known;",
                       "it applies the method to a physics-based and a learned engine generator."], 1):
    F.p(f"({n})\u2002{t}", after=60, ind='<w:ind w:left="567" w:hanging="425"/>')
F.p("The primary objective of this report is to set out the problem, the existing work, the scope, the proposed system and its requirements. All results come from public, de-identified recordings {dashlink}, and every number is given with the sample it rests on.", before=80)

F.h("2. PROBLEM DEFINITION", 0, "problem")
F.p("A generator of engine data is useful only if models trained on its output carry over to real aircraft. That depends on whether the generated channels move together, in the right order and at the right speed, as a real engine’s do. No agreed test says when they do.")
F.p("The project has to solve four problems:", after=80, keep=True)
F.table([2300, 6720], ["Problem", "What has to be solved"], [
    ["The wrong reference", "A random split of one aircraft’s flights asks whether the synthetic data could be *that* aircraft. A simulated fleet is made of new aircraft, so the reference must be the difference between real aircraft."],
    ["A bar made of noise", "A distance between two finite sets of flights is above zero even when both come from the same aircraft. A bar built from such distances rises and falls with the number of flights, not with realism."],
    ["One score for many faults", "A classifier or a transfer score gives one number. It does not say whether the fuel flow is late, the temperature is offset or only the recorder’s rounding differs, so it cannot guide a repair."],
    ["No ground truth for the test", "A realism test can itself be wrong. It must be shown to pass real flights and to fail data with a known fault of a known size, before it is used on a generator."],
], size=11)
F.p("The inputs are recorded flights of two aircraft, and one candidate set of flights: real, deliberately faulty or generated. The output is a verdict for each engine mechanism, PASS, FAIL or INCONCLUSIVE, together with the sample size and the spread behind it.")
F.p("Two errors matter, and they must be reported separately. Rejecting real flights makes the test useless, because nothing can pass it. Accepting faulty flights is worse, because a maintenance model then learns from behaviour that no engine shows.")
F.note("Problem statement", "Develop and test a method that decides whether synthetic engine telemetry is as close to a real aircraft as another real aircraft is, names the mechanism that fails when it is not, and is itself shown to pass real flights and to fail known faults.")

F.h("2.1 EXISTING SYSTEM", 1, "existing")
F.p("Synthetic time series are judged today in three ways. The discriminative score trains a classifier to tell synthetic from real sequences {yoon}; it is a form of the classifier two-sample test {c2st}. Train on synthetic, test on real (TSTR) measures whether a model trained on synthetic data still works on real data {esteban}. Distances compare statistics of the two sets directly.")
F.caption("2.1", "How synthetic time series are judged today")
F.table([2150, 2500, 2100, 2270], ["Measure", "Question it answers", "Usual reference", "Weakness for fleets"], [
    ["Classifier test", "Can a model tell the two sets apart?", "Chance, AUC 0.50", "It also tells two real aircraft apart"],
    ["TSTR", "Does one prediction task transfer?", "Same model trained on real data", "It checks one relation between channels"],
    ["Plug-in distance", "How far apart are the statistics?", "Random split of the real data", "It is above zero even for identical sources"],
], size=10.5)
F.p("The weaknesses of these scores are partly known. A benchmark of generators reports that the discriminative score varies with classifier training, architecture and data size {ang}. A benchmark of 41 measures places it among the least reliable {steb}. The recommended remedy is a reference value from two disjoint sets of real data {platzer,bischoff}, and these sets are almost always random splits.")
F.p("References between different *units* are rare. SynSys compares synthetic smart-home data with another home and another period {dahmen}, without an acceptance rule. Other fields do build tolerances from the spread of real units: crash dummies are ranked against the scatter of human cadaver responses {rhule}, and generic versions of highly variable drugs are judged on a scale set by the original product’s own variability {davit}. We found no such rule for continuous machine sensor data.")
F.p("For aircraft engines the gap is wider. The public data set closest to real operation takes its flight conditions from a real aircraft but does not compare its engine channels with the recorded ones {arias}. Four works that bear on this gap are reviewed next.")


def paper(h, key, glance, paras):
    F.h(h, 2, key)
    F.table([1900, 7120], None, glance, size=11, zebra=False, fills={(i, 0): TINT for i in range(len(glance))})
    for t in paras:
        F.p(t)


paper("2.1.1 Revisiting Classifier Two-Sample Tests", "p1", [
    ["Authors", "D. Lopez-Paz and M. Oquab, ICLR 2017 {c2st}"],
    ["Question", "Are two samples drawn from the same distribution?"],
    ["Method", "Train a binary classifier on the two samples and test it on held-out data"],
    ["Used here as", "The main measure we compare our battery with"]], [
    "Lopez-Paz and Oquab turn a classifier into a statistical test. Examples from one sample are labelled positive and examples from the other negative. If both samples come from the same distribution, accuracy on held-out data should stay near chance. If accuracy is clearly higher, the samples differ.",
    "The paper sets out the main theoretical properties of the test and compares it with established alternatives. It also proposes the test for judging generative models, which is how it reached time series. Its advantages are practical: the result is in familiar units, the distribution under “no difference” is simple, and the classifier learns which features matter.",
    "Its limit for this project lies in the question it asks. The test detects *any* difference, however harmless. Real aircraft differ from one another, so a good classifier separates them too, and then a high score on synthetic data no longer shows that the data are unrealistic.",
    "We therefore use the test twice: once as it is normally used, and once read against the score that a second real aircraft obtains. Section 2.3 shows that neither reading gives a usable rule on our flights."])
paper("2.1.2 Real-Valued (Medical) Time Series Generation with Recurrent Conditional GANs", "p2", [
    ["Authors", "C. Esteban, S. L. Hyland and G. Rätsch, arXiv 2017 {esteban}"],
    ["Question", "Can a recurrent adversarial network generate useful medical time series?"],
    ["Method", "Recurrent generator and discriminator; train on synthetic data, test on real data"],
    ["Used here as", "Source of the TSTR measure"]], [
    "Esteban, Hyland and Rätsch generate real-valued, multichannel time series with recurrent adversarial networks and apply them to intensive-care data. Their lasting contribution to evaluation is a simple procedure: train a model on the synthetic data, test it on real data, and compare the result with a model trained on real data.",
    "The procedure measures usefulness directly. The authors demonstrate it on digit images read as sequences and on an early-warning task built from 17,000 intensive-care patients, and report only a minor loss in performance on real data.",
    "The measure depends on the task it is given. It needs one prediction problem, and it rewards data that get that one relation right, whatever else is wrong. For an engine, a model that predicts temperature ten seconds ahead may work well on data whose fuel flow is late or whose channels are too noisy.",
    "We include TSTR with exactly such a task. In our tests it passed every fault we injected, and its score did not fall steadily as noise increased: R² was 0.48 at one recorder step of noise and 0.78 at four."])
paper("2.1.3 Aircraft Engine Run-to-Failure Dataset under Real Flight Conditions for Prognostics and Diagnostics", "p3", [
    ["Authors", "M. Arias Chao, C. Kulkarni, K. Goebel and O. Fink, Data 2021 {arias}"],
    ["Question", "Can run-to-failure data be made more realistic by using real flight conditions?"],
    ["Method", "Recorded flight conditions drive the NASA C-MAPSS simulator; wear is imposed on five components"],
    ["Used here as", "Evidence of the gap: realistic inputs, engine outputs not compared"]], [
    "This data set, known as N-CMAPSS, is the successor to the most used benchmark in engine prognostics. It takes altitude, Mach number, throttle setting and inlet temperature from recorded flights, runs them through NASA’s C-MAPSS engine model, and links the wear of each engine to its operating history.",
    "It improved on earlier data in two ways. Whole climbs, cruises and descents replace a few fixed operating points, and degradation follows use. It also supplies fault classes, so it serves diagnosis as well as prognosis.",
    "The flights come from Tail 687, one of the two aircraft used in this project. The recordings also contain fan speed, core speed, exhaust gas temperature and fuel flow. The paper’s validation checks the flight envelope, the shape of the degradation and the plausibility of the outputs. It reports no comparison with the recorded engine channels, and the simulated engine is not the type fitted to the aircraft.",
    "This is the gap the project addresses. The recordings needed for a direct comparison are public, and what was missing is a fair way to judge the result."])
paper("2.1.4 Uncertainty Quantification for Full-Flight Data Based Engine Fault Detection with Neural Networks", "p4", [
    ["Authors", "M. Weiss, S. Staudacher, J. Mathes, D. Becchio and C. Keller, Machines 2022 {weiss}"],
    ["Question", "Can engine faults be detected within a single flight, without too many false alarms?"],
    ["Method", "A neural network predicts healthy engine readings and its own uncertainty"],
    ["Used here as", "Evidence that engines differ, from the same recordings"]], [
    "Weiss and colleagues move engine monitoring from one data point per flight to continuous in-flight data. A neural network learns the normal readings of an engine, and a fault is declared when the measurements leave the predicted range. The network also recognises conditions it was not trained on.",
    "The method was tested on in-flight measurements from a commercially operated regional jet, taken from the recordings we use. When few false alarms are allowed, true detections improved 2.8 times over methods that model measurement scatter alone.",
    "One design choice matters most to us. The authors train on 300 consecutive flights of *one* engine, because readings vary with production scatter and wear. They avoid the difference between engines; they do not measure it.",
    "We measure it. The distance between two real aircraft becomes the yardstick for synthetic data, and the distance between two periods of one aircraft shows how far wear alone can move that yardstick."])

F.h("2.1.5 LITERATURE SURVEY SUMMARY", 2, "survey")
F.caption("2.2", "Summary of the works reviewed")
F.table([560, 1230, 1400, 1500, 1060, 1960, 1500],
        ["S.No", "Research", "Technique", "Features Used", "Domain", "Disadvantage / Advantage", "Future Direction"], [
    ["1.", "**Lopez-Paz and Oquab 2017** {c2st}", "Classifier two-sample test", "Any features; accuracy on held-out data", "Machine learning", "**Advantage:** familiar units, simple null.\n**Disadvantage:** detects every difference, harmless ones included.", "Read the score against another real unit."],
    ["2.", "**Esteban et al. 2017** {esteban}", "Recurrent conditional GAN; TSTR", "Multichannel patient records", "Health care", "**Advantage:** measures usefulness directly.\n**Disadvantage:** tests one prediction task.", "Pair it with tests of separate mechanisms."],
    ["3.", "**Arias Chao et al. 2021** {arias}", "Simulation driven by recorded flights", "Altitude, Mach number, throttle, inlet temperature", "Aircraft engines", "**Advantage:** realistic flight conditions.\n**Disadvantage:** outputs not compared with recorded engines.", "Compare engine channels with the recordings."],
    ["4.", "**Weiss et al. 2022** {weiss}", "Neural network with uncertainty", "N1, N2, EGT and fuel flow", "Aircraft engines", "**Advantage:** detects faults within one flight.\n**Disadvantage:** limited to a single engine.", "Measure the difference between engines."],
    ["5.", "**Platzer and Reutterer 2021** {platzer}", "Distance to a real holdout", "Marginal distributions", "Tabular data", "**Advantage:** a real-to-real reference value.\n**Disadvantage:** the holdout is a random split.", "Use a holdout from another unit."],
    ["6.", "**Dahmen and Cook 2019** {dahmen}", "Synthetic smart-home data", "Sensor event sequences", "Smart homes", "**Advantage:** compares with another home and period.\n**Disadvantage:** no acceptance rule.", "Turn the comparison into a tested rule."],
], size=9, bold_first=False, split=True)
F.note("What the survey shows", "Measures exist, and real-to-real references exist. What is missing is a reference taken from another *real aircraft*, an estimator that does not mistake sample size for difference, and a check that the test itself works.")

F.h("2.2 SCOPE OF THE PROJECT", 1, "scope")
F.p("The project covers a method for judging synthetic engine telemetry, its validation on real and deliberately faulty flights, and its use on two generators. Figure 2.1 shows why the choice of reference decides the outcome. Every point compares real flights with real flights, so a fair test should object to none of them. A fixed limit that accepts random splits still rejects nearly every comparison across time and every comparison between aircraft. Each point is one kind of classifier on one set of features. Recorder texture on its own is left out; it separates the two aircraft less well, at 0.66 to 0.87.")
F.fig("fig2_1_reference", "2.1", "How easily a classifier separates real flights from real flights",
      "Strip chart of classifier AUC. Random splits of one aircraft lie between 0.43 and 0.54, one aircraft months or years apart between 0.61 and 0.94, and two different aircraft between 0.95 and 1.00.")
F.p("**Data.** The scope is limited to public NASA recordings of regional jets in commercial service {dashlink}. We use two aircraft, Tail 687 and Tail 652. Each has four engines, and for each engine fan speed N1, core speed N2, exhaust gas temperature (EGT) and fuel flow (FF) are recorded four times a second. Table 2.3 lists the flights.")
F.caption("2.3", "Flights used, after the eligibility checks (491 in total)")
F.table([800, 2700, 1000, 4520], ["Tail", "Period", "Flights", "Role"], [
    ["687", "April to May 2001", "77", "Earlier period of the reference aircraft"],
    ["687", "July to September 2001", "304", "Reference and candidate sets, 152 flights each"],
    ["652", "June to July 2003", "70", "The bar: another real aircraft"],
    ["652", "January to March 2010", "40", "The bar aircraft seven years later"],
], size=10.5, align=["left", "left", "center", "left"])
F.p("A flight is eligible if it lasts at least 30 min, has one take-off and one landing, at least 10 min of cruise and at least 60 s on the ground before departure. Both generators were fitted to 152 Tail 687 flights drawn from the first two rows.")
F.p("**Reference design.** The scope includes a comparison rule built on three sets of 40 flights, redrawn 20 times, and a distance estimator that reads zero when nothing differs.")
F.p("**Behavioural battery.** Nine statistics cover how the engine channels move together, which one leads, how fast they respond, and whether they obey the corrected-parameter laws of gas turbines.")
F.p("**Validation with known faults.** Six kinds of fault are injected into real flights at four strengths each. The same measures are applied to real flights that should pass.")
F.p("**Generators.** Two generators are judged, one built from engine physics and one learned from data. They are test cases for the method. Improving them is outside the scope.")
F.p("**Out of scope.** The project does not predict failures, does not use military or restricted data, and does not claim results for a whole fleet. One pair of aircraft cannot support such a claim, and the two aircraft were recorded in different years, so aircraft and calendar year cannot be separated.")

F.h("2.3 PROPOSED SYSTEM", 1, "proposed")
F.p("The proposed system replaces one question, “can the data be told from real?”, with a fairer one: “is the candidate closer to the reference aircraft than another real aircraft is?” Figure 2.2 shows how the question is answered.")
F.fig("fig2_2_design", "2.2", "The evaluation design: three sets, one reference, twenty draws",
      "Diagram in three steps. Three sets of 40 flights are drawn: reference R, candidate C and bar B. The battery, a classifier and TSTR measure C and B against R. The difference over 20 draws gives FAIL, INCONCLUSIVE or PASS.")
F.p("In each draw, the same measure is computed for the candidate and for the bar against the same reference. The verdict comes from the difference between the two. If the candidate is worse than the bar in at least 95 % of the draws, the verdict is FAIL. If it is better in at least 95 %, the verdict is PASS. Anything else is INCONCLUSIVE, which is reported and never counted as a pass.")
F.sub("The behavioural battery")
F.p("Each part of the battery reduces a flight to a few numbers that describe one mechanism. A failure therefore points to a cause.", keep=True)
F.caption("2.4", "The nine parts of the battery")
F.table([1150, 4720, 3150], ["Part", "What is measured in each flight", "Engine mechanism"], [
    ["B1 fast", "Correlation of the 16 engine channels, changes faster than 5 s", "Channels move together"],
    ["B1 slow", "The same, changes slower than 5 s", "Channels move together"],
    ["B2", "Time lag between pairs of channels", "Fuel first, then speed, then temperature"],
    ["B3 (i)", "Strength of response from lever to fuel and fuel to the rest", "Dynamic response"],
    ["B3 (ii)", "Time constant after a lever step", "Speed of response"],
    ["B4", "Which channel helps to predict which (Granger test)", "Direction of cause"],
    ["B5 (i)", "Scatter of corrected fuel flow about its curve", "Corrected fuel-flow law"],
    ["B5 (ii)", "Temperature exponent that best aligns the EGT curve", "Corrected EGT law"],
    ["B5 (iii)", "Corrected fuel flow and EGT at fixed speeds", "Level of the readings"],
], size=10.5)
F.sub("An estimator that does not measure sample size")
F.p("Our first bars used the plain difference between two sets of flights. Figure 2.3 shows the flaw. Even two halves of the *same* aircraft’s flights appear to differ, and the difference shrinks as flights are added. With 55 flights per set, this floor made up 7 to 96 % of the bar, depending on the part.")
F.fig("fig2_3_estimator", "2.3", "The plug-in distance shrinks as flights are added; the cross-validated distance does not",
      "Left: plug-in distances fall with the number of flights for all three comparisons. Middle: the cross-validated distance stays flat for two aircraft and at zero for one aircraft. Right: share of the old bar that was sampling floor, from 7 to 96 percent.")
F.p("The remedy is to split each set in two at random and multiply the two independent differences, a method established in neuroscience {walther}. Noise in one half is unrelated to noise in the other, so it averages out:", keep=True)
EQ = F.p("", jc="center", before=60, after=60, line=240)
F.p("Here G is the statistic of a set, K the number of its components and S = 20 the number of random splits. The estimate is zero on average when nothing differs, and it can be slightly negative. In our check, 5 of 108 intervals for identical sources excluded zero, where 5.4 would be expected by chance.")
F.sub("Results to date")
F.panel([[("7–96 %", 20, True, NAVY), ("of the old bars was sample-size noise", 10, False, None)],
         [("0.95–1.00", 20, True, NAVY), ("AUC between two real aircraft", 10, False, None)],
         [("17 of 24", 20, True, NAVY), ("faulty sets flagged by the battery", 10, False, None)],
         [("0 of 24", 20, True, NAVY), ("flagged by classifier or TSTR against the bar", 10, False, None)]])
F.p("**Known faults.** Figure 2.4 gives every verdict. Read against the bar, the classifier and TSTR flag nothing: another real aircraft already scores an AUC of 1.000 and a TSTR R² of 0.012, so no fault can look worse. Read without a bar, the classifier flags every fault, but it also rejects real flights of the same aircraft from earlier in the same year.")
F.p("The battery behaves as a test should. It passes real flights of the same aircraft, including the earlier ones. It flags noise of half a recorder step, a fuel-flow delay of 0.25 s, a temperature lag of 0.5 s, loss of coupling from one half, and a temperature gain of 4 % (about 20 °C in cruise). Each fault fails the parts aimed at it: the delay fails the lead–lag part, and the gain fails only the level part. A change in recorder texture alone passes, as it should.")
F.p("One result is not a blind test. The level part, B5 (iii), was added after a first run showed that the battery missed the temperature gain. Adding it changed no other verdict.")
F.fig("fig2_4_verdicts", "2.4", "Verdicts on real flights and on six graded faults (20 draws of 40 flights)",
      "Grid of verdicts. The battery flags noise, fuel-flow delay and EGT lag at every level, decoupling from 0.5, and EGT gain from 4 percent. It does not flag the texture-only change. Classifiers and TSTR against the bar flag nothing. The classifier without a bar flags everything except same-period flights.", width=6.0)
F.p("**Two generators.** G1 is a grey-box model with physical structure. G2 is a recurrent neural network with gated units {cho}. Both were fitted to the same 152 flights of Tail 687 and asked to reproduce Tail 652. The classifier gives both an AUC of 1.000 and cannot rank them. Figure 2.5 can.")
F.fig("fig2_5_generators", "2.5", "Where each generator fails: distance from real flights, relative to the bar (line at 1)",
      "Dot plot of battery distance divided by the median bar distance for six parts. Real flights lie near zero. The grey-box fails all six; the neural network fails coupling, lead-lag, dynamics and causal order but passes the fuel-flow law.")
F.p("Both generators fail, for different reasons. G1 comes close on the order of events, at 1.6 times the bar, but its levels are far off. G2 reproduces the fuel-flow law and passes that part, but its channels do not move together as a real engine’s do: coupling is 59 times the bar, against 25 for G1. In total G1 fails eight of nine parts and G2 five. These ratios are medians of the 20 draws; Figure 2.5 divides by the median bar, so its values differ, most of all for the level part.")
F.note("What the results mean, and what they do not", "On these flights a classifier cannot serve as an acceptance test, and the battery can tell faults and generators apart by mechanism. The evidence is exploratory: one pair of aircraft, flights already used in development, and one training run of G2. A PASS means “as close as another aircraft of the fleet on these statistics”. It does not show that the data are adequate for a given use {oberkampf}.")
F.p("The next step is a fleet study: many aircraft recorded in the same period, with the aircraft as the unit of inference and an agreed margin.")

F.h("3. SYSTEM ANALYSIS AND DESIGN", 0, "design")
F.p("The system is a chain of four layers, shown in Figure 3.1. Each layer reads only the output of the one above it, so a new generator or a new statistic can be added without changing the rest. Real, faulty and generated flights pass through the same statistics and the same verdict rule.")
F.fig("fig3_1_architecture", "3.1", "System architecture",
      "Four layers: data (archive, eligibility filter, airborne mask, flight pools), candidates (real flights, defect injector, G1, G2), statistics (battery, classifier features, relation model, set sampler) and verdict (distance estimator, bar comparison, verdict rule, report builder).")
F.sub("Functional Requirements:", newpage=True)
W3 = [960, 4960, 3100]
F.table(W3, ["ID", "Requirement", "Evidence to date"], [
    ["FR1", "**Flight Ingestion:** read N1, N2, EGT and fuel flow of four engines at 4 Hz, with lever angle, altitude, Mach number and air temperature.", "491 eligible flights loaded"],
    ["FR2", "**Eligibility and Airborne Mask:** keep complete flights, and use only samples in the air.", "Replaces a rule that let in 4 to 30 % taxi samples"],
    ["FR3", "**Set Sampling:** draw separate sets of 40 flights, 20 times, with fixed seeds.", "Same draws for every measure"],
    ["FR4", "**Behavioural Battery:** compute nine statistics per flight, each tied to one mechanism.", "Nine parts in use"],
    ["FR5", "**Distance Estimation:** return zero on average when two sets share one source.", "5 of 108 null intervals exclude zero (5.4 expected)"],
    ["FR6", "**Defect Injection:** apply six faults at four levels to the recorded channels, before any statistic is computed.", "24 faulty candidates"],
    ["FR7", "**Generator Interface:** accept any model that maps the recorded inputs to the four engine channels.", "Two generators, 110 flights each"],
    ["FR8", "**Comparison Measures:** compute classifier AUC and TSTR, with and without the bar.", "Two classifiers and one relation model"],
    ["FR9", "**Verdict Rule:** give PASS, FAIL or INCONCLUSIVE for each part from the paired differences.", "Applied to all candidates"],
    ["FR10", "**Report Generation:** build every table and figure from stored result files.", "Figures 2.1 and 2.3 to 2.5 in this report"],
], size=10.5)
F.sub("Non-Functional Requirements:", newpage=True)
F.table(W3, ["ID", "Requirement", "Status"], [
    ["NFR1", "**Soundness:** real flights of the same aircraft and period must pass.", "Met: no measure flags them"],
    ["NFR2", "**Sensitivity:** each fault must fail the part that targets its mechanism.", "Met for D1 to D5; D6 is texture only"],
    ["NFR3", "**Stability:** a verdict must not depend on the number of flights.", "Two parts redefined and one dropped to meet it"],
    ["NFR4", "**Reproducibility:** the same seeds and inputs must give the same numbers.", "Re-run reproduced every earlier value"],
    ["NFR5", "**Traceability:** commit each analysis plan before computing, and log every deviation.", "Two deviations reported, with both readings"],
    ["NFR6", "**Honesty:** state the sample size and spread, and never count INCONCLUSIVE as a pass.", "Applied throughout"],
    ["NFR7", "**Performance:** run on an ordinary multi-core computer.", "G2 trained in 9.8 min; its 20-draw evaluation took 33 s"],
    ["NFR8", "**Extensibility:** a new generator needs one adapter, and a new statistic one function.", "By design (Figure 3.1)"],
    ["NFR9", "**Legal Compliance:** use only public, de-identified recordings, and do not redistribute them.", "NASA data cited, not copied"],
    ["NFR10", "**Documentation and Ethics:** keep plans, code and results together; use no personal data.", "Held in version control"],
], size=10.5)

F.h("REFERENCES", 0, "refs")
for n, k in enumerate(order, 1):
    t = REFS[k]
    F.p(f"[{n}]\t{t}", after=90, line=252, jc="left",
        ind='<w:tabs xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:tab w:val="left" w:pos="567"/></w:tabs><w:ind w:left="567" w:hanging="567"/>')
F.p("", size=8, after=120, line=240, keep=True)

# native Word equation
with tempfile.TemporaryDirectory() as td:
    src, o = os.path.join(td, "e.tex"), os.path.join(td, "e.docx")
    open(src, "w").write(r"\documentclass{article}\begin{document}\[\widehat{D^2}(A,B)=\frac{1}{S}\sum_{s=1}^{S}\frac{1}{K}\sum_{k=1}^{K}\bigl[G_k(A^{(1)}_s)-G_k(B^{(1)}_s)\bigr]\bigl[G_k(A^{(2)}_s)-G_k(B^{(2)}_s)\bigr]\]\end{document}")
    subprocess.run(["pandoc", "-f", "latex", "-t", "docx", src, "-o", o], check=True)
    M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
    om = next(Document(o).element.body.iter(M + "oMathPara"))
    for r in EQ.findall(qn("w:r")):
        EQ.remove(r)
    EQ.append(copy.deepcopy(om))

# pPr children must follow the schema order: tabs before spacing
for ppr in body.iter(qn("w:pPr")):
    tabs, sp = ppr.find(qn("w:tabs")), ppr.find(qn("w:spacing"))
    if tabs is not None and sp is not None and list(ppr).index(tabs) > list(ppr).index(sp):
        sp.addprevious(tabs)
cp = doc.core_properties
cp.title = "Indistinguishable from Which Aircraft? Judging Synthetic Engine Telemetry"
cp.subject, cp.comments = "Projectwork1 Review 1", ""
doc.save(OUT)
json.dump(order, open(CITES, "w"))
unused = [k for k in REFS if k not in order]
print("saved", OUT, "references", len(order), "uncited:", unused)
