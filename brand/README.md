# Logo sources

The scripts that draw every chanx logo, and why it looks the way it does. Finished files and
usage rules live in each project's own brand folder; the logos here are the source for them.

## The idea

The logo is the word **chanx**, with **cx** as the short form. The letters are drawn, not typed.

- **c** holds a dot: a message to broadcast.
- **x** has a dot at its centre: a hub where channels meet and traffic flows both ways.
- Dots are messages. Letters stay navy (white on dark), and the dot colour marks the project.

| Project | Dots on light | Dots on dark and icons | Why |
|---|---|---|---|
| chanx (Python) | `#0B9AD8` sky | `#0B9AD8` sky | Blue family with the navy letters |
| chanx-js | `#B88300` amber | `#F7DF1E` yellow | JavaScript yellow; amber because yellow vanishes on white |
| chanx-kit | `#16A34A` green | `#22C55E` light green | |
| chanx-go | `#00837E` aqua | `#00A29C` light aqua | Go's brand aqua, darkened on light |
| chanx-rs | `#B7410E` rust | `#FF7A2F` light rust | Rust's orange, darkened on light |

Navy is `#1E3A8A`.

## What was tried and dropped (October 2026)

- **Abstract marks** (crossover, typed frame, broadcast, ripple): they read as generic code
  icons. The name itself turned out to be the stronger mark.
- **Arrows on the x:** replaced by the hub dot.
- **Several nested c's for broadcast:** replaced by one dot.
- **Indigo:** it only came from an early chanx-js icon. Blues won, then sky dots on navy.
- **Letters and dots in one colour:** more uniform, but the sky dots looked better.

## Make the files

Needs only Python 3:

```sh
cd brand
python3 chanx.py      # also chanx_js.py, chanx_kit.py, chanx_go.py, chanx_rs.py
```

SVGs land in `dist/<project>/`. PNG and ICO files are exported from them by hand, and
`social-card.png` is a 1280 × 640 screenshot of `dist/<project>/social.html`.

## Add a project

1. Copy `chanx_go.py`, draw the suffix letters in its geometry function and pick two dot colours.
2. Run it and check the icon at 16 px and the wordmark on white and on dark.
3. Copy the files into the project's brand folder, and the symbols into `assets/brand`.
4. Add the colours to the table above.

The original design work used the
[logo-design skill](https://github.com/kaankiziltug/logo-design-skill) for Claude.

## Drafts

`archive/` holds every early version and review board. It is gitignored, so it exists only on
the author's machine.
