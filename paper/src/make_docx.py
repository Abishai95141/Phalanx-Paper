"""Build an editable Word version (main.docx) of the LNCS manuscript.

Usage (from the repository root):
    python3 -I paper/src/make_docx.py paper <out.docx> <work_dir>

Inputs: main.tex, main.aux and main.bbl (run latexmk first, so that citation, figure, table and section
numbers match the PDF exactly) and the figure PDFs in figures/.
Steps:
  1. Rewrite the body of main.tex into plain LaTeX that pandoc reads: citations and cross-references are
     replaced by the numbers LaTeX assigned, figures point to 600-dpi PNG renderings, and the reference
     list is taken from main.bbl.
  2. pandoc converts it to .docx; equations become native Word equations and tables native Word tables.
  3. python-docx applies the LNCS layout: A4 page with the 12.2 x 19.3 cm text block, Times New Roman
     10 pt body, 9 pt abstract, captions and references, numbered headings, bold "Fig. n." / "Table n."
     caption labels, booktabs-style table rules, a numbered display equation, running heads, and alt text
     on every figure.
Needs pandoc, pdftoppm (Poppler) and python-docx.
"""
from __future__ import annotations

import copy
import re
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Times New Roman"
MONO = "Courier New"
TEXT_W_CM = 12.2
TEXT_H_CM = 19.3
PAGE_W_CM, PAGE_H_CM = 21.0, 29.7
PARINDENT = Pt(15)
DPI = 600
FLOAT_MOVES = {"fig:e3": r"\subsection{Case Study: Two Generators}"}
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


# ----------------------------------------------------------------------------------------------------------
# LaTeX helpers
# ----------------------------------------------------------------------------------------------------------
def balanced(s: str, start: int) -> tuple[str, int]:
    """Return the content of the brace group opening at s[start] == '{' and the index after it."""
    assert s[start] == "{", s[start : start + 20]
    depth = 0
    for i in range(start, len(s)):
        if s[i] == "{":
            depth += 1
        elif s[i] == "}":
            depth -= 1
            if depth == 0:
                return s[start + 1 : i], i + 1
    raise ValueError("unbalanced braces")


def command_arg(s: str, name: str) -> str:
    i = s.index("\\" + name + "{")
    return balanced(s, i + len(name) + 1)[0]


def strip_command(s: str, name: str) -> tuple[str, list[str]]:
    """Remove every \\name{...} (balanced) and return the text and the removed arguments."""
    out, args, pos = [], [], 0
    pat = "\\" + name + "{"
    while True:
        i = s.find(pat, pos)
        if i < 0:
            out.append(s[pos:])
            break
        out.append(s[pos:i])
        arg, j = balanced(s, i + len(pat) - 1)
        args.append(arg)
        pos = j
    return "".join(out), args


def strip_comments(s: str) -> str:
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", line) for line in s.splitlines())


def read_aux(aux: Path) -> tuple[dict[str, str], dict[str, str]]:
    labels, cites = {}, {}
    for line in aux.read_text().splitlines():
        m = re.match(r"\\newlabel\{([^}]*)\}\{\{([^}]*)\}", line)
        if m:
            labels[m.group(1)] = m.group(2)
        m = re.match(r"\\bibcite\{([^}]*)\}\{([^}]*)\}", line)
        if m:
            cites[m.group(1)] = m.group(2)
    return labels, cites


def resolve_refs(s: str, labels: dict[str, str], cites: dict[str, str]) -> str:
    # llncs prints multiple citations in the order given, comma-separated without spaces: [28,13]
    s = re.sub(r"\\cite\{([^}]*)\}", lambda m: "[" + ",".join(cites[k.strip()] for k in m.group(1).split(",")) + "]", s)
    s = re.sub(r"\\ref\{([^}]*)\}", lambda m: labels[m.group(1)], s)
    s = re.sub(r"\\label\{[^}]*\}", "", s)
    return s


PLAIN_MATH = {r"$+1$": "+1", r"$+4$": "+4", r"$+8$": "+8", r"$\pm0.1$": "±0.1", r"$\pm0.5$": "±0.5",
              r"$\pm0.64$": "±0.64", r"$>$": ">", r"$\geq$": "≥", r"$\gg$": "≫", r"$\times$": "×", r"$\to$": "→"}


def latex_text_fixes(s: str) -> str:
    # Signed numbers and lone relation symbols are set as text, so that Word cannot break a line between
    # them and the following punctuation.
    for k, v in PLAIN_MATH.items():
        s = s.replace(k, v)
    s = s.replace(r"$+20\,^\circ$C", r"+20\,°C")
    s = s.replace(r"$^\circ$", "°")
    s = s.replace(r"\ackname", "Acknowledgments.").replace(r"\discintname", "Disclosure of Interests.")
    s = s.replace(r"et al.\ ", "et al. ").replace(r"ref.\ ", "ref. ").replace(r"unref.\ ", "unref. ")
    return s


