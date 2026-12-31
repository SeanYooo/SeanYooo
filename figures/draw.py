# /// script
# dependencies = ["fonttools", "brotli"]
# ///
"""Draws the README's docking chart, in light and dark.

    uv run figures/draw.py

Orange is the rerun and what it corrected. Letters are saved as outlines because GitHub won't load a font for
an image. It is shown about 400 wide, so nothing is drawn smaller than 22.
"""
import math
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).parent
W, H = 640, 360
THEMES = {
    "light": dict(ink="#1f2328", guess="#656d76", held="#b94a13", panel="#f6f8fa"),
    "dark": dict(ink="#f0f6fc", guess="#9198a1", held="#f0883e", panel="#151b23"),
}


def inter(weight):
    return instantiateVariableFont(TTFont(HERE / "fonts/inter-latin-wght.woff2"), {"wght": weight})


FONTS = {"text": inter(500)}


def text(s, x, y, size, font="text", anchor="start", track=0, **attrs):
    """Returns (svg, left edge, right edge)."""
    f = FONTS[font]
    glyphs, cmap, k = f.getGlyphSet(), f.getBestCmap(), size / f["head"].unitsPerEm
    names = [cmap[ord(c)] for c in s]
    width = sum(glyphs[n].width * k + track for n in names) - track
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    pen, at = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip(".")), x
    for n in names:
        glyphs[n].draw(TransformPen(pen, (k, 0, 0, -k, at, y)))
        at += glyphs[n].width * k + track
    return f'<path d="{pen.getCommands()}"{attr(attrs)}/>', x, x + width


def attr(d):
    return "".join(f' {k.replace("_", "-")}="{v}"' for k, v in d.items())


def line(x1, y1, x2, y2, **a):
    return f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}"{attr(a)}/>'


def circle(x, y, r, **a):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}"{attr(a)}/>'


# From quercetin-sle: analysis/results_summary.csv, primary runs, kcal/mol.
SCORES = [("MCL-1", -8.2, -8.13), ("IL-22", -8.4, -6.77), ("KEAP1", -9.5, -7.80), ("BCL6", -8.2, -5.30),
          ("IL-21", -8.1, -4.97), ("S100A8", -10.1, -6.49), ("NRF2", -9.5, -4.60)]


def rerun(c):
    x = lambda v: 222 + (-v - 4.4) / (10.3 - 4.4) * 392
    out = [f'<rect width="{W}" height="{H}" rx="18" fill="{c["panel"]}"/>']
    top, step = 86, 36
    for i, (name, reported, again) in enumerate(SCORES):
        y = top + i * step
        wrong = name == "NRF2"
        label, a, b = text(name, 26, y + 9, 25, fill=c["guess"] if wrong else c["ink"])
        out.append(label)
        if wrong:
            out += [line(a - 3, y + 1, b + 4, y - 2, stroke=c["held"], stroke_width=3, stroke_linecap="round"),
                    text("KEAP1", b + 12, y + 9, 25, fill=c["held"])[0]]
        gx, hx = x(reported), x(again)
        if gx - hx > 25:
            out.append(line(hx + 8, y, gx - 12, y, stroke=c["guess"], stroke_width=2, stroke_dasharray="2 6", stroke_linecap="round"))
        out += [circle(gx, y, 10, fill="none", stroke=c["guess"], stroke_width=2.5, stroke_dasharray="3.7 2.58"),
                circle(hx, y, 7, fill=c["held"])]
    out.append(text("only match", x(-8.2) + 19, top + 8, 24, fill=c["held"])[0])
    out.append(text("reported in 2025", W - 26, 44, 24, anchor="end", fill=c["guess"])[0])
    out.append(text("rerun in 2026", x(-4.6) - 7, 44, 24, fill=c["held"])[0])
    out.append(text("further right is stronger, kcal/mol", W - 26, H - 16, 22, anchor="end", fill=c["guess"])[0])
    return H, "".join(out)


if __name__ == "__main__":
    for name, figure in dict(rerun=rerun).items():
        for theme, colors in THEMES.items():
            height, body = figure(colors)
            (HERE / f"{name}-{theme}.svg").write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}">{body}</svg>\n')
