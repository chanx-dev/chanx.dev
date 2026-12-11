"""The chanx-kit wordmark, built on the final chanx geometry."""
import math

import chanx as b
from common import add_title, save, social_card

NAVY, WHITE = b.NAVY, b.WHITE


def kit_geometry():
    """Base chanx geometry plus '-kit' in the same monoline style."""
    lines, arcs, rings, dots, W = b.geometry(True)
    h = b.SW / 2
    x = W - 6 - h + b.G * 0.9
    # hyphen
    hy = b.XH * 0.36
    lines.append(((x + h, b.MY + 6), (x + h + hy, b.MY + 6)))
    x += hy + b.SW + b.G * 0.9
    # k: ascender stem, with an arm and a leg meeting it just below the middle
    kx = x
    lines.append(((kx, b.ASC), (kx, b.BASE - h)))
    # The arm rises at exactly 45 degrees and the leg falls at exactly 60, so neither reads
    # as a near miss.
    jy = b.MY + 12
    rise = jy - (b.XL + h)
    kw = rise + 2                                  # 45 degrees: as wide as it is tall
    lines.append(((kx + 2, jy), (kx + kw, b.XL + h)))
    sx, sy = kx + 2 + 0.42 * rise, jy - 0.42 * rise   # leg starts on the arm
    drop = (b.BASE - h) - sy
    lines.append(((sx, sy), (sx + drop / math.tan(math.radians(60)), b.BASE - h)))
    kw = max(kw, sx + drop / math.tan(math.radians(60)) - kx)
    x = kx + kw + b.SW + b.G * 0.75
    # i: x-height stem and a message dot
    ix = x
    lines.append(((ix, b.XL + h), (ix, b.BASE - h)))
    kit_dots = [(ix, b.XL - 30)]
    x = ix + b.SW + b.G * 0.75
    # t: shorter ascender, crossbar on the x-line
    tx = x + 27
    lines.append(((tx, b.XL - 34), (tx, b.BASE - h)))
    lines.append(((tx - 20, b.XL + h), (tx + 26, b.XL + h)))
    W = tx + 26 + h + 6
    return lines, arcs, rings, dots, kit_dots, W


def render(letters, dot):
    lines, arcs, rings, dots, kit_dots, W = kit_geometry()
    h = b.SW / 2
    top = b.ASC - h - 6
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {top:.1f} {W:.1f} {b.BASE + 6 - top:.1f}">']
    out += [f'<path fill="{letters}" d="{b.capsule(p1, p2, h)}"/>' for p1, p2 in lines]
    out += [f'<path fill="{letters}" d="{b.band(cx, cy, r, a0, a1, caps, h)}"/>' for cx, cy, r, a0, a1, caps in arcs]
    for cx, cy, r in rings:
        out.append(f'<path fill="{letters}" fill-rule="evenodd" d="M{cx + r + h:.2f} {cy:.2f} a{r + h:.2f} {r + h:.2f} 0 1 0 {-2 * (r + h):.2f} 0 a{r + h:.2f} {r + h:.2f} 0 1 0 {2 * (r + h):.2f} 0 Z M{cx + r - h:.2f} {cy:.2f} a{r - h:.2f} {r - h:.2f} 0 1 0 {-2 * (r - h):.2f} 0 a{r - h:.2f} {r - h:.2f} 0 1 0 {2 * (r - h):.2f} 0 Z"/>')
    out += [f'<circle fill="{dot}" cx="{cx:.2f}" cy="{cy:.2f}" r="{b.DOT:.2f}"/>' for cx, cy in dots + kit_dots]
    out.append("</svg>")
    return "".join(out)


GREEN, GREEN_LIGHT = "#16a34a", "#22c55e"

if __name__ == "__main__":
    out = lambda name, svg: save("chanx-kit", name, svg)
    mark = lambda letters, dot: add_title(render(letters, dot), "chanx-kit")
    out("chanx-kit-wordmark.svg", mark(NAVY, GREEN))
    out("chanx-kit-wordmark-dark.svg", mark(WHITE, GREEN_LIGHT))
    out("chanx-kit-wordmark-black.svg", mark("#000000", "#000000"))
    out("chanx-kit-wordmark-white.svg", mark(WHITE, WHITE))
    out("cx-symbol.svg", b.svg(False, "outline", NAVY, title="chanx-kit", dot_color=GREEN))
    out("cx-symbol-dark.svg", b.svg(False, "outline", WHITE, title="chanx-kit", dot_color=GREEN_LIGHT))
    out("cx-app-icon.svg", b.tile_svg(dot=GREEN_LIGHT, title="chanx-kit"))
    social_card("chanx-kit", mark(WHITE, GREEN_LIGHT), "Copy-in WebSocket kits for chanx.",
                "Notifications · chat · presence · agent streaming · voice · React UI kits", height=170)
