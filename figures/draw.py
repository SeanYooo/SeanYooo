# /// script
# dependencies = ["fonttools", "brotli"]
# ///
"""Draws the README's headline and docking chart, in light and dark.

    uv run figures/draw.py

Orange is the editor's pencil: an insertion in the headline, a correction in
the chart. Letters are saved as outlines because GitHub won't load a font for
an image. Small text stays at 28 or more so it can still be read on a phone.
"""
import math
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).parent
W = 840
THEMES = {
    "light": dict(ink="#1f2328", guess="#6e7781", held="#b94a13"),
    "dark": dict(ink="#f0f6fc", guess="#9198a1", held="#f0883e"),
}


def inter(weight):
    return instantiateVariableFont(TTFont(HERE / "fonts/inter-latin-wght.woff2"), {"wght": weight})


FONTS = {"text": inter(500), "bold": inter(750), "hand": TTFont(HERE / "fonts/caveat-latin-600.woff2")}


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


def headline(c):
    """The sentence, with the second half written in by hand."""
    typed, _, end = text("I build things", 2, 74, 84, "bold", track=-2.8, fill=c["ink"])
    added, _, right = text("then check whether they hold up.", 34, 168, 69, "hand", fill=c["held"])
    assert right < W
    caret = f'<path d="M{end + 8:.0f} 104L{end + 25:.0f} 72L{end + 41:.0f} 102" fill="none" stroke="{c["held"]}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
    return 192, typed + caret + added


# From quercetin-sle: analysis/results_summary.csv, primary runs, kcal/mol.
SCORES = [("MCL-1", -8.2, -8.13), ("IL-22", -8.4, -6.77), ("KEAP1", -9.5, -7.80), ("BCL6", -8.2, -5.30),
          ("IL-21", -8.1, -4.97), ("S100A8", -10.1, -6.49), ("NRF2", -9.5, -4.60)]


def rerun(c):
    x = lambda v: 262 + (-v - 4.4) / (10.3 - 4.4) * 545
    out, top, step = [], 70, 41
    for i, (name, reported, again) in enumerate(SCORES):
        y = top + i * step
        wrong = name == "NRF2"
        label, a, b = text(name, 2, y + 10, 30, fill=c["guess"] if wrong else c["ink"])
        out.append(label)
        if wrong:
            out += [line(a - 3, y + 1, b + 4, y - 2, stroke=c["held"], stroke_width=3, stroke_linecap="round"),
                    text("KEAP1", b + 14, y + 10, 30, fill=c["held"])[0]]
        gx, hx = x(reported), x(again)
        if gx - hx > 25:
            out.append(line(hx + 9, y, gx - 13, y, stroke=c["guess"], stroke_width=2, stroke_dasharray="2 6", stroke_linecap="round"))
        out += [circle(gx, y, 12, fill="none", stroke=c["guess"], stroke_width=2.5, stroke_dasharray="4.4 3.14"),
                circle(hx, y, 7.5, fill=c["held"])]
    out.append(text("reported in 2025", x(-10.3) + 12, 30, 29, anchor="end", fill=c["guess"])[0])
    out.append(text("rerun in 2026", x(-4.6) - 8, 30, 29, fill=c["held"])[0])
    foot = top + 6 * step + 48
    out.append(text("further right is a stronger prediction", x(-10.3) + 12, foot, 28, anchor="end", fill=c["guess"])[0])
    return foot + 10, "".join(out)


if __name__ == "__main__":
    for name, figure in dict(headline=headline, rerun=rerun).items():
        for theme, colors in THEMES.items():
            height, body = figure(colors)
            (HERE / f"{name}-{theme}.svg").write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}">{body}</svg>\n')
