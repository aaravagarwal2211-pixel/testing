// Turns a spec + body measurements into flat pattern pieces (cm, y pointing down),
// then works out whether those pieces fit on the cloth you have.
// Every piece is drawn whole (never "cut on fold"), so what you see is what you cut.
import { EASE } from './spec.js';

export const SEAM = 1.5; // seam allowance added all round
const HEM = 1.5; // extra below the finished hem; with the seam allowance that is a 3 cm hem

// ---------- geometry ----------
const lerp = (a, b, t) => a + (b - a) * t;
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
export const pathLength = (pts) => pts.slice(1).reduce((n, p, i) => n + dist(pts[i], p), 0);
function curve(p0, c1, c2, p1, n = 14) {
  const out = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, u = 1 - t;
    out.push([0, 1].map((k) => u ** 3 * p0[k] + 3 * u * u * t * c1[k] + 3 * u * t * t * c2[k] + t ** 3 * p1[k]));
  }
  return out;
}
export const area = (poly) =>
  Math.abs(poly.reduce((n, [x, y], i) => { const [a, b] = poly[(i + 1) % poly.length]; return n + x * b - a * y; }, 0)) / 2;
export function bounds(poly) {
  const xs = poly.map((p) => p[0]), ys = poly.map((p) => p[1]);
  const x = Math.min(...xs), y = Math.min(...ys);
  return { x, y, w: Math.max(...xs) - x, h: Math.max(...ys) - y };
}
const dedupe = (poly) => poly.filter((p, i) => dist(p, poly[(i + poly.length - 1) % poly.length]) > 0.01);
const mirror = (half) => dedupe([...half, ...half.map(([x, y]) => [-x, y]).reverse()]);

// Grow a polygon outwards by d (the seam allowance). Sharp corners are capped so they don't spike.
export function offset(polyIn, d) {
  const poly = dedupe(polyIn), n = poly.length;
  let signed = 0;
  poly.forEach(([x, y], i) => { const [a, b] = poly[(i + 1) % n]; signed += x * b - a * y; });
  const dir = signed > 0 ? 1 : -1;
  const normal = (a, b) => { const l = dist(a, b); return [(dir * (b[1] - a[1])) / l, (-dir * (b[0] - a[0])) / l]; };
  return poly.map((p, i) => {
    const n1 = normal(poly[(i + n - 1) % n], p), n2 = normal(p, poly[(i + 1) % n]);
    const m = [n1[0] + n2[0], n1[1] + n2[1]], len = Math.hypot(...m) || 1;
    const k = Math.min(d / Math.max(len / 2, 0.01), d * 1.8) / len;
    return [p[0] + m[0] * k, p[1] + m[1] * k];
  });
}
// Find x in [lo, hi] where the rising function f hits the target.
function solve(f, target, lo, hi) {
  for (let i = 0; i < 50; i++) { const m = (lo + hi) / 2; if (f(m) < target) lo = m; else hi = m; }
  return (lo + hi) / 2;
}
const rect = (w, h) => [[0, 0], [w, 0], [w, h], [0, h]];

// ---------- shared body numbers (the 3D view uses these too) ----------
export function bodice(spec, body) {
  const ease = EASE[spec.fit];
  const drop = Math.max(0, (ease - 10) * 0.16); // looser clothes have a dropped shoulder
  const shoulder = body.bust * 0.1 + 10 + drop;
  const base = body.bust * 0.04 + 3.6;
  const neck = {
    crew: [base, base + 1], scoop: [base + 2.5, 15], v: [base + 0.5, 19],
    boat: [shoulder - 5, 5], square: [base + 2.5, 12],
  }[spec.neckline];
  return {
    ease, shoulder, drop, neckW: neck[0], neckD: neck[1], backD: 2.2, shoulderDrop: 4.2,
    scye: body.bust / 8 + 10.5 + ease * 0.12, // armhole depth
    chest: (body.bust + ease) / 4, waistY: body.height * 0.25, hipY: body.height * 0.25 + 20,
  };
}
export const hasWaistSeam = (spec) => spec.kind === 'dress' && ['gathered', 'circle'].includes(spec.skirtShape);