# ----------------------------------------------------------------------------------------------------------
# Step 1: pandoc-ready LaTeX
# ----------------------------------------------------------------------------------------------------------
def front_matter(tex: str) -> dict:
    title = command_arg(tex, "title")
    title_lines = [re.sub(r"\s+", " ", t).strip() for t in title.split(r"\\")]
    authors_raw = command_arg(tex, "author")
    authors = []
    for a in re.split(r"\\and", authors_raw):
        a = a.strip()
        m = re.match(r"(.*?)\\inst\{(.*)\}\s*$", a, re.S)
        name, inst = m.group(1), m.group(2)
        name = name.replace("~", " ").strip()
        corresponding = r"\Letter" in inst
        inst = re.sub(r"\(\\textnormal\{\\Letter\}\)", "", inst)
        authors.append({"name": name, "inst": inst, "corresponding": corresponding})
    institutes = []
    for block in re.split(r"\\and", command_arg(tex, "institute")):
        block, emails = strip_command(block, "email")
        text = re.sub(r"\s+", " ", block.replace(r"\\", " ")).strip()
        # keep the last two address parts (city with PIN, country) on one line
        parts = text.rsplit(", ", 2)
        if len(parts) == 3:
            text = parts[0] + ", " + (parts[1] + ", " + parts[2]).replace(" ", "\u00a0")
        institutes.append({"text": text, "email": emails[0].strip() if emails else ""})
    abstract = re.search(r"\\begin\{abstract\}(.*?)\\keywords", tex, re.S).group(1)
    keywords = command_arg(tex, "keywords")
    keywords = [k.strip().rstrip(".") for k in keywords.split(r"\and")]
    return {
        "title_lines": title_lines,
        "titlerunning": command_arg(tex, "titlerunning"),
        "authorrunning": command_arg(tex, "authorrunning"),
        "authors": authors,
        "institutes": institutes,
        "abstract": abstract.strip(),
        "keywords": keywords,
    }


def bbl_to_latex(bbl: str) -> list[str]:
    items = re.split(r"\\bibitem\{[^}]*\}", bbl.split(r"\end{thebibliography}")[0])[1:]
    out = []
    for it in items:
        it = it.replace(r"\newblock", " ")
        it = re.sub(r"\\doi\{([^}]*)\}", r"\\url{https://doi.org/\1}", it)
        it = re.sub(r"\s+", " ", it).strip()
        out.append(it)
    return out


def build_pandoc_input(src: Path, work: Path, labels, cites) -> tuple[str, dict, list[str]]:
    tex = (src / "main.tex").read_text()
    fm = front_matter(tex)
    macros = "\n".join(re.findall(r"^\\newcommand.*$", tex, re.M))
    body = tex[tex.index(r"\section{Introduction}") : tex.index(r"\bibliographystyle")]
    body = strip_comments(body)
    # Word figures are inline, not floats: a figure that does not fit below the text leaves an empty block.
    # Fig. 3 is therefore anchored after the two paragraphs that discuss it, where LaTeX also places it
    # (top of the next page).
    for label, anchor in FLOAT_MOVES.items():
        i = body.index(r"\label{" + label + "}")
        start = body.rfind(r"\begin{figure}", 0, i)
        end = body.index(r"\end{figure}", i) + len(r"\end{figure}")
        block = body[start:end]
        body = body[:start] + body[end:]
        j = body.index(anchor)
        body = body[:j] + block + "\n\n" + body[j:]
    body = resolve_refs(body, labels, cites)
    body = latex_text_fixes(body)

    # Figures: PNG renderings at 600 dpi; keep the alt text for the post-processing pass.
    body, descriptions = strip_command(body, "Description")
    descriptions = [re.sub(r"\s+", " ", d).strip() for d in descriptions]

    def fig_png(m: re.Match) -> str:
        pdf = src / m.group(1)
        stem = pdf.stem
        subprocess.run(["pdftoppm", "-png", "-r", str(DPI), "-singlefile", str(pdf), str(work / stem)], check=True)
        return r"\includegraphics{" + str(work / (stem + ".png")) + "}"

    body = re.sub(r"\\includegraphics\[[^\]]*\]\{([^}]*)\}", fig_png, body)

    # Section numbering as text, as printed by llncs ("1 Introduction", "5.1 ...").
    sec = sub = 0

    def number(m: re.Match) -> str:
        nonlocal sec, sub
        kind, title = m.group(1), m.group(2)
        if kind == "section":
            sec += 1
            sub = 0
            return r"\section*{" + f"{sec}\u2003" + title + "}"
        sub += 1
        return r"\subsection*{" + f"{sec}.{sub}\u2003" + title + "}"

    body = re.sub(r"\\(section|subsection)\{([^{}]*)\}", number, body)
    # Credits block: run-in bold headings in 9 pt; marked so the formatting pass can find them.
    body = re.sub(r"\\subsubsection\{([^{}]*)\}\s*", r"\\textbf{\1} ", body)
    body = body.replace(r"\begin{credits}", "").replace(r"\end{credits}", "")
    # Table group gaps (\addlinespace) become a marker on the next row.
    body = re.sub(r"\\addlinespace(\[[^\]]*\])?\s*", "GAPMARK ", body)
    for cmd in (r"\centering", r"\small", r"\footnotesize"):
        body = body.replace(cmd, "")
    body = re.sub(r"\\setlength\{\\tabcolsep\}\{[^}]*\}", "", body)

    refs = bbl_to_latex((src / "main.bbl").read_text())
    bib = "\\section*{References}\n\\begin{enumerate}\n" + "\n".join("\\item " + r for r in refs) + "\n\\end{enumerate}\n"
    doc = (
        "\\documentclass{article}\n\\usepackage{amsmath,amssymb,graphicx,booktabs}\n"
        + macros
        + "\n\\begin{document}\n"
        + body
        + bib
        + "\\end{document}\n"
    )
    return doc, fm, descriptions


