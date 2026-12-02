"""Builds profile.svg: ONE continuous blueprint sheet in the style of parthcodz.ext.io.

  top    : your ASCII portrait (left) + neofetch details (right)
  below  : "Commit log" contribution heatmap from data/contributions.json
  footer : stats strip + legend

Inputs : parth-ascii.original.svg   (your hand-picked portrait, recoloured here)
         data/contributions.json    (written by fetch_contributions.py)
Output : profile.svg

Run:      python scripts/render_profile_svg.py
Preview:  $env:STATIC=1; python scripts/render_profile_svg.py; Remove-Item Env:STATIC
"""
import datetime as dt, html, json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PORTRAIT = os.path.join(ROOT, "parth-ascii.original.svg")
DATA = os.path.join(ROOT, "data", "contributions.json")
OUT = os.path.join(ROOT, "profile.svg")
STATIC = bool(os.environ.get("STATIC"))

# ---------------------------------------------------------------- your details
# Edit these lines and re-run. Keep them short: about 45 characters per value.
NAME, HANDLE = "Parth Betai", "parth@github"
ROWS = [
    ("Role",      "Software Dev & Robotics Engineer"),
    ("Base",      "Kolkata → Jaipur"),
    ("Study",     "B.Tech CSE · Manipal University Jaipur"),
    ("Langs",     "Java, Kotlin, C++, Python"),
    ("Stack",     "Android, React Native, Spring, Arduino"),
    ("Learning",  "Next.js, TypeScript, Docker & more..."),
    ("Ventures",  "Founded a couple of small ventures"),
    ("Leads",     "Tech clubs & student communities"),
    ("Interests", "AI, Cybersecurity, Robotics"),
]
NOW_TITLE = "Now"
NOW = [
    "Building Android apps & web projects",
    "Tinkering with robots & embedded systems",
    "Open to internships, freelance & collabs",
]

# ---------------------------------------------------------------- palette
BG, BAR, FRAME, GRID = "#0e1332", "#131a4a", "#3a4170", "#e2ebff"
MUTED, TEXT, YELLOW, BLUE, RED = "#8f97c4", "#efe7d6", "#f6c400", "#b3c3ea", "#e0563f"
LEVELS = ["#1a2256", "#4b4a3a", "#867321", "#c39a0e", YELLOW]
FONT = "'JetBrains Mono',Consolas,Menlo,'DejaVu Sans Mono',monospace"

# ---------------------------------------------------------------- layout
W, H = 860, 768
TB = 30                       # title bar height
PX = 20                       # side padding
esc = html.escape
p = []


def fade_smil(begin):
    """fade + slide in (SMIL) used for the neofetch lines"""
    if STATIC:
        return ""
    return (f'<animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" dur=".35s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="-10 0" to="0 0" '
            f'begin="{begin:.2f}s" dur=".35s" fill="freeze"/>')


HIDE = "" if STATIC else ' opacity="0"'


def css_fade(delay):
    return "" if STATIC else f' class="f" style="animation-delay:{delay:.2f}s"'


def dim_line(x1, x2, y, label=None, delay=0.0):
    """red technical-drawing dimension line with end ticks and an optional centred label"""
    s = (f'<g{css_fade(delay)}><g stroke="{RED}" stroke-width="1">'
         f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}"/>'
         f'<line x1="{x1}" y1="{y-4}" x2="{x1}" y2="{y+4}"/><line x1="{x2}" y1="{y-4}" x2="{x2}" y2="{y+4}"/></g>')
    if label:
        lw = len(label) * (9.5 * 0.62 + 1.2) + 24
        cx = (x1 + x2) / 2
        s += (f'<rect x="{cx-lw/2:.1f}" y="{y-7}" width="{lw:.1f}" height="14" fill="{BG}"/>'
              f'<text x="{cx}" y="{y+3.5}" text-anchor="middle" font-size="9.5" fill="{RED}" '
              f'letter-spacing="1.2">{esc(label)}</text>')
    return s + '</g>'


# ================================================================ sheet + chrome
p.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="{FONT}">')
p.append('<defs>'
         f'<pattern id="bp1" width="20" height="20" patternUnits="userSpaceOnUse">'
         f'<path d="M20 0H0V20" fill="none" stroke="{GRID}" stroke-opacity=".05"/></pattern>'
         f'<pattern id="bp5" width="100" height="100" patternUnits="userSpaceOnUse">'
         f'<path d="M100 0H0V100" fill="none" stroke="{GRID}" stroke-opacity=".09"/></pattern>'
         f'<linearGradient id="nameg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{YELLOW}"/>'
         f'<stop offset="1" stop-color="{TEXT}"/></linearGradient>'
         f'<linearGradient id="pg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{TEXT}"/>'
         f'<stop offset="1" stop-color="{BLUE}"/></linearGradient>'
         '</defs>')
