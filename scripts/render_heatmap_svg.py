"""Draws contrib-heatmap.svg from data/contributions.json in the parthcodz.ext.io blueprint style.

Run:      python scripts/render_heatmap_svg.py
Preview:  $env:STATIC=1; python scripts/render_heatmap_svg.py; Remove-Item Env:STATIC
"""
import datetime as dt, json, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "data", "contributions.json")
OUT = os.path.join(ROOT, "contrib-heatmap.svg")
STATIC = bool(os.environ.get("STATIC"))

# ---- Size: shown at width 860 in the README; same scale as the portrait and card ----
SCALE = 723 / 370
W, H = 860, 332
VW, VH = round(W * SCALE), round(H * SCALE)
BAR_PX = 32
TITLEBAR_H = BAR_PX / SCALE
PAD_X = 20

# ---- Blueprint palette (same as info-card.svg) ----
BG, BAR, FRAME, GRID = "#0e1332", "#131a4a", "#3a4170", "#e2ebff"
MUTED, TEXT, YELLOW, BLUE, RED = "#8f97c4", "#efe7d6", "#f6c400", "#b3c3ea", "#e0563f"
# level 0 = empty paper square, 1-4 = taxi yellow getting stronger
LEVELS = ["#1a2256", "#4b4a3a", "#867321", "#c39a0e", YELLOW]

FONT = "'JetBrains Mono',Consolas,Menlo,'DejaVu Sans Mono',monospace"
GAP = 3

data = json.load(open(SRC, encoding="utf-8"))
days = data["days"]
first = dt.date.fromisoformat(days[0]["date"])
start = first - dt.timedelta(days=(first.weekday() + 1) % 7)   # back to Sunday


def pos(date_str):
    d = dt.date.fromisoformat(date_str)
    off = (d - start).days
    return off // 7, off % 7          # (week column, weekday row: Sun=0)


weeks = pos(days[-1]["date"])[0] + 1
GRID_X = PAD_X + 30
GRID_Y = 112
STEP = (W - PAD_X - GRID_X + GAP) / weeks      # stretch the grid to the full width
CELL = round(STEP - GAP, 2)
grid_w = weeks * STEP - GAP

p = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{VW}" height="{VH}" viewBox="0 0 {VW} {VH}">',
    '<defs>'
    f'<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">'
    f'<path d="M40 0H0V40" fill="none" stroke="{GRID}" stroke-opacity=".06"/></pattern>'
    f'<pattern id="grid5" width="200" height="200" patternUnits="userSpaceOnUse">'
    f'<path d="M200 0H0V200" fill="none" stroke="{GRID}" stroke-opacity=".1"/></pattern>'
    '</defs>',
]
if not STATIC:
    # CSS keyframes: cells drop in along a diagonal, once (no loop)
    p.append('<style>'
             '.c{opacity:0;transform-box:fill-box;transform-origin:center;'
             'animation:drop .45s cubic-bezier(.2,.8,.2,1) forwards}'
             '@keyframes drop{from{opacity:0;transform:translateY(-8px) scale(.6)}'
             'to{opacity:1;transform:none}}'
             '.f{opacity:0;animation:fade .6s ease-out forwards}'
             '@keyframes fade{to{opacity:1}}'
             '</style>')

p += [
    f'<rect width="{VW}" height="{VH}" rx="10" fill="{BG}"/>',
    f'<rect y="{BAR_PX}" width="{VW}" height="{VH-BAR_PX}" fill="url(#grid)"/>',
    f'<rect y="{BAR_PX}" width="{VW}" height="{VH-BAR_PX}" fill="url(#grid5)"/>',
    f'<rect x=".5" y=".5" width="{VW-1}" height="{VH-1}" rx="10" fill="none" stroke="{FRAME}"/>',
    f'<rect width="{VW}" height="{BAR_PX}" rx="10" fill="{BAR}"/><rect y="{BAR_PX-10}" width="{VW}" height="10" fill="{BAR}"/>',
    f'<line x1="0" y1="{BAR_PX}" x2="{VW}" y2="{BAR_PX}" stroke="{FRAME}"/>',
]
for k, c in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
    p.append(f'<circle cx="{20+k*20}" cy="16" r="6" fill="{c}"/>')
p.append(f'<text x="{VW/2}" y="20" text-anchor="middle" font-family="monospace" font-size="12" fill="{MUTED}">'
         f'parth@github: ~/commit-log</text>')
