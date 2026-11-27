"""Draw the running example `x ^ (s - 1) * exp (-x)` on `Ioi 0`, for `s = 1/2`.

The curve is computed from the function. The plot marks the three pieces of the split (the end
at `0`, the middle, the end at `+∞`, in the colours used throughout the deck) and, as dashed
curves inside the band of their end only, the functions which bound it at the two ends:
`x ^ (-1/2)` near `0` and `exp (-x)` at `+∞`.
At `+∞` both curves are close to `0`, so the comparison function there is drawn only in a
magnified inset.

The SVG is written to `images/example.svg`, and also inlined into `EndpointSlides.lean` between
the lines `<!-- plot:begin -->` and `<!-- plot:end -->`: an SVG loaded through `<img>` cannot use
the slide font, an inline one can.

Run with `python3 plot_example.py` from this directory; it uses only the standard library.
"""

import math
import os

S = 0.5
X_MAX, Y_MAX = 5.0, 2.2
W, H = 900, 400
LEFT, RIGHT, TOP, BOTTOM = 56, 30, 78, 44
END0, ENDINF = 1.0, 2.2  # where the band of the end at 0 stops / the band at +∞ starts
INSET_Y_MAX = 0.12  # vertical range of the magnified inset of the end at +∞

ZERO, ZERO_DARK = "#f4cccc", "#a61c00"
MID, MID_DARK = "#d9ead3", "#38761d"
INF, INF_DARK = "#cfe2f3", "#1155cc"
INK = "#1e293b"


def f(x):
    return x ** (S - 1) * math.exp(-x)


def near0(x):
    return x ** (S - 1)


def atinf(x):
    return math.exp(-x)


def px(x):
    return LEFT + (W - LEFT - RIGHT) * x / X_MAX


def py(y):
    return TOP + (H - TOP - BOTTOM) * (1 - y / Y_MAX)


def path(g, x0, x1, n=160):
    """The polyline of `g` on `[x0, x1]`, clipped to `y ≤ Y_MAX` (the singularity at `0`)."""
    pts = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        y = g(x)
        if y <= Y_MAX:
            pts.append(f"{px(x):.1f},{py(y):.1f}")
    return "M" + " L".join(pts)


def x_where(g, y):
    """The `x` in `(0, 1]` with `g x = y`, by bisection, for a decreasing `g`."""
    lo, hi = 1e-9, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if g(mid) > y:
            lo = mid
        else:
            hi = mid
    return hi


