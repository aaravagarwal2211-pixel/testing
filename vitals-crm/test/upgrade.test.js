import test from 'node:test';
import assert from 'node:assert/strict';
import { copyFileSync, mkdtempSync, rmSync, readdirSync } from 'node:fs';
import { DatabaseSync } from 'node:sqlite';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { open, get, all, run } from '../src/db.js';
import * as d from '../src/domain.js';

// received-version.db was written by the code as handed over (see make-received-version.mjs), not by today's code.
const copy = t => {
  const dir = mkdtempSync(join(tmpdir(), 'vitals-up-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  copyFileSync(new URL('./fixtures/received-version.db', import.meta.url), join(dir, 'v.db'));
  return { dir, path: join(dir, 'v.db') };
};

test('every row and column of an older database survives the upgrade', t => {
  const { path } = copy(t);
  const old = new DatabaseSync(new URL('./fixtures/received-version.db', import.meta.url), { readOnly: true });
  const db = open(path);
  for (const { name } of all(old, "SELECT name FROM sqlite_master WHERE type='table'")) {
    const cols = all(old, `PRAGMA table_info(${name})`).map(c => c.name).filter(c => name !== 'batches' || !c.startsWith('recall'));
    const rows = x => all(x, `SELECT ${cols} FROM ${name} ORDER BY rowid`).map(r => ({ ...r }));
    const before = rows(old), after = rows(db);
    assert.deepEqual(after.slice(0, before.length), before, name);
    if (name !== 'movements') assert.equal(after.length, before.length, name);
  }
});

test('money received before the upgrade has a payment entry, and lost refunds reappear', t => {
  const db = open(copy(t).path);
  assert.deepEqual(all(db, 'SELECT order_id, amount FROM payments ORDER BY order_id').map(p => [p.order_id, p.amount]), [[1, 100000], [3, 10500]]);
  assert.deepEqual(d.refundsDue(db).map(x => [x.id, x.due]), [[3, 10500]]);
});

test('old invoices keep their totals once VAT is stored per line', t => {
  const db = open(copy(t).path);
  for (const o of all(db, 'SELECT * FROM orders')) {
    const i = get(db, 'SELECT SUM(qty*price-discount) net, SUM(vat) vat, SUM(discount) discount, MIN(vat_pct) pct FROM order_items WHERE order_id=?', o.id);
    assert.deepEqual([i.net + i.vat, i.vat, i.discount, i.pct], [o.total, o.vat, o.discount, 5]);
  }
});

test('a recall loophole already in the data is closed once, and an administrator can still reopen it', t => {
  const { path } = copy(t);
  let db = open(path);
  const twin = () => get(db, "SELECT * FROM batches WHERE batch_no='lot-9'");
  assert.ok(twin().recalled_at);
  d.cancelRecall(db, twin().id);
  db.close();
  db = open(path);
  assert.equal(twin().recalled_at, null);
});

test('open orders from the old version can be finished', t => {
  const db = open(copy(t).path);
  d.setOrderStatus(db, 4, 'delivered');
  d.setOrderStatus(db, 2, 'dispatched');
  assert.equal(get(db, "SELECT status FROM orders WHERE id=4").status, 'delivered');
});

test('a copy is kept before upgrading, and a database from a newer version is refused', t => {
  const { dir, path } = copy(t);
  const db = open(path);
  assert.equal(readdirSync(dir).filter(f => f.includes('before-upgrade')).length, 1);
  run(db, 'PRAGMA user_version=99');
  db.close();
  assert.throws(() => open(path), /newer version/);
});

test('buyers of a recalled batch that was sold under another spelling are warned by the upgrade', () => {
  const dir = mkdtempSync(join(tmpdir(), 'vitals-'));
  try {
    const path = join(dir, 'v.db');
    copyFileSync(new URL('./fixtures/received-version.db', import.meta.url), path);
    const old = new DatabaseSync(path); // order 1 was filled from the batch that slipped past the recall
    old.exec("UPDATE allocations SET batch_id=(SELECT id FROM batches WHERE batch_no='lot-9') WHERE item_id IN(SELECT id FROM order_items WHERE order_id=1); DELETE FROM messages WHERE kind='Recall'");
    old.close();
    const db = open(path);
    assert.match(get(db, "SELECT body FROM messages WHERE kind='Recall' AND status='queued' AND customer_id=1")?.body ?? '', /recall.*Alpha, batch lot-9/i);
    assert.ok(get(db, "SELECT 1 FROM tasks WHERE customer_id=1 AND done=0 AND title LIKE 'Recall%lot-9'"));
    db.close();
  } finally { rmSync(dir, { recursive: true, force: true }); }
});
