"""Page number of each contents row, measured on the rendered report (body numbering starts at 1)."""
import json
import subprocess
import sys

HEADS = {"intro": "1. INTRODUCTION", "problem": "2. PROBLEM DEFINITION", "existing": "2.1 EXISTING SYSTEM", "p1": "2.1.1 ",
         "p2": "2.1.2 ", "p3": "2.1.3 ", "p4": "2.1.4 ", "survey": "2.1.5 ", "scope": "2.2 SCOPE", "proposed": "2.3 PROPOSED",
         "design": "3. SYSTEM ANALYSIS", "refs": "REFERENCES"}
pages = subprocess.run(["pdftotext", "-layout", sys.argv[1], "-"], capture_output=True, text=True, check=True).stdout.split("\f")
first = next(i for i, p in enumerate(pages) if p.strip().startswith(HEADS["intro"]))
out = {k: next(i for i, p in enumerate(pages) if p.strip().startswith(h)) - first + 1 for k, h in HEADS.items()}
json.dump(out, open(sys.argv[2], "w"))
print(out)