# ----------------------------------------------------------------------------------------------------------
# Step 3: LNCS formatting pass
# ----------------------------------------------------------------------------------------------------------
def set_style(doc, name, size=10, bold=None, italic=None, align=None, before=0, after=0, first=None,
              left=None, right=None, keep_next=None, font=FONT, color=None, line_at_least=None):
    try:
        st = doc.styles[name]
    except KeyError:
        return None
    f = st.font
    f.name = font
    f.size = Pt(size)
    rpr = st.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for att in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(att), font)
    for att in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rfonts.get(qn(att)) is not None:
            del rfonts.attrib[qn(att)]
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    f.color.rgb = color if color is not None else RGBColor(0, 0, 0)
    if hasattr(st, "paragraph_format"):
        pf = st.paragraph_format
        if align is not None:
            pf.alignment = align
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        if line_at_least:
            pf.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
            pf.line_spacing = Pt(line_at_least)
        if first is not None:
            pf.first_line_indent = first
        if left is not None:
            pf.left_indent = left
        if right is not None:
            pf.right_indent = right
        if keep_next is not None:
            pf.keep_with_next = keep_next
    return st


def style_document(doc):
    body = dict(align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_at_least=12)
    set_style(doc, "Normal", **body)
    set_style(doc, "Body Text", first=PARINDENT, **body)
    set_style(doc, "First Paragraph", first=Pt(0), **body)
    set_style(doc, "Compact", first=Pt(0), **body)
    set_style(doc, "Heading 1", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, before=18, after=12, keep_next=True,
              first=Pt(0), line_at_least=12)
    set_style(doc, "Heading 2", size=10, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, before=14, after=8, keep_next=True,
              first=Pt(0), line_at_least=12)
    set_style(doc, "Title", size=14.4, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=0, line_at_least=17)
    set_style(doc, "Captioned Figure", align=WD_ALIGN_PARAGRAPH.CENTER, before=10, after=0, keep_next=True)
    set_style(doc, "Figure", align=WD_ALIGN_PARAGRAPH.CENTER, before=10, after=0, keep_next=True)
    set_style(doc, "Image Caption", size=9, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=6, after=10,
              line_at_least=11)
    set_style(doc, "Table Caption", size=9, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=10, after=6,
              keep_next=True, line_at_least=11)
    set_style(doc, "Hyperlink", size=9, color=RGBColor(0x00, 0x00, 0xCC))
    for name in ("Heading 1", "Heading 2", "Title", "Hyperlink"):
        st = doc.styles[name]
        st.font.underline = False
    # Remove theme colour links that pandoc's reference document sets on headings and links.
    for st in doc.styles:
        rpr = st.element.rPr
        if rpr is not None:
            c = rpr.find(qn("w:color"))
            if c is not None:
                for att in ("w:themeColor", "w:themeShade", "w:themeTint"):
                    if c.get(qn(att)) is not None:
                        del c.attrib[qn(att)]
    # Document defaults: Times New Roman, British English.
    rpr_default = doc.styles.element.find(qn("w:docDefaults")).find(qn("w:rPrDefault")).find(qn("w:rPr"))
    for child in list(rpr_default):
        if child.tag in (qn("w:rFonts"), qn("w:lang")):
            rpr_default.remove(child)
    rf = OxmlElement("w:rFonts")
    for att in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(att), FONT)
    rpr_default.insert(0, rf)
    lang = OxmlElement("w:lang")
    lang.set(qn("w:val"), "en-GB")
    rpr_default.append(lang)


def para_after(p, text="", style=None):
    new = OxmlElement("w:p")
    p._p.addnext(new)
    from docx.text.paragraph import Paragraph

    para = Paragraph(new, p._parent)
    if style:
        para.style = style
    if text:
        para.add_run(text)
    return para


def para_before(p, style=None):
    new = OxmlElement("w:p")
    p._p.addprevious(new)
    from docx.text.paragraph import Paragraph

    para = Paragraph(new, p._parent)
    if style:
        para.style = style
    return para


def fmt(p, size, align=None, before=0, after=0, left=None, right=None, first=Pt(0), keep_next=None, line=None):
    pf = p.paragraph_format
    if align is not None:
        pf.alignment = align
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.first_line_indent = first
    if left is not None:
        pf.left_indent = left
    if right is not None:
        pf.right_indent = right
    if keep_next is not None:
        pf.keep_with_next = keep_next
    if line:
        pf.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
        pf.line_spacing = Pt(line)
    for r in p.runs:
        r.font.size = Pt(size)


def run(p, text, size, bold=False, italic=False, sup=False, font=None):
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    if sup:
        r.font.superscript = True
    if font:
        r.font.name = font
        rpr = r._r.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        for att in ("w:ascii", "w:hAnsi", "w:cs"):
            rf.set(qn(att), font)
    return r


