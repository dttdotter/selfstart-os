#!/usr/bin/env python3
"""Top and bottom white space on each page of a PDF, in inches, measured from the ink. Flags a bottom under 0.5in.
Use after printing any resume or cover letter: python3 scripts/check_margins.py file.pdf ...."""
import subprocess, sys, tempfile, os, glob
MIN = 0.5
for pdf in sys.argv[1:]:
    d = tempfile.mkdtemp()
    subprocess.run(["/opt/homebrew/bin/pdftoppm", "-r", "50", "-gray", pdf, f"{d}/p"], check=True)
    for f in sorted(glob.glob(f"{d}/p-*.pgm")):
        data = open(f, "rb").read()
        parts = data.split(b"\n", 3)
        w, h = map(int, parts[1].split()); px = parts[3]
        rows = [i for i in range(h) if min(px[i*w:(i+1)*w]) < 200]
        top, bottom = rows[0] / 50, (h - 1 - rows[-1]) / 50
        flag = "  TOO TIGHT" if bottom < MIN else ""
        print(f"{os.path.basename(pdf)} page {f[-5]}: top {top:.2f}in, bottom {bottom:.2f}in{flag}")
