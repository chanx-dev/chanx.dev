"""The chanx-js wordmark and icon, built on the final chanx geometry."""
import math

import chanx as b
from common import add_title, save, social_card


NAVY, WHITE = b.NAVY, b.WHITE
JS_YELLOW, JS_AMBER = "#f7df1e", "#b88300"


def spline_band(centre, h):
    """Outline a stroke of width 2h along a densely sampled centre line, with round ends."""
    left, right = [], []
    for i, (x, y) in enumerate(centre):
        a = centre[max(i - 1, 0)]; c = centre[min(i + 1, len(centre) - 1)]
        dx, dy = c[0] - a[0], c[1] - a[1]; L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L * h, dx / L * h
        left.append((x + nx, y + ny)); right.append((x - nx, y - ny))
    f = lambda p: f"{p[0]:.2f} {p[1]:.2f}"
    body = "M" + " L".join(f(p) for p in left + right[::-1]) + " Z"
    caps = [f"M{centre[0][0] + h:.2f} {centre[0][1]:.2f} a{h} {h} 0 1 0 {-2 * h} 0 a{h} {h} 0 1 0 {2 * h} 0 Z",
            f"M{centre[-1][0] + h:.2f} {centre[-1][1]:.2f} a{h} {h} 0 1 0 {-2 * h} 0 a{h} {h} 0 1 0 {2 * h} 0 Z"]
    return [body] + caps


def s_spline(x):
    """The s, starting at x: its centre line and its right edge. chanx-rs shares it."""
    h = b.SW / 2
    # s: an upper and a lower oval arc joined by a curve that matches both tangents, so the
    # middle flows through the turn instead of flipping at a point. The upper bowl is a little
    # smaller (the optical correction against a top-heavy s); the ends reach the outer edges.
    top, bot = b.XL + h, b.BASE - h
    span = bot - top
    ryt, ryb = span * 0.236, span * 0.264    # upper bowl shorter than the lower one
    rxb = ryb * 1.25
    rxt = ryt * 1.33
    sx = x + rxb + h
    cxt, cyt = sx + 1, top + ryt
    cxb, cyb = sx, bot - ryb
    E = lambda cx, cy, ax, ay, d: (cx + ax * math.cos(math.radians(d)), cy + ay * math.sin(math.radians(d)))
    T = lambda ax, ay, d, sign: (-ax * math.sin(math.radians(d)) * sign, ay * math.cos(math.radians(d)) * sign)
    centre = [E(cxt, cyt, rxt, ryt, a) for a in [-10 - i * (215 / 34) for i in range(35)]]   # -10 -> -225
    lower = [E(cxb, cyb, rxb, ryb, a) for a in [-45 + i * (211 / 34) for i in range(35)]]    # -45 -> 166
    p0, p3 = centre[-1], lower[0]
    t0 = T(rxt, ryt, -225, -1); t3 = T(rxb, ryb, -45, 1)
    n0, n3 = math.hypot(*t0), math.hypot(*t3)
    d = math.hypot(p3[0] - p0[0], p3[1] - p0[1]) * 0.38
    c1 = (p0[0] + t0[0] / n0 * d, p0[1] + t0[1] / n0 * d)
    c2 = (p3[0] - t3[0] / n3 * d, p3[1] - t3[1] / n3 * d)
    for i in range(1, 16):
        t = i / 16; u = 1 - t
        centre.append(tuple(u ** 3 * p0[j] + 3 * u * u * t * c1[j] + 3 * u * t * t * c2[j] + t ** 3 * p3[j] for j in (0, 1)))
    centre += lower
    return centre, sx + rxb + h


def js_geometry():
    """Base chanx geometry plus '-js' drawn in the same monoline style."""
    lines, arcs, rings, dots, W = b.geometry(True)
    splines = []
    h = b.SW / 2
    x = W - 6 - h + b.G * 0.9
    # hyphen
    hy = b.XH * 0.36
    lines.append(((x + h, b.MY + 6), (x + h + hy, b.MY + 6)))
    x += hy + b.SW + b.G * 0.9
    # j: stem from the x-line into a descender hook, tittle above
    jx = x + 26
    desc = b.BASE + 34
    rj = 22
    lines.append(((jx, b.XL + h), (jx, desc)))
    arcs.append((jx - rj, desc, rj, 0, 150, True))
    js_dots = [(jx, b.XL - 30)]
    x = jx + h + b.G
    s_curve, right = s_spline(x)
    splines.append(s_curve)
    W = right + 6
    return lines, arcs, rings, dots, js_dots, W, desc + rj + h + 6, splines