def insert_front_matter(doc, fm, pandoc_bin):
    first = doc.paragraphs[0]
    # Title
    t = para_before(first, "Title")
    for i, line in enumerate(fm["title_lines"]):
        r = t.add_run(line)
        r.bold = True
        r.font.size = Pt(14.4)
        if i < len(fm["title_lines"]) - 1:
            r.add_break()
    t.paragraph_format.space_after = Cm(0.8)
    t.paragraph_format.keep_with_next = True
    # Authors: "A^1, B^1, ..., and E^3"; the corresponding author carries Springer's envelope mark.
    a = para_before(first)
    fmt(a, 10, align=WD_ALIGN_PARAGRAPH.CENTER, after=10, keep_next=True, line=12)
    n = len(fm["authors"])
    for i, au in enumerate(fm["authors"]):
        if i == n - 1:
            run(a, ", and ", 10)
        elif i > 0:
            run(a, ", ", 10)
        run(a, au["name"].replace(" ", "\u00a0"), 10)
        run(a, au["inst"], 10, sup=True)
        if au["corresponding"]:
            run(a, "(\u2709)", 10, sup=True, font="Segoe UI Symbol")
    # Institutes and e-mail addresses (9 pt, centred)
    for k, inst in enumerate(fm["institutes"], start=1):
        p = para_before(first)
        fmt(p, 9, align=WD_ALIGN_PARAGRAPH.CENTER, keep_next=True, line=11)
        run(p, str(k), 9, sup=True)
        run(p, "\u2002" + inst["text"], 9)
        if inst["email"]:
            e = para_before(first)
            fmt(e, 9, align=WD_ALIGN_PARAGRAPH.CENTER, after=2, keep_next=True, line=11)
            run(e, inst["email"], 9, font=MONO)
    # Abstract (9 pt, indented 1 cm both sides) and keywords, converted with pandoc for the inline math.
    abs_doc = latex_snippet_to_paragraphs(pandoc_bin, fm["abstract"])
    ab = para_before(first)
    ab.paragraph_format.space_before = Pt(10 + 10)  # 0.35 cm extra topsep plus the list's own topsep
    for el in abs_doc:
        ab._p.append(el)
    lead = OxmlElement("w:r")
    ab._p.insert(1 if ab._p.pPr is not None else 0, lead)
    from docx.text.run import Run

    lead_run = Run(lead, ab)
    lead_run.text = "Abstract. "
    lead_run.bold = True
    fmt(ab, 9, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=20, after=0, left=Cm(1), right=Cm(1), line=11)
    for mr in ab._p.iter(f"{{{M_NS}}}r"):
        set_math_run_size(mr, 9)
    kw = para_before(first)
    fmt(kw, 9, align=WD_ALIGN_PARAGRAPH.LEFT, before=11, after=8, left=Cm(1), right=Cm(1), line=11)
    run(kw, "Keywords:", 9, bold=True)
    run(kw, "\u2002" + " \u00b7 ".join(fm["keywords"]) + ".", 9)


def latex_snippet_to_paragraphs(pandoc_bin, latex: str):
    """Convert a LaTeX paragraph (with inline math) to the runs of one Word paragraph."""
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "s.tex"
        out = Path(td) / "s.docx"
        src.write_text("\\documentclass{article}\\newcommand{\\pct}{\\,\\%}\\begin{document}\n" + latex + "\n\\end{document}")
        subprocess.run([pandoc_bin, "-f", "latex", "-t", "docx", str(src), "-o", str(out)], check=True)
        d = Document(str(out))
        p = d.paragraphs[0]._p
        return [copy.deepcopy(ch) for ch in p if ch.tag != qn("w:pPr")]


def page_setup(doc, fm):
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(PAGE_W_CM), Cm(PAGE_H_CM)
    side = (PAGE_W_CM - TEXT_W_CM) / 2
    tb = (PAGE_H_CM - TEXT_H_CM) / 2
    sec.left_margin = sec.right_margin = Cm(side)
    sec.top_margin = sec.bottom_margin = Cm(tb)
    sec.header_distance = Cm(tb - 1.0)
    sec.footer_distance = Cm(tb - 1.0)
    sec.gutter = Cm(0)
    sec.different_first_page_header_footer = True
    doc.settings.odd_and_even_pages_header_footer = True

    def page_field(p, size=9):
        fld = OxmlElement("w:fldSimple")
        fld.set(qn("w:instr"), " PAGE ")
        r = OxmlElement("w:r")
        rpr = OxmlElement("w:rPr")
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(size * 2))
        rpr.append(sz)
        r.append(rpr)
        t = OxmlElement("w:t")
        t.text = "1"
        r.append(t)
        fld.append(r)
        p._p.append(fld)

    tab_right = Cm(TEXT_W_CM)
    # Odd pages: running title, then the page number at the right margin.
    hp = sec.header.paragraphs[0]
    hp.paragraph_format.tab_stops.add_tab_stop(tab_right, WD_TAB_ALIGNMENT.RIGHT)
    run(hp, fm["titlerunning"] + "\t", 9)
    page_field(hp)
    hp.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    # Even pages: page number, then the author running head.
    ep = sec.even_page_header.paragraphs[0]
    page_field(ep)
    run(ep, "\u2003\u2003" + fm["authorrunning"], 9)
    ep.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    # Odd page: put the title flush right before the number, as llncs does.
    hp.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hp.paragraph_format.tab_stops.clear_all()
    for r in hp.runs:
        r.text = r.text.replace("\t", "\u2003\u2003")


def set_cell_border(cell, **edges):
    tcpr = cell._tc.get_or_add_tcPr()
    borders = tcpr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcpr.append(borders)
    for edge, sz in edges.items():
        el = OxmlElement(f"w:{edge}")
        if sz:
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), str(sz))
            el.set(qn("w:color"), "000000")
        else:
            el.set(qn("w:val"), "nil")
        el.set(qn("w:space"), "0")
        borders.append(el)