def svg():
    # Clip the start of the curves on a geometric grid so that the steep part stays smooth.
    x_start_f = x_where(f, Y_MAX)
    x_start_0 = x_where(near0, Y_MAX)
    out = []
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
               f'width="{W}" height="{H}" role="img" aria-label="Graph of x to the power -1/2 '
               f'times exp of -x on the interval from 0 to 5, with the end at 0, the middle and '
               f'the end at infinity shaded" '
               f'font-family="Source Sans Pro, Helvetica, Arial, sans-serif">')
    # The three pieces of the split.
    bands = [(0, END0, ZERO, ZERO_DARK, "end at 0⁺", "𝓝[>] 0"),
             (END0, ENDINF, MID, MID_DARK, "middle", "continuity"),
             (ENDINF, X_MAX, INF, INF_DARK, "end at +∞", "atTop")]
    for a, b, colour, dark, label, sub in bands:
        out.append(f'<rect x="{px(a):.1f}" y="0" width="{px(b) - px(a):.1f}" '
                   f'height="{H - BOTTOM:.1f}" fill="{colour}" opacity="0.8"/>')
        cx = (px(a) + px(b)) / 2
        out.append(f'<text x="{cx:.1f}" y="30" font-size="25" font-weight="600" '
                   f'text-anchor="middle" fill="{dark}">{label}</text>')
        out.append(f'<text x="{cx:.1f}" y="58" font-size="20" text-anchor="middle" '
                   f'fill="{dark}" font-family="Menlo, monospace">{sub}</text>')
    # Axes, with few ticks.
    x0, y0 = px(0), py(0)
    out.append(f'<line x1="{x0}" y1="{y0}" x2="{W - RIGHT}" y2="{y0}" stroke="{INK}" '
               f'stroke-width="2"/>')
    out.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{TOP - 8}" stroke="{INK}" '
               f'stroke-width="2"/>')
    for t in (0, 1, 2, 3, 4):
        out.append(f'<line x1="{px(t):.1f}" y1="{y0}" x2="{px(t):.1f}" y2="{y0 + 7}" '
                   f'stroke="{INK}" stroke-width="2"/>')
        out.append(f'<text x="{px(t):.1f}" y="{y0 + 30}" font-size="22" text-anchor="middle" '
                   f'fill="{INK}">{t}</text>')
    for t in (1, 2):
        out.append(f'<line x1="{x0 - 7}" y1="{py(t):.1f}" x2="{x0}" y2="{py(t):.1f}" '
                   f'stroke="{INK}" stroke-width="2"/>')
        out.append(f'<text x="{x0 - 13}" y="{py(t) + 7:.1f}" font-size="22" text-anchor="end" '
                   f'fill="{INK}">{t}</text>')
    out.append(f'<text x="{W - RIGHT - 4}" y="{y0 + 30}" font-size="24" text-anchor="end" '
               f'fill="{INK}" font-style="italic" font-family="Times New Roman, serif">x</text>')
    # The comparison function of the end at 0, inside its band only. That of the end at +∞ is
    # drawn in the magnified inset alone: on the main axes it cannot be told from the curve.
    out.append(f'<path d="{path(near0, x_start_0, END0)}" fill="none" stroke="{ZERO_DARK}" '
               f'stroke-width="3" stroke-dasharray="9 6"/>')
    # The integrand.
    out.append(f'<path d="{path(f, x_start_f, X_MAX, 400)}" fill="none" stroke="{INK}" '
               f'stroke-width="4"/>')
    # Labels of the curves, in the notation of the slides.
    serif = 'font-family="Times New Roman, serif" font-style="italic"'
    out.append(f'<text x="{px(0.50):.1f}" y="{py(1.85):.1f}" font-size="26" fill="{ZERO_DARK}" '
               f'{serif}>x<tspan dy="-11" font-size="18">−1/2</tspan></text>')
    # At +∞ both curves are close to 0: a magnified inset in the empty top of the band.
    ix0, ix1, iy0, iy1 = px(2.5), px(4.85), py(1.95), py(0.62)  # inset box, in pixels
    yz = INSET_Y_MAX

    def ipx(x):
        return ix0 + (ix1 - ix0) * (x - ENDINF) / (X_MAX - ENDINF)

    def ipy(y):
        return iy1 - (iy1 - iy0) * y / yz

    def ipath(g, n=120):
        pts = []
        for i in range(n + 1):
            x = ENDINF + (X_MAX - ENDINF) * i / n
            pts.append(f"{ipx(x):.1f},{ipy(min(g(x), yz)):.1f}")
        return "M" + " L".join(pts)

    out.append(f'<rect x="{ix0:.1f}" y="{iy0:.1f}" width="{ix1 - ix0:.1f}" '
               f'height="{iy1 - iy0:.1f}" fill="#ffffff" stroke="{INF_DARK}" stroke-width="1.5" '
               f'rx="4"/>')
    out.append(f'<path d="{ipath(atinf)}" fill="none" stroke="{INF_DARK}" stroke-width="3" '
               f'stroke-dasharray="9 6"/>')
    out.append(f'<path d="{ipath(f)}" fill="none" stroke="{INK}" stroke-width="3.5"/>')
    out.append(f'<text x="{ix1 - 8:.1f}" y="{iy0 + 24:.1f}" font-size="21" font-weight="600" '
               f'text-anchor="end" fill="{INF_DARK}">magnified ({ENDINF:g} ≤ x ≤ {X_MAX:g})</text>')
    out.append(f'<text x="{ipx(2.75):.1f}" y="{ipy(atinf(2.75)) - 8:.1f}" font-size="24" '
               f'fill="{INF_DARK}" {serif}>e<tspan dy="-10" font-size="17">−x</tspan></text>')
    out.append(f'<text x="{px(1.22):.1f}" y="{py(0.62):.1f}" font-size="26" fill="{INK}" '
               f'{serif}>x<tspan dy="-11" font-size="18">−1/2</tspan>'
               f'<tspan dy="11"> e</tspan><tspan dy="-11" font-size="18">−x</tspan></text>')
    out.append('</svg>')
    return "\n".join(out) + "\n"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    text = svg()
    os.makedirs(os.path.join(here, "images"), exist_ok=True)
    with open(os.path.join(here, "images", "example.svg"), "w", encoding="utf-8") as h:
        h.write(text)
    deck = os.path.join(here, "EndpointSlides.lean")
    with open(deck, encoding="utf-8") as h:
        lines = h.read().split("\n")
    begin = lines.index("<!-- plot:begin -->")
    end = lines.index("<!-- plot:end -->")
    lines[begin + 1:end] = text.rstrip("\n").split("\n")
    with open(deck, "w", encoding="utf-8") as h:
        h.write("\n".join(lines))


if __name__ == "__main__":
    main()
