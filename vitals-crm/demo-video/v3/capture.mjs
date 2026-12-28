// Drives the real app through the story and takes a sharp picture after every change, with a plan of when each one shows.
// The film is drawn later from these pictures (render.mjs), so the pointer, zooms and fades are smooth at 60 frames a second.
//   node capture.mjs <work folder> [chapter ids...]      Each chapter gets its own copy of the sample data, so chapters can run side by side.
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { createHash } from 'node:crypto';
import { copyFileSync, mkdirSync, rmSync, writeFileSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chapters } from './story.mjs';
import { totpAt } from '../../src/account.js';

const { chromium } = createRequire(import.meta.url)('playwright');
const here = dirname(fileURLToPath(import.meta.url)), app = join(here, '../..');
const [work, ...only] = process.argv.slice(2);
const PASSWORD = 'demo-password-local', DESK = { width: 1360, height: 765 }, PHONE = { width: 390, height: 780 };
const seconds = text => { const b = readFileSync(join(work, 'voice', `${createHash('sha1').update(text).digest('hex').slice(0, 12)}.wav`)); return (b.length - 44) / b.readUInt32LE(28); };
const round = n => Math.round(n * 1000) / 1000;

const list = chapters.map((c, n) => [c, n]).filter(([c]) => !only.length || only.includes(c.id));
let failed = 0;
for (const [chapter, n] of list) {
  try { await film(chapter, n); } catch (e) { failed++; console.log(`FAILED ${chapter.id}: ${e.message.split('\n').slice(0, 4).join(' | ')}`); }
}
process.exit(failed ? 1 : 0);

