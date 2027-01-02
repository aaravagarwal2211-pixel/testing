import test from 'node:test';
import assert from 'node:assert/strict';
import { KINDS, OPTIONS, BODY_PRESETS, FIELDS, normalizeSpec, range } from '../js/spec.js';
import { draft, layout, offset, area, bounds, metresNeeded, shrinkToFit, SEAM } from '../js/draft.js';
import { patternPdf, tiles, PAPER } from '../js/pdf.js';

const M = BODY_PRESETS.M;
// every option of every kind, one change at a time, at min / default / max lengths
function* allSpecs() {
  for (const kind of Object.keys(KINDS)) {
    yield { kind };
    for (const f of FIELDS[kind]) {
      if (OPTIONS[f]) for (const v of Object.keys(OPTIONS[f])) for (const sleeve of [0, 20, 60]) yield { kind, sleeve, [f]: v };
      else { const [lo, hi] = range(kind, f); yield { kind, [f]: lo }; yield { kind, [f]: hi }; }
    }
  }
}

test('normalizeSpec makes anything safe', () => {
  for (const junk of [null, 5, 'x', [], {}, { kind: '__proto__', length: NaN, main: 'red;}', neckline: 'constructor' }, { kind: 'top', length: 1e9, sleeve: '20cm' }]) {
    const s = normalizeSpec(junk);
    assert.ok(KINDS[s.kind]); assert.match(s.main, /^#[0-9a-f]{6}$/);
    assert.ok(Object.hasOwn(OPTIONS.neckline, s.neckline));
    for (const v of Object.values(s)) assert.ok(typeof v === 'string' || Number.isFinite(v));
  }
  assert.equal(normalizeSpec({ kind: 'top', length: 1e9 }).length, 95);
  assert.equal(normalizeSpec({ kind: 'top', sleeve: '20cm' }).sleeve, 20);
});

test('every kind, option and size drafts valid pieces', () => {
  for (const body of Object.values(BODY_PRESETS)) for (const raw of allSpecs()) {
    const d = draft(normalizeSpec(raw), body);
    assert.ok(d.pieces.length, JSON.stringify(raw));
    for (const p of d.pieces) {
      const where = `${JSON.stringify(raw)} ${body.bust} ${p.id}`;
      for (const pt of [...p.cut, ...p.poly, ...p.lines.flat(), ...p.dots]) assert.ok(pt.every(Number.isFinite), where);
      assert.ok(p.w > 3 && p.h > 3 && p.w < 320 && p.h < 320, `${where} ${p.w}x${p.h}`);
      assert.ok(area(p.cut) > area(p.poly), where);
    }
  }
});

test('sleeve tops match the armhole they are sewn into', () => {
  for (const body of Object.values(BODY_PRESETS)) for (const fit of Object.keys(OPTIONS.fit)) {
    const s = draft(normalizeSpec({ kind: 'top', sleeve: 58, fit }), body).pieces.find((p) => p.id === 'sleeve');
    assert.ok(Math.abs(s.capLen - s.armLen - 1) < 0.05, `${fit} ${body.bust}: cap ${s.capLen} armhole ${s.armLen}`);
  }
});

test('front and back inside-leg seams match', () => {
  for (const body of Object.values(BODY_PRESETS)) for (const legShape of Object.keys(OPTIONS.legShape)) for (const length of [35, 70, 100]) {
    const d = draft(normalizeSpec({ kind: 'trousers', legShape, length }), body).pieces;
    const [f, b] = ['legfront', 'legback'].map((id) => d.find((p) => p.id === id).inseam);
    assert.ok(Math.abs(f - b) < 0.1, `${legShape} ${length} ${body.hip}: ${f} vs ${b}`);
  }
});

test('garments go round the body', () => {
  for (const body of Object.values(BODY_PRESETS)) {
    const top = draft(normalizeSpec({ kind: 'top' }), body).pieces;
    const chest = bounds(top.find((p) => p.id === 'front').poly).w + bounds(top.find((p) => p.id === 'back').poly).w;
    assert.ok(chest >= body.bust + 5, `chest ${chest} on ${body.bust}`);
    for (const skirtShape of Object.keys(OPTIONS.skirtShape)) {
      const sk = draft(normalizeSpec({ kind: 'skirt', skirtShape }), body).pieces.find((p) => p.id === 'skirt');
      assert.ok(bounds(sk.poly).w * 2 >= body.hip, skirtShape);
    }
  }
});

test('seam allowance is the right width', () => {
  const sq = offset([[0, 0], [10, 0], [10, 20], [0, 20]], SEAM);
  const b = bounds(sq);
  assert.ok(Math.abs(b.w - 13) < 1e-6 && Math.abs(b.h - 23) < 1e-6);
});

test('layout never overlaps, never leaves the cloth, and accounts for every piece', () => {
  for (const raw of allSpecs()) for (const cloth of [{ width: 60, length: 90, count: 1 }, { width: 110, length: 130, count: 2 }, { width: 150, length: Infinity }]) {
    const { pieces } = draft(normalizeSpec(raw), M), r = layout(pieces, cloth);
    assert.equal(r.placed.length + r.missing.length, pieces.reduce((n, p) => n + p.qty, 0));
    r.placed.forEach((a, i) => {
      assert.ok(a.x >= 0 && a.y >= 0 && a.x + a.w <= cloth.width + 0.02 && a.y + a.h <= cloth.length + 0.02);
      for (const b of r.placed.slice(i + 1)) if (a.sheet === b.sheet)
        assert.ok(a.x + a.w <= b.x + 0.02 || b.x + b.w <= a.x + 0.02 || a.y + a.h <= b.y + 0.02 || b.y + b.h <= a.y + 0.02, JSON.stringify(raw));
    });
  }
});

test('fabric amounts are in the range a shop would quote', () => {
  const need = (raw, w = 140) => metresNeeded(draft(normalizeSpec(raw), M).pieces, w);
  const tee = need({ kind: 'top', sleeve: 20 }), dress = need({ kind: 'dress', sleeve: 20 }), pants = need({ kind: 'trousers' });
  assert.ok(tee >= 0.8 && tee <= 1.6, `tee ${tee}`);
  assert.ok(dress >= 1.2 && dress <= 3, `dress ${dress}`);
  assert.ok(pants >= 1.1 && pants <= 2.6, `trousers ${pants}`);
});

test('shrinkToFit returns something that fits, or null', () => {
  const cloth = { width: 100, length: 100, count: 1 }, spec = normalizeSpec({ kind: 'dress', sleeve: 58, length: 120, skirtShape: 'gathered' });
  const s = shrinkToFit(spec, M, cloth, {}, range);
  if (s) assert.ok(layout(draft(s, M).pieces, cloth).fits);
  const t = shrinkToFit(normalizeSpec({ kind: 'tote' }), M, { width: 60, length: 80, count: 1 }, {}, range);
  assert.ok(t);
  assert.equal(shrinkToFit(spec, M, { width: 10, length: 10, count: 1 }, {}, range), null);
});

test('warns when a head will not fit, and not when it will', () => {
  const w = (raw, o) => draft(normalizeSpec(raw), M, o).warnings.length;
  assert.equal(w({ kind: 'top', neckline: 'crew' }), 1);
  assert.equal(w({ kind: 'top', neckline: 'crew' }, { stretch: true }), 0);
  assert.equal(w({ kind: 'top', neckline: 'crew', opening: 'buttons' }), 0);
  assert.equal(w({ kind: 'top', neckline: 'scoop' }), 0);
});

test('pdf: tiles cover each piece, xref offsets are right, text is escaped', () => {
  const { pieces } = draft(normalizeSpec({ kind: 'dress', sleeve: 40, opening: 'buttons' }), M);
  for (const paper of Object.keys(PAPER)) {
    for (const p of pieces) for (const [x, y] of p.cut)
      assert.ok(tiles(p, paper).some((t) => x >= t.x - 1e-6 && x <= t.x + t.w + 1e-6 && y >= t.y - 1e-6 && y <= t.y + t.h + 1e-6), `${p.id} ${x},${y}`);
    const pdf = patternPdf('Robe d’été (v2) \\ साड़ी', pieces, paper);
    assert.match(pdf, /^[\x0a\x20-\x7e]*$/);
    const start = +pdf.match(/startxref\n(\d+)/)[1];
    assert.ok(pdf.slice(start).startsWith('xref'));
    [...pdf.slice(start).matchAll(/^(\d{10}) 00000 n/gm)].forEach((m, i) => assert.ok(pdf.slice(+m[1]).startsWith(`${i + 1} 0 obj`)));
  }
});
