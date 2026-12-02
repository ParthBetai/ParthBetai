"""Builds info-card.svg: a Neofetch-style card in the blueprint style of parthcodz.ext.io.

Run:      python scripts/make_info_card.py
Preview:  $env:STATIC=1; python scripts/make_info_card.py; Remove-Item Env:STATIC
"""
import html, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "info-card.svg")
STATIC = bool(os.environ.get("STATIC"))

# ---- Size ----
# In the README the portrait (723x852) is shown at width 370 and this card at 490.
# The card is drawn on a canvas scaled the same way, so both title bars match.
SCALE = 723 / 370
W, H = 490, 436                         # on-profile size
VW, VH = round(W * SCALE), 852          # real canvas size
BAR_PX = 32
TITLEBAR_H = BAR_PX / SCALE
PAD_X = 20

# ---- Blueprint palette (taken from parthcodz.ext.io) ----
BG = "#0e1332"       # deep navy
BAR = "#131a4a"      # title bar navy
FRAME = "#3a4170"    # frame / rules
GRID = "#e2ebff"     # blueprint grid lines (drawn very faint)
MUTED = "#8f97c4"
TEXT = "#efe7d6"     # cream ink
YELLOW = "#f6c400"   # Kolkata taxi yellow
BLUE = "#b3c3ea"     # light blueprint blue
RED = "#e0563f"      # brighter take on the site's red, readable on navy

# ---- Your details (from your resume + portfolio). Edit and re-run. ----
USER, HOST = "parth", "github"
ROWS = [
    ("kv", "Role",     "Software Dev & Robotics Engineer"),
    ("kv", "Route",    "Kolkata → Jaipur"),
    ("kv", "Study",    "B.Tech CSE · Manipal Univ. Jaipur"),
    ("kv", "Langs",    "Java, Kotlin, C++, Python"),
    ("kv", "Builds",   "Android, React Native, Spring, Arduino"),
    ("kv", "Learning", "Next.js, TypeScript, Docker, ROS"),
    ("kv", "Ventures", "Founded Psquare Online & Afferex"),
    ("kv", "Leads",    "Director, Tech Club · mentored 50+"),
    ("gap",),
    ("head", "Highlights"),
    ("item", "1st · Robotics, IIT Hyderabad (national)"),
    ("item", "Offline Bluetooth LE SOS mesh app"),
    ("item", "1st · App Dev, Cresco Scientiam 2024"),
    ("item", "All India Inter-School Abacus winner"),
    ("item", "Certs: HarvardX CS50 · Cisco Cybersecurity"),
]

FONT = "'JetBrains Mono',Consolas,Menlo,'DejaVu Sans Mono',monospace"
FS = 12            # font size (on-profile px)
LINE = 19          # line height
KEY_W = 10         # characters reserved for the key column
CHAR_W = FS * 0.6
START = 0.35       # seconds before the first line appears
STEP = 0.11        # delay between lines
DUR = 0.35         # fade/slide duration per line


def anim(i):
    if STATIC:
        return ""
    b = START + i * STEP
    return (f'<animate attributeName="opacity" from="0" to="1" begin="{b:.2f}s" dur="{DUR}s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="-12 0" to="0 0" '
            f'begin="{b:.2f}s" dur="{DUR}s" fill="freeze"/>')


HIDE = "" if STATIC else ' opacity="0"'


def line(i, y, inner):
    return f'<g{HIDE}>{anim(i)}<text x="{PAD_X}" y="{y}" xml:space="preserve">{inner}</text></g>'


esc = html.escape
p = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{VW}" height="{VH}" viewBox="0 0 {VW} {VH}">',
    '<defs>'
    f'<linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{YELLOW}"/>'
    f'<stop offset="1" stop-color="{TEXT}"/></linearGradient>'
    f'<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">'
    f'<path d="M40 0H0V40" fill="none" stroke="{GRID}" stroke-opacity=".06"/></pattern>'
    f'<pattern id="grid5" width="200" height="200" patternUnits="userSpaceOnUse">'
    f'<path d="M200 0H0V200" fill="none" stroke="{GRID}" stroke-opacity=".1"/></pattern>'
    '</defs>',
    f'<rect width="{VW}" height="{VH}" rx="10" fill="{BG}"/>',
    f'<rect y="{BAR_PX}" width="{VW}" height="{VH-BAR_PX}" fill="url(#grid)"/>',
    f'<rect y="{BAR_PX}" width="{VW}" height="{VH-BAR_PX}" fill="url(#grid5)"/>',
    f'<rect x=".5" y=".5" width="{VW-1}" height="{VH-1}" rx="10" fill="none" stroke="{FRAME}"/>',
    f'<rect width="{VW}" height="{BAR_PX}" rx="10" fill="{BAR}"/>'
    f'<rect y="{BAR_PX-10}" width="{VW}" height="10" fill="{BAR}"/>',
    f'<line x1="0" y1="{BAR_PX}" x2="{VW}" y2="{BAR_PX}" stroke="{FRAME}"/>',
]
for k, c in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
    p.append(f'<circle cx="{20+k*20}" cy="16" r="6" fill="{c}"/>')
