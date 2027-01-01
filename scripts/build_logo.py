"""Builds fledgeboard-logo.svg, the small Fledgeboard logo in the profile README.

    pip install fonttools brotli
    python scripts/build_logo.py path/to/bricolage-grotesque.woff2

Text is drawn as outlines, because GitHub shows the SVG as an image and an image
cannot load a web font.
"""
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

W, H = 152, 40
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


def text(s, x, y, size, color, weight=700, track=0.0):
    font = face(weight)
    glyphs, cmap, k = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
    missing = [c for c in s if ord(c) not in cmap]
    if missing:
        raise SystemExit(f"font has no glyph for {missing}")
    names = [cmap[ord(c)] for c in s]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        glyphs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += glyphs[n].width * k + track
    return f'<path fill="{color}" d="{pen.getCommands()}"/>'


svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Fledgeboard">
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="#131110" stroke="#2e2925"/>
<g transform="translate(9 8) scale(.75)"><rect width="32" height="32" rx="9" fill="#c2410c"/><path d="M6.500 13c4.500.3 7.700 3 9.500 8.500 2.600-8 6.500-12.500 12-13.800" fill="none" stroke="#fff" stroke-width="3.200" stroke-linecap="round" stroke-linejoin="round"/></g>
{text("fledgeboard", 42, 26, 18, "#fbf4ea", 700, -.3)}
</svg>
"""
out = Path(__file__).resolve().parent.parent / "fledgeboard-logo.svg"
out.write_text(svg, encoding="utf-8", newline="\n")
print(f"{out.name} {len(svg)} bytes")
