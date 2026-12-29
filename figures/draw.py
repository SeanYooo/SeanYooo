# /// script
# dependencies = ["fonttools", "brotli"]
# ///
"""Draws the README's figures, each in a light and a dark version.

    uv run figures/draw.py

One rule for all of them: dashed grey is the first guess, solid orange is how
it turned out. Letters are saved as outlines because GitHub won't load a font for an
image. Small text stays at 24 or more so it can still be read on a phone.
"""
import math
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).parent
W = 840
BELOW = 16  # GitHub leaves no gap under a picture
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
    """The sentence, with an editor's pencil through half of it."""
    first, _, _ = text("I build things", 2, 74, 78, "bold", track=-2.5, fill=c["ink"])
    cut, a, b = text("and they work.", 2, 160, 78, "bold", track=-2.5, fill=c["guess"])
    fix, _, right = text("then check whether they hold up.", 60, 236, 65, "hand", fill=c["held"])
    assert right < W
    pencil = dict(fill="none", stroke=c["held"], stroke_width=6, stroke_linecap="round", stroke_linejoin="round")
    strike = f'<path d="M{a + 2:.0f} 141C{a + 130:.0f} 128 {a + 300:.0f} 141 {b - 150:.0f} 131S{b - 20:.0f} 127 {b + 14:.0f} 130"{attr(pencil)}/>'
    caret = f'<path d="M14 240L30 206L46 238"{attr(pencil)}/>'
    return 262, first + cut + strike + caret + fix


# From quercetin-sle: analysis/results_summary.csv, primary runs, kcal/mol.
SCORES = [("MCL-1", -8.2, -8.13), ("IL-22", -8.4, -6.77), ("KEAP1", -9.5, -7.80), ("BCL6", -8.2, -5.30),
          ("IL-21", -8.1, -4.97), ("S100A8", -10.1, -6.49), ("NRF2", -9.5, -4.60)]


def rerun(c):
    x = lambda v: 262 + (-v - 4.4) / (10.3 - 4.4) * 545
    out, top, step = [], 74, 44
    for i, (name, reported, again) in enumerate(SCORES):
        y = top + i * step
        wrong = name == "NRF2"
        label, a, b = text(name, 2, y + 9, 26, fill=c["guess"] if wrong else c["ink"])
        out.append(label)
        if wrong:
            out += [line(a - 3, y + 1, b + 4, y - 2, stroke=c["held"], stroke_width=3, stroke_linecap="round"),
                    text("KEAP1", b + 14, y + 9, 26, fill=c["held"])[0]]
        gx, hx = x(reported), x(again)
        if gx - hx > 25:
            out.append(line(hx + 9, y, gx - 13, y, stroke=c["guess"], stroke_width=2, stroke_dasharray="2 6", stroke_linecap="round"))
        out += [circle(gx, y, 12, fill="none", stroke=c["guess"], stroke_width=2.5, stroke_dasharray="4.4 3.14"),
                circle(hx, y, 7.5, fill=c["held"])]
    out.append(text("reported in 2025", x(-10.3) + 12, 28, 24, anchor="end", fill=c["guess"])[0])
    out.append(text("rerun in 2026", x(-4.6) - 8, 28, 24, fill=c["held"])[0])
    foot = top + 6 * step + 50
    out.append(text("further right is a stronger prediction", x(-10.3) + 12, foot, 24, anchor="end", fill=c["guess"])[0])
    return foot + 10, "".join(out)


def cutoff(c):
    edge = 668
    num, left, _ = text("82.99999999999999", edge - 16, 84, 58, "bold", anchor="end", track=-1.6, fill=c["held"])
    ghost, _, _ = text("83", edge + 20, 88, 104, "bold", track=-3, fill="none", stroke=c["guess"], stroke_width=2.5, stroke_dasharray="6 5")
    assert left >= 0
    return 146, "".join([
        num, ghost, line(edge, 6, edge, 140, stroke=c["ink"], stroke_width=3),
        text("the grade below", edge - 18, 134, 26, anchor="end", fill=c["held"])[0],
        text("the cutoff", edge + 20, 134, 26, fill=c["guess"])[0]])


