// Draws any moment of the film. seek(t) puts everything where it belongs at second t, so every frame is exact and motion never stutters.
import { slides } from './slides.js';
const { film, facts } = window.DATA, $ = s => document.querySelector(s);
const clamp = x => Math.min(1, Math.max(0, x));
const out = x => 1 - (1 - clamp(x)) ** 4;                                        // arrives softly
const both = x => { x = clamp(x); return x < .5 ? 8 * x ** 4 : 1 - (-2 * x + 2) ** 4 / 2; }; // leaves and arrives softly
const soft = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const mix = (a, b, k) => a + (b - a) * k, r = n => Math.round(n * 1000) / 1000;
const make = (tag, cls, parent) => { const e = document.createElement(tag); if (cls) e.className = cls; parent?.append(e); return e; };

// Only touches what changed. If nothing did, the last frame is used again.
let dirty = false; const last = new WeakMap();
function set(el, props) {
  const was = last.get(el) ?? {}; last.set(el, was);
  for (const k in props) if (was[k] !== props[k]) { was[k] = props[k]; dirty = true; if (k === 'text') el.textContent = props[k]; else el.style[k] = props[k]; }
}

{ // a little fixed grain keeps the dark background free of visible bands
  const g = $('#grain').getContext('2d'), d = g.createImageData(1920, 1080); let x = 7;
  for (let i = 0; i < d.data.length; i += 4) { x = (x * 1103515245 + 12345) & 0x7fffffff; const v = (x >> 16) & 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
  g.putImageData(d, 0, 0);
}
const bars = film.chapters.filter(c => !c.opening).map(() => make('b', '', make('i', '', $('#bar'))));
const CURSOR = '<svg width="26" height="30" viewBox="0 0 26 30"><path d="M2 2v21l5.4-4.6 3.6 8.2 4-1.8-3.6-8H19z" fill="#fff" stroke="oklch(22% .05 195)" stroke-width="1.8" stroke-linejoin="round"/></svg>';

const views = film.chapters.flatMap(c => c.views.map((v, i) => ({ ...v, c, i, count: c.views.length, dir: `shots/${c.id}/` })));
for (const v of views) v.ops = (v.beats).flatMap(b => (b.ops ?? []).map(o => ({ ...o, t: b.start + o.t })));

function build(v) {
  v.el = make('div', `view${v.phone ? ' phone' : ''}`, $('#views'));
  if (v.slide) {
    const s = make('div', 'slide', v.el); s.innerHTML = slides[v.slide](facts);
    v.parts = [...s.querySelectorAll('[data-b]')].map(el => ({ el, t: v.beats[el.dataset.b].start + Number(el.dataset.d) * .13 - (el.dataset.b === '0' ? .35 : 0), wire: 'line' in el.dataset, grow: el.dataset.grow }));
    v.count2 = s.querySelector('[data-count]'); v.roll = s.querySelector('[data-roll]');
    return;
  }
  const win = make('div', 'win', v.el), cam = make('div', 'cam', win);
  v.k = (v.phone ? 438 : 1600) / v.size.width;
  v.box = v.phone ? { w: 438, h: 894 } : { w: 1600, h: 900 };
  Object.assign(v, { cam, imgs: make('div', '', cam), ring: make('div', 'ring', cam), cur: make('div', 'cur', cam), cache: new Map() });
  v.ripple = make('div', 'ripple', v.cur); v.arrow = make('div', '', v.cur); v.arrow.innerHTML = CURSOR; v.arrow.style.transformOrigin = '2px 2px';
  v.dim = make('div', 'dim', win); v.menu = make('img', '', cam); v.menu.style.width = `${v.size.width}px`; v.paper = make('div', 'paper', win); v.paperImg = make('img', '', v.paper);
  if (v.phone) { v.arrow.style.display = 'none'; v.pointEls = v.points.map(p => { const e = make('div', '', null); e.textContent = p; return e; }); make('div', 'points', v.el).append(...v.pointEls); }
}
async function image(v, file, tall) {
  let im = v.cache.get(file);
  if (!im) {
    im = new Image(); im.src = v.dir + file; im.style.width = `${v.size.width}px`; im.style.display = 'none';
    v.cache.set(file, im); v.imgs.append(im);
    if (v.cache.size > 14) { const [old, e] = v.cache.entries().next().value; e.remove(); v.cache.delete(old); }
  } else { v.cache.delete(file); v.cache.set(file, im); }
  await im.decode();
  return im;
}

async function drawApp(v, t) {
  const shots = [{ t: -1, dur: .01, file: v.first }, ...v.ops.filter(o => o.kind === 'shot')];
  let i = shots.findLastIndex(o => o.t <= t); if (i < 0) i = 0;
  const now = shots[i], k = now.cut ? 1 : soft((t - now.t) / now.dur), shown = new Map();
  if (k < 1 && i > 0) shown.set(await image(v, shots[i - 1].file), { opacity: 1, y: 0, z: 1 });
  shown.set(await image(v, now.file), { opacity: k, y: 0, z: 2 });
  const sc = v.ops.find(o => o.kind === 'scroll' && t >= o.t && t < o.t + o.dur);
  if (sc) shown.set(await image(v, sc.tall), { opacity: 1, y: -mix(sc.from, sc.to, both((t - sc.t) / sc.dur)), z: 3 });
  for (const im of v.cache.values()) { const s = shown.get(im); set(im, s ? { display: 'block', opacity: r(s.opacity), zIndex: s.z, transform: `translateY(${r(s.y)}px)` } : { display: 'none' }); }
  if (sc?.menu) { const src = v.dir + now.file; if (v.menuSrc !== src) { v.menuSrc = src; v.menu.src = src; } await v.menu.decode(); }
  set(v.menu, { display: sc?.menu ? 'block' : 'none', zIndex: 4, clipPath: sc?.menu ? `inset(0 ${v.size.width - sc.menu.w}px ${v.size.height - sc.menu.h}px 0)` : 'none' });
  set(v.ring, { zIndex: 5 }); set(v.cur, { zIndex: 6 });

  let x = v.size.width * .62, y = v.size.height * .72, cam = { x: v.size.width / 2, y: v.size.height / 2, scale: 1 }, ring = null, ringOn = 0, press = 0, paper = null, paperOn = 0;
  for (const o of v.ops) {
    if (o.t > t) break;
    const p = (t - o.t) / o.dur;
    if (o.kind === 'move') { const e = both(p); x = mix(x, o.x, e); y = mix(y, o.y, e); }
    if (o.kind === 'press') press = (t - o.t) / .55;
    if (o.kind === 'zoom') { const e = both(p); cam = { x: mix(cam.x, o.x, e), y: mix(cam.y, o.y, e), scale: mix(cam.scale, o.scale, e) }; }
    if (o.kind === 'ring') { ring = o; ringOn = soft(p); }
    if (o.kind === 'unring') ringOn = 1 - soft(p);
    if (o.kind === 'paper') { paper = o; paperOn = out(p); }
    if (o.kind === 'unpaper') paperOn = 1 - soft(p);
  }
  // The camera brings its subject towards the middle, but never shows past the edge of the screen.
  const s = v.k * cam.scale, px = Math.min(0, Math.max(v.box.w - v.size.width * s, v.box.w / 2 - cam.x * s)), py = Math.min(0, Math.max(v.box.h - v.size.height * s, v.box.h / 2 - cam.y * s));
  set(v.cam, { transform: `translate(${r(px)}px,${r(py)}px) scale(${r(s)})`, width: `${v.size.width}px`, height: `${v.size.height}px` });
  set(v.cur, { transform: `translate(${r(x)}px,${r(y)}px)` });
  set(v.arrow, { transform: `scale(${r(press > 0 && press < 1 ? 1 - .16 * Math.sin(Math.PI * clamp(press * 2)) : 1)})` });
  set(v.ripple, { opacity: r(press > 0 && press < 1 ? .9 * (1 - press) : 0), transform: `scale(${r(press > 0 && press < 1 ? .3 + out(press) : .3)})` });
  if (ring) set(v.ring, { left: `${ring.x}px`, top: `${ring.y}px`, width: `${ring.w}px`, height: `${ring.h}px`, transform: `scale(${r(1 + .03 * (1 - ringOn))})` });
  set(v.ring, { opacity: r(ringOn) });
  if (paper && paperOn > 0) { if (!v.paperImg.src) v.paperImg.src = v.dir + paper.file; await v.paperImg.decode(); }
  set(v.paper, { opacity: r(paperOn), transform: `translateY(${r(60 * (1 - paperOn))}px)` }); set(v.dim, { opacity: r(paperOn) });
  v.pointEls?.forEach((e, n) => { const p = out((t - v.beats[n].start) / .8); set(e, { opacity: r(p), transform: `translateX(${r(40 * (1 - p))}px)` }); });
  for (const o of shots.slice(i + 1, i + 4)) image(v, o.file).catch(() => {}); // ready before they are needed
}

function drawSlide(v, t) {
  for (const { el, t: from, wire, grow } of v.parts) {
    const p = (t - from) / .85;
    if (wire) set(el, { strokeDashoffset: r(1 - both(p * .9)), opacity: p > 0 ? 1 : 0 });
    else if (grow) set(el, { transform: `scaleX(${r(grow * out(p * .7))})`, opacity: 1 });
    else set(el, { opacity: r(soft(p * 1.3)), transform: `translateY(${r(26 * (1 - out(p)))}px)` });
  }
  if (v.count2) set(v.count2, { text: String(Math.round(v.count2.dataset.count * out((t - v.beats[0].start) / 2.4))) });
  if (v.roll) { v.rollBy ??= v.roll.scrollHeight - 740; set(v.roll, { transform: `translateY(${r(80 - (v.rollBy) * soft((t - v.start) / (v.end - v.start)))}px)` }); }
}

const T = 1.25, glide = x => { x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10); }; // how long one view takes to give way to the next
let labelText, labelW = 0;
async function seek(t) {
  dirty = false;
  for (const v of views) {
    const first = v.i === 0, end = v.i === v.count - 1, from = v.start + (first ? .2 : -T / 2), to = v.end + (end ? .7 : T / 2);
    if (t < from || t > to) { if (v.el) { v.el.remove(); v.el = null; v.cache = null; dirty = true; } continue; }
    if (!v.el) { build(v); dirty = true; }
    let o = 1, x = 0, y = 0, s = 1;
    const a = (t - from) / (first ? 1.1 : T), b = (t - (end ? v.end : v.end - T / 2)) / (end ? .5 : T);
    if (a < 1) { if (first) { o = soft(a * 1.4); y = 90 * (1 - out(a)); s = .95 + .05 * out(a); } else x = 1800 * (1 - glide(a)); }
    if (b > 0) { if (end && v.slide === 'outro') { /* stays to the end */ } else if (end) { o *= 1 - soft(b * 1.15); y -= 60 * both(b); s *= 1 - .03 * both(b); } else x -= 1800 * glide(b); }
    set(v.el, { opacity: r(o), transform: `translate(${r(x)}px,${r(y)}px) scale(${r(s)})` });
    if (v.slide) drawSlide(v, t); else await drawApp(v, t);
  }

  // The chapter title waits in the middle, then shrinks into the corner and becomes the label under the screen.
  const c = film.chapters.findLast(x => t >= x.start - .1) ?? film.chapters[0], n = film.chapters.indexOf(c);
  if (labelText !== c.title) { labelText = c.title; $('#label').textContent = c.title; labelW = $('#label').offsetWidth; dirty = true; $('#title p').textContent = c.sub; }
  const enter = (t - c.start - .3) / .8, shrink = both((t - c.open + .55) / 1.15), leave = (t - c.end) / .5, size = mix(1, .3, shrink);
  const outro = n === film.chapters.length - 1 ? soft((t - c.views.at(-1).start + .4) / .6) : 0;
  const lx = mix(960 - labelW / 2, 160, shrink), ly = mix(450, 963, shrink) + 46 * (1 - out(enter)) * (1 - shrink);
  set($('#label'), { transform: `translate(${r(lx)}px,${r(ly - 20 * soft(leave))}px) scale(${r(size)})`, opacity: r(soft(enter * 1.4) * (1 - soft(leave)) * (1 - outro)), color: `color-mix(in oklch, oklch(97% .012 195), oklch(84% .05 195) ${Math.round(shrink * 100)}%)` });
  const sub = soft((t - c.start - .55) / .7) * (1 - soft((t - c.open + .6) / .45));
  set($('#title p'), { opacity: r(sub), transform: `translateY(${r(26 * (1 - out((t - c.start - .55) / 1)))}px)` });
  const no = n; // the opening is not numbered
  set($('#part'), { text: no ? `Part ${no} of ${film.chapters.length - 1}` : 'Made-up sample data', opacity: r(soft((t - c.open) / .6) * (1 - soft(leave)) * (1 - outro)) });

  const beats = c.views.flatMap(v => v.beats), bi = beats.findLastIndex(b => t >= b.start - .2), box = $('#caption');
  const want = bi < 0 ? [] : [bi - 1, bi].filter(i => i >= 0);
  for (const e of [...box.children]) if (e.dataset.c !== c.id || !want.includes(Number(e.dataset.i))) { e.remove(); dirty = true; }
  for (const i of want) {
    let e = [...box.children].find(x => x.dataset.i === String(i));
    if (!e) { e = make('span', '', box); e.dataset.i = i; e.dataset.c = c.id; e.textContent = beats[i].caption; dirty = true; }
    const p = (t - beats[i].start + .2) / .6, q = i < bi ? (t - beats[bi].start + .2) / .4 : leave;
    set(e, { opacity: r(soft(p) * (1 - soft(q * 1.4)) * (1 - outro)), transform: `translateY(${r(16 * (1 - out(p)) - 12 * soft(q))}px)` });
  }
  bars.forEach((b, i) => { const ch = film.chapters[i + 1]; set(b, { transform: `scaleX(${t >= ch.end ? 1 : t <= ch.start ? 0 : Math.round(400 * (t - ch.start) / (ch.end - ch.start)) / 400})` }); });
  set($('#bar'), { opacity: r(soft(t / 1.2) * (1 - soft((t - film.total + 1.2) / 1))) });
  if (t > film.total - 1.3) set($('#views'), { opacity: r(1 - soft((t - film.total + 1.3) / 1.1)) });
  return dirty;
}
await document.fonts.ready;
window.seek = seek;
window.ready = true;