function neckCurve(b, depth, shape) {
  const a = [0, depth], z = [b.neckW, 0];
  if (shape === 'v') return [a, z];
  if (shape === 'square') return [a, [b.neckW - 0.6, depth], z];
  return curve(a, [b.neckW * 0.62, depth], [b.neckW, depth * 0.55], z);
}
function armhole(b) {
  const h = b.scye - b.shoulderDrop;
  return curve([b.shoulder, b.shoulderDrop], [b.shoulder - 1.6, b.shoulderDrop + h * 0.58],
    [b.shoulder + (b.chest - b.shoulder) * 0.15, b.scye], [b.chest, b.scye]);
}

function side(spec, body, b) {
  const quarter = (c) => (c + b.ease) / 4;
  if (spec.kind === 'top') {
    const hem = spec.length > b.waistY + 10 ? Math.max(b.chest, quarter(body.hip) - 1) : b.chest;
    return [[hem, spec.length + HEM]];
  }
  const waist = Math.min(b.chest, quarter(body.waist) + (spec.fit === 'close' ? 0.5 : 2));
  if (hasWaistSeam(spec)) return [[waist, b.waistY]];
  const hip = Math.max(waist, quarter(body.hip));
  const flare = spec.skirtShape === 'aline' ? Math.max(0, spec.length - b.hipY) * 0.16 : 0;
  return [[waist, b.waistY], [hip, b.hipY], [hip + flare, spec.length + HEM]];
}

function bodicePieces(spec, body, opts, out) {
  const b = bodice(spec, body);
  const down = side(spec, body, b);
  const bottom = down.at(-1)[1];
  const half = (depth, shape) => dedupe([...neckCurve(b, depth, shape), ...armhole(b), ...down, [0, bottom]]);
  const neckLen = 2 * (pathLength(neckCurve(b, b.neckD, spec.neckline)) + pathLength(neckCurve(b, b.backD, 'crew')));
  const split = (name, id, pts, extra, note) => {
    // an opening down the middle: extend past centre, and cut two mirrored pieces
    const poly = dedupe([...pts, [-extra, pts.at(-1)[1]], [-extra, pts[0][1]]]);
    out.push({ id, name, qty: 2, pair: true, poly, note, lines: [[[0, pts[0][1]], [0, bottom]]] });
  };
  const frontHalf = half(b.neckD, spec.neckline), backHalf = half(b.backD, 'crew');
  const frontOpen = spec.opening === 'buttons' || (spec.opening === 'zip' && spec.kind === 'top');
  if (frontOpen) {
    const buttons = spec.opening === 'buttons';
    split('Front', 'front', frontHalf, buttons ? 6.5 : 1,
      buttons ? 'The dashed line is the centre front. Fold the extra back to make the button band.' : 'The zip goes on the dashed centre line.');
    if (buttons) {
      const n = Math.max(3, Math.round((bottom - b.neckD) / 9));
      out.at(-1).dots = Array.from({ length: n }, (_, i) => [0, lerp(b.neckD + 1.5, bottom - 9, i / (n - 1))]);
    }
  } else out.push({ id: 'front', name: 'Front', qty: 1, poly: mirror(frontHalf) });
  if (spec.opening === 'zip' && spec.kind === 'dress') split('Back', 'back', backHalf, 1, 'The zip goes on the dashed centre line.');
  else out.push({ id: 'back', name: 'Back', qty: 1, poly: mirror(backHalf) });

  const armLen = 2 * pathLength(armhole(b));
  if (spec.sleeve > 0) out.push(sleevePiece(spec, body, b, armLen));
  else out.push({ id: 'armbind', name: 'Armhole binding', qty: 2, poly: rect(armLen + 2, 4), rot: true, note: 'Best cut on the diagonal (bias) if you have room.' });

  if (spec.collar === 'hood') {
    const bot = neckLen / 2;
    out.push({ id: 'hood', name: 'Hood', qty: 2, pair: true, poly: dedupe([[0, 0], ...curve([bot - 2, 0], [bot + 7, 1], [bot + 6, 16], [bot + 1, 27]), [bot, 35], [0, 35]]) });
  } else if (spec.collar === 'shirt') {
    const w = neckLen + 3;
    out.push({ id: 'collar', name: 'Collar', qty: 2, rot: true, poly: [[0, 0], [w, 0], [w + 2, 7.5], [-2, 7.5]], note: 'One outer, one under. Iron interfacing on one.' });
  } else if (spec.collar === 'stand') {
    out.push({ id: 'collar', name: 'Stand collar', qty: 2, rot: true, poly: rect(neckLen + 3, 4), note: 'Iron interfacing on one.' });
  } else if (opts.stretch) {
    out.push({ id: 'neckband', name: 'Neckband', qty: 1, rot: true, poly: rect(neckLen * 0.87, 5), note: 'Shorter than the neckline on purpose: stretch it as you sew.' });
  } else {
    out.push({ id: 'neckbind', name: 'Neck binding', qty: 1, rot: true, poly: rect(neckLen + 2, 4), note: 'Best cut on the diagonal (bias) if you have room.' });
  }

  if (!opts.stretch && spec.opening === 'none') {
    if (neckLen < body.height * 0.34) opts.warn.push('This neckline is too small to pull over a head in fabric that does not stretch. Add a front or back opening, or pick a wider neckline.');
    if (spec.kind === 'dress' && spec.fit === 'close') opts.warn.push('A close-fitting dress in fabric that does not stretch needs a zip to get into.');
  }
  return { b, waistHalf: down[0][0], neckLen, armLen };
}