p.append(f'<text x="{VW-16}" y="20" text-anchor="end" font-family="monospace" font-size="10" '
         f'fill="{MUTED}" letter-spacing="1">SHEET 03 · 1 SQUARE = 1 DAY</text>')

p.append(f'<g transform="scale({SCALE:.4f})" font-family="{FONT}">')


def fade(delay):
    return "" if STATIC else f' class="f" style="animation-delay:{delay:.2f}s"'


# header
d_from = dt.date.fromisoformat(data["range"]["from"]).strftime("%b %Y").upper()
d_to = dt.date.fromisoformat(data["range"]["to"]).strftime("%b %Y").upper()
p.append(f'<g{fade(0.1)}><text x="{PAD_X}" y="{round(TITLEBAR_H+26)}" font-size="12" xml:space="preserve">'
         f'<tspan fill="{YELLOW}">$</tspan><tspan fill="{TEXT}"> git log --author=parth --since="1 year"</tspan></text></g>')
p.append(f'<g{fade(0.3)}><text x="{PAD_X}" y="70" font-size="17" font-weight="bold" fill="{TEXT}">Commit log</text>'
         f'<text x="{PAD_X+118}" y="70" font-size="10" fill="{MUTED}" letter-spacing="1.5">'
         f'CONTRIBUTION ACTIVITY · {d_from} – {d_to}</text>'
         f'<text x="{W-PAD_X}" y="70" text-anchor="end" font-size="12" fill="{MUTED}">'
         f'<tspan fill="{YELLOW}" font-weight="bold" font-size="17">{data["total"]}</tspan> contributions</text></g>')
# red dimension line spanning the grid width, like the portfolio drawings
y_dim = 84
p.append(f'<g{fade(0.4)} stroke="{RED}"><line x1="{GRID_X}" y1="{y_dim}" x2="{GRID_X+grid_w}" y2="{y_dim}"/>'
         f'<line x1="{GRID_X}" y1="{y_dim-4}" x2="{GRID_X}" y2="{y_dim+4}"/>'
         f'<line x1="{GRID_X+grid_w}" y1="{y_dim-4}" x2="{GRID_X+grid_w}" y2="{y_dim+4}"/></g>')
p.append(f'<g{fade(0.4)}><rect x="{GRID_X+grid_w/2-34}" y="{y_dim-6}" width="68" height="12" fill="{BG}"/>'
         f'<text x="{GRID_X+grid_w/2}" y="{y_dim+3.5}" text-anchor="middle" font-size="9" fill="{RED}">{weeks} WEEKS</text></g>')

# month + weekday labels
seen = set()
for w in range(weeks):
    d = start + dt.timedelta(days=w * 7)
    key = (d + dt.timedelta(days=6)).strftime("%Y-%m")
    first_of_month = any((d + dt.timedelta(days=k)).day == 1 for k in range(7))
    if (first_of_month or w == 0) and key not in seen and w < weeks - 2:
        seen.add(key)
        label = (d + dt.timedelta(days=6)).strftime("%b")
        p.append(f'<text{fade(0.5)} x="{GRID_X + w*STEP:.1f}" y="{GRID_Y-7}" font-size="9" fill="{MUTED}">{label}</text>')
for row, name in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
    p.append(f'<text{fade(0.5)} x="{PAD_X}" y="{GRID_Y + row*STEP + 9:.1f}" font-size="9" fill="{MUTED}">{name}</text>')

# cells
for d in days:
    w, r = pos(d["date"])
    x, y = round(GRID_X + w * STEP, 2), round(GRID_Y + r * STEP, 2)
    lvl = max(0, min(4, d["level"]))
    stroke = f' stroke="{FRAME}" stroke-width=".6"' if lvl == 0 else ""
    cls = "" if STATIC else f' class="c" style="animation-delay:{0.6 + w*0.022 + r*0.05:.3f}s"'
    tip = f'{d["count"]} contribution{"s" if d["count"] != 1 else ""} on {d["date"]}'
    p.append(f'<rect{cls} x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" fill="{LEVELS[lvl]}"{stroke}>'
             f'<title>{tip}</title></rect>')

