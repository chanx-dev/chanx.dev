# Demo videos

The videos in "From handler to typed client" on chanx.dev, and on each project's docs
home page. Each one shows four steps: write a handler, open the AsyncAPI docs the running
server serves, generate a client from them, and watch the compiler reject a typo in code
that uses the client.

Only the Rust video is recorded here so far. The Python, TypeScript and Go videos were
recorded in October 2026 by a script that was not kept; record them here too when they
next need to change.

## Record one

Needs Node 22, Google Chrome, ffmpeg, and the language's own tools. For Rust: cargo and
`cargo install chanx-codegen`, and port 8000 free.

```sh
cd demo
npm install
node record.mjs rust
```

It writes to `out/`:

| File | Is | Copy it to |
| --- | --- | --- |
| `rust.mp4` | the video, 1600 × 700 at 24 frames a second | `assets/demo/rust.mp4`, and `docs/public/chanx-rs-demo.mp4` in chanx-rs |
| `rust.jpg` | its first frame, shown until the video plays | `assets/demo/rust.jpg`, and `docs/public/chanx-rs-demo-poster.jpg` |
| `rust.gif` | the same at 1200px and 12 frames a second, for READMEs | `docs/public/chanx-rs-demo.gif` |

## How it works

- `<language>/` is a real project: the server, and the program that uses the generated
  client. The video shows its files, so what you see compiles.
- `<language>/script.mjs` is the storyboard. It starts the server, finds the compiler's
  real error for the typo, then drives the four steps. The terminal step runs the
  generator for real and shows what it printed.
- `stage.html` is what is filmed: a title bar, a Monaco editor, the docs page in a frame,
  and a terminal.
- `record.mjs` opens the stage in Chrome and screenshots it once per frame, so typing
  speed and pauses come out the same on any machine. It pipes the frames to ffmpeg.

To add a language, copy `rust/`, swap in that language's project and commands, and keep
the four captions in the same order.
