// The Rust demo: the handler of src/main.rs, the AsyncAPI docs the running server serves,
// chanx-codegen writing a client from them, and the compiler rejecting a typo in
// src/bin/bot/main.rs. Code and output come from the real files and commands.
import { spawn } from 'node:child_process';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';

const BASE = 'http://localhost:8000';
const CLIENT_DIR = 'src/bin/bot/chat_client';
const SEND = 'chat.send(ChatMessage { payload: ChatPayload { text: "hi".into() } }).await';
const TYPO = SEND.replace('{ text:', '{ txt:');

export default async function (rec) {
  rec.run('cargo', ['build', '--quiet', '--bin', 'chat']);
  const server = spawn('cargo', ['run', '--quiet', '--bin', 'chat'], { cwd: rec.project, stdio: 'ignore' });
  try {
    await until(() => fetch(`${BASE}/asyncapi.json`).then((r) => r.ok, () => false));
    const error = compileError(rec);
    await record(rec, error);
  } finally {
    server.kill();
  }
}

// The error the compiler gives for the typo, read from cargo before recording.
function compileError(rec) {
  rec.run('chanx-codegen', ['-o', CLIENT_DIR, `${BASE}/asyncapi.json`]);
  const bot = rec.read('src/bin/bot/main.rs');
  const path = join(rec.project, 'src/bin/bot/main.rs');
  writeFileSync(path, bot.replace(SEND, TYPO));
  let output = '';
  try {
    rec.run('cargo', ['build', '--quiet', '--bin', 'bot', '--message-format', 'json']);
  } catch (failed) {
    output = failed.stdout;
  } finally {
    writeFileSync(path, bot);
  }
  const message = output.split('\n').filter(Boolean).map((l) => JSON.parse(l))
    .find((m) => m.reason === 'compiler-message' && m.message.level === 'error')?.message;
  if (!message) throw new Error('the typo compiled: the demo would show nothing');
  return { text: message.message, code: message.code?.code };
}

async function record(rec, error) {
  // 1. The handler, typed into a file that already has its messages.
  const main = rec.read('src/main.rs');
  const shown = main.slice(main.indexOf('#[derive'), main.indexOf('#[tokio::main]')).trimEnd() + '\n';
  const start = shown.indexOf('    #[ws_handler');
  const handler = shown.slice(start, shown.lastIndexOf('}'));
  await rec.show('editor', 'src/main.rs', '1. Write a typed handler in Rust');
  await rec.code(shown.slice(0, start) + '}\n', 'rust');
  await rec.cursor(-1, 1);
  await rec.poster();
  await rec.hold(1);
  await rec.type(handler, 24);
  await rec.hold(1.5);

  // 2. The docs page the server serves, opened on the message the handler accepts.
  // Shown first: the page lays out nothing while its frame is hidden.
  await rec.show('docs', 'localhost:8000/asyncapi', '2. chanx-rs generates AsyncAPI docs from it');
  await rec.docs.open(`${BASE}/asyncapi`);
  await rec.hold(1.2);
  await rec.docs.scrollTo('Accepts the following message:', 1.6);
  await rec.hold(0.6);
  await rec.docs.expand('[ChatMessage]');
  await rec.hold(0.6);
  await rec.docs.scrollTo('[ChatPayload]', 1.4, 120);
  await rec.hold(1.8);

  // 3. The generator, run for real against that server.
  const prompt = '<span class="prompt">~/chat $</span> ';
  const command = `chanx-codegen -o ${CLIENT_DIR} ${BASE}/asyncapi.json`;
  await rec.show('term', 'terminal', '3. Generate a typed Rust client from the spec');
  await rec.term.set(`${prompt}<span class="cursor"> </span>`);
  await rec.hold(0.6);
  await rec.term.type(prompt, command);
  await rec.hold(0.4);
  const output = rec.run('chanx-codegen', ['-o', CLIENT_DIR, `${BASE}/asyncapi.json`], { stdio: ['ignore', 'pipe', 'pipe'] })
    || '';
  let screen = `${prompt}${command}\n`;
  for (const line of output.trimEnd().split('\n')) {
    screen += `<span class="out">${line}</span>\n`;
    await rec.term.set(screen);
    await rec.hold(0.15);
  }
  await rec.term.set(`${screen}${prompt}<span class="cursor"> </span>`);
  await rec.hold(1.6);

  // 4. The generated client in use: the typo does not compile.
  const bot = rec.read('src/bin/bot/main.rs');
  await rec.show('editor', 'src/bin/bot/main.rs', '4. Use it: a mistake fails to compile');
  await rec.code(bot.replace(SEND, ''), 'rust');
  await rec.cursor(-2, 5);
  await rec.hold(1);
  await rec.type(TYPO, 20);
  await rec.hold(0.5);
  await rec.mark('txt', error.text, 'rustc', error.code);
  await rec.hold(0.6);
  await rec.hover();
  await rec.hold(3.4);
  await rec.clearMarks();
  await rec.select('txt');
  await rec.hold(0.3);
  await rec.type('text', 10);
  await rec.hold(1.8);
}

async function until(ready) {
  for (let i = 0; i < 600; i++) {
    if (await ready()) return;
    await new Promise((r) => setTimeout(r, 500));
  }
  throw new Error('the server did not start');
}
