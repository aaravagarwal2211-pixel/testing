import test from 'node:test';
import assert from 'node:assert/strict';
import { clean, prompts, swatch } from '../js/ai.js';
import { BODY_PRESETS } from '../js/spec.js';

test('junk answers are rejected or cleaned, never passed through', () => {
  for (const junk of [null, {}, [], { ideas: 'x' }, { ideas: [null, {}] }]) assert.throws(() => clean.ideas(junk, 1));
  assert.throws(() => clean.copy({}, 1)); assert.throws(() => clean.plan({ steps: [{}] })); assert.throws(() => clean.change(null));
  const r = clean.ideas({ cloth: { stretch: 'lots', main: '#AABBCC', swatch: { image: 9, x: 2, y: -1, w: 5, h: 'a' } }, ideas: [{ title: 5, hours: 'many', spec: { kind: 'rocket' } }] }, 2);
  assert.equal(r.cloth.stretch, 'none'); assert.equal(r.ideas[0].spec.main, '#aabbcc');
  const s = r.cloth.swatch; assert.ok(s.image === 1 && s.x + s.w <= 1.0001 && s.y + s.h <= 1.0001);
});
test('only real https links survive, and money is ordered', () => {
  const p = clean.prices({ prices: [{ name: 'Zip', low: 9, high: 3, url: 'https://shop.example/zip' }, { name: 'Bad', low: 1, high: 2, url: 'javascript:alert(1)' }, { name: 'Bad2', high: 2, url: 'https://a"onclick=x' }] });
  assert.equal(p.length, 1); assert.deepEqual([p[0].low, p[0].high], [3, 9]);
});
test('own-fabric swatch never points at the garment picture', () => {
  const r = clean.copy({ spec: { kind: 'top' }, own: { swatch: { image: 1 } } }, 2);
  assert.equal(r.own.swatch.image, 1); // second picture, counted from 0
  assert.equal(swatch(null, 1), null);
});
test('every prompt builds and carries the facts it needs', () => {
  const ctx = { images: [1, 2], item: 'old "curtain"', cloth: { width: 130, length: 200, count: 2 }, body: BODY_PRESETS.M, skill: 'beginner', machine: false, wish: 'a skirt', hasCloth: true, title: 'T', spec: { kind: 'top' }, clothName: 'c', stretch: 'none', pieces: 'Front x1', currency: 'INR', items: ['Zip'], ownCloth: true, fits: false, missing: 'Sleeve' };
  for (const [k, f] of Object.entries(prompts)) { const t = f(ctx); assert.ok(!/undefined|\[object/.test(t), k); assert.ok(t.includes('JSON')); }
  assert.ok(prompts.ideas(ctx).includes('2 pieces, each 130 cm wide x 200 cm long'));
});
