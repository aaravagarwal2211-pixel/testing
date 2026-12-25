import test from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { totpAt } from '../src/account.js';

const PORT = 3999, base = `http://localhost:${PORT}`;

test('logins, roles and the bot feed over HTTP', async t => {
  const dir = mkdtempSync(join(tmpdir(), 'vitals-'));
  let server;
  const boot = async () => {
    server = spawn(process.execPath, ['server.js'], {
      env: { ...process.env, PORT, DB_PATH: join(dir, 'db'), PUBLIC_URL: base, ADMIN_EMAIL: 'a@example.test',
        ADMIN_PASSWORD: 'test-password-1', BOT_API_KEY: 'test-bot-key', ANTHROPIC_API_KEY: '' },
    });
    await new Promise(r => server.stdout.once('data', r));
  };
  const restart = async () => { await new Promise(r => { server.once('exit', r); server.kill(); }); await boot(); };
  t.after(() => { server.kill(); rmSync(dir, { recursive: true, force: true }); });
  await boot();

  const call = async (path, { body, cookie, headers = {}, method = body ? 'POST' : 'GET' } = {}) => {
    const res = await fetch(base + path, { method, body: body && JSON.stringify(body),
      headers: { ...(body && { 'content-type': 'application/json' }), ...(cookie && { cookie }), ...headers } });
    return { status: res.status, cookie: res.headers.get('set-cookie')?.split(';')[0], data: res.headers.get('content-type').includes('json') ? await res.json() : null };
  };
  const signIn = async (email, password) => (await call('/api/login', { body: { email, password } })).cookie;

  assert.equal((await call('/api/customers')).status, 401);
  assert.equal(await signIn('a@example.test', 'wrong-password'), undefined);
  const admin = await signIn('a@example.test', 'test-password-1');
  await call('/api/users', { cookie: admin, body: { name: 'S', email: 's@example.test', password: 'test-password-2', role: 'sales' } });
  const sales = await signIn('s@example.test', 'test-password-2');

  const med = (await call('/api/medicines', { cookie: admin, body: { name: 'M', composition: 'C', price: '2.50' } })).data.id;
  await call('/api/stock', { cookie: admin, body: { medicine_id: med, batch_no: 'B', expiry: '2099-01-01', qty: 10 } });
  const cust = (await call('/api/customers', { cookie: sales, body: { name: 'P', phone: '0501111111' } })).data.id;
  const order = extra => ({ cookie: sales, body: { customer_id: cust, items: [{ medicine_id: med, qty: 4, ...extra }] } });
  assert.match((await call('/api/orders', order({ price: '0' }))).data.error, /administrator/);
  const id = (await call('/api/orders', order())).data.id;
  assert.equal((await call(`/api/orders/${id}/status`, { cookie: sales, body: { status: 'delivered' } })).status, 400);
  assert.equal((await call('/api/stock', { cookie: sales, body: {} })).status, 403);
  assert.equal((await call('/api/export/customers', { cookie: sales })).status, 403);
  assert.equal((await call('/api/customers', { cookie: admin, body: { name: 'X' }, headers: { origin: 'https://evil.example' } })).status, 403);

  const report = (await call('/api/reports', { cookie: admin })).data;
  assert.equal(report.monthly_sales.length, 6);
  assert.deepEqual(report.stock_levels, [{ name: 'M', available: 6, low: false }]);

  // Regressions from the security review.
  await call(`/api/customers/${cust}`, { cookie: admin, method: 'PATCH', body: { licence_expiry: '2099-01-01' } });
  assert.match((await call(`/api/customers/${cust}`, { cookie: sales, method: 'PATCH', body: { licence_expiry: '2100-01-01' } })).data.error, /administrator/);
  assert.equal((await call(`/api/customers/${cust}`, { cookie: sales, method: 'PATCH', body: { licence_expiry: '2099-01-01', contact: 'N' } })).status, 200);
  assert.equal((await call('/api/customers', { cookie: admin, body: { name: 'q', address: { a: 1 } } })).status, 400);
  assert.equal((await call('/api/join', { body: { name: 'z', phone: '+++++++++' } })).status, 400);
  await call('/api/join', { body: { name: 'Pay at evil.example', phone: '0502222222' } });
  assert.ok((await call('/api/messages', { cookie: admin })).data.every(m => !m.body.includes('evil')));
  let last;
  for (let i = 0; i < 40; i++) last = (await call('/api/login', { body: { email: `spray${i}@example.test`, password: 'x' } })).status;
  assert.equal(last, 429);

  // Password change and two-step sign-in.
  const creds = { email: 's@example.test', password: 'test-password-3' };
  const other = sales;
  await restart(); // clears the address limit that the spraying above used up
  const mine = await signIn('s@example.test', 'test-password-2');
  assert.equal((await call('/api/account/password', { cookie: mine, body: { current: 'nope', password: creds.password } })).status, 400);
  assert.equal((await call('/api/account/password', { cookie: mine, body: { current: 'test-password-2', password: creds.password } })).status, 200);
  assert.equal((await call('/api/me', { cookie: other })).status, 401);
  const { secret } = (await call('/api/account/two-step/start', { cookie: mine, body: { password: creds.password } })).data;
  const now = () => totpAt(secret, Math.floor(Date.now() / 30_000));
  const { backup } = (await call('/api/account/two-step/confirm', { cookie: mine, body: { code: now() } })).data;
  const login = extra => call('/api/login', { body: { ...creds, ...extra } });
  assert.equal((await login()).data.needCode, true);
  assert.equal((await login({ code: now() })).status, 401); // the code used to turn it on cannot be replayed
  assert.equal((await login({ code: backup[0] })).status, 200);
  assert.equal((await login({ code: backup[0] })).status, 401);

  const key = { authorization: 'Bearer test-bot-key' };
  assert.equal((await call('/api/bot/products')).status, 401);
  assert.deepEqual((await call('/api/bot/products?q=M', { headers: key })).data.map(p => [p.price_aed, p.available_units]), [[2.5, 6]]);
  const enquiry = await call('/api/bot/enquiry', { headers: key, body: { phone: '0502222222', message: 'need 5', order_request: true } });
  assert.equal(enquiry.status, 200);
  assert.equal((await call('/api/join', { body: { name: 'New', phone: '0503333333', ref: cust } })).status, 200);
  assert.equal((await call('/../package.json')).status, 404);
  assert.equal((await call(`/api/qr?ref=${cust}`, { cookie: mine })).status, 200);
});
