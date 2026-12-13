// Records a language's demo video: `node record.mjs rust` writes out/rust.mp4, out/rust.gif
// and out/rust.jpg. Each frame is a screenshot of stage.html, so the timing never depends on
// how fast the machine is. See README.md.
import { execFileSync, spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import http from 'node:http';
import { dirname, extname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const here = dirname(fileURLToPath(import.meta.url));
const lang = process.argv[2];
if (!lang) throw new Error('usage: node record.mjs <language>, such as rust');
const project = join(here, lang);
const script = (await import(join(project, 'script.mjs'))).default;
const FPS = 24;

const types = { '.html': 'text/html', '.mjs': 'text/javascript', '.js': 'text/javascript' };
const files = http.createServer((req, res) => {
  try {
    const path = join(here, decodeURIComponent(new URL(req.url, 'http://x').pathname));
    const body = readFileSync(path);
    res.writeHead(200, { 'content-type': types[extname(path)] ?? 'application/octet-stream' });
    res.end(body);
  } catch {
    res.writeHead(404).end();
  }
});
files.listen(0, '127.0.0.1');
await once(files, 'listening');

const out = join(here, 'out');
mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage({ viewport: { width: 1600, height: 700 } });
await page.goto(`http://127.0.0.1:${files.address().port}/stage.html`);
await page.evaluate(() => window.stageReady);

// One pass writes the MP4 and a lossless copy for the GIF: made from the MP4, the GIF would
// carry its compression noise into every frame and grow several times larger.
const lossless = join(out, `${lang}.lossless.mkv`);
const ffmpeg = spawn('ffmpeg', [
  '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
  '-map', '0', '-c:v', 'libx264', '-preset', 'slow', '-crf', '33', '-tune', 'stillimage', '-pix_fmt', 'yuv420p',
  '-movflags', '+faststart', join(out, `${lang}.mp4`),
  '-map', '0', '-c:v', 'ffv1', lossless,
], { stdio: ['pipe', 'inherit', 'inherit'] });

let frames = 0;
let seed = 7;
const random = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

const rec = {
  project,
  read: (file) => readFileSync(join(project, file), 'utf8'),
  // Runs a command in the project and returns what it printed.
  run: (cmd, args, options = {}) =>
    execFileSync(cmd, args, { cwd: project, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], ...options }),

  async frame() {
    await page.evaluate(() => window.stage.painted());
    const shot = await page.screenshot({ type: 'png' });
    if (!ffmpeg.stdin.write(shot)) await once(ffmpeg.stdin, 'drain');
    frames++;
    return shot;
  },
  async hold(seconds) {
    for (let i = Math.round(seconds * FPS); i > 0; i--) await rec.frame();
  },
  // The poster is what a page shows before the video plays: the first frame, in the others.
  async poster() {
    await page.evaluate(() => window.stage.painted());
    writeFileSync(join(out, `${lang}.jpg`), await page.screenshot({ type: 'jpeg', quality: 90 }));
  },
  stage: (fn, ...args) => page.evaluate(fn, args),

  show: (pane, file, caption) => page.evaluate(([p, f, c]) => window.stage.show(p, f, c), [pane, file, caption]),
  code: (text, language) => page.evaluate(([t, l]) => window.stage.setCode(t, l), [text, language]),
  // Puts the cursor on a line counted from the end (-1 is the last full line), at a column.
  cursor: (fromEnd, column) => page.evaluate(([l, c]) => window.stage.cursor(l, c), [fromEnd, column]),
  select: (text) => page.evaluate((t) => window.stage.select(t), text),
  mark: (text, message, source, code) =>
    page.evaluate(([t, m, s, c]) => window.stage.mark(t, m, s, c), [text, message, source, code]),
  hover: () => page.evaluate(() => window.stage.hover()),
  clearMarks: () => page.evaluate(() => window.stage.clearMarks()),

  // Types into the editor at about `cps` characters a second, unevenly, as a hand does.
  async type(text, cps = 22) {
    let due = 0;
    for (const ch of text) {
      await page.evaluate((c) => window.stage.type(c), ch);
      due += (0.55 + random() * 0.9) / cps;
      while (due >= 1 / FPS) {
        await rec.frame();
        due -= 1 / FPS;
      }
    }
    await rec.frame();
  },

  term: {
    set: (html) => page.evaluate((h) => window.stage.term.set(h), html),
    // Types a command after the prompt, with the block cursor at its end.
    async type(prompt, command, cps = 30) {
      let due = 0;
      for (let i = 0; i <= command.length; i++) {
        await rec.term.set(`${prompt}${escape(command.slice(0, i))}<span class="cursor"> </span>`);
        due += (0.55 + random() * 0.9) / cps;
        while (due >= 1 / FPS) {
          await rec.frame();
          due -= 1 / FPS;
        }
      }
    },
  },

  docs: {
    frame: () => page.frames().find((f) => f.parentFrame() === page.mainFrame() && f.url().startsWith('http')),
    async open(url) {
      await page.evaluate((u) => { document.querySelector('#docs iframe').src = u; }, url);
      await page.waitForFunction((u) => document.querySelector('#docs iframe').src === u, url);
      let frame;
      while (!(frame = page.frames().find((f) => f.url() === url))) await page.waitForTimeout(100);
      await frame.waitForFunction(() => document.body.innerText.includes('Operations'), null, { timeout: 60000 });
    },
    // Scrolls the docs so the first element holding `text` sits `margin` px below the top.
    async scrollTo(text, seconds, margin = 20) {
      const frame = rec.docs.frame();
      const [from, to] = await frame.evaluate(([t, m]) => {
        const el = [...document.querySelectorAll('body *')].find((e) => e.children.length === 0 && e.textContent.includes(t));
        return [scrollY, scrollY + el.getBoundingClientRect().top - m];
      }, [text, margin]);
      const steps = Math.round(seconds * FPS);
      for (let i = 1; i <= steps; i++) {
        const k = i / steps;
        const ease = k < 0.5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2;
        await frame.evaluate((y) => scrollTo(0, y), from + (to - from) * ease);
        await rec.frame();
      }
    },
    // Clicks the "Expand all" of the box that names `title`, such as "[ChatMessage]".
    expand: (title) => rec.docs.frame().evaluate((t) => {
      const box = [...document.querySelectorAll('body *')].find((e) => e.children.length === 0 && e.textContent.includes(t));
      let node = box;
      while (node && ![...node.querySelectorAll('button')].some((b) => b.textContent.includes('Expand all'))) node = node.parentElement;
      [...node.querySelectorAll('button')].find((b) => b.textContent.includes('Expand all')).click();
    }, title),
  },
};

const escape = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');

try {
  await script(rec);
} finally {
  ffmpeg.stdin.end();
  await once(ffmpeg, 'close');
  await browser.close();
  files.close();
}
// The GIF for READMEs, where a video does not play: 1200px wide at 12 frames a second.
execFileSync('ffmpeg', [
  '-v', 'error', '-y', '-i', lossless, '-filter_complex',
  'fps=12,scale=1200:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=64:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle',
  join(out, `${lang}.gif`),
]);
rmSync(lossless);
console.log(`wrote out/${lang}.mp4 (${(frames / FPS).toFixed(1)}s) out/${lang}.gif and out/${lang}.jpg`);