if not STATIC:
    p.append('<style>'
             '.f{opacity:0;animation:fade .6s ease-out forwards}@keyframes fade{to{opacity:1}}'
             '.c{opacity:0;transform-box:fill-box;transform-origin:center;'
             'animation:drop .45s cubic-bezier(.2,.8,.2,1) forwards}'
             '@keyframes drop{from{opacity:0;transform:translateY(-8px) scale(.6)}to{opacity:1;transform:none}}'
             '</style>')
p.append(f'<rect width="{W}" height="{H}" rx="10" fill="{BG}"/>')
p.append(f'<rect y="{TB}" width="{W}" height="{H-TB}" fill="url(#bp1)"/>'
         f'<rect y="{TB}" width="{W}" height="{H-TB}" fill="url(#bp5)"/>')
p.append(f'<rect width="{W}" height="{TB}" rx="10" fill="{BAR}"/><rect y="{TB-10}" width="{W}" height="10" fill="{BAR}"/>'
         f'<line x1="0" y1="{TB}" x2="{W}" y2="{TB}" stroke="{FRAME}"/>')
p.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="10" fill="none" stroke="{FRAME}"/>')
for k, c in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
    p.append(f'<circle cx="{18+k*18}" cy="15" r="5.5" fill="{c}"/>')
p.append(f'<text x="{W/2}" y="19" text-anchor="middle" font-size="11" fill="{MUTED}">parth@github: ~</text>')
p.append(f'<text x="{W-14}" y="19" text-anchor="end" font-size="9" fill="{MUTED}" letter-spacing="1">'
         f'SHEET 01 · SCALE 1:1</text>')

# ================================================================ portrait (left)
src = open(PORTRAIT, encoding="utf-8").read()
art = re.search(r'<g font-family="[^"]*" font-size="[^"]*" fill="url\(#g\)" xml:space="preserve">.*?</g>',
                src, re.S).group(0)
art = art.replace('fill="url(#g)"', 'fill="url(#pg)"')
if STATIC:
    art = re.sub(r'<animate [^>]*/>', '', art).replace(' opacity="0"', '')
AX, AY, AW = PX, TB + 16, 330                 # where the portrait sits
VB = (20, 44, 683, 760)                       # art area inside the original 723x852 file
AH = AW * VB[3] / VB[2]
p.append(f'<svg x="{AX}" y="{AY}" width="{AW}" height="{AH:.1f}" viewBox="{" ".join(map(str, VB))}">{art}</svg>')
# crop marks + figure label, like a technical drawing
m = 10
for (cx, cy, dx, dy) in [(AX, AY, 1, 1), (AX+AW, AY, -1, 1), (AX, AY+AH, 1, -1), (AX+AW, AY+AH, -1, -1)]:
    p.append(f'<path d="M{cx} {cy+dy*m}V{cy}H{cx+dx*m}" fill="none" stroke="{BLUE}" stroke-opacity=".5"/>')
p.append(f'<text x="{AX}" y="{AY+AH+15:.1f}" font-size="9" fill="{MUTED}" letter-spacing="1.2">'
         f'FIG. 1 — PORTRAIT · ASCII</text>')

# ================================================================ neofetch (right)
RX = 378
KEY_COL = RX + 90
FS, LINE = 12.5, 19.5
i = 0
step, t0 = 0.1, 0.4


def line(y, inner, size=FS):
    global i
    s = f'<g{HIDE}>{fade_smil(t0 + i*step)}<text x="{RX}" y="{y}" font-size="{size}" xml:space="preserve">{inner}</text></g>'
    i += 1
    return s


y = TB + 34
p.append(line(y, f'<tspan fill="{YELLOW}">$</tspan><tspan fill="{TEXT}"> neofetch</tspan>'))
y += 32
p.append(line(y, f'<tspan fill="url(#nameg)" font-weight="bold" font-size="22">{esc(NAME)}</tspan>'
                 f'<tspan fill="{MUTED}" font-size="11">   {esc(HANDLE)}</tspan>'))