# road + taxi driving to "today"
road_y = round(GRID_Y + 7 * STEP + 12, 1)
end_x = GRID_X + (weeks - 1) * STEP
p.append(f'<g{fade(0.6)}><line x1="{GRID_X}" y1="{road_y}" x2="{GRID_X+grid_w}" y2="{road_y}" '
         f'stroke="{BLUE}" stroke-opacity=".35" stroke-dasharray="6 5"/>'
         f'<text x="{GRID_X}" y="{road_y+13}" font-size="9" fill="{MUTED}">{days[0]["date"]}</text>'
         f'<text x="{GRID_X+grid_w}" y="{road_y+13}" text-anchor="end" font-size="9" fill="{YELLOW}">today ●</text></g>')
taxi = (f'<rect x="-11" y="-7" width="22" height="6" rx="2" fill="{YELLOW}"/>'
        f'<rect x="-6" y="-11" width="11" height="5" rx="1.5" fill="{YELLOW}"/>'
        f'<rect x="-4.5" y="-10" width="3.5" height="3" fill="{BG}"/><rect x="0" y="-10" width="3.5" height="3" fill="{BG}"/>'
        f'<circle cx="-6" cy="-1" r="2.2" fill="{TEXT}" stroke="{BG}"/><circle cx="6" cy="-1" r="2.2" fill="{TEXT}" stroke="{BG}"/>')
if STATIC:
    p.append(f'<g transform="translate({end_x+CELL/2},{road_y-1})">{taxi}</g>')
else:
    p.append(f'<g transform="translate({GRID_X},{road_y-1})"><g>{taxi}'
             f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{end_x+CELL/2-GRID_X} 0" '
             f'begin="0.6s" dur="2.2s" calcMode="spline" keySplines=".4 0 .2 1" keyTimes="0;1" fill="freeze"/></g></g>')

# stats footer, like the portfolio's SOURCE / SCALE / AS OF boxes
best = data["best_day"]
best_txt = f'{best["count"]} · {dt.date.fromisoformat(best["date"]).strftime("%d %b")}' if best["count"] else "—"
fetched = data["fetched_at"][:10]
cols = [("TOTAL", str(data["total"])), ("ACTIVE DAYS", str(data["active_days"])),
        ("LONGEST STREAK", f'{data["longest_streak"]}d'), ("CURRENT STREAK", f'{data["current_streak"]}d'),
        ("BEST DAY", best_txt), ("AS OF", fetched)]
box_y = road_y + 26
box_h = 36
col_w = (W - 2 * PAD_X) / len(cols)
p.append(f'<g{fade(2.6)}>')
p.append(f'<rect x="{PAD_X}" y="{box_y}" width="{W-2*PAD_X}" height="{box_h}" fill="none" stroke="{FRAME}"/>')
for k, (label, val) in enumerate(cols):
    x = PAD_X + k * col_w
    if k:
        p.append(f'<line x1="{x}" y1="{box_y}" x2="{x}" y2="{box_y+box_h}" stroke="{FRAME}"/>')
    p.append(f'<text x="{x+10}" y="{box_y+14}" font-size="8" fill="{MUTED}" letter-spacing="1.2">{label}</text>'
             f'<text x="{x+10}" y="{box_y+29}" font-size="12" font-weight="bold" fill="{TEXT}">{val}</text>')
p.append('</g>')

# legend
ly = box_y + box_h + 16
lx = round(W - PAD_X - 5 * STEP - 30, 1)
p.append(f'<g{fade(2.6)}><text x="{PAD_X}" y="{ly+8}" font-size="9" fill="{MUTED}">'
         f'source: github.com/{data["username"]} · refreshed daily by GitHub Actions</text>'
         f'<text x="{lx-6}" y="{ly+8}" text-anchor="end" font-size="9" fill="{MUTED}">Less</text>')
for k, c in enumerate(LEVELS):
    s = f' stroke="{FRAME}" stroke-width=".6"' if k == 0 else ""
    p.append(f'<rect x="{lx + k*STEP:.1f}" y="{ly:.1f}" width="{CELL}" height="{CELL}" rx="2.5" fill="{c}"{s}/>')
p.append(f'<text x="{lx + 5*STEP + 2:.1f}" y="{ly+8}" font-size="9" fill="{MUTED}">More</text></g>')

p.append('</g></svg>')

if ly + CELL > H - 6:
    print(f"WARNING: content reaches y={ly+CELL}, canvas height is {H}.")

svg = "".join(p)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(svg)
print("Created:", os.path.abspath(OUT), len(svg), "bytes;", VW, "x", VH, ";", weeks, "weeks")
