"""The chanx wordmark and cx symbol. The js, kit and go scripts build on this geometry."""
import math

SW = 20                 # stroke weight
XL, BASE = 70, 200      # x-line and baseline
XH = BASE - XL
MY = XL + XH / 2
R = XH / 2 - SW / 2     # bowl radius to the stroke centre
G = 24                  # letter gap
OPEN = 48               # c aperture half-angle
DOT = SW * 0.65         # shared radius of the c dot and the x hub dot
HUB_GAP = SW * 1.5      # distance from the x centre to where its arms start
ASC = XL - 48           # ascender of h

P = lambda cx, cy, r, d: (cx + r * math.cos(math.radians(d)), cy + r * math.sin(math.radians(d)))
f = lambda p: f"{p[0]:.2f} {p[1]:.2f}"


def geometry(word):
    """Return (lines, arcs, rings, dots, width). Lines/arcs carry round caps."""
    lines, arcs, rings, dots = [], [], [], []
    x = SW / 2 + 6
    cx = x + R
    arcs.append((cx, MY, R, -OPEN, -360 + OPEN, True))
    dots.append((cx + 6, MY))
    x = cx + R * math.cos(math.radians(OPEN)) + G + SW / 2
    if word:
        ar = R * 0.9
        def arch(x0):
            arcs.append((x0 + ar, MY + 8, ar, 180, 360, False))
            lines.append(((x0 + 2 * ar, MY + 8), (x0 + 2 * ar, BASE - SW / 2)))
        lines.append(((x, ASC), (x, BASE - SW / 2)))
        arch(x)
        x += 2 * ar + G + SW
        ac = x + R
        rings.append((ac, MY, R))
        lines.append(((ac + R, XL + SW / 2), (ac + R, BASE - SW / 2)))
        x = ac + R + G + SW
        lines.append(((x, XL + SW / 2), (x, BASE - SW / 2)))
        arch(x)
        x += 2 * ar + G + SW / 2 + 4
    else:
        x += 6
    w = XH - SW + 8
    top, bot = XL + SW / 2, BASE - SW / 2
    mid = (x + w / 2, MY)
    k = HUB_GAP / math.sqrt(2)
    for end in ((x, bot), (x + w, top), (x, top), (x + w, bot)):
        sx = mid[0] + k * (1 if end[0] > mid[0] else -1)
        sy = mid[1] + k * (1 if end[1] > mid[1] else -1)
        lines.append(((sx, sy), end))
    dots.append(mid)
    return lines, arcs, rings, dots, x + w + SW / 2 + 6


def capsule(p1, p2, h):
    ux, uy = p2[0] - p1[0], p2[1] - p1[1]
    L = math.hypot(ux, uy)
    nx, ny = -uy / L * h, ux / L * h
    a, b = (p1[0] + nx, p1[1] + ny), (p2[0] + nx, p2[1] + ny)
    c, d = (p2[0] - nx, p2[1] - ny), (p1[0] - nx, p1[1] - ny)
    return f"M{f(a)} L{f(b)} A{h} {h} 0 0 0 {f(c)} L{f(d)} A{h} {h} 0 0 0 {f(a)} Z"


def band(cx, cy, r, a0, a1, caps, h):
    sweep = 1 if a1 > a0 else 0
    large = 1 if abs(a1 - a0) > 180 else 0
    ro, ri = r + h, r - h
    o0, o1, i0, i1 = P(cx, cy, ro, a0), P(cx, cy, ro, a1), P(cx, cy, ri, a0), P(cx, cy, ri, a1)
    d = f"M{f(o0)} A{ro:.2f} {ro:.2f} 0 {large} {sweep} {f(o1)} "
    d += f"A{h} {h} 0 0 {sweep} {f(i1)} " if caps else f"L{f(i1)} "
    d += f"A{ri:.2f} {ri:.2f} 0 {large} {1 - sweep} {f(i0)} "
    d += f"A{h} {h} 0 0 {sweep} {f(o0)} Z" if caps else "Z"
    return d