y += 12
p.append(f'<g{HIDE}>{fade_smil(t0 + i*step)}{dim_line(RX, RX+320, y)}</g>'); i += 1
y += 26
for k, v in ROWS:
    p.append(line(y, f'<tspan fill="{YELLOW}" font-weight="bold">{esc(k)}</tspan><tspan fill="{MUTED}">:</tspan>'
                     f'<tspan x="{KEY_COL}" fill="{TEXT}">{esc(v)}</tspan>'))
    y += LINE
y += 10
p.append(line(y, f'<tspan fill="{BLUE}" font-weight="bold">{esc(NOW_TITLE)}</tspan><tspan fill="{MUTED}">:</tspan>'))
y += LINE
for t in NOW:
    p.append(line(y, f'<tspan fill="{RED}">  ▸ </tspan><tspan fill="{TEXT}">{esc(t)}</tspan>'))
    y += LINE
y += 4
blocks = ["#484f58", RED, "#7ee787", YELLOW, "#58a6ff", "#d2a8ff", "#76e3ea", TEXT]
p.append(f'<g{HIDE}>{fade_smil(t0 + i*step)}' +
         "".join(f'<rect x="{RX + k*24}" y="{y}" width="20" height="11" rx="2" fill="{c}"/>' for k, c in enumerate(blocks)) +
         '</g>'); i += 1
top_bottom = max(AY + AH + 15, y + 11)

# ================================================================ commit log (below)
data = json.load(open(DATA, encoding="utf-8"))
days = data["days"]
first = dt.date.fromisoformat(days[0]["date"])
start = first - dt.timedelta(days=(first.weekday() + 1) % 7)


def pos(ds):
    off = (dt.date.fromisoformat(ds) - start).days
    return off // 7, off % 7


weeks = pos(days[-1]["date"])[0] + 1
HD = 2.0   # heatmap starts after the top half has drawn

y = top_bottom + 26
p.append(dim_line(PX, W - PX, y, "SECTION A–A · COMMIT LOG", HD - 0.3))
y += 30
d_from = dt.date.fromisoformat(data["range"]["from"]).strftime("%b %Y").upper()
d_to = dt.date.fromisoformat(data["range"]["to"]).strftime("%b %Y").upper()
p.append(f'<g{css_fade(HD-0.2)}>'
         f'<text x="{PX}" y="{y}" font-size="12" xml:space="preserve"><tspan fill="{YELLOW}">$</tspan>'
         f'<tspan fill="{TEXT}"> git log --author=parth --since="1 year"</tspan></text>'
         f'<text x="{W-PX}" y="{y}" text-anchor="end" font-size="11" fill="{MUTED}">'
         f'<tspan fill="{YELLOW}" font-weight="bold" font-size="18">{data["total"]}</tspan> contributions</text></g>')
y += 20
p.append(f'<text{css_fade(HD-0.1)} x="{PX}" y="{y}" font-size="9.5" fill="{MUTED}" letter-spacing="1.5">'
         f'CONTRIBUTION ACTIVITY · {d_from} – {d_to} · 1 SQUARE = 1 DAY</text>')

GAP = 3
GX = PX + 30
GY = y + 24
STEP = (W - PX - GX + GAP) / weeks
CELL = round(STEP - GAP, 2)
grid_w = weeks * STEP - GAP

seen = set()
for w in range(weeks):
    wk = start + dt.timedelta(days=w * 7)
    key = (wk + dt.timedelta(days=6)).strftime("%Y-%m")
    if (w == 0 or any((wk + dt.timedelta(days=k)).day == 1 for k in range(7))) and key not in seen and w < weeks - 2:
        seen.add(key)
        p.append(f'<text{css_fade(HD)} x="{GX + w*STEP:.1f}" y="{GY-7}" font-size="9" fill="{MUTED}">'
                 f'{(wk + dt.timedelta(days=6)).strftime("%b")}</text>')
for r, nm in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
    p.append(f'<text{css_fade(HD)} x="{PX}" y="{GY + r*STEP + 9:.1f}" font-size="9" fill="{MUTED}">{nm}</text>')

for d in days:
    w, r = pos(d["date"])
    lvl = max(0, min(4, d["level"]))
    stroke = f' stroke="{FRAME}" stroke-width=".6"' if lvl == 0 else ""
    cls = "" if STATIC else f' class="c" style="animation-delay:{HD + w*0.02 + r*0.045:.3f}s"'
    tip = f'{d["count"]} contribution{"s" if d["count"] != 1 else ""} on {d["date"]}'
    p.append(f'<rect{cls} x="{GX + w*STEP:.2f}" y="{GY + r*STEP:.2f}" width="{CELL}" height="{CELL}" rx="2.5" '
             f'fill="{LEVELS[lvl]}"{stroke}><title>{tip}</title></rect>')

