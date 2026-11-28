"""Build the header banner SVG for the profile README.

Usage: <python with fonttools> scripts/make_header.py <font.otf> assets/header.svg
One flat colour on a dark background. The name is converted to vector
paths, so it looks the same whatever fonts a visitor has installed.
"""
import sys

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONT, OUT = sys.argv[1], sys.argv[2]

NAME = "Kundan Bandaru"
ROLES = ["Software Engineer", "Full-stack, backend-heavy", "APIs, multi-tenancy, data pipelines"]
W, H = 1200, 320
BG = "#0D1117"
INK = "#C9D7E0"  # the one colour; everything else is this at lower opacity
LEFT = 64

font = TTFont(FONT)
gs = font.getGlyphSet()
cmap = font.getBestCmap()

pen = SVGPathPen(gs)
bounds = BoundsPen(gs)
x = 0
for ch in NAME:
    g = gs[cmap[ord(ch)]]
    g.draw(TransformPen(pen, (1, 0, 0, -1, x, 0)))
    g.draw(TransformPen(bounds, (1, 0, 0, -1, x, 0)))
    x += g.width
xmin, ymin, xmax, ymax = bounds.bounds

CAP = 64  # rendered height of the capitals, px
scale = CAP / font["OS/2"].sCapHeight
baseline = 160
tx = LEFT - xmin * scale
place = f"translate({tx:.2f} {baseline}) scale({scale:.5f})"

n = len(ROLES)
step = 100 / n
role_css = "".join(f".r{i}{{animation-delay:{i * 3}s}}" for i in range(n))
role_text = "".join(
    f'<text class="role r{i}" x="{LEFT}" y="216">{r}</text>' for i, r in enumerate(ROLES)
)

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Kundan Bandaru, Software Engineer">
<style>
  .mono {{ font-family: 'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; fill: {INK}; }}
  .small {{ font-size: 13px; letter-spacing: 1.5px; opacity: .55; }}
  .role {{ font-family: 'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
          font-size: 22px; fill: {INK}; opacity: 0; animation: cycle {n * 3}s infinite; }}
  @keyframes cycle {{ 0% {{opacity:0}} 3% {{opacity:.8}} {step - 3:.0f}% {{opacity:.8}} {step:.0f}% {{opacity:0}} 100% {{opacity:0}} }}
  {role_css}
  .name {{ animation: in .9s ease-out both; }}
  @keyframes in {{ from {{ opacity: 0 }} to {{ opacity: 1 }} }}
</style>
<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="15.5" fill="none" stroke="{INK}" stroke-opacity=".14"/>

<text class="mono small" x="{LEFT}" y="56">github.com/Kundanbandaru</text>
<text class="mono small" x="{W-LEFT}" y="56" text-anchor="end">open to new roles</text>

<path class="name" d="{pen.getCommands()}" transform="{place}" fill="{INK}"/>

{role_text}

<line x1="{LEFT}" y1="268" x2="{W-LEFT}" y2="268" stroke="{INK}" stroke-opacity=".14"/>
<text class="mono small" x="{LEFT}" y="294">Java · Spring Boot · React · Python · PostgreSQL · Azure</text>
<text class="mono small" x="{W-LEFT}" y="294" text-anchor="end">kundanbandaru.online</text>
</svg>
"""

with open(OUT, "w") as f:
    f.write(svg)
print(f"wrote {OUT}: {len(svg)//1024} KB")
