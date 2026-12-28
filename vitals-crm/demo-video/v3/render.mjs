// Draws the film from the pictures, plans and voice, with several browsers side by side.
//   node render.mjs <work folder> stills 3.5 60 ...     single frames to look at, in <work>/stills
//   node render.mjs <work folder> film [frames per second] [workers]
import { createRequire } from 'node:module';
import { createServer } from 'node:http';
import { spawn, execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { dirname, join, extname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chapters } from './story.mjs';
import { timeline } from './timeline.mjs';

const { chromium } = createRequire(import.meta.url)('playwright');
const here = dirname(fileURLToPath(import.meta.url)), [work, mode, ...rest] = process.argv.slice(2);
const film = timeline(chapters.map(c => JSON.parse(readFileSync(join(work, 'shots', c.id, 'plan.json'), 'utf8'))));
writeFileSync(join(work, 'film.json'), JSON.stringify(film));
const data = JSON.stringify({ film, facts: JSON.parse(readFileSync(join(work, 'facts.json'), 'utf8')) });
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png' };
const server = createServer((req, res) => {
  const path = decodeURIComponent(req.url.split('?')[0]).slice(1), file = path.startsWith('shots/') ? join(work, path) : join(here, path);
  try { const body = readFileSync(file); res.writeHead(200, { 'content-type': TYPES[extname(file)] ?? 'text/plain', 'cache-control': 'max-age=9999' }); res.end(body); } catch { res.writeHead(404); res.end(); }
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));

async function stage() {
  const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('pageerror', e => console.log('STAGE ERROR', e.message)); page.on('console', m => m.type() === 'error' && !/favicon/.test(m.location().url) && console.log('STAGE', m.text()));
  await page.addInitScript(d => { window.DATA = JSON.parse(d); }, data);
  await page.goto(`http://127.0.0.1:${server.address().port}/stage.html`);
  await page.waitForFunction(() => window.ready);
  const cdp = await page.context().newCDPSession(page);
  const frame = async () => Buffer.from((await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 95, optimizeForSpeed: true })).data, 'base64');
  return { browser, page, frame, seek: t => page.evaluate(t => window.seek(t), t) };
}

if (mode === 'stills') {
  mkdirSync(join(work, 'stills'), { recursive: true });
  const s = await stage();
  for (const t of rest.map(Number)) { await s.seek(t); writeFileSync(join(work, 'stills', `${t.toFixed(2).padStart(7, '0')}.jpg`), await s.frame()); }
  await s.browser.close();
} else {
  const fps = Number(rest[0] ?? 60), workers = Number(rest[1] ?? 4), frames = Math.ceil(film.total * fps), parts = join(work, 'parts');
  mkdirSync(parts, { recursive: true });
  // Pieces of about 20 seconds; a finished piece is kept, so a stopped run can go on where it was.
  const size = fps * 20, jobs = []; for (let a = 0; a < frames; a += size) jobs.push([a, Math.min(a + size, frames)]);
  const name = a => join(parts, `${String(a).padStart(6, '0')}.mp4`), todo = jobs.filter(([a]) => !existsSync(name(a))), t0 = Date.now(); let done = 0, drawn = 0;
  await Promise.all(Array.from({ length: workers }, async () => {
    const s = await stage();
    for (let job; (job = todo.shift());) {
      const [a, b] = job, tmp = name(a).replace('.mp4', '.part.mp4');
      const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'mjpeg', '-framerate', fps, '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', fps * 2, '-threads', 2, tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
      let buf;
      for (let f = a; f < b; f++) { if ((await s.seek(f / fps)) || !buf) { buf = await s.frame(); drawn++; } if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
      ff.stdin.end(); const code = await new Promise(r => ff.once('close', r)); if (code) throw new Error(`ffmpeg ${code}`);
      execFileSync('mv', [tmp, name(a)]);
      console.log(`${++done} pieces, ${drawn} drawn, ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    await s.browser.close();
  }));
  writeFileSync(join(work, 'parts.txt'), jobs.map(([a]) => `file '${name(a)}'`).join('\n'));
  console.log('all pieces done', frames, 'frames', film.total.toFixed(1), 's');
}
server.close();