# Table font sizes (pt) and column widths (cm), from the LaTeX tables (\small = 9 pt, \footnotesize = 8 pt).
TABLE_SPECS = [
    (9, [0.8, 2.2, 1.2, 8.0]),  # Table 1: flight pools
    (8, [1.3, 5.6, 2.0, 2.7]),  # Table 2: battery parts (p-column as in LaTeX)
    (8, [4.1] + [1.35] * 6),  # Table 3: AUC ladder
]


def cm_dxa(x: float) -> int:
    return int(round(x * 567))


def format_tables(doc, specs):
    for ti, table in enumerate(doc.tables):
        size, widths = specs[ti]
        tbl = table._tbl
        tblpr = tbl.tblPr
        for child in list(tblpr):
            if child.tag in (qn("w:tblStyle"), qn("w:tblLook"), qn("w:tblBorders"), qn("w:tblW"), qn("w:tblLayout")):
                tblpr.remove(child)
        tw = OxmlElement("w:tblW")
        tw.set(qn("w:w"), str(sum(cm_dxa(w) for w in widths)))
        tw.set(qn("w:type"), "dxa")
        insert_ordered(tblpr, tw, TBLPR_ORDER)
        lay = OxmlElement("w:tblLayout")
        lay.set(qn("w:type"), "fixed")
        insert_ordered(tblpr, lay, TBLPR_ORDER)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        cm = OxmlElement("w:tblCellMar")
        for side, w in (("top", 0), ("left", 40), ("bottom", 0), ("right", 40)):
            e = OxmlElement(f"w:{side}")
            e.set(qn("w:w"), str(w))
            e.set(qn("w:type"), "dxa")
            cm.append(e)
        insert_ordered(tblpr, cm, TBLPR_ORDER)
        rows = table.rows
        for ri, row in enumerate(rows):
            gap = False
            for cell in row.cells:
                for p in cell.paragraphs:
                    for r in p.runs:
                        if "GAPMARK" in r.text:
                            r.text = r.text.replace("GAPMARK ", "").replace("GAPMARK", "")
                            gap = True
                    for t in p._p.iter(qn("w:t")):
                        if "GAPMARK" in (t.text or ""):
                            t.text = t.text.replace("GAPMARK ", "").replace("GAPMARK", "")
                            gap = True
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.style = doc.styles["Compact"]
                    fmt(p, size, before=3 if gap else 0, after=0, line=size + 1.5)
                    if ri == 0:
                        p.paragraph_format.keep_with_next = True
                    for r in p.runs:
                        r.font.size = Pt(size)
                    for mr in p._p.iter(f"{{{M_NS}}}r"):
                        set_math_run_size(mr, size)
                top = 12 if ri == 0 else None
                bottom = 12 if ri == len(rows) - 1 else (6 if ri == 0 else None)
                edges = {"top": top or 0, "left": 0, "bottom": bottom or 0, "right": 0}  # schema order
                set_cell_border(cell, **edges)
            for ci, cell in enumerate(row.cells):
                tcpr = cell._tc.get_or_add_tcPr()
                tcw = tcpr.find(qn("w:tcW"))
                if tcw is None:
                    tcw = OxmlElement("w:tcW")
                    tcpr.insert(0, tcw)
                tcw.set(qn("w:w"), str(cm_dxa(widths[ci])))
                tcw.set(qn("w:type"), "dxa")
                # Keep the whole table on one page, as a LaTeX float is.
                if ri < len(rows) - 1:
                    for p in cell.paragraphs:
                        p.paragraph_format.keep_with_next = True
            trpr = row._tr.get_or_add_trPr()
            cs = OxmlElement("w:cantSplit")
            trpr.append(cs)
        grid = tbl.find(qn("w:tblGrid"))
        for gi, gc in enumerate(grid.findall(qn("w:gridCol"))):
            gc.set(qn("w:w"), str(cm_dxa(widths[gi])))


def space_after_tables(doc, n_tables):
    from docx.text.paragraph import Paragraph

    for table in doc.tables[:n_tables]:
        nxt = table._tbl.getnext()
        if nxt is not None and nxt.tag == qn("w:p"):
            Paragraph(nxt, table._parent).paragraph_format.space_before = Pt(10)


def set_math_run_size(mr, size):
    rpr = mr.find(qn("w:rPr"))
    if rpr is None:
        rpr = OxmlElement("w:rPr")
        mrpr = mr.find(f"{{{M_NS}}}rPr")
        if mrpr is not None:
            mrpr.addnext(rpr)
        else:
            mr.insert(0, rpr)
    for tag in ("w:sz", "w:szCs"):
        e = rpr.find(qn(tag))
        if e is None:
            e = OxmlElement(tag)
            rpr.append(e)
        e.set(qn("w:val"), str(int(size * 2)))


