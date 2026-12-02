"""Builds the three clickable link tiles that sit under profile.svg:

  assets/link-portfolio.svg   (thumbnail of parthcodz.ext.io)
  assets/link-linkedin.svg    (LinkedIn logo)
  assets/link-email.svg       (envelope)

They use the same blueprint style, laid out like the title block of a drawing.
Run once (they don't change daily):  python scripts/make_link_cards.py
"""
import base64, html, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(ROOT, "assets")
THUMB = os.path.join(ASSETS, "portfolio-thumb.jpg")

BG, BAR, FRAME, GRID = "#0e1332", "#131a4a", "#3a4170", "#e2ebff"
MUTED, TEXT, YELLOW, BLUE, RED = "#8f97c4", "#efe7d6", "#f6c400", "#b3c3ea", "#e0563f"
FONT = "'JetBrains Mono',Consolas,Menlo,'DejaVu Sans Mono',monospace"
W, H = 287, 96
IX, IY, IW, IH = 14, 14, 104, 68          # icon / thumbnail box

CARDS = [
    ("link-portfolio.svg", "DWG 02 · PORTFOLIO", "Portfolio", "parthcodz.ext.io", "thumb"),
    ("link-linkedin.svg",  "DWG 03 · NETWORK",   "LinkedIn",  "/in/codewithparth", "linkedin"),
    ("link-email.svg",     "DWG 04 · CONTACT",   "Email",     "Say hello",         "mail"),
]


def icon(kind):
    cx, cy = IX + IW / 2, IY + IH / 2
    if kind == "thumb":
        b64 = base64.b64encode(open(THUMB, "rb").read()).decode()
        return (f'<clipPath id="tc"><rect x="{IX}" y="{IY}" width="{IW}" height="{IH}" rx="4"/></clipPath>'
                f'<image href="data:image/jpeg;base64,{b64}" x="{IX}" y="{IY}" width="{IW}" height="{IH}" '
                f'preserveAspectRatio="xMidYMid slice" clip-path="url(#tc)"/>'
                f'<rect x="{IX}" y="{IY}" width="{IW}" height="{IH}" rx="4" fill="none" stroke="{BLUE}" stroke-opacity=".6"/>')
    box = (f'<rect x="{IX}" y="{IY}" width="{IW}" height="{IH}" rx="4" fill="{BAR}" stroke="{FRAME}"/>')
    if kind == "linkedin":
        s = 40
        return box + (f'<rect x="{cx-s/2}" y="{cy-s/2}" width="{s}" height="{s}" rx="7" fill="#0a66c2"/>'
                      f'<rect x="{cx-12}" y="{cy-3}" width="6" height="16" fill="#fff"/>'
                      f'<circle cx="{cx-9}" cy="{cy-9}" r="3.6" fill="#fff"/>'
                      f'<path d="M{cx-2} {cy-3}h5.6v2.4c.9-1.6 2.6-2.8 5.2-2.8 4.3 0 5.2 2.8 5.2 6.4V{cy+13}h-6v-8.4'
                      f'c0-2-.3-3.6-2.4-3.6s-2.6 1.6-2.6 3.6V{cy+13}H{cx-2}z" fill="#fff"/>')
    # mail
    w, h = 46, 32
    x0, y0 = cx - w / 2, cy - h / 2
    return box + (f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="3" fill="none" stroke="{YELLOW}" stroke-width="2"/>'
                  f'<path d="M{x0+2} {y0+3}L{cx} {cy+3}L{x0+w-2} {y0+3}" fill="none" stroke="{YELLOW}" stroke-width="2" '
                  f'stroke-linejoin="round"/>')


os.makedirs(ASSETS, exist_ok=True)
for fname, tag, title, sub, kind in CARDS:
    tx = IX + IW + 16
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">'
           f'<defs><pattern id="g1" width="20" height="20" patternUnits="userSpaceOnUse">'
           f'<path d="M20 0H0V20" fill="none" stroke="{GRID}" stroke-opacity=".05"/></pattern></defs>'
           f'<rect width="{W}" height="{H}" rx="8" fill="{BG}"/><rect width="{W}" height="{H}" rx="8" fill="url(#g1)"/>'
           f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="8" fill="none" stroke="{FRAME}"/>'
           f'{icon(kind)}'
           f'<text x="{tx}" y="30" font-size="8" fill="{MUTED}" letter-spacing="1.2">{html.escape(tag)}</text>'
           f'<text x="{tx}" y="52" font-size="16" font-weight="bold" fill="{TEXT}">{html.escape(title)}</text>'
           f'<text x="{tx}" y="69" font-size="10" fill="{BLUE}">{html.escape(sub)}</text>'
           f'<text x="{W-14}" y="{H-12}" text-anchor="end" font-size="11" fill="{YELLOW}">open ↗</text>'
           f'</svg>')
    out = os.path.join(ASSETS, fname)
    open(out, "w", encoding="utf-8").write(svg)
    print("Created:", os.path.abspath(out), len(svg), "bytes")
