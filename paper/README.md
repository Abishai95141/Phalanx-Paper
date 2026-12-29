# Manuscript

`main.pdf` is the paper, set in Springer LNCS format (12 pages). `main.docx` is an editable Word version. Known errors are listed
in [ERRATA.md](../ERRATA.md); the files here have not been changed.

```bash
cd paper && latexmk -pdf main.tex                                        # PDF
python paper/src/make_figures.py analysis paper/figures                  # Figs. 2 to 4, needs LaTeX
cd paper/figures && pdflatex -output-directory=. src/fig1_design.tex     # Fig. 1
python paper/src/make_docx.py paper paper/main.docx WORK_DIR             # Word, after a LaTeX build
```

Still to fill in: ORCID iDs and the funding statement.
