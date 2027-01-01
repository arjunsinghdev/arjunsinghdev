"""Builds fledgeboard-card.svg, the Fledgeboard card in the profile README.

    pip install fonttools brotli
    python scripts/build_card.py path/to/bricolage-grotesque.woff2

Text is drawn as outlines, because GitHub shows the SVG as an image and an image
cannot load a web font.
"""
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

W, H = 900, 330
INK, MUTED, CORAL, CREAM = "#fbf4ea", "#b5aaa0", "#ff8a5c", "#fbf4ea"
faces = {}


def face(weight):
    if weight not in faces:
        font = TTFont(sys.argv[1])
        axes = {a.axisTag: a.defaultValue for a in font["fvar"].axes} if "fvar" in font else {}
        if axes:
            axes["wght"] = weight
            font = instancer.instantiateVariableFont(font, axes)
        faces[weight] = font
    return faces[weight]


def text(s, x, y, size, color, weight=700, track=0.0, anchor="start"):
    font = face(weight)
    glyphs, cmap, k = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
    missing = [c for c in s if ord(c) not in cmap]
    if missing:
        raise SystemExit(f"font has no glyph for {missing}")
    names = [cmap[ord(c)] for c in s]
    width = sum(glyphs[n].width * k + track for n in names) - track
    if anchor == "middle":
        x -= width / 2
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        glyphs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += glyphs[n].width * k + track
    return f'<path fill="{color}" d="{pen.getCommands()}"/>'


bird = """<g transform="translate(700 104.500) scale(2.500)" stroke-linecap="round" stroke-linejoin="round">
<path d="M20 37v6.500m0 0h-3m3 0h2.500M28 37v6.500m0 0h-3m3 0h2.500" fill="none" stroke="#f5a524" stroke-width="2"/>
<g class="bob"><path fill="#c9603a" d="M9 27 3.500 22.500 10 23Z"/><ellipse fill="#ff8a5c" cx="24" cy="25" rx="14.500" ry="13.500"/>
<ellipse fill="#ffb08f" cx="27" cy="29.500" rx="8.500" ry="7.500"/><path fill="#d9714a" d="M12.500 23c5-2.500 9.500-1 11 3.500-2 4.500-7 6-11.500 3.500Z"/>
<path fill="none" stroke="#ff8a5c" stroke-width="2.600" d="M23 11.500c-.5-3 1-5 3.500-6-.5 2 0 3.500 1.500 5.500"/>
<g class="eye"><circle fill="#1a1613" cx="31" cy="20.500" r="2.400"/><circle fill="#fff" cx="31.800" cy="19.700" r=".8"/></g>
<path fill="#f5a524" d="M37.500 22.500 44 25l-6.500 2.500Z"/></g></g>"""

title = "Fledgeboard: jobs straight from the company, nothing in between. Over 300,000 open roles at 15,000 companies. Open the site."
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{title}">
<style>.bob{{animation:bob 2.6s ease-in-out infinite}}.eye{{transform-box:fill-box;transform-origin:center;animation:blink 4.6s infinite}}
@keyframes bob{{50%{{transform:translateY(1px)}}}}@keyframes blink{{0%,94%,100%{{transform:scaleY(1)}}97%{{transform:scaleY(.1)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="#131110" stroke="#2e2925"/>
<g transform="translate(40 32) scale(1.125)"><rect width="32" height="32" rx="9" fill="#c2410c"/><path d="M6.500 13c4.500.3 7.700 3 9.500 8.500 2.600-8 6.500-12.500 12-13.800" fill="none" stroke="#fff" stroke-width="3.200" stroke-linecap="round" stroke-linejoin="round"/></g>
{text("fledgeboard", 88, 58, 27, INK, 700, -.5)}
{text("Jobs straight from the company.", 40, 128, 46, INK, 800, -1.6)}
{text("Nothing in between.", 40, 178, 46, CORAL, 800, -1.6)}
{bird}
<rect x="40" y="214" width="820" height="76" rx="20" fill="{CREAM}"/>
{text("300,000+ open roles at 15,000+ companies", 66, 260, 24, "#3b332d", 600, -.3)}
<rect x="682" y="223" width="169" height="58" rx="14" fill="#c2410c"/>
{text("Find a job", 766.5, 260, 24, "#fff", 700, -.3, "middle")}
</svg>
"""
out = Path(__file__).resolve().parent.parent / "fledgeboard-card.svg"
out.write_text(svg, encoding="utf-8", newline="\n")
print(f"{out.name} {len(svg) // 1024} KB")