def tidy_math(doc):
    """Merge runs of upright letters (pandoc writes \\mathrm{AUC} as A, U, C) into one run, and give every
    math run the size of its paragraph (10 pt body; captions, tables and abstract are set later)."""
    from lxml import etree

    body = doc.element.body
    for omath in body.iter(f"{{{M_NS}}}oMath"):
        for parent in list(omath.iter()):
            kids = list(parent)
            i = 0
            while i < len(kids) - 1:
                a, b = kids[i], kids[i + 1]
                if a.tag == b.tag == f"{{{M_NS}}}r":
                    ta, tb = a.find(f"{{{M_NS}}}t"), b.find(f"{{{M_NS}}}t")
                    ra, rb = a.find(f"{{{M_NS}}}rPr"), b.find(f"{{{M_NS}}}rPr")
                    same = (etree.tostring(ra) if ra is not None else b"") == (etree.tostring(rb) if rb is not None else b"")
                    upright = ra is not None and ra.find(f"{{{M_NS}}}sty") is not None
                    if (same and upright and ta is not None and tb is not None and (ta.text or "").isalnum()
                            and (tb.text or "").isalnum()):
                        ta.text = (ta.text or "") + (tb.text or "")
                        parent.remove(b)
                        kids.pop(i + 1)
                        continue
                i += 1
    for mr in body.iter(f"{{{M_NS}}}r"):
        set_math_run_size(mr, 10)


def number_equation(doc, eq_no: str):
    """Display equation centred on the text block with its number at the right margin.

    A borderless three-cell row keeps the equation in display style (alone in its paragraph) in Word and
    LibreOffice alike; the outer cells are 0.7 cm wide."""
    for p in doc.paragraphs:
        omp = p._p.find(f"{{{M_NS}}}oMathPara")
        if omp is None:
            continue
        widths = [0.7, TEXT_W_CM - 1.4, 0.7]
        tbl = OxmlElement("w:tbl")
        tblpr = OxmlElement("w:tblPr")
        tw = OxmlElement("w:tblW")
        tw.set(qn("w:w"), str(sum(cm_dxa(w) for w in widths)))
        tw.set(qn("w:type"), "dxa")
        tblpr.append(tw)
        jc = OxmlElement("w:jc")
        jc.set(qn("w:val"), "center")
        tblpr.append(jc)
        borders = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{edge}")
            e.set(qn("w:val"), "nil")
            borders.append(e)
        tblpr.append(borders)
        lay = OxmlElement("w:tblLayout")
        lay.set(qn("w:type"), "fixed")
        tblpr.append(lay)
        mar = OxmlElement("w:tblCellMar")
        for side in ("top", "left", "bottom", "right"):
            e = OxmlElement(f"w:{side}")
            e.set(qn("w:w"), "0")
            e.set(qn("w:type"), "dxa")
            mar.append(e)
        tblpr.append(mar)
        tbl.append(tblpr)
        grid = OxmlElement("w:tblGrid")
        for w in widths:
            gc = OxmlElement("w:gridCol")
            gc.set(qn("w:w"), str(cm_dxa(w)))
            grid.append(gc)
        tbl.append(grid)
        tr = OxmlElement("w:tr")
        for ci, w in enumerate(widths):
            tc = OxmlElement("w:tc")
            tcpr = OxmlElement("w:tcPr")
            tcw = OxmlElement("w:tcW")
            tcw.set(qn("w:w"), str(cm_dxa(w)))
            tcw.set(qn("w:type"), "dxa")
            tcpr.append(tcw)
            va = OxmlElement("w:vAlign")
            va.set(qn("w:val"), "center")
            tcpr.append(va)
            tc.append(tcpr)
            cp = OxmlElement("w:p")
            ppr = OxmlElement("w:pPr")
            sp = OxmlElement("w:spacing")
            sp.set(qn("w:before"), "100")
            sp.set(qn("w:after"), "100")
            ppr.append(sp)
            ind = OxmlElement("w:ind")
            ind.set(qn("w:firstLine"), "0")
            ppr.append(ind)
            pjc = OxmlElement("w:jc")
            pjc.set(qn("w:val"), ["left", "center", "right"][ci])
            ppr.append(pjc)
            cp.append(ppr)
            if ci == 1:
                cp.append(omp)
            elif ci == 2:
                r = OxmlElement("w:r")
                t = OxmlElement("w:t")
                t.text = f"({eq_no})"
                r.append(t)
                cp.append(r)
            tc.append(cp)
            tr.append(tc)
        tbl.append(tr)
        p._p.addprevious(tbl)
        p._p.getparent().remove(p._p)
        return
    raise RuntimeError("display equation not found")


def _tab_run():
    r = OxmlElement("w:r")
    r.append(OxmlElement("w:tab"))
    return r


def split_display_math(doc):
    """pandoc keeps display math inside the running paragraph; give it a paragraph of its own."""
    from docx.text.paragraph import Paragraph

    for p in list(doc.paragraphs):
        omp = p._p.find(f"{{{M_NS}}}oMathPara")
        if omp is None:
            continue
        children = [c for c in p._p if c.tag != qn("w:pPr")]
        idx = children.index(omp)
        before, after = children[:idx], children[idx + 1 :]
        if before:
            pre = OxmlElement("w:p")
            if p._p.pPr is not None:
                pre.append(copy.deepcopy(p._p.pPr))
            for c in before:
                pre.append(c)
            p._p.addprevious(pre)
        if after:
            post = OxmlElement("w:p")
            ppr = OxmlElement("w:pPr")
            ps = OxmlElement("w:pStyle")
            ps.set(qn("w:val"), "FirstParagraph")
            ppr.append(ps)
            post.append(ppr)
            for c in after:
                post.append(c)
            p._p.addnext(post)
            Paragraph(post, p._parent).paragraph_format.first_line_indent = Pt(0)