function capCurve(w, h) {
  const left = curve([-w, h], [-w * 0.55, h], [-w * 0.5, 0], [0, 0]);
  return [...left, ...left.slice(0, -1).map(([x, y]) => [-x, y]).reverse()];
}
function sleevePiece(spec, body, b, armLen) {
  const capH = (b.scye - b.shoulderDrop) * (b.ease > 14 ? 0.55 : 0.72);
  const puff = spec.sleeveShape === 'puff';
  // The sleeve top must be as long as the armhole it is sewn into: solve for the width that does it.
  const target = armLen * (puff ? 1.35 : 1) + 1;
  const w = solve((x) => pathLength(capCurve(x, capH)), target, 6, 70);
  const total = Math.max(spec.sleeve, capH + 3) + HEM;
  const t = Math.min(1, (total - capH) / (body.height * 0.27));
  const wrist = body.bust * 0.06 + 5.5 + b.ease * 0.12;
  const hem = puff ? w * 0.95 : spec.sleeveShape === 'bell' ? w * (1 + 0.25 * t) : Math.min(w, lerp(w * 0.97, wrist, t));
  return {
    id: 'sleeve', name: 'Sleeve', qty: 2, pair: true, armLen, capLen: pathLength(capCurve(w, capH)), capH, halfW: w, halfHem: hem,
    poly: dedupe([...capCurve(w, capH), [hem, total], [-hem, total]]),
    note: puff ? 'Gather the top and the hem edge.' : undefined,
  };
}