road = round(GY + 7 * STEP + 12, 1)
end_x = GX + (weeks - 1) * STEP + CELL / 2
p.append(f'<g{css_fade(HD)}><line x1="{GX}" y1="{road}" x2="{GX+grid_w:.1f}" y2="{road}" stroke="{BLUE}" '
         f'stroke-opacity=".35" stroke-dasharray="6 5"/>'
         f'<text x="{GX}" y="{road+13}" font-size="9" fill="{MUTED}">{days[0]["date"]}</text>'
         f'<text x="{GX+grid_w:.1f}" y="{road+13}" text-anchor="end" font-size="9" fill="{YELLOW}">today ●</text></g>')
taxi = (f'<rect x="-11" y="-7" width="22" height="6" rx="2" fill="{YELLOW}"/>'
        f'<rect x="-6" y="-11" width="11" height="5" rx="1.5" fill="{YELLOW}"/>'
        f'<rect x="-4.5" y="-10" width="3.5" height="3" fill="{BG}"/><rect x="0" y="-10" width="3.5" height="3" fill="{BG}"/>'
        f'<circle cx="-6" cy="-1" r="2.2" fill="{TEXT}" stroke="{BG}"/><circle cx="6" cy="-1" r="2.2" fill="{TEXT}" stroke="{BG}"/>')
if STATIC:
    p.append(f'<g transform="translate({end_x:.1f},{road-1})">{taxi}</g>')
else:
    p.append(f'<g transform="translate({GX},{road-1})"><g>{taxi}'
             f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{end_x-GX:.1f} 0" '
             f'begin="{HD}s" dur="2.2s" calcMode="spline" keySplines=".4 0 .2 1" keyTimes="0;1" fill="freeze"/></g></g>')

# stats strip
best = data["best_day"]
best_txt = f'{best["count"]} · {dt.date.fromisoformat(best["date"]).strftime("%d %b")}' if best["count"] else "—"
cols = [("TOTAL", str(data["total"])), ("ACTIVE DAYS", str(data["active_days"])),
        ("LONGEST STREAK", f'{data["longest_streak"]}d'), ("CURRENT STREAK", f'{data["current_streak"]}d'),
        ("BEST DAY", best_txt), ("AS OF", data["fetched_at"][:10])]
by, bh = road + 26, 36
cw = (W - 2 * PX) / len(cols)
p.append(f'<g{css_fade(HD+2.0)}><rect x="{PX}" y="{by}" width="{W-2*PX}" height="{bh}" fill="none" stroke="{FRAME}"/>')
for k, (lab, val) in enumerate(cols):
    x = PX + k * cw
    if k:
        p.append(f'<line x1="{x:.1f}" y1="{by}" x2="{x:.1f}" y2="{by+bh}" stroke="{FRAME}"/>')
    p.append(f'<text x="{x+10:.1f}" y="{by+14}" font-size="8" fill="{MUTED}" letter-spacing="1.2">{lab}</text>'
             f'<text x="{x+10:.1f}" y="{by+29}" font-size="12" font-weight="bold" fill="{TEXT}">{val}</text>')
p.append('</g>')

ly = by + bh + 16
lx = round(W - PX - 5 * STEP - 30, 1)
p.append(f'<g{css_fade(HD+2.0)}><text x="{PX}" y="{ly+8}" font-size="9" fill="{MUTED}">'
         f'source: github.com/{data["username"]} · refreshed daily by GitHub Actions</text>'
         f'<text x="{lx-6}" y="{ly+8}" text-anchor="end" font-size="9" fill="{MUTED}">Less</text>')
for k, c in enumerate(LEVELS):
    s = f' stroke="{FRAME}" stroke-width=".6"' if k == 0 else ""
    p.append(f'<rect x="{lx + k*STEP:.1f}" y="{ly}" width="{CELL}" height="{CELL}" rx="2.5" fill="{c}"{s}/>')
p.append(f'<text x="{lx + 5*STEP + 2:.1f}" y="{ly+8}" font-size="9" fill="{MUTED}">More</text></g>')

p.append('</svg>')

if ly + CELL > H - 8:
    print(f"WARNING: content reaches y={ly+CELL:.0f} but the sheet is {H} tall. Increase H.")
svg = "".join(p)
open(OUT, "w", encoding="utf-8").write(svg)
print("Created:", os.path.abspath(OUT), len(svg), "bytes;", W, "x", H, f"; content ends at y={ly+CELL:.0f}")