def captions_and_figures(doc, descriptions, fig_widths_cm):
    fig_no = tab_no = 0
    for p in doc.paragraphs:
        sname = p.style.name if p.style is not None else ""
        if sname in ("Image Caption", "Table Caption"):
            if sname == "Image Caption":
                fig_no += 1
                label = f"Fig.\u2009{fig_no}."
            else:
                tab_no += 1
                label = f"Table {tab_no}."
            r = OxmlElement("w:r")
            rpr = OxmlElement("w:rPr")
            b = OxmlElement("w:b")
            rpr.append(b)
            r.append(rpr)
            t = OxmlElement("w:t")
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            t.text = label + " "
            r.append(t)
            first_run = p._p.find(qn("w:r"))
            if first_run is not None:
                first_run.addprevious(r)
            else:
                p._p.append(r)
            for rr in p.runs:
                rr.font.size = Pt(9)
                rr.italic = False
            for mr in p._p.iter(f"{{{M_NS}}}r"):
                set_math_run_size(mr, 9)
    # Images: natural size (figures were drawn at the text width, lettering >= 6 pt) and alt text.
    k = 0
    for inline in doc.element.body.iter("{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}inline"):
        ext = inline.find("{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent")
        cx, cy = int(ext.get("cx")), int(ext.get("cy"))
        w_emu = int(min(fig_widths_cm[k], TEXT_W_CM) * 360000)
        h_emu = int(cy * w_emu / cx)
        ext.set("cx", str(w_emu))
        ext.set("cy", str(h_emu))
        for e in inline.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}ext"):
            if e.get("cx") is not None:
                e.set("cx", str(w_emu))
                e.set("cy", str(h_emu))
        docpr = inline.find("{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr")
        docpr.set("descr", descriptions[k])
        docpr.set("title", f"Figure {k + 1}")
        for cnv in inline.iter("{http://schemas.openxmlformats.org/drawingml/2006/picture}cNvPr"):
            cnv.set("descr", descriptions[k])
        k += 1
    assert k == len(descriptions), (k, len(descriptions))


def lists_and_references(doc):
    """Contribution list (10 pt, 17 pt indent) and reference list (9 pt, hanging numbers)."""
    in_refs = False
    for p in doc.paragraphs:
        if p.style.name == "Heading 1" and p.text.strip() == "References":
            in_refs = True
            p.paragraph_format.space_before = Pt(18)
            continue
        numpr = p._p.pPr.find(qn("w:numPr")) if p._p.pPr is not None else None
        if numpr is None:
            continue
        size = 9 if in_refs else 10
        p.style = doc.styles["Compact"]
        fmt(p, size, align=WD_ALIGN_PARAGRAPH.LEFT if in_refs else WD_ALIGN_PARAGRAPH.JUSTIFY, line=11 if in_refs else 12,
            left=Pt(17), first=Pt(-17))
        for rr in p.runs:
            rr.font.size = Pt(size)
        for h in p._p.iter(qn("w:hyperlink")):
            for r in h.iter(qn("w:r")):
                rpr = r.find(qn("w:rPr"))
                if rpr is None:
                    rpr = OxmlElement("w:rPr")
                    r.insert(0, rpr)
                sz = OxmlElement("w:sz")
                sz.set(qn("w:val"), str(size * 2))
                rpr.append(sz)


def numbering_labels(doc):
    """Number labels in the reference list and contribution list: '1.' right-aligned in a 17 pt box."""
    numbering = doc.part.numbering_part.element
    for lvl in numbering.iter(qn("w:lvl")):
        if lvl.get(qn("w:ilvl")) != "0":
            continue
        ppr = lvl.find(qn("w:pPr"))
        if ppr is None:
            ppr = OxmlElement("w:pPr")
            lvl.append(ppr)
        for ch in list(ppr):
            ppr.remove(ch)
        tabs = OxmlElement("w:tabs")
        tab = OxmlElement("w:tab")
        tab.set(qn("w:val"), "num")
        tab.set(qn("w:pos"), "340")
        tabs.append(tab)
        ppr.append(tabs)
        ind = OxmlElement("w:ind")
        ind.set(qn("w:left"), "340")
        ind.set(qn("w:hanging"), "340")
        ppr.append(ind)
        jc = lvl.find(qn("w:lvlJc"))
        if jc is not None:
            jc.set(qn("w:val"), "left")


def credits_block(doc):
    labels = ("Acknowledgments.", "Use of AI Tools.", "Data and Code Availability.", "Disclosure of Interests.")
    for p in doc.paragraphs:
        if any(p.text.startswith(lb) for lb in labels):
            fmt(p, 9, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=8, after=0, line=11)
            p.style = doc.styles["First Paragraph"]
            p.paragraph_format.first_line_indent = Pt(0)
            for rr in p.runs:
                rr.font.size = Pt(9)


