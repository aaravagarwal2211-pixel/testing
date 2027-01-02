import { KINDS, OPTIONS, FIELDS, FIELD_LABELS, BODY_PRESETS, normalizeSpec, normalizeBody, range } from './spec.js';
import { draft, layout, metresNeeded, shrinkToFit } from './draft.js';
import { patternPdf, PAPER } from './pdf.js';
import { createViewer, paintFabric } from './garment3d.js';
import * as ai from './ai.js';
import { SAMPLE, SAMPLE_PLAN } from './sample.js';

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);

// What each kind of cloth usually measures, so nobody has to fetch a tape to get started.
const ITEMS = { 'Leftover fabric': [100, 100, 1], Curtain: [130, 210, 1], 'Bed sheet': [220, 240, 1], Shirt: [52, 65, 2], 'T-shirt': [48, 62, 2], Jeans: [28, 85, 4], Dress: [60, 95, 2], 'Dupatta or scarf': [90, 220, 1], Saree: [110, 520, 1], Tablecloth: [140, 180, 1] };
const CURRENCIES = ['INR', 'USD', 'EUR', 'GBP', 'AED', 'AUD', 'CAD', 'SGD'];
const zone = (() => { try { return Intl.DateTimeFormat().resolvedOptions().timeZone; } catch { return ''; } })();
const homeCurrency = /Kolkata|Calcutta/.test(zone) ? 'INR' : /London/.test(zone) ? 'GBP' : /^Europe/.test(zone) ? 'EUR' : /Dubai/.test(zone) ? 'AED' : /^Australia/.test(zone) ? 'AUD' : /Singapore/.test(zone) ? 'SGD' : /Toronto|Vancouver/.test(zone) ? 'CAD' : /^America/.test(zone) ? 'USD' : 'INR';

const COPY = {
  fabric: { h: 'What could this old cloth become?', p: 'Add a photo of a curtain, shirt or leftover piece. You get ideas that fit it, and a pattern for the one you like.', d: [['Photo of the cloth', 'Lay it flat in good light'], ['Close-up of its design', 'Optional, but it helps']], wish: 'Anything in mind? (optional)', ph: 'A summer dress for my sister, or leave this empty for ideas', go: 'Get ideas' },
  copy: { h: 'Found something you want to make?', p: 'Add any picture of a garment. It gets rebuilt in 3D, with a pattern in your size and a shopping list.', d: [['Picture of the garment', 'Choose, drop or paste it'], ['Your own fabric', 'Optional, to see it made in this']], wish: 'Anything to change? (optional)', ph: 'Shorter, no collar', go: 'Work out how to make it' },
};

// ---------- state ----------
const form = { tab: 'fabric', item: 'Curtain', cw: 130, cl: 210, cc: 1, wish: '', body: { ...BODY_PRESETS.M }, skill: 'beginner', machine: '1', currency: homeCurrency, have: '', paper: 'A4' };
const photos = { fabric: [null, null], copy: [null, null] }; // {blob, canvas, url}
let project = makeProject({ ...SAMPLE, plan: SAMPLE_PLAN });
let viewer = null, working = null, online = { ai: false, search: false }, derived = {};

function makeProject(p) {
  const spec = normalizeSpec(p.spec);
  return { id: p.id || Date.now().toString(36), title: p.title, about: p.about || '', example: !!p.example, spec,
    body: normalizeBody(p.body || form.body), cloth: p.cloth || null, own: !!p.own, roll: p.roll || 140, stretch: p.stretch || 'none', clothName: p.clothName || '', item: p.item || '',
    looks: p.looks || [], look: p.look || 0, report: p.report || null, garment: p.garment || null, ideas: p.ideas || null, pick: p.pick ?? -1,
    plan: p.plan || null, planFor: p.planFor || (p.plan ? key(spec) : ''), done: p.done || {}, prices: p.prices || null };
}
function key(spec) { return JSON.stringify({ ...spec, main: 0, accent: 0, pattern: 0 }); }
const activeLook = () => project.looks[project.look] || {};
const lookSpec = (spec = project.spec, l = activeLook()) => ({ ...spec, ...(l.main ? normalizeSpec({ ...spec, pattern: l.pattern, main: l.main, accent: l.accent }) : {}) });

// ---------- storage: this browser only ----------
const store = { get(k) { try { return JSON.parse(localStorage.getItem(`stitch.${k}`)); } catch { return null; } }, set(k, v) { try { localStorage.setItem(`stitch.${k}`, JSON.stringify(v)); return true; } catch { return false; } } };
const pack = (p) => ({ ...p, looks: p.looks.map(({ photo, ...l }) => l) });
async function unpack(p) {
  const q = makeProject(p);
  for (const l of q.looks) if (l.url) l.photo = await toCanvas(l.url).catch(() => null);
  return q;
}
let saveTimer;
function remember() { clearTimeout(saveTimer); saveTimer = setTimeout(() => { store.set('form', form); if (!project.example) store.set('current', pack(project)); }, 300); }

