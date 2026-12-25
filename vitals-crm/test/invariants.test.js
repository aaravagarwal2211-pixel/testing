import test from 'node:test';
import assert from 'node:assert/strict';
import { open, all, get, insert, run } from '../src/db.js';
import * as d from '../src/domain.js';

/** Thousands of random actions, many of them refused. Whatever happens, stock, money and points have to add up. */
test('stock, money and points always add up', () => {
  for (const seed of [1, 2, 3, 4]) {
    let x = seed * 7919;
    const rnd = n => { x = (x * 1103515245 + 12345) % 2147483648; return Math.floor(x / 2147483648 * n); };
    const db = open(), user = insert(db, 'users', { name: 'U', email: 'u@x.y', pass: 'x', role: 'admin' });
    for (let i = 1; i <= 4; i++) insert(db, 'medicines', { name: `M${i}`, composition: 'c', price: 333 * i, vat_pct: i % 2 ? null : 0 });
    for (let i = 1; i <= 3; i++) d.createCustomer(db, { name: `C${i}`, phone: `05000000${i}0`, referred_by: i > 1 ? 1 : null });
    run(db, "INSERT INTO settings VALUES('bulk_min_aed',10)");
    const pick = table => rnd(get(db, `SELECT COUNT(*) n FROM ${table}`).n) + 1;
    const acts = [
      () => d.addStock(db, { medicine_id: 1 + rnd(4), batch_no: ['A1', 'a-1', 'B2', 'C 3'][rnd(4)], expiry: '2099-01-01', qty: 1 + rnd(80), cost: rnd(500) }, user),
      () => d.countBatch(db, { medicine_id: 1 + rnd(4), batch_no: 'A1', expiry: '2099-01-01', counted: rnd(100) }, user),
      () => d.adjustStock(db, pick('batches'), rnd(21) - 10, 'x', user),
      () => d.placeOrder(db, { customer_id: 1 + rnd(3), redeem: rnd(3) ? 0 : rnd(40), items: Array.from({ length: 1 + rnd(3) }, () => ({ medicine_id: 1 + rnd(4), qty: 1 + rnd(30) })) }),
      () => d.setOrderStatus(db, pick('orders'), ['reserved', 'dispatched', 'delivered', 'delivered', 'cancelled'][rnd(5)], user),
      () => d.recordPayment(db, pick('orders'), { amount: 1 + rnd(9000), kind: ['payment', 'payment', 'refund', 'correction'][rnd(4)], method: 'cash' }, user),
      () => d.recallBatch(db, pick('batches'), 'x', user), () => d.cancelRecall(db, pick('batches'), user), () => d.reallocate(db, pick('orders')),
      () => { const id = pick('orders'), lots = d.returnable(db, id); const l = lots[rnd(lots.length || 1)]; d.returnItems(db, id, { reason: 'x', items: [{ ...l, qty: 1 + rnd(12), restock: rnd(2) }] }, user); },
    ];
    let done = 0;
    for (let i = 0; i < 2500; i++) {
      try { acts[rnd(acts.length)](); done++; } catch (e) { if (!(e instanceof d.UserError)) throw e; }
    }
    assert.ok(done > 500, `only ${done} actions were accepted`);
    const none = (sql, what) => assert.deepEqual(all(db, sql), [], `seed ${seed}: ${what}`);
    none('SELECT b.id FROM batches b WHERE qty<0 OR qty<>(SELECT COALESCE(SUM(delta),0) FROM movements WHERE batch_id=b.id)', 'units match the history');
    none("SELECT b.id FROM batches b WHERE qty<(SELECT COALESCE(SUM(a.qty),0) FROM allocations a JOIN order_items i ON i.id=a.item_id JOIN orders o ON o.id=i.order_id WHERE a.batch_id=b.id AND o.status IN('reserved','dispatched'))", 'nothing is promised twice');
    none('SELECT i.id FROM order_items i WHERE qty<>(SELECT SUM(qty) FROM allocations WHERE item_id=i.id)', 'every line has its batches');
    none('SELECT o.id FROM orders o WHERE paid<0 OR paid<>(SELECT COALESCE(SUM(amount),0) FROM payments WHERE order_id=o.id)', 'paid matches the payments');
    none('SELECT o.id FROM orders o WHERE total<>subtotal-discount+vat OR total<>(SELECT SUM(qty*price-discount+vat) FROM order_items WHERE order_id=o.id)', 'totals match the lines');
    none('SELECT o.id FROM orders o WHERE credited>total OR credited<>(SELECT COALESCE(SUM(net+vat),0) FROM credit_notes WHERE order_id=o.id)', 'credits match and never exceed the invoice');
    none('SELECT i.id FROM order_items i WHERE qty<(SELECT COALESCE(SUM(qty),0) FROM credit_note_items WHERE item_id=i.id)', 'no more is returned than was sold');
    none('SELECT c.id FROM customers c WHERE (SELECT COALESCE(SUM(remaining),0) FROM points WHERE customer_id=c.id)<>(SELECT COALESCE(SUM(delta),0) FROM points WHERE customer_id=c.id) OR EXISTS(SELECT 1 FROM points WHERE remaining<0)', 'points match their history');
  }
});