def first_paragraphs(doc):
    """No indent after headings, figures, tables and lists, as in LaTeX."""
    prev_kind = None
    body = doc.element.body
    for el in body:
        if el.tag == qn("w:tbl"):
            prev_kind = "float"
            continue
        if el.tag != qn("w:p"):
            continue
        ppr = el.pPr
        sname = ""
        if ppr is not None and ppr.find(qn("w:pStyle")) is not None:
            sname = ppr.find(qn("w:pStyle")).get(qn("w:val"))
        if sname == "BodyText" and prev_kind in ("heading",):
            ppr.find(qn("w:pStyle")).set(qn("w:val"), "FirstParagraph")
        if sname.startswith("Heading"):
            prev_kind = "heading"
        elif sname in ("ImageCaption", "TableCaption", "CaptionedFigure", "Figure"):
            prev_kind = "float"
        else:
            prev_kind = "text"


def unbreakable_thin_spaces(doc):
    """LaTeX's \\, is unbreakable; pandoc writes U+2006, which Word and LibreOffice may break at."""
    for el in doc.element.iter(qn("w:t"), f"{{{M_NS}}}t"):
        if el.text and ("\u2006" in el.text or "\u2009" in el.text):
            el.text = el.text.replace("\u2006", "\u202f").replace("\u2009", "\u202f")
    for part in (doc.sections[0].header, doc.sections[0].even_page_header):
        for t in part._element.iter(qn("w:t")):
            if t.text:
                t.text = t.text.replace("\u2009", "\u202f")


PPR_ORDER = ["pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl", "numPr",
             "suppressLineNumbers", "pBdr", "shd", "tabs", "suppressAutoHyphens", "kinsoku", "wordWrap",
             "overflowPunct", "topLinePunct", "autoSpaceDE", "autoSpaceDN", "bidi", "adjustRightInd", "snapToGrid",
             "spacing", "ind", "contextualSpacing", "mirrorIndents", "suppressOverlap", "jc", "textDirection",
             "textAlignment", "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr", "sectPr", "pPrChange"]


TBLPR_ORDER = ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize",
               "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook",
               "tblCaption", "tblDescription"]


def insert_ordered(parent, el, order):
    """Insert el into parent at the position the OOXML schema sequence `order` requires."""
    rank = order.index(el.tag.split("}")[1])
    for child in parent:
        cname = child.tag.split("}")[1]
        if cname in order and order.index(cname) > rank:
            child.addprevious(el)
            return
    parent.append(el)


def insert_ppr(ppr, el):
    insert_ordered(ppr, el, PPR_ORDER)


def no_hyphenation(doc, n_front: int):
    for name in ("Title", "Heading 1", "Heading 2", "Image Caption", "Table Caption"):
        try:
            st = doc.styles[name]
        except KeyError:
            continue
        ppr = st.element.get_or_add_pPr()
        if ppr.find(qn("w:suppressAutoHyphens")) is None:
            insert_ppr(ppr, OxmlElement("w:suppressAutoHyphens"))
    for p in doc.paragraphs[:n_front]:
        ppr = p._p.get_or_add_pPr()
        if ppr.find(qn("w:suppressAutoHyphens")) is None:
            insert_ppr(ppr, OxmlElement("w:suppressAutoHyphens"))


def settings(doc, fm):
    st = doc.settings.element
    ah = OxmlElement("w:autoHyphenation")
    st.insert(0, ah)
    cp = doc.core_properties
    cp.title = "Indistinguishable from Which Aircraft? Judging Synthetic Engine Telemetry Against the Difference Between Real Aircraft"
    cp.keywords = "synthetic data evaluation; flight recorder data; turbofan engine; two-sample testing; PHM"
    cp.comments = "Springer LNCS single-column layout; generated from main.tex by src/make_docx.py"
    cp.author = ", ".join(a["name"] for a in fm["authors"])


def main() -> None:
    src, out, work = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    work.mkdir(parents=True, exist_ok=True)
    labels, cites = read_aux(src / "main.aux")
    tex_doc, fm, descriptions = build_pandoc_input(src, work, labels, cites)
    pin = work / "pandoc_input.tex"
    pin.write_text(tex_doc)
    raw = work / "raw.docx"
    subprocess.run(["pandoc", "-f", "latex", "-t", "docx", str(pin), "-o", str(raw), "--resource-path", str(work)],
                   check=True)
    doc = Document(str(raw))
    style_document(doc)
    split_display_math(doc)
    tidy_math(doc)
    insert_front_matter(doc, fm, "pandoc")
    widths = []
    for stem in ("fig1_design", "fig2_estimator", "fig3_detection", "fig4_generators"):
        from PIL import Image  # noqa: PLC0415  (python-docx depends on Pillow-free code; only used here)

        with Image.open(work / f"{stem}.png") as im:
            widths.append(im.size[0] / DPI * 2.54)
    captions_and_figures(doc, descriptions, widths)
    format_tables(doc, TABLE_SPECS)
    space_after_tables(doc, len(TABLE_SPECS))
    number_equation(doc, labels["eq:cv"])
    lists_and_references(doc)
    numbering_labels(doc)
    credits_block(doc)
    first_paragraphs(doc)
    page_setup(doc, fm)
    unbreakable_thin_spaces(doc)
    no_hyphenation(doc, n_front=2 + 2 * len(fm["institutes"]))
    settings(doc, fm)
    doc.save(str(out))
    import zipfile

    with zipfile.ZipFile(out) as z:  # Word can refuse packages that contain folder entries
        assert not [n for n in z.namelist() if n.endswith("/")], "folder entries in package"
    print(f"wrote {out}: {len(doc.paragraphs)} paragraphs, {len(doc.tables)} tables, {len(descriptions)} figures")


if __name__ == "__main__":
    main()