def render(letters, dot, js_letters=None, js_dot=None, suffix=True):
    """SVG string. js_letters/js_dot colour the '-js' part (default: same as the rest)."""
    if suffix:
        lines, arcs, rings, dots, js_dots, W, bottom, splines = js_geometry()
    else:
        lines, arcs, rings, dots, W = b.geometry(True); js_dots = []; splines = []; bottom = b.BASE + 6
    h = b.SW / 2
    n_base = len(b.geometry(True)[0]), len(b.geometry(True)[1])
    top = b.ASC - h - 6
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {top:.1f} {W:.1f} {bottom - top:.1f}">']
    for i, (p1, p2) in enumerate(lines):
        c = js_letters if (js_letters and i >= n_base[0]) else letters
        out.append(f'<path fill="{c}" d="{b.capsule(p1, p2, h)}"/>')
    for i, (cx, cy, r, a0, a1, caps) in enumerate(arcs):
        c = js_letters if (js_letters and i >= n_base[1]) else letters
        out.append(f'<path fill="{c}" d="{b.band(cx, cy, r, a0, a1, caps, h)}"/>')
    for pts in splines:
        for d in spline_band(pts, h):
            out.append(f'<path fill="{js_letters or letters}" d="{d}"/>')
    for cx, cy, r in rings:
        out.append(f'<path fill="{letters}" fill-rule="evenodd" d="M{cx + r + h:.2f} {cy:.2f} a{r + h:.2f} {r + h:.2f} 0 1 0 {-2 * (r + h):.2f} 0 a{r + h:.2f} {r + h:.2f} 0 1 0 {2 * (r + h):.2f} 0 Z M{cx + r - h:.2f} {cy:.2f} a{r - h:.2f} {r - h:.2f} 0 1 0 {-2 * (r - h):.2f} 0 a{r - h:.2f} {r - h:.2f} 0 1 0 {2 * (r - h):.2f} 0 Z"/>')
    for cx, cy in dots:
        out.append(f'<circle fill="{dot}" cx="{cx:.2f}" cy="{cy:.2f}" r="{b.DOT:.2f}"/>')
    for cx, cy in js_dots:
        out.append(f'<circle fill="{js_dot or dot}" cx="{cx:.2f}" cy="{cy:.2f}" r="{b.DOT:.2f}"/>')
    out.append("</svg>")
    return "".join(out)


if __name__ == "__main__":
    out = lambda name, svg: save("chanx-js", name, svg)
    mark = lambda letters, dot: add_title(render(letters, dot), "chanx-js").replace(
        'xmlns="http://www.w3.org/2000/svg"', 'xmlns="http://www.w3.org/2000/svg" role="img"', 1)
    out("chanx-js-wordmark.svg", mark(NAVY, JS_AMBER))
    out("chanx-js-wordmark-dark.svg", mark(WHITE, JS_YELLOW))
    out("chanx-js-wordmark-black.svg", mark("#000000", "#000000"))
    out("chanx-js-wordmark-white.svg", mark(WHITE, WHITE))
    out("cx-symbol.svg", b.svg(False, "outline", NAVY, title="chanx-js", dot_color=JS_AMBER))
    out("cx-symbol-dark.svg", b.svg(False, "outline", WHITE, title="chanx-js", dot_color=JS_YELLOW))
    out("cx-app-icon.svg", b.tile_svg(dot=JS_YELLOW, title="chanx-js"))
    social_card("chanx-js", mark(WHITE, JS_YELLOW), "Type-safe WebSockets for TypeScript, end to end.",
                "Node · Fastify · Hono · NestJS · Bun · Deno · React · Vue · Svelte · Solid")