// Skirt panels. `join` is the seam length the top edge is sewn to (dress bodice), or null for a skirt with its own waist.
function skirtPieces(spec, body, join, len, out) {
  const elastic = spec.waist === 'elastic';
  const own = join == null;
  const wearWaist = own ? (elastic ? body.hip + 6 : body.waist + 2) : join;
  const band = own ? 3.5 : 0;
  const L = len - band + HEM;
  if (spec.skirtShape === 'circle') {
    const r = wearWaist / (2 * Math.PI), R = r + L, arc = [];
    for (let i = 0; i <= 36; i++) arc.push([Math.cos((i / 36) * Math.PI), Math.sin((i / 36) * Math.PI)]);
    out.push({ id: 'skirt', name: 'Skirt half', qty: 2, poly: dedupe([...arc.map(([x, y]) => [x * R, y * R]), ...arc.slice().reverse().map(([x, y]) => [x * r, y * r])]) });
  } else if (spec.skirtShape === 'gathered') {
    const w = Math.max(body.hip + 14, (own ? body.waist : join) * 1.7) / 2;
    out.push({ id: 'skirt', name: 'Skirt panel', qty: 2, poly: rect(w, L), note: 'Gather the top edge to fit.' });
  } else {
    const hip = (body.hip + 4) / 4, hipY = Math.min(20 - band, L * 0.5);
    const top = elastic ? (body.hip + 6) / 4 : body.waist / 4 + 3;
    const hem = Math.max(hip, top) + (spec.skirtShape === 'aline' ? L * 0.16 : 0);
    const half = elastic ? [[0, 0], [top, 0], [hem, L], [0, L]]
      : [[0, 0.8], [top, 0], ...curve([top, 0], [top + (hip - top) * 0.6, hipY * 0.35], [hip, hipY * 0.7], [hip, hipY], 8).slice(1), [hem, L], [0, L]];
    const darts = elastic ? undefined : [-1, 1].map((s) => [[s * (top / 2 - 1.25), 0.4], [(s * top) / 2, 11], [s * (top / 2 + 1.25), 0.4]]);
    out.push({ id: 'skirt', name: 'Skirt front / back', qty: 2, poly: mirror(half), lines: darts, note: darts && 'Sew the two V-shaped darts first. Leave the top 18 cm of one side seam open for the zip.' });
  }
  if (own) {
    const w = elastic ? body.hip + 6 : body.waist + 5;
    out.push({ id: 'waistband', name: 'Waistband', qty: 1, rot: true, poly: rect(w, 7), note: elastic ? `Folds in half to hold ${Math.round(body.waist * 0.92)} cm of elastic.` : 'Folds in half. Iron interfacing on first.' });
  }
}

function trouserPieces(spec, body, out) {
  const ease = EASE[spec.fit] * 0.6;
  const elastic = spec.waist === 'elastic';
  const q = (body.hip + ease) / 4, band = 3.5;
  const crotch = body.hip / 4 + 1.5 + ease * 0.15, L = Math.max(spec.length - band, crotch + 6) + HEM;
  const hemHalf = { slim: 8.5, straight: 11, wide: 16 }[spec.legShape] * (body.hip / 102) ** 0.6;
  const t = Math.min(1, (L - crotch) / (body.height * 0.42)); // shorts are wider at the hem than full-length legs
  const waist = elastic ? q : Math.min(q, body.waist / 4 + 2.5);
  const leg = (ext, rise, extraHem, tipY) => {
    const cx = (q - ext) / 2, thigh = (q + ext) / 2;
    const h = lerp(Math.max(thigh - 1.5, hemHalf), hemHalf, t) + extraHem;
    const inseam = [[-ext, tipY], [cx - h, L]];
    return { inseam, poly: dedupe([[rise * 0.5, -rise], [waist, 0], ...curve([waist, 0], [q, crotch * 0.3], [q, crotch * 0.6], [q, crotch * 0.8], 6), [cx + h, L], [cx - h, L], [-ext, tipY], ...curve([-ext, tipY], [-ext * 0.4, tipY], [0, tipY - ext * 0.3], [0, tipY - ext * 1.6 - 1]), ]) };
  };
  const fExt = body.hip / 20 + 0.5, bExt = body.hip / 10 + 0.5;
  const front = leg(fExt, 0, 0, crotch);
  const want = pathLength(front.inseam);
  // Lower the back crotch point until both inside-leg seams are the same length.
  const tipY = solve((y) => -pathLength(leg(bExt, 2.5, 1, y).inseam), -want, crotch - 6, crotch + 8);
  const back = leg(bExt, 2.5, 1, tipY);
  out.push({ id: 'legfront', name: 'Front leg', qty: 2, pair: true, poly: front.poly, inseam: want });
  out.push({ id: 'legback', name: 'Back leg', qty: 2, pair: true, poly: back.poly, inseam: pathLength(back.inseam) });
  const w = elastic ? q * 4 : body.waist + 5;
  out.push({ id: 'waistband', name: 'Waistband', qty: 1, rot: true, poly: rect(w, 7), note: elastic ? `Folds in half to hold ${Math.round(body.waist * 0.92)} cm of elastic.` : 'Folds in half. Iron interfacing on first. Needs a fly or side zip.' });
}

