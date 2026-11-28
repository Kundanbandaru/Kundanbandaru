"""Turn a photo into an animated ASCII-portrait SVG for the GitHub profile README.

Usage: python3 -I scripts/make_portrait.py <photo.jpg> assets/portrait.svg
Needs Pillow. Dark parts of the photo become dense glyphs; the light wall
behind becomes empty space, so the portrait floats on the dark card.
"""
import sys
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

SRC, OUT = sys.argv[1], sys.argv[2]
THEME = sys.argv[3] if len(sys.argv) > 3 else "light"
GAMMA = float(sys.argv[4]) if len(sys.argv) > 4 else 0.6

COLS = 104                # characters per row
CHAR_W, LINE_H = 6.6, 11  # monospace cell at font-size 11
RAMP = " .`':-~=+*cxoe%#&@$"[::-1]  # dense -> sparse (index 0 = darkest)
CROP = (20, 0, 1280, 1200)  # head, shoulders and the hand-on-chin pose

# Outline of the person in the original 1280x1280 photo; everything outside
# it (the wall and its line drawing) is blanked out.
OUTLINE = [
    (43, 1280), (36, 996), (71, 711), (156, 626), (341, 540), (400, 480),
    (363, 330), (363, 213), (412, 114), (569, 28), (740, 50), (825, 110),
    (845, 200), (848, 370), (870, 420), (896, 427), (967, 462), (1081, 560),
    (1140, 597), (1142, 645), (1124, 700), (1150, 800), (1238, 1138), (1273, 1280),
]

src = Image.open(SRC).convert("L")
mask = Image.new("L", src.size, 0)
ImageDraw.Draw(mask).polygon(OUTLINE, fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(6))

im = ImageOps.autocontrast(src, cutoff=1, mask=mask.point(lambda m: 255 if m > 128 else 0))
im = im.filter(ImageFilter.UnsharpMask(radius=3, percent=160, threshold=1))
im = im.point(lambda v: int(255 * (v / 255) ** GAMMA))
white = Image.new("L", src.size, 255)
im = Image.composite(im, white, mask).crop(CROP)

rows = round(COLS * (im.height / im.width) * (CHAR_W / LINE_H))
small = im.resize((COLS, rows), Image.LANCZOS)
px = small.load()

lines = []
for y in range(rows):
    row = []
    for x in range(COLS):
        v = px[x, y] / 255  # 0 dark .. 1 light
        # push the light wall to pure blank so only the subject shows
        v = min(1.0, max(0.0, (v - 0.02) / 0.86))
        idx = min(len(RAMP) - 1, int(v * len(RAMP)))
        row.append(RAMP[idx])
    lines.append("".join(row).rstrip())

PAL = {
    "dark":  dict(bg="#0E151C", ink=("#A5C8D6", "#D9E4E0", "#7FB3C8"), lbl="#A5C8D6"),
    "light": dict(bg="#F0F4F8", ink=("#1B2631", "#2E4A5A", "#3F4E4F"), lbl="#3F4E4F"),
}[THEME]

PAD_X, PAD_TOP, PAD_BOTTOM = 28, 46, 26
W = round(PAD_X * 2 + COLS * CHAR_W)
H = round(PAD_TOP + rows * LINE_H + PAD_BOTTOM)

text_rows = []
for i, line in enumerate(lines):
    if not line.strip():
        continue
    y = PAD_TOP + (i + 1) * LINE_H
    delay = i * 0.035
    text_rows.append(
        f'<text x="{PAD_X}" y="{y:.1f}" style="animation-delay:{delay:.2f}s">'
        f"{escape(line)}</text>"
    )

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="ASCII portrait of Kundan Bandaru">
<defs>
  <linearGradient id="ink" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{PAL['ink'][0]}"/>
    <stop offset="0.5" stop-color="{PAL['ink'][1]}"/>
    <stop offset="1" stop-color="{PAL['ink'][2]}"/>
  </linearGradient>
  <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#A5C8D6"/>
    <stop offset="1" stop-color="#3F4E4F"/>
  </linearGradient>
  <linearGradient id="scan" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#A5C8D6" stop-opacity="0"/>
    <stop offset="0.5" stop-color="#A5C8D6" stop-opacity="0.22"/>
    <stop offset="1" stop-color="#A5C8D6" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="card"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18"/></clipPath>
</defs>
<style>
  text {{ font-family: 'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
         font-size: 11px; fill: {PAL['ink'][0]}; white-space: pre; opacity: 0;
         animation: in .5s ease-out forwards; }}
  @keyframes in {{ from {{ opacity: 0 }} to {{ opacity: 1 }} }}
  .scan {{ animation: scan 5s linear infinite; }}
  @keyframes scan {{ from {{ transform: translateY(-120px) }} to {{ transform: translateY({H}px) }} }}
  .dot {{ animation: blink 1.6s ease-in-out infinite; }}
  @keyframes blink {{ 50% {{ opacity: .25 }} }}
  .lbl {{ font-family: 'JetBrains Mono',ui-monospace,monospace; font-size: 11px; fill: {PAL['lbl']}; opacity: .8; animation: none; }}
</style>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="{PAL['bg']}"/>
  <text class="lbl" x="{W/2}" y="26" text-anchor="middle" style="opacity:.8">~/kundan — portrait.ascii</text>
  {''.join(text_rows)}
</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="none" stroke="#1B2631" stroke-opacity=".15" stroke-width="1"/>
</svg>
"""

with open(OUT, "w") as f:
    f.write(svg)
print(f"wrote {OUT}: {COLS}x{rows} chars, {W}x{H}px, {len(svg)//1024} KB")
print("\n".join(lines))
