import test from 'node:test';
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { lookup } from '../src/lookup.js';

const product = (brand_name, name, strength, dosage_form = 'TABLET') => ({ brand_name, dosage_form, labeler_name: 'L', active_ingredients: [{ name, strength }] });
/** openFDA matches any brand containing the word, so the replies here do too. */
function fda(t, results) {
  const real = globalThis.fetch;
  globalThis.fetch = async () => ({ ok: true, json: async () => ({ results }) });
  t.after(() => { globalThis.fetch = real; });
  delete process.env.ANTHROPIC_API_KEY;
}

test('a longer brand name is never taken for the one asked about', async t => {
  fda(t, [product('Tylenol Cold and Flu', 'DEXTROMETHORPHAN', '10 mg/1'), product('Tylenol', 'ACETAMINOPHEN', '500 mg/1')]);
  assert.deepEqual((await lookup('Tylenol')).map(s => s.composition), ['ACETAMINOPHEN 500 mg/1']);
  fda(t, [product('Tylenol Cold and Flu', 'DEXTROMETHORPHAN', '10 mg/1')]);
  assert.deepEqual(await lookup('Tylenol'), []);
});

test('several strengths are offered as a choice, and a typed strength must match', async t => {
  fda(t, [product('LIPITOR', 'ATORVASTATIN', '10 mg/1'), product('Lipitor', 'ATORVASTATIN', '20 mg/1'), product('Lipitor', 'ATORVASTATIN', '20 mg/1')]);
  assert.equal((await lookup('Lipitor')).length, 2);
  assert.deepEqual((await lookup('Lipitor 20 mg')).map(s => s.composition), ['ATORVASTATIN 20 mg/1']);
  assert.deepEqual(await lookup('Lipitor 40'), []);
});

test('an AI answer counts only when it is complete and names its sources', async t => {
  let answer;
  const server = createServer((req, res) => { req.resume(); res.setHeader('content-type', 'application/json'); res.end(JSON.stringify(answer)); });
  await new Promise(r => server.listen(0, r));
  t.after(() => server.close());
  fda(t, []); // and restore fetch after, but the AI client needs the real one
  const none = globalThis.fetch;
  const { Agent, request } = await import('node:http');
  globalThis.fetch = (url, init) => String(url).includes('api.fda.gov') ? none(url) : new Promise((ok, no) => {
    const q = request(String(url), { method: init.method, headers: Object.fromEntries(new Headers(init.headers)), agent: new Agent() }, r => {
      const parts = []; r.on('data', c => parts.push(c)); r.on('end', () => ok(new Response(Buffer.concat(parts), { status: r.statusCode, headers: { 'content-type': 'application/json' } })));
    });
    q.on('error', no); q.end(init.body);
  });
  process.env.ANTHROPIC_API_KEY = 'test'; process.env.ANTHROPIC_BASE_URL = `http://localhost:${server.address().port}`;
  t.after(() => { delete process.env.ANTHROPIC_API_KEY; delete process.env.ANTHROPIC_BASE_URL; });
  const input = { found: true, composition: 'Paracetamol 500 mg', strength: '500 mg', form: 'tablet', manufacturer: 'M', sources: ['https://example.test/leaflet'] };
  const say = (over, stop_reason = 'tool_use') => { answer = { id: 'm', type: 'message', role: 'assistant', model: 'x', stop_reason, usage: { input_tokens: 1, output_tokens: 1 },
    content: [{ type: 'tool_use', id: 't', name: 'record_composition', input: { ...input, ...over } }] }; };
  say({});
  assert.deepEqual((await lookup('Panadol')).map(s => s.composition), ['Paracetamol 500 mg']);
  say({ sources: [] });
  assert.deepEqual(await lookup('Panadol'), []);
  say({}, 'max_tokens');
  assert.deepEqual(await lookup('Panadol'), []);
});