p.append(f'<text x="{VW/2}" y="20" text-anchor="middle" font-family="monospace" font-size="12" fill="{MUTED}">'
         f'{USER}@{HOST}: ~/neofetch</text>')
p.append(f'<text x="{VW-16}" y="20" text-anchor="end" font-family="monospace" font-size="10" '
         f'fill="{MUTED}" letter-spacing="1">SHEET 02 · SCALE 1:1</text>')

# content: laid out in on-profile units, scaled up as one group
p.append(f'<g transform="scale({SCALE:.4f})" font-family="{FONT}" font-size="{FS}">')
y = round(TITLEBAR_H + 30)
i = 0

p.append(line(i, y, f'<tspan fill="{YELLOW}">$</tspan> <tspan fill="{TEXT}">neofetch</tspan>')); i += 1
y += LINE + 6
p.append(line(i, y, f'<tspan fill="url(#g)" font-weight="bold" font-size="{FS+3}">Parth Betai</tspan>'
                    f'<tspan fill="{MUTED}">  {USER}@{HOST}</tspan>')); i += 1
y += 9
# dimension-line style rule, like the portfolio's technical drawings
rule_w = 200
p.append(f'<g{HIDE}>{anim(i)}<g stroke="{RED}" stroke-width="1">'
         f'<line x1="{PAD_X}" y1="{y}" x2="{PAD_X+rule_w}" y2="{y}"/>'
         f'<line x1="{PAD_X}" y1="{y-4}" x2="{PAD_X}" y2="{y+4}"/>'
         f'<line x1="{PAD_X+rule_w}" y1="{y-4}" x2="{PAD_X+rule_w}" y2="{y+4}"/></g></g>'); i += 1
y += LINE + 2

for r in ROWS:
    if r[0] == "gap":
        y += LINE // 2
        continue
    if r[0] == "kv":
        _, k, v = r
        inner = (f'<tspan fill="{YELLOW}" font-weight="bold">{esc(k)}</tspan>'
                 f'<tspan fill="{MUTED}">:</tspan>'
                 f'<tspan x="{PAD_X + KEY_W*CHAR_W:.1f}" fill="{TEXT}">{esc(v)}</tspan>')
    elif r[0] == "head":
        inner = f'<tspan fill="{BLUE}" font-weight="bold">{esc(r[1])}</tspan><tspan fill="{MUTED}">:</tspan>'
    else:
        inner = f'<tspan fill="{RED}">  ▸ </tspan><tspan fill="{TEXT}">{esc(r[1])}</tspan>'
    p.append(line(i, y, inner)); i += 1
    y += LINE

# blinking cursor on the last prompt
blink = "" if STATIC else ('<animate attributeName="opacity" values="1;1;0;0" '
                           'keyTimes="0;0.5;0.51;1" dur="1s" repeatCount="indefinite"/>')
cy = H - 16
p.append(f'<g{HIDE}>{anim(i)}<text x="{PAD_X}" y="{cy}"><tspan fill="{YELLOW}">$</tspan> '
         f'<tspan fill="{TEXT}">█{blink}</tspan></text>'
         f'<text x="{W-PAD_X}" y="{cy}" text-anchor="end" font-size="10" fill="{MUTED}">parthcodz.ext.io</text></g>')
i += 1

p.append('</g></svg>')

if y > cy - LINE + 4:
    print(f"WARNING: content ends at y={y}, overlapping the bottom prompt at {cy}. Remove a row.")

svg = "".join(p)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(svg)
print("Created:", os.path.abspath(OUT), len(svg), "bytes;", VW, "x", VH, "; lines animated:", i)