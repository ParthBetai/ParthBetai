"""Recolours your hand-picked parth-ascii.svg into the parthcodz.ext.io blueprint palette.

The ASCII art itself is not changed. The first run saves your original as
parth-ascii.original.svg, and every run starts from that backup, so it is safe
to run again. To undo: copy parth-ascii.original.svg back over parth-ascii.svg.

Run:  python scripts/theme_portrait.py
"""
import os, re, shutil

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SVG = os.path.join(ROOT, "parth-ascii.svg")
ORIG = os.path.join(ROOT, "parth-ascii.original.svg")

if not os.path.exists(ORIG):
    shutil.copyfile(SVG, ORIG)
    print("Backup saved:", os.path.abspath(ORIG))

s = open(ORIG, encoding="utf-8").read()

# 1) ASCII gradient: green->blue becomes cream->light blueprint blue
s = s.replace('<stop offset="0" stop-color="#7ee787"/><stop offset="1" stop-color="#58a6ff"/>',
              '<stop offset="0" stop-color="#efe7d6"/><stop offset="1" stop-color="#b3c3ea"/>', 1)

# 2) everything else: GitHub-dark colours -> blueprint colours
for old, new in {
    "#0d1117": "#0e1332",   # background
    "#161b22": "#131a4a",   # title bar
    "#30363d": "#3a4170",   # frame
    "#8b949e": "#8f97c4",   # muted text
    "#c9d1d9": "#efe7d6",   # cream ink
    "#7ee787": "#f6c400",   # prompt $ -> taxi yellow
    "#58a6ff": "#f6c400",   # whoami answer -> taxi yellow
}.items():
    s = s.replace(old, new)

# 3) faint blueprint grid behind the art + a drawing-sheet label in the title bar
grid_defs = ('<pattern id="bpgrid" width="40" height="40" patternUnits="userSpaceOnUse">'
             '<path d="M40 0H0V40" fill="none" stroke="#e2ebff" stroke-opacity=".06"/></pattern>'
             '<pattern id="bpgrid5" width="200" height="200" patternUnits="userSpaceOnUse">'
             '<path d="M200 0H0V200" fill="none" stroke="#e2ebff" stroke-opacity=".1"/></pattern>')
s = s.replace("</defs>", grid_defs + "</defs>", 1)

m = re.search(r'<svg[^>]*\bwidth="(\d+)"[^>]*\bheight="(\d+)"', s)
w, h = int(m.group(1)), int(m.group(2))
bg = re.search(r'<rect width="%d" height="%d"[^>]*/>' % (w, h), s)
s = s[:bg.end()] + (f'<rect y="32" width="{w}" height="{h-32}" fill="url(#bpgrid)"/>'
                    f'<rect y="32" width="{w}" height="{h-32}" fill="url(#bpgrid5)"/>') + s[bg.end():]

title = re.search(r'<text[^>]*>parth@github: ~/portrait</text>', s)
s = s[:title.end()] + (f'<text x="{w-16}" y="20" text-anchor="end" font-family="monospace" '
                       f'font-size="10" fill="#8f97c4" letter-spacing="1">SHEET 01 · SCALE 1:1</text>') + s[title.end():]

open(SVG, "w", encoding="utf-8").write(s)
print("Recoloured:", os.path.abspath(SVG))