// ---------- pictures ----------
async function toCanvas(src, max = 1400) {
  const img = new Image();
  const url = typeof src === 'string' ? src : URL.createObjectURL(src);
  try { img.src = url; await img.decode(); } finally { if (typeof src !== 'string') URL.revokeObjectURL(url); }
  const k = Math.min(1, max / Math.max(img.naturalWidth, img.naturalHeight)), c = document.createElement('canvas');
  c.width = Math.max(1, Math.round(img.naturalWidth * k)); c.height = Math.max(1, Math.round(img.naturalHeight * k));
  c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
  return c;
}
async function addPhoto(slot, file) {
  if (!file) return;
  const tab = form.tab === 'copy' ? 'copy' : 'fabric';
  try {
    if (!file.type.startsWith('image/')) throw 0;
    const canvas = await toCanvas(file);
    const blob = await new Promise((r) => canvas.toBlob(r, 'image/jpeg', 0.88));
    photos[tab][slot] = { canvas, blob, url: canvas.toDataURL('image/jpeg', 0.6) };
    say('');
  } catch { say('That file could not be opened as a picture. Try a JPG or PNG.'); }
  renderForm();
}
// Cut the clean bit of cloth out of a photo, ready to wrap round the 3D garment.
const clamp = (v, hi) => Math.max(0, Math.min(v, hi));
function cutSwatch(photo, s, solid) {
  if (!photo || !s) return null;
  const W = photo.canvas.width, H = photo.canvas.height, w = s.w * W, h = s.h * H;
  const side = Math.max(24, Math.min(w, h, (w * 45) / s.cm)); // 45 cm of cloth at most, so the weave and print stay sharp
  const c = document.createElement('canvas'); c.width = c.height = 384;
  const g = c.getContext('2d');
  g.drawImage(photo.canvas, clamp(s.x * W + (w - side) / 2, W - side), clamp(s.y * H + (h - side) / 2, H - side), side, side, 0, 0, 384, 384);
  if (solid) { // plain cloth photographed in shade: keep its texture, but bring the colour back to what it really is
    const d = g.getImageData(0, 0, 384, 384), want = [1, 3, 5].map((i) => parseInt(solid.slice(i, i + 2), 16)), sum = [0, 0, 0];
    for (let i = 0; i < d.data.length; i += 4) for (let k = 0; k < 3; k++) sum[k] += d.data[i + k];
    const gain = sum.map((t, k) => Math.min(2.2, Math.max(0.5, want[k] / Math.max(1, t / (384 * 384)))));
    for (let i = 0; i < d.data.length; i += 4) for (let k = 0; k < 3; k++) d.data[i + k] *= gain[k];
    g.putImageData(d, 0, 0);
  }
  return { photo: c, url: c.toDataURL('image/jpeg', 0.8), tileCm: Math.max(4, (s.cm * side) / w) };
}

// ---------- messages and progress ----------
function say(text) { $('alert').hidden = !text; $('alert').textContent = text; }
async function work(text, chars, job) {
  if (working) return null;
  const ctl = new AbortController(), start = Date.now();
  let got = 0;
  working = ctl; say(''); $('tape').hidden = false;
  const bar = document.querySelector('.tape i'); bar.style.width = '0';
  const tick = () => {
    const s = Math.round((Date.now() - start) / 1000), part = got ? 0.35 + 0.63 * Math.min(1, got / chars) : 0.33 * (1 - Math.exp(-s / 20));
    bar.style.width = `${part * 100}%`; $('tapeText').textContent = `${got ? text[1] : text[0]} ${s} seconds so far.`;
  };
  tick(); const timer = setInterval(tick, 1000); renderButtons();
  try { return await job({ signal: ctl.signal, onProgress: (t) => { got = t.length; } }); }
  catch (e) { if (e?.code !== 'cancelled') { say(ai.MESSAGES[e?.code] || ai.MESSAGES.other); if (!e?.code) console.error(e); } return null; }
  finally { clearInterval(timer); working = null; $('tape').hidden = true; renderButtons(); }
}

// ---------- AI actions ----------
const context = () => ({ body: form.body, skill: form.skill, machine: !!form.machine, have: form.have, currency: form.currency });
const formCloth = () => ({ width: +form.cw || 100, length: +form.cl || 100, count: +form.cc || 1 });