async function film(chapter, n) {
  const dir = join(work, 'shots', chapter.id), db = join(work, 'db', `${chapter.id}.db`), port = 3300 + n, base = `http://localhost:${port}`;
  rmSync(dir, { recursive: true, force: true }); mkdirSync(dir, { recursive: true }); mkdirSync(join(work, 'db'), { recursive: true });
  for (const end of ['', '-wal', '-shm']) rmSync(db + end, { force: true });
  copyFileSync(join(work, 'base.db'), db);
  const needsApp = chapter.views.some(v => !v.slide);
  const env = { ...process.env, PORT: port, DB_PATH: db, BACKUP_DIR: join(work, 'db', `${chapter.id}-backups`), PUBLIC_URL: base, ANTHROPIC_API_KEY: '', BOT_API_KEY: '' };
  const server = needsApp && spawn(process.execPath, ['server.js'], { cwd: app, env });
  const browser = needsApp && await chromium.launch({ args: ['--lang=en-GB'], env: { ...process.env, LANG: 'en_GB.UTF-8', LANGUAGE: 'en_GB' } });
  const plan = { id: chapter.id, title: chapter.title, sub: chapter.sub, opening: Boolean(chapter.opening), line: { text: chapter.line, dur: round(seconds(chapter.line)) }, views: [] };
  try {
    if (needsApp) for (let i = 0; ; i++) { try { await fetch(`${base}/healthz`); break; } catch (e) { if (i > 50) throw e; await new Promise(r => setTimeout(r, 100)); } }
    if (chapter.setup) { // orders made before the filming starts
      const page = await signedIn('admin', DESK);
      await chapter.setup((path, body, method = 'POST') => page.evaluate(async ([p, b, method]) => { const r = await fetch(`/api/${p}`, { method, headers: { 'content-type': 'application/json' }, body: JSON.stringify(b) }); if (!r.ok) throw new Error(await r.text()); }, [path, body, method]));
      await page.context().close();
    }
    for (const v of chapter.views) plan.views.push(v.slide ? slide(v) : await screen(v, plan.views.length));
  } finally { await browser?.close?.(); server?.kill?.(); }
  writeFileSync(join(dir, 'plan.json'), JSON.stringify(plan));
  const total = plan.views.reduce((t, v) => t + v.beats.reduce((s, b) => s + b.dur, 0), 0);
  console.log(`${chapter.id}: ${plan.views.length} views, ${plan.views.reduce((s, v) => s + (v.shots?.length ?? 0), 0)} pictures, ${total.toFixed(0)}s`);

  async function signedIn(who, viewport, phone) {
    const context = await browser.newContext({ viewport, deviceScaleFactor: phone ? 3 : 2, reducedMotion: 'reduce', hasTouch: Boolean(phone), locale: 'en-GB', timezoneId: 'Asia/Dubai' });
    const page = await context.newPage();
    page.setDefaultTimeout(5000);
    page.on('dialog', d => d.accept());
    page.on('pageerror', e => { failed++; console.log(`PAGE ERROR ${chapter.id}: ${e.message}`); });
    await page.addInitScript(() => { window.print = () => {}; });
    await page.goto(base);
    await page.waitForSelector('[name=email]');
    if (who === 'out') return page;
    const status = await page.evaluate(async ([email, password]) => (await fetch('/api/login', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ email, password }) })).status, [`${who}@example.test`, PASSWORD]);
    if (status !== 200) throw new Error(`sign-in as ${who}: ${status}`);
    await page.reload();
    await page.waitForSelector('.side');
    return page;
  }

  function slide(v) {
    return { slide: v.slide, beats: v.beats.map(([say, caption]) => { const voice = round(seconds(say)); return { say, caption, voice, dur: round(voice + .55), ops: [] }; }) };
  }

  async function screen(v, viewNo) {
    const size = v.phone ? PHONE : DESK;
    let page;
    if (v.join) { page = await signedIn('out', DESK); await page.goto(`${base}/join?ref=1`); } else page = await signedIn(v.app ?? v.phone, size, v.phone);
    if (v.start) { await page.evaluate(h => { location.hash = `#/${h}`; }, v.start); }
    const shots = [];
    let secret;
    /** Lets the screen settle, then takes a picture and returns its name. */
    const settle = async () => { await page.waitForLoadState('networkidle').catch(() => {}); await page.waitForTimeout(260); };
    const shoot = async (o = {}) => { const file = `${viewNo}-${String(shots.length).padStart(3, '0')}.png`; await page.screenshot({ path: join(dir, file), ...o }); shots.push(file); return file; };
    await settle();
    const first = await shoot();
    let mouse = { x: size.width * .62, y: size.height * .72 }, ops = [];
    const find = (what, i) => { const l = typeof what === 'string' ? page.locator(what) : page.locator(what.css); return typeof what === 'object' ? l.nth(what.i ?? i ?? 0) : l.first(); };
    const op = (kind, dur, more = {}) => ops.push({ kind, dur, ...more });
    const y = () => page.evaluate(() => scrollY);
    const change = async (fade = .3) => { await settle(); op('shot', fade, { file: await shoot() }); };

    /** Scrolls smoothly on film: one tall picture slides past, then the ordinary picture takes over. */
    const scrollTo = async to => {
      const from = await y(), max = await page.evaluate(() => document.documentElement.scrollHeight - innerHeight), target = Math.round(Math.max(0, Math.min(to, max)));
      if (Math.abs(target - from) < 4) return;
      // The menu stays put while the page moves, so it is left out of the tall picture and drawn on top (see stage.js).
      const menu = await page.evaluate(() => { const b = document.querySelector('.side')?.getBoundingClientRect(); return b && { w: b.width, h: Math.min(b.height, innerHeight) }; });
      await page.evaluate(() => { const css = new CSSStyleSheet(); css.replaceSync('.side, .side * { position: static !important } #toast { display: none !important }'); document.adoptedStyleSheets = [css]; });
      const tall = await shoot({ fullPage: true });
      await page.evaluate(() => { document.adoptedStyleSheets = []; });
      await page.evaluate(t => scrollTo(0, t), target);
      await page.waitForTimeout(120);
      op('scroll', Math.min(1.5, .7 + Math.abs(target - from) / 1400), { tall, menu, from, to: target, height: await page.evaluate(() => document.documentElement.scrollHeight) });
      op('shot', .01, { file: await shoot() });
    };
    const box = async (what, view = true) => {
      const el = find(what);
      await el.waitFor({ state: 'visible' });
      let b = await el.boundingBox();
      if (view && (b.y < 8 || b.y + Math.min(b.height, 200) > size.height - 12)) {
        if (await page.evaluate(() => document.querySelector('#dialog')?.open)) { // inside a dialog: let the dialog scroll
          await el.scrollIntoViewIfNeeded(); await change(.45);
        } else await scrollTo(await y() + b.y + Math.min(b.height, 300) / 2 - size.height * .5);
        b = await el.boundingBox();
      }
      return b;
    };
    const point = async what => {
      const b = await box(what);
      const to = { x: Math.round(b.x + Math.min(b.width * .5, 150)), y: Math.round(b.y + Math.min(b.height * .5, 90)) };
      const far = Math.hypot(to.x - mouse.x, to.y - mouse.y);
      if (far > 3) op('move', Math.min(1.05, .42 + far / 1500), { x: to.x, y: to.y });
      mouse = to;
      if (!v.phone) await page.mouse.move(to.x, to.y);
      return to;
    };
    const click = async what => {
      const at = await point(what);
      op('press', .2, at);
      await find(what).click();
      await change();
    };
    const a = {
      point, click,
      hold: async (w = 1) => op('hold', .35 * w, { weight: w }),
      async type(what, text, { pick, replace } = {}) {
        const at = await point(what), el = find(what);
        op('press', .15, at);
        await el.click();
        if (replace) await el.fill('');
        const step = text.length > 26 ? 3 : text.length > 12 ? 2 : 1;
        for (let i = 0; i < text.length; i += step) {
          await el.pressSequentially(text.slice(i, i + step));
          op('shot', .045 * step, { file: await shoot(), cut: true });
        }
        if (pick) await el.blur();
        await change(.2);
      },
      async clear(what) { await point(what); await find(what).fill(''); await change(); },
      async set(what, value) { const at = await point(what); op('press', .15, at); await find(what).fill(value); await change(.2); },
      async choose(what, value) { const at = await point(what); op('press', .2, at); await find(what).selectOption(value); await change(); },
      async file(what, name, text) { const at = await point(what); op('press', .2, at); await find(what).setInputFiles({ name, mimeType: 'text/csv', buffer: Buffer.from(text) }); await change(); },
      async ring(what) { const b = await box(what); const top = Math.max(b.y - 8, 6); op('ring', .4, { x: b.x - 8, y: top, w: b.width + 16, h: Math.min(b.y + b.height + 8, size.height - 6) - top }); },
      async unring() { op('unring', .3); },
      async zoom(what, scale) { const b = await box(what); op('zoom', 1.1, { x: b.x + b.width / 2, y: Math.min(Math.max(b.y + b.height / 2, 0), size.height), scale }); },
      async unzoom() { op('zoom', .9, { x: size.width / 2, y: size.height / 2, scale: 1 }); },
      async scroll(what) { const el = find(what); await el.waitFor(); const b = await el.boundingBox(); await scrollTo(await y() + b.y - 24); },
      async scrollBy(d) { await scrollTo(await y() + d); },
      async goto(hash) { await page.evaluate(h => { document.querySelector('#dialog')?.close(); location.hash = `#/${h}`; }, hash); await change(.5); },
      async nav(name) { await click(`nav a:text-is("${name}")`); },
      /** What comes out of the printer, for a "Print ..." button. */
      async paper(button) {
        await page.locator(`main button:has-text("${button}")`).first().click();
        await page.emulateMedia({ media: 'print' });
        await page.setViewportSize({ width: 700, height: 600 });
        await page.waitForTimeout(150);
        op('paper', .6, { file: await shoot(), w: 700, h: 600 });
      },
      async back() { await page.setViewportSize(size); await page.emulateMedia({ media: 'screen' }); await page.reload(); await page.waitForSelector('.side'); await settle(); op('unpaper', .45); op('shot', .01, { file: await shoot() }); },
      /** The six digits an authenticator app would show now. */
      async code(what) {
        secret ??= (await page.locator('#dialog .code').first().textContent()).trim();
        await a.type(what, String(totpAt(secret, Math.floor(Date.now() / 30000))));
      },
    };

    const beats = [];
    for (const [say, caption, act] of v.beats) {
      ops = [];
      await page.evaluate(() => { document.querySelector('#toast')?.classList.remove('show'); });
      await (act?.(a));
      if (ops.at(-1)?.kind === 'shot') op('hold', .8, { weight: 1 }); // time to see the result
      const voice = round(seconds(say)), natural = ops.reduce((t, o) => t + o.dur, 0), room = voice + .35;
      // Spare time goes to the pauses, so the pictures stay in step with the words. If there is too much to do, the pointer hurries a little.
      const spare = room - .25 - natural, weight = ops.reduce((t, o) => t + (o.weight ?? 0), 0) || 0;
      if (spare > 0) { if (weight) for (const o of ops) o.dur += (spare * .92) * (o.weight ?? 0) / weight; }
      const squeeze = spare < 0 ? Math.max(.8, (room - .25) / natural) : 1;
      let t = .15;
      for (const o of ops) { o.dur = round(o.dur * squeeze); o.t = round(t); t += o.dur; }
      const dur = round(Math.max(room + .2, t + .25));
      if (dur > voice + 2.2) console.log(`  slow: ${chapter.id} "${caption}" is ${(dur - voice).toFixed(1)}s longer than its words`);
      beats.push({ say, caption, voice, dur, ops: ops.filter(o => o.kind !== 'hold').map(({ weight: _, ...o }) => o) });
    }
    await page.context().close();
    return { app: true, phone: Boolean(v.phone), points: v.points, size, first, shots, beats };
  }
}
