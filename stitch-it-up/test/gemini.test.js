import test from 'node:test';
import assert from 'node:assert/strict';
import { connect, errorCode, gemini, pickModels, reader } from '../js/gemini.js';

const ev = (parts, finishReason) => `data: ${JSON.stringify({ candidates: [{ content: { parts }, finishReason }] })}\r\n\r\n`;
const code = (c) => (e) => e.code === c;

test('the newest plain Flash model comes first, and models that cannot answer in text are left out', () => {
  const m = (id, can = ['generateContent']) => ({ name: `models/${id}`, displayName: id, supportedGenerationMethods: can });
  const got = pickModels([m('gemini-4-carbon'), m('gemini-3.5-flash-lite'), m('gemini-3.6-flash'), m('gemini-3.8-flash'), m('gemini-3.8-flash-tts'), m('gemini-nano-banana-3'), m('gemma-3'), m('gemini-embedding-2', ['embedContent']), null]).map((x) => x.id);
  assert.deepEqual(got, ['gemini-3.8-flash', 'gemini-3.6-flash', 'gemini-3.5-flash-lite', 'gemini-4-carbon']);
  assert.deepEqual(pickModels(null), []);
});
test('Google errors become messages the page knows', () => {
  assert.equal(errorCode(400, { error: { code: 400, status: 'INVALID_ARGUMENT', details: [{ reason: 'API_KEY_INVALID' }, {}] } }), 'bad_key');
  assert.deepEqual([errorCode(403), errorCode(404), errorCode(429, null), errorCode(503, {}), errorCode(400, {})], ['bad_key', 'model_gone', 'rate_limited', 'busy', 'other']);
});
test('a streamed answer survives being cut anywhere, and thinking is ignored', () => {
  const all = ev([{ text: 'hmm {', thought: true }]) + ev([{ text: '{"a":' }]) + ev([{ text: '"é"}' }], 'STOP');
  for (let n = 1; n < all.length; n += 7) { const r = reader(); r.feed(all.slice(0, n)); r.feed(all.slice(n)); assert.deepEqual(r.finish(), { a: 'é' }); }
  const r = reader(); r.feed(ev([{ text: '```json\n{"a":1}\n```' }], 'STOP')); assert.deepEqual(r.finish(), { a: 1 });
});
test('blocked, cut short and broken answers are told apart', () => {
  assert.throws(() => reader().feed('data: {"promptFeedback":{"blockReason":"SAFETY"}}\n'), code('refused'));
  assert.throws(() => reader().feed('data: {"error":{"code":503}}\n'), code('busy'));
  for (const [why, want] of [['SAFETY', 'refused'], ['MAX_TOKENS', 'invalid_json'], ['STOP', 'invalid_json']]) { const r = reader(); r.feed(ev([{ text: '{"a"' }], why)); assert.throws(() => r.finish(), code(want)); }
});
test('the key travels in a header, never in the address', async (t) => {
  const seen = [];
  t.mock.method(globalThis, 'fetch', async (url, o) => { seen.push([url, o]); return url.includes('models?') ? Response.json({ models: [{ name: 'models/gemini-3.8-flash', supportedGenerationMethods: ['generateContent'] }] }) : new Response(ev([{ text: '{"ok":true}' }], 'STOP')); });
  const g = await connect('SECRET', 'gone-model'); assert.equal(g.model, 'gemini-3.8-flash');
  assert.deepEqual(await gemini(g).json('hi'), { ok: true });
  for (const [url, o] of seen) { assert.ok(!url.includes('SECRET')); assert.equal(o.headers['x-goog-api-key'], 'SECRET'); }
});
