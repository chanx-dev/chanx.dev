"""The chanx-go wordmark, built on the final chanx geometry."""
import chanx as b
from common import save, social_card

NAVY, WHITE = b.NAVY, b.WHITE


def go_geometry():
    """Base chanx geometry plus '-go': the g is the a's bowl and stem, carried into a hook."""
    lines, arcs, rings, dots, W = b.geometry(True)
    h = b.SW / 2
    x = W - 6 - h + b.G * 0.9
    hy = b.XH * 0.36
    lines.append(((x + h, b.MY + 6), (x + h + hy, b.MY + 6)))
    x += hy + b.SW + b.G * 0.9
    # g: same bowl and stem as the a; the hook bottoms out where the j's does in chanx-js
    gc = x + b.R - h
    rings.append((gc, b.MY, b.R))
    stem = gc + b.R
    rg = b.R * 0.82
    desc = b.BASE + 56 - rg
    lines.append(((stem, b.XL + h), (stem, desc)))
    arcs.append((stem - rg, desc, rg, 0, 150, True))
    x = stem + h + b.G + h
    oc = x + b.R
    rings.append((oc, b.MY, b.R))
    W = oc + b.R + h + 6
    return lines, arcs, rings, dots, W, b.BASE + 56 + h + 6


def render(letters, dot, title="chanx-go"):
    lines, arcs, rings, dots, W, bottom = go_geometry()
    h = b.SW / 2
    top = b.ASC - h - 6
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" role="img" viewBox="0 {top:.1f} {W:.1f} {bottom - top:.1f}"><title>{title}</title>']
    out += [f'<path fill="{letters}" d="{b.capsule(p1, p2, h)}"/>' for p1, p2 in lines]
    out += [f'<path fill="{letters}" d="{b.band(cx, cy, r, a0, a1, caps, h)}"/>' for cx, cy, r, a0, a1, caps in arcs]
    for cx, cy, r in rings:
        out.append(f'<path fill="{letters}" fill-rule="evenodd" d="M{cx + r + h:.2f} {cy:.2f} a{r + h:.2f} {r + h:.2f} 0 1 0 {-2 * (r + h):.2f} 0 a{r + h:.2f} {r + h:.2f} 0 1 0 {2 * (r + h):.2f} 0 Z M{cx + r - h:.2f} {cy:.2f} a{r - h:.2f} {r - h:.2f} 0 1 0 {-2 * (r - h):.2f} 0 a{r - h:.2f} {r - h:.2f} 0 1 0 {2 * (r - h):.2f} 0 Z"/>')
    out += [f'<circle fill="{dot}" cx="{cx:.2f}" cy="{cy:.2f}" r="{b.DOT:.2f}"/>' for cx, cy in dots]
    out.append("</svg>")
    return "".join(out) + "\n"


AQUA, AQUA_LIGHT = "#00837e", "#00a29c"

if __name__ == "__main__":
    out = lambda name, svg: save("chanx-go", name, svg)
    mark = lambda letters, dot: render(letters, dot)
    out("chanx-go-wordmark.svg", mark(NAVY, AQUA))
    out("chanx-go-wordmark-dark.svg", mark(WHITE, AQUA_LIGHT))
    out("chanx-go-wordmark-black.svg", mark("#000000", "#000000"))
    out("chanx-go-wordmark-white.svg", mark(WHITE, WHITE))
    out("cx-symbol.svg", b.svg(False, "outline", NAVY, title="chanx-go", dot_color=AQUA))
    out("cx-symbol-dark.svg", b.svg(False, "outline", WHITE, title="chanx-go", dot_color=AQUA_LIGHT))
    out("cx-app-icon.svg", b.tile_svg(dot=AQUA_LIGHT, title="chanx-go"))
    social_card("chanx-go", mark(WHITE, AQUA_LIGHT), "Structured WebSockets for Go.",
                "Typed handlers · validation · groups and topics · AsyncAPI · same protocol as chanx", height=226)