export function draft(spec, body, { stretch = false } = {}) {
  const out = [], opts = { stretch, warn: [] };
  let info = {};
  if (spec.kind === 'top' || spec.kind === 'dress') {
    info = bodicePieces(spec, body, opts, out);
    if (hasWaistSeam(spec)) skirtPieces(spec, body, info.waistHalf * 4, spec.length - info.b.waistY, out);
  } else if (spec.kind === 'skirt') skirtPieces(spec, body, null, spec.length, out);
  else if (spec.kind === 'trousers') trouserPieces(spec, body, out);
  else if (spec.kind === 'tote') {
    out.push({ id: 'body', name: 'Bag side', qty: 2, rot: true, poly: rect(spec.width + spec.depth, spec.height + spec.depth / 2 + 2), note: spec.depth ? `Box the bottom corners to ${spec.depth} cm.` : undefined });
    out.push({ id: 'strap', name: 'Strap', qty: 2, rot: true, poly: rect(60, 7), note: 'Fold in four lengthways, then stitch.' });
  } else if (spec.kind === 'pouch') {
    out.push({ id: 'outer', name: 'Outside', qty: 2, rot: true, poly: rect(spec.width, spec.height) });
    out.push({ id: 'lining', name: 'Lining', qty: 2, rot: true, poly: rect(spec.width, spec.height), note: 'Any thin fabric works here.' });
  } else if (spec.kind === 'cushion') {
    out.push({ id: 'front', name: 'Front', qty: 1, rot: true, poly: rect(spec.width, spec.height) });
    out.push({ id: 'back', name: 'Back flap', qty: 2, rot: true, poly: rect(spec.width, spec.height / 2 + 8), note: 'The two flaps overlap, so no zip is needed.' });
  } else if (spec.kind === 'apron') {
    const w = spec.width / 2, bib = w * 0.4, bibH = Math.min(28, spec.height * 0.36);
    out.push({ id: 'body', name: 'Apron', qty: 1, poly: mirror([[0, 0], [bib, 0], ...curve([bib, 0], [bib + 1, bibH * 0.75], [w * 0.7, bibH], [w, bibH]).slice(1), [w, spec.height + HEM], [0, spec.height + HEM]]) });
    out.push({ id: 'tie', name: 'Waist tie', qty: 2, rot: true, poly: rect(75, 5) });
    out.push({ id: 'loop', name: 'Neck loop', qty: 1, rot: true, poly: rect(58, 5) });
  } else out.push({ id: 'panel', name: 'Piece', qty: spec.count, rot: true, poly: rect(spec.width, spec.height) });

  if (spec.pockets) {
    const small = spec.kind === 'top' && spec.pockets <= 2;
    out.push({ id: 'pocket', name: 'Pocket', qty: spec.pockets, rot: true, poly: rect(small ? 12 : 16, small ? 14 : 18), note: 'Includes a fold-down top edge.' });
  }

  const pieces = out.map((p) => {
    const cut = offset(p.poly, SEAM), b = bounds(cut);
    const move = (pts) => pts.map(([x, y]) => [x - b.x, y - b.y]);
    return { ...p, poly: move(p.poly), cut: move(cut), lines: (p.lines || []).map(move), dots: move(p.dots || []), w: b.w, h: b.h };
  });
  return { pieces, warnings: opts.warn, neckLen: info.neckLen };
}

