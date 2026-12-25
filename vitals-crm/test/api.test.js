import test from 'node:test';
import assert from 'node:assert/strict';
import { start, PASSWORD } from './helpers.js';
import { readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { open, all } from '../src/db.js';

test('each role gets what it needs and no more', async t => {
  const { signIn } = await start(t, 3981);
  const [admin, sales, store] = await Promise.all(['admin', 'sales', 'store'].map(signIn));

  // purchase cost is for those who buy
  assert.equal((await sales('medicines/1')).data.batches[0].cost, undefined);
  assert.equal((await store('medicines/1')).data.batches.find(b => b.batch_no === 'A1').cost, 400);
  // staff emails and who lacks two-step sign-in are for the administrator
  assert.deepEqual(Object.keys((await sales('meta')).data.users[0]).sort(), ['active', 'id', 'name', 'role']);
  assert.ok((await admin('meta')).data.users[0].email);
  // the warehouse sees where to deliver, not what was said, owed or earned
  await sales('interactions', { customer_id: 1, kind: 'call', body: 'private note' });
  const seen = await store('customers/1');
  assert.equal(seen.data.customer.phone, '+971501111111');
  assert.doesNotMatch(JSON.stringify(seen.data), /private note|credit_limit|points|owing/);
  assert.doesNotMatch(JSON.stringify((await store('customers')).data), /credit_limit|points|owing/);
  assert.equal((await store('reports')).data.totals, undefined);
  assert.ok((await store('reports')).data.to_send.length);
  assert.equal((await sales('reports')).data.totals.stock_value_cost_aed, undefined);
  for (const path of ['backup', 'changes']) assert.equal((await sales(path)).status, 403, path);
});

test('controls a salesperson cannot get round', async t => {
  const { signIn } = await start(t, 3982);
  const [admin, sales, store] = await Promise.all(['admin', 'sales', 'store'].map(signIn));
  assert.match((await sales('customers/1', { referred_by: 1 }, 'PATCH')).data.error, /administrator/);
  assert.match((await admin('customers/1', { referred_by: 1 }, 'PATCH')).data.error, /itself/);
  const { id } = (await sales('orders', { customer_id: 1, items: [{ medicine_id: 1, qty: 1 }], rep_id: 1 })).data;
  assert.equal((await sales(`orders/${id}`)).data.order.rep, 'Sales');
  const note = (await admin('interactions', { customer_id: 1, kind: 'note', body: 'by admin' })).data.id;
  assert.equal((await sales(`interactions/${note}`, { body: 'rewritten' }, 'PATCH')).status, 400);
  assert.match((await store('medicines/1', { vat_pct: 0 }, 'PATCH')).data.error, /administrator/);
  await sales(`orders/${id}/payment`, { amount: 5, method: 'cash' });
  assert.match((await sales(`orders/${id}/payment`, { amount: 5, method: 'cash', kind: 'correction' })).data.error, /administrator/);
  assert.equal((await admin(`orders/${id}/payment`, { amount: 5, method: 'cash', kind: 'correction' })).status, 200);
});

test('wrong values get a plain refusal, never a server error or silent success', async t => {
  const { signIn, call, raw } = await start(t, 3983);
  const admin = await signIn('admin');
  const med = extra => admin('medicines', { name: `N${Math.random()}`, composition: 'x', price: 1, ...extra });
  const cases = {
    'warning level in words': med({ reorder_level: 'lots' }), 'negative warning level': med({ reorder_level: -1 }), 'blank price': med({ price: '' }),
    'blank name': med({ name: '   ' }), 'vat over 100': med({ vat_pct: 101 }),
    'customer type': admin('customers', { name: 'x', type: 'spaceship' }), 'customer status': admin('customers/1', { status: 'king' }, 'PATCH'),
    'task date': admin('tasks', { title: 'x', due: 'soon' }), 'new tax number': admin('customers/1', { trn: '123' }, 'PATCH'),
    'customer email': admin('customers/1', { email: 'a@b.c?bcc=all@x.y' }, 'PATCH'),
    'object as id': admin('stock', { medicine_id: {}, batch_no: 'x', expiry: '2099-01-01', qty: 1 }),
    'huge setting': admin('settings', { quote_days: 1e12 }), 'half a day': admin('settings', { payment_days: 1.5 }),
    'gold below silver': admin('settings', { gold_aed: 1 }),
  };
  for (const [name, reply] of Object.entries(cases)) {
    const { status, data } = await reply;
    assert.equal(status, 400, name);
    assert.ok(data.error.length > 5 && !/undefined|SQL|cannot be bound/.test(data.error), `${name}: ${data.error}`);
  }
  for (const path of ['medicines/999', 'customers/999', 'orders/999', 'quotes/999', 'batches/999']) assert.equal((await admin(path)).status, 404, path);
  for (const path of ['medicines/999', 'customers/999', 'tasks/999']) assert.equal((await admin(path, { name: 'x', title: 'x' }, 'PATCH')).status, 404, path);
  assert.equal((await call('/api/login', { body: { email: { a: 1 }, password: 'x' } })).status, 401);
  assert.equal((await raw('/healthz')).status, 200);
});

test('a correct sign-in never uses up the limit; wrong ones do', async t => {
  const { call } = await start(t, 3984);
  const login = password => call('/api/login', { body: { email: 'sales@example.test', password } });
  for (let i = 0; i < 35; i++) assert.equal((await login(PASSWORD)).status, 200, `sign-in ${i + 1}`);
  for (let i = 0; i < 8; i++) assert.equal((await login('wrong')).status, 401);
  assert.equal((await login('wrong')).status, 429);
  assert.equal((await login(PASSWORD)).status, 429); // guessing right at the end does not help
});

test('an import is all or nothing, safe to repeat, and says what is wrong', async t => {
  const { signIn } = await start(t, 3985);
  const admin = await signIn('admin');
  const head = 'name,composition,price,quantity,batch_no,expiry,cost\n';
  const good = 'Gamma,Gammol 5 mg,12.50,100,G1,2099-01-01,5\nGamma,Gammol 5 mg,12.50,50,G2,2099-01-01,5\n';
  const send = csv => admin('import/medicines', { csv });
  const find = async name => (await admin('medicines')).data.find(m => m.name === name);

  const bad = (await send(`${head}${good}Delta,Deltol,3,10,D1,31/12/2099,1\nEps,Epsol,,,,,\n`)).data;
  assert.equal(bad.added, 0);
  assert.deepEqual(bad.errors.map(e => e.slice(0, 6)), ['Row 4:', 'Row 5:']);
  assert.match(bad.errors[0], /YYYY-MM-DD/);
  assert.match(bad.errors[1], /price/i);
  assert.equal(await find('Gamma'), undefined);

  assert.equal((await send(head + good)).data.added, 2);
  assert.equal((await find('Gamma')).on_hand, 150);
  assert.match((await send(head + good)).data.errors[0], /already recorded/);
  assert.equal((await find('Gamma')).on_hand, 150);
  assert.match((await send(`${head}Gamma,Something else,12.50,1,G3,2099-01-01,5\n`)).data.errors[0], /composition/);
});

test('imported customers are not greeted as strangers', async t => {
  const { signIn } = await start(t, 3986);
  const admin = await signIn('admin');
  const before = (await admin('messages')).data.length;
  assert.equal((await admin('import/customers', { csv: 'name,phone,status\nImported One,0509999991,active\n' })).data.added, 1);
  assert.equal((await admin('messages')).data.length, before);
  assert.equal((await admin('customers')).data.find(c => c.name === 'Imported One').status, 'active');
});

test('withdrawing consent stops offers that are still waiting', async t => {
  const { signIn } = await start(t, 3987);
  const admin = await signIn('admin');
  await admin('broadcast', { body: 'Offer!' });
  const offers = async () => (await admin('messages')).data.filter(m => m.kind === 'Campaign').length;
  assert.equal(await offers(), 1);
  await admin('customers/1', { consent: 0 }, 'PATCH');
  assert.equal(await offers(), 0);
});

test('important changes are logged with who made them, and composition edits update their source', async t => {
  const { signIn } = await start(t, 3988);
  const [admin, store] = await Promise.all([signIn('admin'), signIn('store')]);
  await admin('medicines/1', { price: 11 }, 'PATCH');
  await store('medicines/1', { composition: 'Alphol 250 mg' }, 'PATCH');
  await admin('settings', { payment_days: 45 });
  await admin('company', { name: 'Vitals Drug Store LLC', trn: '100 1234 5678 9012' });
  const log = (await admin('changes')).data;
  const row = (record, field) => log.find(x => x.record === record && x.field === field);
  assert.deepEqual([row('medicines', 'price').was, row('medicines', 'price').now, row('medicines', 'price').user], ['1000', '1100', 'Admin']);
  assert.equal(row('settings', 'payment_days').now, '45');
  assert.match((await admin('medicines/1')).data.medicine.source, /Store/);
  assert.equal((await admin('meta')).data.company.trn, '100123456789012');
  assert.equal((await admin('company', { trn: '12' })).status, 400);
});

test('orders are paged, searched and filtered on the server', async t => {
  const { signIn } = await start(t, 3989);
  const admin = await signIn('admin');
  const { rows, total } = (await admin('orders?limit=2')).data;
  assert.deepEqual([rows.map(o => o.id), total], [[4, 3], 4]);
  assert.deepEqual((await admin('orders?limit=2&offset=2')).data.rows.map(o => o.id), [2, 1]);
  assert.deepEqual((await admin('orders?q=clinic&status=cancelled')).data.rows.map(o => o.id), [3]);
  assert.deepEqual((await admin('orders?q=%232')).data.rows.map(o => o.id), [2]);
});

test('a backup is made, can be downloaded, and opens as a working system', async t => {
  const { signIn, raw, dir } = await start(t, 3990);
  const admin = await signIn('admin');
  const kept = () => readdirSync(join(dir, 'backups')).filter(f => f.endsWith('.db'));
  assert.equal(kept().length, 1);
  await admin('customers', { name: 'After the first backup', phone: '0508888888' });
  const res = await raw('/api/backup', { cookie: admin.cookie });
  assert.match(res.headers.get('content-disposition'), /attachment; filename="vitals-backup-.*\.db"/);
  writeFileSync(join(dir, 'restored.db'), Buffer.from(await res.arrayBuffer()));
  const db = open(join(dir, 'restored.db'));
  assert.equal(all(db, "SELECT 1 FROM customers WHERE name='After the first backup'").length, 1);
  assert.equal(all(db, 'SELECT 1 FROM sessions').length, 0); // a stolen backup must not hold live sign-ins
  assert.equal(all(db, 'PRAGMA integrity_check')[0].integrity_check, 'ok');
  assert.equal(kept().length, 1);
});

test('the bot is never told a price of zero, or offered a discontinued medicine', async t => {
  const { signIn, call } = await start(t, 3991);
  const admin = await signIn('admin');
  const feed = async () => (await call('/api/bot/products', { headers: { authorization: 'Bearer test-bot-key' } })).data;
  assert.equal((await feed()).length, 2);
  await admin('medicines/2', { archived: 1 }, 'PATCH');
  assert.deepEqual((await feed()).map(p => p.name), ['Alpha']);
  assert.equal((await admin('orders', { customer_id: 1, items: [{ medicine_id: 2, qty: 1 }] })).status, 400);
});

test('dates in exports and lists are UAE dates', async t => {
  const { signIn, dir } = await start(t, 3992);
  const admin = await signIn('admin');
  const db = open(join(dir, 'v.db'));
  db.exec("UPDATE orders SET created_at='2026-12-01 21:30:00' WHERE id=1");
  db.close();
  assert.match((await admin('export/orders')).data.csv, /2026-12-02 01:30/);
});

test('returns are for those who can check the goods, and receiving errors name the medicine', async t => {
  const { signIn } = await start(t, 3995);
  const [sales, store] = await Promise.all(['sales', 'store'].map(signIn));
  const { returnable: [lot] } = (await store('orders/1')).data, body = { reason: 'Damaged', items: [{ ...lot, qty: 1 }] };
  assert.equal((await sales('orders/1/returns', body)).status, 403);
  assert.equal((await store('orders/1/returns', body)).status, 200);
  const [shipment] = (await store('shipments')).data;
  assert.match((await store(`shipments/${shipment.id}/status`, { status: 'received', items: [{ id: shipment.items[0].id, qty: 5 }] })).data.error, /^Alpha: Batch number/);
});

test('every script the screens load is served', async t => {
  const { raw } = await start(t, 3996);
  const todo = ['/app.js', '/join.js'], seen = new Set(todo);
  for (const path of todo) {
    const res = await raw(path);
    assert.equal(res.status, 200, path);
    for (const [, name] of (await res.text()).matchAll(/from '\.(\/[\w-]+\.js)'/g)) if (!seen.has(name)) { seen.add(name); todo.push(name); }
  }
  assert.ok(seen.size > 7);
});
