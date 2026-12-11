"""The chanx-rs wordmark, built on the final chanx geometry."""
import chanx as b
from chanx_js import s_spline, spline_band
from common import save, social_card

NAVY, WHITE = b.NAVY, b.WHITE
RUST, RUST_LIGHT = "#b7410e", "#ff7a2f"
R_END = 296              # where the r's arm stops, in degrees along the arch


def rs_geometry():
    """Base chanx geometry plus '-rs': the r is the n's arch, cut short of its shoulder."""
    lines, arcs, rings, dots, W = b.geometry(True)
    h = b.SW / 2
    x = W - 6 - h + b.G * 0.9
    hy = b.XH * 0.36
    lines.append(((x + h, b.MY + 6), (x + h + hy, b.MY + 6)))
    # Tighter than the hyphen's other side: the x opens towards it, the r's stem does not.
    x += hy + b.SW + b.G * 0.65 + h
    # r
    ar = b.R * 0.9
    lines.append(((x, b.XL + h), (x, b.BASE - h)))
    arcs.append((x + ar, b.MY + 8, ar, 180, R_END, True))
    r_right = b.P(x + ar, b.MY + 8, ar, R_END)[0] + h
    # The r is open on its right, so the s sits closer than the letter gap.
    s, right = s_spline(r_right + b.G * 0.6)
    return lines, arcs, rings, dots, [s], right + 6


def render(letters, dot, title="chanx-rs"):
    lines, arcs, rings, dots, splines, W = rs_geometry()
    h = b.SW / 2
    top, bottom = b.ASC - h - 6, b.BASE + 6
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" role="img" viewBox="0 {top:.1f} {W:.1f} {bottom - top:.1f}"><title>{title}</title>']
    out += [f'<path fill="{letters}" d="{b.capsule(p1, p2, h)}"/>' for p1, p2 in lines]
    out += [f'<path fill="{letters}" d="{b.band(cx, cy, r, a0, a1, caps, h)}"/>' for cx, cy, r, a0, a1, caps in arcs]
    out += [f'<path fill="{letters}" d="{d}"/>' for centre in splines for d in spline_band(centre, h)]
    for cx, cy, r in rings:
        out.append(f'<path fill="{letters}" fill-rule="evenodd" d="M{cx + r + h:.2f} {cy:.2f} a{r + h:.2f} {r + h:.2f} 0 1 0 {-2 * (r + h):.2f} 0 a{r + h:.2f} {r + h:.2f} 0 1 0 {2 * (r + h):.2f} 0 Z M{cx + r - h:.2f} {cy:.2f} a{r - h:.2f} {r - h:.2f} 0 1 0 {-2 * (r - h):.2f} 0 a{r - h:.2f} {r - h:.2f} 0 1 0 {2 * (r - h):.2f} 0 Z"/>')
    out += [f'<circle fill="{dot}" cx="{cx:.2f}" cy="{cy:.2f}" r="{b.DOT:.2f}"/>' for cx, cy in dots]
    out.append("</svg>")
    return "".join(out) + "\n"


if __name__ == "__main__":
    out = lambda name, svg: save("chanx-rs", name, svg)
    mark = lambda letters, dot: render(letters, dot)
    out("chanx-rs-wordmark.svg", mark(NAVY, RUST))
    out("chanx-rs-wordmark-dark.svg", mark(WHITE, RUST_LIGHT))
    out("chanx-rs-wordmark-black.svg", mark("#000000", "#000000"))
    out("chanx-rs-wordmark-white.svg", mark(WHITE, WHITE))
    out("cx-symbol.svg", b.svg(False, "outline", NAVY, title="chanx-rs", dot_color=RUST))
    out("cx-symbol-dark.svg", b.svg(False, "outline", WHITE, title="chanx-rs", dot_color=RUST_LIGHT))
    out("cx-app-icon.svg", b.tile_svg(dot=RUST_LIGHT, title="chanx-rs"))
    social_card("chanx-rs", mark(WHITE, RUST_LIGHT), "Structured WebSockets for Rust.",
                "Typed handlers · validation · groups and topics · AsyncAPI · same protocol as chanx")