// ---------- cutting layout ----------
// Places each piece's bounding box at the lowest free spot, trying a few orders and keeping the best.
// cloth = { width, length, count }; length Infinity means "off the roll, tell me how much".
export function layout(pieces, cloth) {
  const items = pieces.flatMap((p) => Array.from({ length: p.qty }, (_, i) => ({ piece: p, n: i, flip: !!p.pair && i % 2 === 1 })));
  const orders = [(a) => -a.piece.h, (a) => -a.piece.w * a.piece.h, (a) => -a.piece.w, (a) => -Math.max(a.piece.w, a.piece.h)];
  let best = null;
  for (const key of orders) {
    const res = place(items.slice().sort((a, b) => key(a) - key(b)), cloth);
    if (!best || res.missing.length < best.missing.length || (res.missing.length === best.missing.length && res.used < best.used)) best = res;
  }
  return { ...best, fits: best.missing.length === 0 };
}
function place(items, { width, length, count = 1 }) {
  const placed = [], missing = [];
  for (const it of items) {
    const { w, h } = it.piece;
    const shapes = it.piece.rot ? [[w, h, false], [h, w, true]] : [[w, h, false]];
    let spot = null;
    for (let sheet = 0; sheet < count && !spot; sheet++) {
      const here = placed.filter((p) => p.sheet === sheet);
      const xs = [0, ...here.map((p) => p.x + p.w)], ys = [0, ...here.map((p) => p.y + p.h)];
      for (const [pw, ph, rot] of shapes) for (const y of ys) for (const x of xs) {
        if (x + pw > width + 0.01 || y + ph > length + 0.01) continue;
        if (spot && (y + ph > spot.y + spot.h || (y + ph === spot.y + spot.h && x >= spot.x))) continue;
        if (here.some((p) => x < p.x + p.w - 0.01 && x + pw > p.x + 0.01 && y < p.y + p.h - 0.01 && y + ph > p.y + 0.01)) continue;
        spot = { ...it, sheet, x, y, w: pw, h: ph, rot };
      }
    }
    if (spot) placed.push(spot); else missing.push(it);
  }
  return { placed, missing, used: Math.max(0, ...placed.map((p) => p.y + p.h)) };
}

// Metres to buy at a given roll width (rounded up to 10 cm, plus 5% for shrinkage). null = too wide for that roll.
export function metresNeeded(pieces, rollWidth) {
  const r = layout(pieces, { width: rollWidth, length: Infinity });
  return r.fits ? Math.ceil(r.used * 1.05 / 10) / 10 : null;
}

// Shorten / shrink until the pieces fit the cloth. Returns a new spec, or null if nothing reasonable fits.
export function shrinkToFit(spec, body, cloth, opts, range) {
  const test = (s) => layout(draft(s, body, opts).pieces, cloth).fits;
  const tries = [spec];
  if (spec.pockets) tries.push({ ...spec, pockets: 0 });
  if (['gathered', 'circle'].includes(spec.skirtShape) && ['skirt', 'dress'].includes(spec.kind)) tries.push({ ...spec, pockets: 0, skirtShape: 'aline' });
  if (spec.sleeve > 22) tries.push({ ...spec, pockets: 0, sleeve: 20 });
  if (spec.sleeve > 0) tries.push({ ...spec, pockets: 0, sleeve: 0 });
  for (const t of tries) {
    for (let k = 1; k >= 0.55; k -= 0.025) {
      const s = { ...t };
      for (const f of ['length', 'width', 'height', 'depth']) if (s[f]) s[f] = Math.max(range(s.kind, f)[0], Math.round(t[f] * k * 2) / 2);
      if (test(s)) return s;
    }
  }
  return null;
}