async function start() {
  const tab = form.tab, [a, b] = photos[tab];
  if (!a) { say(tab === 'copy' ? 'Add a picture of the garment first.' : 'Add a photo of your cloth first.'); $('file0').focus(); return; }
  const shots = [a, b].filter(Boolean), images = shots.map((p) => p.blob), cloth = formCloth();
  const ctx = { ...context(), images, item: form.item, cloth, wish: form.wish, hasCloth: tab === 'copy' && !!b };
  if (tab === 'fabric') {
    const r = await work(['Looking closely at your cloth.', 'Writing down ideas.'], 5200, (o) => ai.getIdeas(ctx, { images, ...o }));
    if (!r) return;
    const u = r.cloth.usable, usable = u && u.width >= 5 && u.length >= 5 ? { width: Math.min(u.width, cloth.width), length: Math.min(u.length, cloth.length), count: Math.min(u.count, cloth.count) } : cloth;
    const s = r.ideas[0].spec, sw = r.cloth.swatch;
    project = makeProject({ title: r.ideas[0].title, about: r.ideas[0].pitch, spec: s, cloth: usable, own: true, stretch: r.cloth.stretch, clothName: r.cloth.name, item: form.item,
      looks: [{ label: 'Your cloth', ...cutSwatch(shots[sw?.image ?? 0], sw, s.pattern === 'solid' && s.main) }], report: r.cloth, ideas: r.ideas, pick: 0 });
    renderAll(); $('ideas').scrollIntoView();
  } else {
    const r = await work(['Studying how it is made.', 'Rebuilding it as a pattern.'], 3200, (o) => ai.copyGarment(ctx, { images, ...o }));
    if (!r) return;
    const look = ({ pattern, main, accent }) => ({ pattern, main, accent });
    const looks = [{ label: 'Original', ...look(r.spec), ...cutSwatch(a, r.swatch, r.spec.pattern === 'solid' && r.spec.main) }];
    if (r.own) looks.push({ label: 'My fabric', ...look(normalizeSpec({ ...r.spec, ...look(r.own) })), ...cutSwatch(shots[r.own.swatch?.image ?? 1], r.own.swatch, r.own.pattern === 'solid' && /^#[0-9a-f]{6}$/i.test(r.own.main) && r.own.main) });
    project = makeProject({ title: r.garment.title, about: r.garment.summary, spec: r.spec, cloth: r.own ? cloth : null, own: !!r.own, stretch: r.own ? r.own.stretch : r.stretch,
      clothName: r.own ? form.item : r.fabrics[0]?.name || r.garment.fabric, item: r.own ? form.item : '', looks, look: looks.length - 1, garment: r });
    renderAll(); $('top').scrollIntoView();
  }
}

async function makePlan() {
  const d = derived, p = project;
  const r = await work(['Planning the sewing order.', 'Writing the steps and shopping list.'], 6000, (o) => ai.getPlan({ ...context(), body: p.body, title: p.title, about: p.about, spec: p.spec, clothName: p.clothName || 'fabric', stretch: p.stretch, ownCloth: p.own, cloth: p.cloth, item: p.item,
    fits: d.lay.fits, missing: names(d.lay.missing), pieces: d.pieces.map((x) => `${x.name} x${x.qty} (${Math.round(x.w)} x ${Math.round(x.h)} cm)`).join(', ') }, o));
  if (!r || p !== project) return;
  Object.assign(project, { plan: { ...r, currency: form.currency }, planFor: key(project.spec), done: {}, prices: null });
  renderAll(); $('shopping').scrollIntoView();
}
async function askChange() {
  const wish = $('changeText').value.trim();
  if (!wish) { $('changeText').focus(); return; }
  const p = project;
  const r = await work(['Thinking about your change.', 'Redrawing the design.'], 500, (o) => ai.changeDesign({ ...context(), title: p.title, spec: p.spec, clothName: p.clothName || 'fabric', stretch: p.stretch, ownCloth: p.own, cloth: p.cloth, wish }, o));
  if (!r || p !== project) return;
  Object.assign(project, { spec: r.spec, title: r.title || p.title, example: false, said: r.said });
  renderAll();
}
async function checkPrices() {
  const p = project, items = [...(derived.buyMetres ? [`${p.plan.fabric.name} (per metre)`] : []), ...p.plan.materials.filter((m) => !m.have).map((m) => `${m.name} (${m.qty})`)];
  const r = await work(['Searching shops.', 'Comparing prices.'], 1500, (o) => ai.livePrices({ currency: p.plan.currency, items }, o));
  if (!r || p !== project) return;
  project.prices = r; if (!r.length) say('No shop pages with clear prices came up, so the estimates stay.');
  renderShopping(); remember();
}

// ---------- drawing the page ----------
const opt = (o, v) => Object.entries(o).map(([k, t]) => `<option value="${esc(k)}"${k === String(v) ? ' selected' : ''}>${esc(t)}</option>`).join('');
const names = (items) => [...new Set(items.map((i) => i.piece.name))].join(', ');
const head = (h, p, acts = '') => `<div class="sechead"><div><h2>${esc(h)}</h2>${p ? `<p>${esc(p)}</p>` : ''}</div><div class="acts">${acts}</div></div>`;
const size = (c) => `${c.count > 1 ? `${c.count} pieces, each ` : ''}${c.width} × ${c.length} cm`;

function renderForm() {
  const tab = form.tab, adjust = tab === 'adjust', t = COPY[adjust ? 'fabric' : tab];
  document.querySelector('.bench').dataset.tab = tab;
  for (const b of document.querySelectorAll('.tabs button')) { const on = b.dataset.tab === tab; b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1; }
  $('form').hidden = adjust; $('adjust').hidden = !adjust;
  if (adjust) return renderAdjust();
  $('form').setAttribute('aria-labelledby', `tab-${tab}`);
  $('headline').textContent = t.h; $('lede').textContent = t.p; $('wishLabel').textContent = t.wish; $('wish').placeholder = t.ph;
  photos[tab].forEach((p, i) => {
    const d = $(`drop${i}`); d.classList.toggle('full', !!p); d.style.backgroundImage = p ? `url(${p.url})` : '';
    d.querySelector('.dropText').innerHTML = p ? '<b>Change picture</b>' : `<b>${esc(t.d[i][0])}</b>${esc(t.d[i][1])}`;
  });
  $('clothFields').hidden = tab === 'copy' && !photos.copy[1];
  $('item').innerHTML = opt(Object.fromEntries(Object.keys(ITEMS).map((k) => [k, k])), form.item);
  $('currency').innerHTML = opt(Object.fromEntries(CURRENCIES.map((k) => [k, k])), form.currency);
  for (const k of ['cw', 'cl', 'cc', 'wish', 'skill', 'machine', 'have']) if (document.activeElement !== $(k)) $(k).value = form[k];
  renderSizes(); renderButtons();
}
function renderSizes() {
  $('sizes').innerHTML = Object.entries(BODY_PRESETS).map(([k, b]) => `<button type="button" data-size="${k}" aria-pressed="${Object.keys(b).every((m) => b[m] === form.body[m])}">${k}</button>`).join('');
  for (const k of ['bust', 'waist', 'hip', 'height']) if (document.activeElement !== $(k)) $(k).value = form.body[k];
}
function renderButtons() {
  const t = COPY[form.tab] || COPY.fabric;
  $('go').textContent = t.go; $('go').disabled = !!working;
  $('goNote').textContent = online.ai ? (ai.local ? 'Uses your own Gemini key. Your pictures go to Google and nowhere else.' : 'Uses your own Claude account. Your pictures go to Claude and nowhere else.') : online.checked ? ai.MESSAGES.offline : '';
  for (const b of document.querySelectorAll('[data-ai]')) b.disabled = !!working || !online.ai;
}

function renderAdjust() {
  const s = project.spec;
  const ctl = (f) => {
    const id = `a-${f}`;
    if (OPTIONS[f]) return `<div class="ctl"><label for="${id}">${FIELD_LABELS[f]}</label><select id="${id}" data-spec="${f}">${opt(OPTIONS[f], s[f])}</select></div>`;
    const [lo, hi] = range(s.kind, f), unit = ['pockets', 'count'].includes(f) ? '' : ' cm';
    return `<div class="ctl"><label for="${id}">${FIELD_LABELS[f]}</label><div class="rng"><input type="range" id="${id}" data-spec="${f}" min="${lo}" max="${hi}" step="1" value="${s[f]}"><output for="${id}">${f === 'sleeve' && !s[f] ? 'None' : s[f] + unit}</output></div></div>`;
  };
  $('adjust').innerHTML = `<h1>Make it yours</h1>
    <div class="ask"><label for="changeText">Ask for a change<input type="text" id="changeText" maxlength="400" placeholder="Longer sleeves and a V-neck"></label><button type="button" class="quiet" data-act="change" data-ai>Change it</button></div>
    ${project.said ? `<p class="note">${esc(project.said)}</p>` : ''}
    <div class="ctl"><label for="a-kind">Make a</label><select id="a-kind" data-spec="kind">${opt(KINDS, s.kind)}</select></div>
    ${FIELDS[s.kind].filter((f) => !(f === 'sleeveShape' && !s.sleeve)).map(ctl).join('')}
    <div class="ctl"><label for="a-stretch">Fabric stretch</label><select id="a-stretch">${opt({ none: 'None (woven)', some: 'Some', high: 'Very stretchy (knit)' }, project.stretch)}</select></div>
    ${activeLook().photo ? '' : `<div class="ctl"><label for="a-pattern">Fabric look</label><select id="a-pattern" data-look="pattern">${opt(OPTIONS.pattern, lookSpec().pattern)}</select></div>
    <div class="ctl"><span class="lab">Colours</span><div class="fields" style="grid-template-columns:1fr 1fr"><input type="color" aria-label="Main colour" data-look="main" value="${lookSpec().main}"><input type="color" aria-label="Second colour" data-look="accent" value="${lookSpec().accent}"></div></div>`}
    <div><div class="lab" style="font-weight:600;margin-bottom:6px">Size</div><div class="chips">${Object.entries(BODY_PRESETS).map(([k, b]) => `<button type="button" data-size="${k}" aria-pressed="${Object.keys(b).every((m) => b[m] === project.body[m])}">${k}</button>`).join('')}</div></div>
    <div class="acts"><button type="button" class="go" data-act="plan" data-ai>${project.plan ? 'Rewrite the making plan' : 'Write the making plan'}</button><button type="button" class="quiet" data-act="save">Save project</button></div>
    ${online.checked && !online.ai ? `<p class="small">${esc(ai.MESSAGES.offline)}</p>` : ''}`;
  renderButtons();
}

function compute() {
  const p = project, d = draft(p.spec, p.body, { stretch: p.stretch !== 'none' });
  const roll = { width: p.roll, length: Infinity };
  const lay = layout(d.pieces, p.own && p.cloth ? p.cloth : roll);
  let buyMetres = 0;
  if (!p.own || !p.cloth) buyMetres = metresNeeded(d.pieces, p.roll);
  else if (!lay.fits) {
    const count = new Map(); lay.missing.forEach((m) => count.set(m.piece, (count.get(m.piece) || 0) + 1));
    buyMetres = metresNeeded([...count].map(([x, qty]) => ({ ...x, qty })), p.roll);
  }
  derived = { ...d, lay, buyMetres };
}

const points = (pts) => pts.map((p) => p.map((n) => n.toFixed(1)).join()).join(' ');
function pieceShape(p) {
  const gx = p.w / 2, a = p.h * 0.3, b = p.h * 0.7, k = Math.min(3, p.h * 0.06);
  return `<polygon class="cutline" points="${points(p.cut)}"/><polygon class="sewline" points="${points(p.poly)}"/>${p.lines.map((l) => `<polyline class="sewline" points="${points(l)}"/>`).join('')}
    ${p.dots.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="1" fill="currentColor"/>`).join('')}<path class="grain" d="M${gx} ${a}V${b}M${gx - k / 2} ${a + k}L${gx} ${a}l${k / 2} ${k}M${gx - k / 2} ${b - k}L${gx} ${b}l${k / 2} ${-k}"/>`;
}
function renderPattern() {
  const { pieces, warnings } = derived;
  $('pattern').innerHTML = head('Your pattern pieces', 'Drawn to your measurements. Solid line: cut. Dashed line: sew. Arrow: straight grain. The 1.5 cm seam allowance is already added.',
    `<select id="paper" aria-label="Paper size">${opt(Object.fromEntries(Object.keys(PAPER).map((k) => [k, `${k} paper`])), form.paper)}</select><button type="button" class="go" data-act="pdf">Save full-size PDF</button>`)
    + warnings.map((w) => `<p class="note" style="margin-bottom:20px">${esc(w)}</p>`).join('')
    + `<div class="pieces">${pieces.map((p) => `<figure><svg viewBox="-1 -1 ${p.w + 2} ${p.h + 2}" role="img" aria-label="${esc(p.name)} pattern piece">${pieceShape(p)}</svg><figcaption><b>${esc(p.name)}</b>Cut ${p.qty}${p.pair ? ', one mirrored' : ''}. ${Math.round(p.w)} × ${Math.round(p.h)} cm<small>${esc(p.note || '')}</small></figcaption></figure>`).join('')}</div>`;
}

function renderLayout() {
  const p = project, { lay, buyMetres } = derived, own = p.own && p.cloth, L = lookSpec(), look = activeLook();
  const W = own ? p.cloth.width : p.roll, H = own ? p.cloth.length : Math.max(20, Math.ceil(lay.used)), n = own ? p.cloth.count : 1;
  const tex = look.photo || paintFabric(L), tile = look.tileCm || 18, url = look.url || tex.toDataURL('image/jpeg', 0.8);
  const show = Math.min(n, Math.max(1, ...lay.placed.map((x) => x.sheet + 1)));
  const sheet = (i) => `<svg viewBox="0 0 ${W} ${H}" style="width:min(100%,${Math.round(W * 4)}px,${((78 * W) / H).toFixed(1)}vh)" role="img" aria-label="Cutting layout on cloth ${W} by ${H} cm"><defs><pattern id="cl${i}" width="${tile}" height="${tile}" patternUnits="userSpaceOnUse"><image href="${url}" width="${tile}" height="${tile}" preserveAspectRatio="none"/></pattern></defs><rect width="${W}" height="${H}" fill="${L.main}"/><rect width="${W}" height="${H}" fill="url(#cl${i})"/>
    ${lay.placed.filter((x) => x.sheet === i).map((x) => `<g transform="translate(${x.x} ${x.y})${x.rot ? ` translate(${x.w} 0) rotate(90)` : ''}"><g${x.flip ? ` transform="translate(${x.piece.w} 0) scale(-1 1)"` : ''}><polygon points="${points(x.piece.cut)}" fill="#fff" fill-opacity=".9" stroke="#14231f" stroke-width=".5"/></g></g>${label(x)}`).join('')}</svg>`;
  // Long thin pieces get their name written along them.
  function label(x) {
    const up = x.h > x.w * 1.6, size = Math.min(6, (up ? x.h : x.w) / (x.piece.name.length * 0.62), (up ? x.w : x.h) * 0.7), cx = x.x + x.w / 2, cy = x.y + x.h / 2;
    return `<text x="${cx}" y="${cy}"${up ? ` transform="rotate(-90 ${cx} ${cy})"` : ''} text-anchor="middle" dominant-baseline="central" font-size="${size}" font-weight="700" fill="#14231f">${esc(x.piece.name)}</text>`;
  }
  const verdict = own ? (lay.fits ? 'It fits on your cloth.' : `Not enough cloth. Left over: ${names(lay.missing)}.`) : buyMetres ? `Buy ${buyMetres} m of fabric ${p.roll} cm wide.` : `A piece is wider than a ${p.roll} cm roll. Try a wider one.`;
  $('layout').innerHTML = head('Where to cut', own ? 'Every piece, placed to waste as little of your cloth as possible.' : 'How the pieces sit on fabric from the roll.')
    + `<div class="lay"><div class="sheets">${Array.from({ length: show }, (_, i) => sheet(i)).join('')}</div><aside><p class="verdict">${esc(verdict)}</p>
      ${own && !lay.fits ? `<button type="button" class="go" data-act="shrink">Resize to fit my cloth</button>${buyMetres ? `<p>Or buy ${buyMetres} m more, ${p.roll} cm wide, for the rest.</p>` : ''}` : ''}
      <label>Cloth<select id="ownSel">${opt({ own: 'I have cloth', buy: 'I will buy fabric' }, own ? 'own' : 'buy')}</select></label>
      ${own ? `<div class="fields"><label>Width<input type="number" id="lw" min="5" max="500" value="${W}"></label><label>Length<input type="number" id="ll" min="5" max="2000" value="${H}"></label><label>Pieces<input type="number" id="lc" min="1" max="10" value="${n}"></label></div>` : ''}
      ${!own || !lay.fits ? `<label>Roll width<select id="roll">${opt({ 90: '90 cm', 110: '110 cm', 140: '140 cm', 150: '150 cm' }, p.roll)}</select></label>` : ''}
      ${p.report?.usable?.why && own ? `<p class="small">${esc(p.report.usable.why)}</p>` : ''}</aside></div>`;
}

function renderCloth() {
  const c = project.report, g = project.garment, box = $('cloth');
  box.hidden = !c && !g;
  const facts = (rows) => `<dl class="facts">${rows.filter(([, v]) => v).map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join('')}</dl>`;
  if (c) box.innerHTML = head(c.name, c.design) + facts([['Probably made of', `${c.fibre} (${{ low: 'a guess', medium: 'fairly sure', high: 'very likely' }[c.sure]})`], ['Check it yourself', c.check], ['Feel', `${cap(c.weight)} weight, ${{ none: 'no stretch', some: 'some stretch', high: 'very stretchy' }[c.stretch]}`], ['Condition', c.condition], ['Good for', c.goodFor], ['Avoid', c.avoid], ['Before you cut', c.care]]);
  else if (g) box.innerHTML = head('How it is made', g.garment.summary) + facts([['Fabric', g.garment.fabric], ['Details', g.garment.details.join('. ')], ['The back (a guess)', g.garment.back], ['Your fabric', g.own && `${{ great: 'Great choice.', okay: 'It can work.', poor: 'Not ideal.' }[g.own.verdict]} ${g.own.why}`], ['Left out or simplified', g.garment.different], ['The picture does not show', g.garment.unsure.join('. ')], ['Fabrics to look for', g.fabrics.map((f) => `${f.name}: ${f.why}`).join(' ')]]);
}

function renderIdeas() {
  const box = $('ideas'), p = project; box.hidden = !p.ideas;
  if (!p.ideas) return;
  box.innerHTML = head('Ideas for your cloth', 'Shown in your own fabric. Pick one to see it in 3D and get its pattern.') + `<div class="ideas">${p.ideas.map((i, n) => {
    const fits = !p.cloth || layout(draft(i.spec, p.body, { stretch: p.stretch !== 'none' }).pieces, p.cloth).fits;
    return `<button type="button" class="idea" data-idea="${n}" aria-pressed="${n === p.pick}"><div class="pic"><img alt="" src="${viewer ? viewer.still(lookSpec(i.spec), p.body, activeLook(), 0.45, 260, 320) : ''}"></div><span><strong>${esc(i.title)}</strong><em>${esc(i.pitch)} ${esc(i.why)}</em><b class="fit${fits ? '' : ' no'}">${fits ? 'Fits your cloth' : 'Needs resizing or extra cloth'}</b><em>${cap(i.level)}, about ${i.hours} hour${i.hours === 1 ? '' : 's'}</em></span></button>`;
  }).join('')}</div>`;
}

function renderShots() {
  $('angleshots').innerHTML = head('From every side', '') + (viewer ? `<div class="shots" tabindex="0" role="group" aria-label="Views of the design">${[['Front', 0], ['Three-quarter', 0.75], ['Side', Math.PI / 2], ['Back', Math.PI]].map(([n, a]) => `<figure><img alt="${n} view" src="${viewer.still(lookSpec(), project.body, activeLook(), a, 360, 460)}"><figcaption>${n}</figcaption></figure>`).join('')}</div>` : '<p>The 3D view could not load. The pattern below still works.</p>');
}

const cash = (n, c) => { try { return new Intl.NumberFormat(undefined, { style: 'currency', currency: c, maximumFractionDigits: n < 20 && c !== 'INR' ? 2 : 0 }).format(n); } catch { return `${c} ${Math.round(n)}`; } };
const spread = (a, b, c) => (Math.round(a * 100) === Math.round(b * 100) ? cash(a, c) : `${cash(a, c)} to ${cash(b, c)}`);
function renderShopping() {
  const p = project, pl = p.plan, buy = derived.buyMetres;
  const planBtn = `<button type="button" class="go" data-act="plan" data-ai>${pl ? 'Update the plan' : 'Write the making plan'}</button>`;
  const stale = pl && p.planFor !== key(p.spec);
  if (!pl) {
    $('shopping').innerHTML = head('What you need, and how to sew it', 'Get a shopping list with estimated costs, and step-by-step instructions for these exact pieces.', planBtn);
    $('steps').hidden = true; return;
  }
  const c = pl.currency, found = (n) => (p.prices || []).filter((x) => x.name.startsWith(n)).slice(0, 2);
  const rows = [
    buy ? { name: pl.fabric.name, qty: `${buy} m`, low: pl.fabric.low * buy, high: pl.fabric.high * buy, note: `${spread(pl.fabric.low, pl.fabric.high, c)} a metre` }
      : buy === null ? { name: pl.fabric.name, qty: 'Pick a wider roll above', low: 0, high: 0 }
        : { name: p.clothName || 'Your cloth', qty: size(p.cloth), low: 0, high: 0, fixed: true },
    ...pl.materials.map((m, i) => ({ ...m, i }))];
  const total = (k) => rows.reduce((n, r) => n + (r.have || r.fixed ? 0 : r[k]), 0);
  $('shopping').innerHTML = head('What you need', p.example ? 'Example prices. Your own plan uses your currency.' : 'Costs are estimates of typical shop prices.', `${online.search ? '<button type="button" class="quiet" data-act="prices" data-ai>Check shop prices online</button>' : ''}${stale ? planBtn : ''}`)
    + (stale ? '<p class="note" style="margin-bottom:20px">You changed the design after this plan was written. Update it so the list and steps match.</p>' : '')
    + `<div class="scroll"><table><thead><tr><th>Item</th><th>Amount</th><th>Have it</th><th class="n">Cost</th></tr></thead><tbody>${rows.map((r) => `<tr class="${r.have || r.fixed ? 'have' : ''}"><td>${esc(r.name)}${r.note ? `<small>${esc(r.note)}</small>` : ''}${found(r.name).map((f) => `<small><a href="${esc(f.url)}" target="_blank" rel="noopener">${esc(f.shop || 'Shop page')}</a>: ${spread(f.low, f.high, c)}${f.unit ? `, ${esc(f.unit)}` : ''}</small>`).join('')}</td><td>${esc(r.qty)}</td><td>${r.i === undefined ? (r.fixed ? 'Yes' : '') : `<input type="checkbox" data-have="${r.i}" aria-label="I already have ${esc(r.name)}"${r.have ? ' checked' : ''}>`}</td><td class="n">${r.fixed ? cash(0, c) : spread(r.low, r.high, c)}</td></tr>`).join('')}</tbody><tfoot><tr><td colspan="3">Total to spend</td><td class="n">${spread(total('low'), total('high'), c)}</td></tr></tfoot></table></div>
    ${pl.tools.length ? `<p style="margin-top:20px"><b>Tools:</b> ${esc(pl.tools.join(', '))}</p>` : ''}`;
  const mins = pl.steps.reduce((n, s) => n + s.minutes, 0);
  $('steps').hidden = false;
  $('steps').innerHTML = head('Sew it, step by step', mins ? `About ${Math.max(1, Math.round(mins / 60))} hour${mins >= 90 ? 's' : ''} in all. Tick steps off as you go.` : '')
    + `<ol class="steps">${pl.steps.map((s, i) => `<li class="${p.done[i] ? 'done' : ''}"><input type="checkbox" id="st${i}" data-step="${i}"${p.done[i] ? ' checked' : ''}><div><h3><label for="st${i}"><span>${esc(s.title)}</span></label>${s.minutes ? `<small>${s.minutes} min</small>` : ''}</h3><p>${esc(s.do)}</p>${s.pieces.length ? `<p class="small">Pieces: ${esc(s.pieces.join(', '))}</p>` : ''}${s.tip ? `<p class="small">Tip: ${esc(s.tip)}</p>` : ''}</div></li>`).join('')}</ol>
    ${pl.mistakes.length ? `<h3 style="margin-top:32px">Easy mistakes to avoid</h3><ul class="miss">${pl.mistakes.map((m) => `<li>${esc(m)}</li>`).join('')}</ul>` : ''}`;
}

function renderHead() {
  $('title').textContent = project.title; $('subtitle').textContent = project.about;
  const l = project.looks; $('looks').innerHTML = l.length > 1 ? l.map((x, i) => `<button type="button" data-look-pick="${i}" aria-pressed="${i === project.look}">${esc(x.label)}</button>`).join('') : '';
  $('jump').innerHTML = [['cloth', project.garment ? 'How it is made' : 'Your cloth', !!(project.report || project.garment)], ['ideas', 'Ideas', !!project.ideas], ['angleshots', 'Views', 1], ['pattern', 'Pattern', 1], ['layout', 'Cutting', 1], ['shopping', 'Cost', 1], ['steps', 'Steps', !!project.plan]].filter((x) => x[2]).map(([id, t]) => `<a href="#${id}">${t}</a>`).join('');
}
function renderProjects() {
  const all = store.get('projects') || [];
  $('projects').innerHTML = `<h2>My projects</h2>${all.length ? `<div class="plist">${all.map((p, i) => `<div><button type="button" data-open="${i}"><img alt="" src="${esc(p.thumb)}">${esc(p.title)}</button><button type="button" class="link" data-drop="${i}" aria-label="Delete ${esc(p.title)}">Delete</button></div>`).join('')}</div>` : '<p>Nothing saved yet. Open "Adjust design" and choose "Save project". Projects stay in this browser.</p>'}`;
}
const show3d = () => viewer?.show(lookSpec(), project.body, activeLook());
function renderRest() { compute(); renderShots(); renderPattern(); renderLayout(); renderShopping(); renderButtons(); remember(); }
function renderAll() { renderHead(); show3d(); renderCloth(); renderIdeas(); renderForm(); renderRest(); }

// Sliders: move the 3D view at once, redraw the slower parts when the hand stops.
let restTimer;
function edited() { project.example = false; show3d(); clearTimeout(restTimer); restTimer = setTimeout(renderRest, 180); }

// ---------- saving the pattern ----------
async function savePdf() {
  const file = `${project.title.replace(/[^\w -]+/g, '').trim() || 'pattern'} ${form.paper}.pdf`;
  const blob = new Blob([patternPdf(project.title, derived.pieces, form.paper)], { type: 'application/pdf' });
  if (globalThis.claude?.use) {
    const d = await claude.use('downloads').catch(() => null);
    if (!d) return say('This view cannot save files. Open the page on claude.ai in a browser to get the PDF.');
    try { await d.save({ filename: file, data: blob }); } catch (e) { if (e?.code !== 'declined') say('The PDF could not be saved. Try again, or open the page on claude.ai in a browser.'); }
  } else { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = file; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); }
}
function saveProject() {
  const all = (store.get('projects') || []).filter((p) => p.id !== project.id);
  project.example = false;
  all.unshift({ ...pack(project), thumb: viewer?.still(lookSpec(), project.body, activeLook(), 0.45, 110, 140) || '' });
  if (!store.set('projects', all.slice(0, 20))) return say('This browser would not save the project. Its storage may be full: delete an old project and try again.');
  renderProjects(); $('projects').hidden = false; document.querySelector('[data-act=projects]').setAttribute('aria-expanded', 'true'); scrollTo(0, 0);
}

// ---------- Gemini, when the page runs outside Claude ----------
function renderConnect() {
  const on = online.ai, box = $('connect');
  box.hidden = !ai.local; if (!ai.local) return;
  const list = online.models || (on ? [{ id: ai.savedGemini().model, name: ai.savedGemini().model }] : []);
  box.innerHTML = on ? `<p><b>Gemini is connected.</b></p><label>Model<select id="model">${opt(Object.fromEntries(list.map((m) => [m.id, m.name])), online.model || ai.savedGemini().model)}</select></label><button type="button" class="link" data-act="forgetKey">Remove key</button>`
    : `<form id="keyForm"><h2>Connect Gemini to use the AI</h2><p>Get a free key from <a href="https://aistudio.google.com/apikey" target="_blank" rel="noopener">Google AI Studio</a>, then paste it here. It is saved in this browser and sent only to Google.</p>
      <div class="ask"><label for="key">Gemini API key<input id="key" type="password" autocomplete="off" spellcheck="false" maxlength="300"></label><button class="quiet">Connect</button></div>
      <p class="small">On the free tier, Google may use your photos to improve its products.</p></form>`;
}
function setOnline(s) { online = { ...s, checked: true }; renderConnect(); renderForm(); renderShopping(); renderButtons(); }
async function connectKey(key, model) {
  say('');
  try { setOnline(await ai.useGemini(key, model)); }
  catch (e) { const typed = $('key')?.value; renderConnect(); if ($('key')) { $('key').value = typed || ''; $('key').focus(); } say(ai.MESSAGES[e?.code] || ai.MESSAGES.other); }
}

// ---------- events ----------
const acts = {
  stop: () => working?.abort(), plan: makePlan, change: askChange, prices: checkPrices, pdf: savePdf, save: saveProject,
  projects(b) { renderProjects(); const open = $('projects').hidden; $('projects').hidden = !open; b.setAttribute('aria-expanded', open); },
  forgetKey() { setOnline(ai.forgetGemini()); },
  shrink() {
    const s = shrinkToFit(project.spec, project.body, project.cloth, { stretch: project.stretch !== 'none' }, range);
    if (!s) return say('Even a small version will not fit on this cloth. Try a bag, pouch or cushion, or add more cloth.');
    say(''); project.spec = s; renderForm(); edited();
  },
};
function setTab(t) { form.tab = t; renderForm(); remember(); }
document.addEventListener('click', async (e) => {
  const b = e.target.closest('button'); if (!b) return;
  const d = b.dataset;
  if (d.act) acts[d.act](b);
  else if (d.tab) setTab(d.tab);
  else if (d.size) { const body = { ...BODY_PRESETS[d.size] }; form.body = body; project.body = { ...body }; if (form.tab === 'adjust') renderAdjust(); else renderSizes(); const ex = project.example; edited(); project.example = ex; }
  else if (d.face !== undefined) viewer?.face(+d.face);
  else if (d.lookPick) { project.look = +d.lookPick; const own = activeLook().label === 'My fabric'; project.own = own; if (own && !project.cloth) project.cloth = formCloth(); project.stretch = own ? project.garment.own.stretch : project.garment.stretch; renderAll(); }
  else if (d.idea) { const i = project.ideas[d.idea]; Object.assign(project, { pick: +d.idea, spec: i.spec, title: i.title, about: i.pitch, plan: null, prices: null, done: {}, said: '' }); form.tab = 'adjust'; renderAll(); $('top').scrollIntoView(); }
  else if (d.open) { const p = (store.get('projects') || [])[d.open]; if (p) { project = await unpack(p); form.tab = 'adjust'; $('projects').hidden = true; renderAll(); scrollTo(0, 0); } }
  else if (d.drop) { const all = store.get('projects') || []; all.splice(+d.drop, 1); store.set('projects', all); renderProjects(); }
});
document.addEventListener('submit', (e) => {
  if (e.target.id !== 'keyForm') return;
  e.preventDefault(); const key = $('key').value.trim(); if (!key) return $('key').focus();
  const b = e.target.querySelector('button'); b.disabled = true; b.textContent = 'Checking'; connectKey(key);
});
$('form').addEventListener('submit', (e) => { e.preventDefault(); start(); });
document.addEventListener('input', (e) => {
  const t = e.target, d = t.dataset;
  if (['cw', 'cl', 'cc', 'wish', 'have'].includes(t.id)) { form[t.id] = t.value; remember(); }
  else if (d.spec) {
    project.spec = normalizeSpec({ ...project.spec, [d.spec]: t.value });
    if (d.spec === 'kind') project.spec = normalizeSpec({ ...project.spec, length: undefined, width: undefined, height: undefined, depth: undefined });
    if (t.type === 'range') { const o = t.nextElementSibling; o.textContent = d.spec === 'sleeve' && !project.spec.sleeve ? 'None' : project.spec[d.spec] + (['pockets', 'count'].includes(d.spec) ? '' : ' cm'); }
    edited();
  } else if (d.look) { const l = activeLook(); if (l.main) l[d.look] = t.value; else project.spec = normalizeSpec({ ...project.spec, [d.look]: t.value }); edited(); }
});
document.addEventListener('change', (e) => {
  const t = e.target, d = t.dataset;
  if (t.type === 'file') { addPhoto(+t.id.slice(-1), t.files[0]); t.value = ''; }
  else if (t.id === 'model') connectKey(ai.savedGemini().key, t.value);
  else if (t.id === 'item') { form.item = t.value; [form.cw, form.cl, form.cc] = ITEMS[t.value]; renderForm(); remember(); }
  else if (['skill', 'machine', 'currency'].includes(t.id)) { form[t.id] = t.value; remember(); }
  else if (['bust', 'waist', 'hip', 'height'].includes(t.id)) { form.body = normalizeBody({ ...form.body, [t.id]: t.value }); project.body = { ...form.body }; t.value = form.body[t.id]; renderSizes(); const ex = project.example; edited(); project.example = ex; }
  else if (d.spec) renderAdjust();
  else if (t.id === 'a-stretch') { project.stretch = t.value; edited(); }
  else if (t.id === 'paper') { form.paper = t.value; remember(); }
  else if (t.id === 'ownSel') { project.own = t.value === 'own'; if (project.own && !project.cloth) project.cloth = formCloth(); renderRest(); }
  else if (['lw', 'll', 'lc'].includes(t.id)) { const k = { lw: 'width', ll: 'length', lc: 'count' }[t.id], n = Math.min(+t.max, Math.max(+t.min, +t.value || project.cloth[k])); project.cloth = { ...project.cloth, [k]: n }; renderIdeas(); renderRest(); }
  else if (t.id === 'roll') { project.roll = +t.value; renderRest(); }
  else if (d.have) { project.plan.materials[d.have].have = t.checked; renderShopping(); renderButtons(); remember(); }
  else if (d.step) { project.done[d.step] = t.checked; t.closest('li').classList.toggle('done', t.checked); remember(); }
});
document.querySelector('.tabs').addEventListener('keydown', (e) => {
  const k = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!k) return;
  const all = ['fabric', 'copy', 'adjust'], t = all[(all.indexOf(form.tab) + k + 3) % 3]; setTab(t); $(`tab-${t}`).focus();
});
for (const i of [0, 1]) {
  const d = $(`drop${i}`);
  d.addEventListener('dragover', (e) => { e.preventDefault(); d.classList.add('over'); });
  d.addEventListener('dragleave', () => d.classList.remove('over'));
  d.addEventListener('drop', (e) => { e.preventDefault(); d.classList.remove('over'); addPhoto(i, e.dataTransfer.files[0]); });
}
document.addEventListener('paste', (e) => {
  const f = [...(e.clipboardData?.files || [])].find((x) => x.type.startsWith('image/'));
  if (f && form.tab !== 'adjust') { e.preventDefault(); addPhoto(photos[form.tab][0] && !photos[form.tab][1] ? 1 : 0, f); }
});
const view = $('view'); let drag = null;
view.addEventListener('pointerdown', (e) => { drag = [e.clientX, e.clientY]; view.setPointerCapture(e.pointerId); });
view.addEventListener('pointermove', (e) => { if (!drag) return; viewer?.turn((drag[0] - e.clientX) * 0.01, e.pointerType === 'mouse' ? (e.clientY - drag[1]) * 0.006 : 0); drag = [e.clientX, e.clientY]; });
for (const n of ['pointerup', 'pointercancel']) view.addEventListener(n, () => { drag = null; });
view.addEventListener('wheel', (e) => { if (!e.ctrlKey) return; e.preventDefault(); viewer?.zoomBy(e.deltaY < 0 ? 1.1 : 0.9); }, { passive: false });
view.addEventListener('keydown', (e) => { const m = { ArrowLeft: [-0.2, 0], ArrowRight: [0.2, 0], ArrowUp: [0, 0.1], ArrowDown: [0, -0.1] }[e.key]; if (m) { e.preventDefault(); viewer?.turn(...m); } });
new ResizeObserver(() => viewer?.render()).observe(view);

// ---------- start ----------
async function boot(kept) {
  const f = kept?.form || store.get('form');
  if (f) { Object.assign(form, f); form.body = normalizeBody(f.body); if (!COPY[form.tab] && form.tab !== 'adjust') form.tab = 'fabric'; if (!CURRENCIES.includes(form.currency)) form.currency = homeCurrency; if (!ITEMS[form.item]) form.item = 'Curtain'; }
  const p = kept?.project || store.get('current');
  if (p?.spec) project = await unpack(p).catch(() => project); else project.body = { ...form.body };
  renderAll();
  try { viewer = createViewer(await import('https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js'), view); renderAll(); } catch (e) { console.error(e); $('subtitle').textContent = 'The 3D view could not load on this device. The pattern still works.'; }
  setOnline(await ai.ready);
  if (ai.local && online.ai) connectKey(ai.savedGemini().key, ai.savedGemini().model); // checks the key still works and fills the model list
}
const hot = globalThis.claude?.hot;
hot?.snapshot?.(() => ({ form, project: project.example ? null : pack(project) }));
if (hot?.ready) hot.ready(boot); else boot(hot?.data);