def svg(word, mode, color="#000", title="chanx", dot_color=None):
    lines, arcs, rings, dots, W = geometry(word)
    h = SW / 2
    if word:
        vb = (0, ASC - h - 6, W, BASE - (ASC - h - 6) + 6)
    else:
        size = max(W, XH + 2 * 6)
        vb = (-(size - W) / 2, MY - size / 2, size, size)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]:.1f} {vb[1]:.1f} {vb[2]:.1f} {vb[3]:.1f}">',
           f"  <title>{title}</title>"]
    if mode == "stroke":
        d = [f"M{f(a)} L{f(b)}" for a, b in lines]
        for cx, cy, r, a0, a1, _ in arcs:
            sweep = 1 if a1 > a0 else 0
            large = 1 if abs(a1 - a0) > 180 else 0
            d.append(f"M{f(P(cx, cy, r, a0))} A{r:.2f} {r:.2f} 0 {large} {sweep} {f(P(cx, cy, r, a1))}")
        out.append(f'  <g fill="none" stroke="{color}" stroke-width="{SW}" stroke-linecap="round">')
        out.append(f'    <path d="{" ".join(d)}"/>')
        out += [f'    <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}"/>' for cx, cy, r in rings]
        out.append("  </g>")
    else:
        d = [capsule(a, b, h) for a, b in lines]
        d += [band(cx, cy, r, a0, a1, caps, h) for cx, cy, r, a0, a1, caps in arcs]
        # One element per shape: overlapping outlines in a single path can cancel under the fill rule.
        out.append(f'  <g fill="{color}">')
        out += [f'    <path d="{x}"/>' for x in d]
        out.append("  </g>")
        for cx, cy, r in rings:
            out.append(f'  <path fill="{color}" fill-rule="evenodd" d="M{cx + r + h:.2f} {cy:.2f} a{r + h:.2f} {r + h:.2f} 0 1 0 {-2 * (r + h):.2f} 0 a{r + h:.2f} {r + h:.2f} 0 1 0 {2 * (r + h):.2f} 0 Z M{cx + r - h:.2f} {cy:.2f} a{r - h:.2f} {r - h:.2f} 0 1 0 {-2 * (r - h):.2f} 0 a{r - h:.2f} {r - h:.2f} 0 1 0 {2 * (r - h):.2f} 0 Z"/>')
    out += [f'  <circle fill="{dot_color or color}" cx="{cx:.2f}" cy="{cy:.2f}" r="{DOT:.2f}"/>' for cx, cy in dots]
    out.append("</svg>")
    return "\n".join(out) + "\n"


NAVY, SKY, WHITE = "#1e3a8a", "#0b9ad8", "#ffffff"


def tile_svg(bg=NAVY, fg=WHITE, dot=SKY, radius=56, fill=0.84, title="chanx"):
    """The small-size cut on a square tile, for favicons and app icons."""
    import re
    global SW, R, DOT, HUB_GAP, G
    saved = SW, R, DOT, HUB_GAP, G
    SW = 30; R = XH / 2 - SW / 2; DOT = SW * 0.62; HUB_GAP = SW * 1.25; G = 20
    mark = svg(False, "outline", fg, dot_color=dot)
    SW, R, DOT, HUB_GAP, G = saved
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', mark).group(1).split()]
    body = re.search(r"<title>chanx</title>(.*)</svg>", mark, re.S).group(1)
    sc = 256 * fill / vb[2]
    tx = (256 - vb[2] * sc) / 2 - vb[0] * sc
    ty = (256 - vb[3] * sc) / 2 - vb[1] * sc
    corner = f' rx="{radius}"' if radius else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">\n  <title>{title}</title>\n'
            f'  <rect width="256" height="256"{corner} fill="{bg}"/>\n'
            f'  <g transform="translate({tx:.2f} {ty:.2f}) scale({sc:.4f})">{body}</g>\n</svg>\n')


if __name__ == "__main__":
    from common import save, social_card
    for word, name in ((True, "chanx-wordmark"), (False, "cx-symbol")):
        save("chanx", f"{name}.svg", svg(word, "outline", NAVY, dot_color=SKY))
        save("chanx", f"{name}-dark.svg", svg(word, "outline", WHITE, dot_color=SKY))
        for variant, colour in (("black", "#000000"), ("white", WHITE), ("mono-1e3a8a", NAVY)):
            save("chanx", f"{name}-{variant}.svg", svg(word, "outline", colour))
    save("chanx", "cx-app-icon.svg", tile_svg())
    save("chanx", "maskable.svg", tile_svg(radius=0, fill=0.6))
    # The card of chanx.dev itself; the Python project keeps its own.
    social_card("chanx", svg(True, "outline", WHITE, dot_color=SKY), "Typed WebSockets, one protocol.",
                "Python · TypeScript · Go · Rust")