def polygons(c):
    out, r, cy, left = [], 62, 76, 8
    for n in (4, 6, 8, 10, 12):
        # As far as the pair can slide before another pair ends up more than 2 apart.
        k = math.cos(2 * math.pi / n)
        t = -k + math.sqrt(k * k + 3) - 1
        h = lambda v: sum(v ** (2 * j) for j in range(n // 2))
        while h(1 + t) * h(1 - t) <= h(1) ** 2:  # and the product has to have gone up
            t *= 0.95
        pts = [(math.cos(2 * math.pi * j / n), math.sin(2 * math.pi * j / n)) for j in range(n)]
        new = [(px + (t if j in (0, n // 2) else 0), py) for j, (px, py) in enumerate(pts)]
        assert max(math.dist(p, q) for p in new for q in new) <= 2 + 1e-9
        cx = left + r
        left = cx + (1 + t) * r + 24.5
        d = lambda ps: "M" + "L".join(f"{cx + px * r:.1f} {cy + py * r:.1f}" for px, py in ps) + "Z"
        out += [f'<path d="{d(pts)}" fill="none" stroke="{c["guess"]}" stroke-width="2.5" stroke-dasharray="5 5"/>',
                f'<path d="{d(new)}" fill="none" stroke="{c["held"]}" stroke-width="3.5" stroke-linejoin="round"/>']
        out += [circle(cx + new[j][0] * r, cy, 7, fill=c["held"]) for j in (0, n // 2)]
        out.append(text(str(n), cx + t * r / 2, 176, 26, anchor="middle", fill=c["ink"])[0])
    assert left - 24.5 + 7 <= W
    return 186, "".join(out)


def flower(x, y, s, face, body, stem):
    petals = "".join(circle(x + math.cos(a) * 13 * s, y + math.sin(a) * 13 * s, round(10 * s, 1), fill=body)
                     for a in [math.tau * j / 6 + .5 for j in range(6)])
    p = dict(fill="none", stroke=stem, stroke_width=2.4, stroke_linecap="round")
    eyes = "".join(circle(x + e * 5 * s, y - 3 * s, round(1.9 * s, 1), fill=stem) for e in (-1, 1))
    mouth = {"smile": f'<path d="M{x - 5 * s:.1f} {y + 3 * s:.1f}q{5 * s:.1f} {6 * s:.1f} {10 * s:.1f} 0"{attr(p)}/>',
             "oh": circle(x, y + 6 * s, round(3 * s, 1), fill=stem)}[face]
    return petals + circle(x, y, round(12.5 * s, 1), fill="#fff") + eyes + mouth


def replay(c):
    """Eight frames of a replay. The last four were cut off."""
    out, w, h, gap = [], 96, 118, 9.7
    for i in range(8):
        x = 2 + i * (w + gap)
        if i > 3:
            out.append(f'<rect x="{x:.1f}" y="4" width="{w}" height="{h}" rx="5" fill="none" stroke="{c["guess"]}" stroke-width="2.5" stroke-dasharray="6 5"/>')
            continue
        lean = (-4, 2, 5, -1)[i]
        out.append(f'<rect x="{x:.1f}" y="4" width="{w}" height="{h}" rx="5" fill="none" stroke="{c["held"]}" stroke-width="3.5"/>')
        for fx, fy, s, body, face in ((30, 58, .92, c["held"], "smile" if i % 2 else "oh"), (66, 46, 1.02, "#2f8f4e", "oh" if i == 2 else "smile")):
            px = x + fx
            out.append(f'<path d="M{px:.1f} 100Q{px:.1f} {fy + 30} {px + lean:.1f} {fy + 14}" fill="none" stroke="#2f8f4e" stroke-width="4"/>')
            out.append(f'<path d="M{px - 11:.1f} 96h22l-3 20h-16z" fill="{c["ink"]}"/>')
            out.append(flower(px + lean, fy, s, face, body, "#1f2328"))
    return 127, "".join(out)


if __name__ == "__main__":
    for name, figure in dict(headline=headline, rerun=rerun, cutoff=cutoff, polygons=polygons, replay=replay).items():
        for theme, colors in THEMES.items():
            height, body = figure(colors)
            height += BELOW
            (HERE / f"{name}-{theme}.svg").write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}">{body}</svg>\n')
