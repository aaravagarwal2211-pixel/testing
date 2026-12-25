import test from 'node:test';
import assert from 'node:assert/strict';
import { open, get, all, insert, run } from '../src/db.js';
import * as d from '../src/domain.js';

function setup() {
  const db = open();
  const med = insert(db, 'medicines', { name: 'Testol', composition: 'x', price: 1000 });
  const zero = insert(db, 'medicines', { name: 'Zerol', composition: 'x', price: 333 });
  const cust = d.createCustomer(db, { name: 'Test Pharmacy', phone: '0501234567' });
  for (const m of [med, zero]) d.addStock(db, { medicine_id: m, batch_no: 'B', expiry: d.today(300), qty: 5000 });
  const order = (qty = 100, redeem) => d.placeOrder(db, { customer_id: cust, items: [{ medicine_id: med, qty }], redeem });
  const row = id => get(db, 'SELECT * FROM orders WHERE id=?', id);
  return { db, med, zero, cust, order, row };
}

test('money held on a cancelled order stays visible until it is refunded', () => {
  const { db, order, row } = setup();
  const id = order();
  d.recordPayment(db, id, { amount: 105000, method: 'bank' });
  d.setOrderStatus(db, id, 'cancelled');
  assert.deepEqual(d.refundsDue(db).map(x => [x.id, x.due]), [[id, 105000]]);
  assert.throws(() => d.recordPayment(db, id, { amount: 105001, kind: 'refund', method: 'bank' }), /up to AED 1050.00/);
  d.recordPayment(db, id, { amount: 105000, kind: 'refund', method: 'bank' });
  assert.deepEqual(d.refundsDue(db), []);
  assert.equal(row(id).paid, 0);
  assert.deepEqual(all(db, 'SELECT amount FROM payments ORDER BY id').map(p => p.amount), [105000, -105000]);
});

test('payments keep a date, method and reference, and cannot exceed what is owed', () => {
  const { db, order } = setup();
  const id = order();
  d.recordPayment(db, id, { amount: 5000, method: 'cheque', reference: '00123', paid_on: d.today(-2) });
  const p = get(db, 'SELECT * FROM payments');
  assert.deepEqual([p.amount, p.method, p.reference, p.paid_on], [5000, 'cheque', '00123', d.today(-2)]);
  assert.throws(() => d.recordPayment(db, id, { amount: 100001, method: 'cash' }), /up to AED 1000.00/);
  assert.throws(() => d.recordPayment(db, id, { amount: 1, method: 'cash', paid_on: d.today(1) }), /future/);
  assert.throws(() => d.recordPayment(db, id, { amount: 1, method: 'magic' }), /how/i);
  assert.throws(() => d.recordPayment(db, id, { amount: 1, kind: 'refund', method: 'cash' }), /No refund/);
  d.recordPayment(db, id, { amount: 5000, kind: 'correction', method: 'cheque', reference: 'typed twice' });
  assert.equal(get(db, 'SELECT paid FROM orders').paid, 0);
});

test('each medicine carries its own VAT rate', () => {
  const { db, med, zero, cust, row } = setup();
  run(db, 'UPDATE medicines SET vat_pct=0 WHERE id=?', zero);
  const id = d.placeOrder(db, { customer_id: cust, items: [{ medicine_id: med, qty: 10 }, { medicine_id: zero, qty: 10 }] });
  assert.deepEqual([row(id).subtotal, row(id).vat, row(id).total], [13330, 500, 13830]);
  run(db, 'UPDATE medicines SET vat_pct=5'); // a later change does not rewrite an invoice
  assert.deepEqual(all(db, 'SELECT vat_pct, vat FROM order_items ORDER BY id').map(i => [i.vat_pct, i.vat]), [[5, 500], [0, 0]]);
});

test('invoice lines always add up to the invoice, with a points discount spread over them', () => {
  const { db, med, zero, cust, order, row } = setup();
  d.setOrderStatus(db, order(1000), 'delivered');
  run(db, 'UPDATE medicines SET vat_pct=0 WHERE id=?', zero);
  const id = d.placeOrder(db, { customer_id: cust, redeem: 77, items: [{ medicine_id: zero, qty: 7 }, { medicine_id: med, qty: 3 }, { medicine_id: zero, qty: 11 }] });
  const items = all(db, 'SELECT * FROM order_items WHERE order_id=?', id), o = row(id);
  const sum = f => items.reduce((n, i) => n + f(i), 0);
  assert.equal(sum(i => i.discount), 770);
  assert.equal(sum(i => i.qty * i.price - i.discount + i.vat), o.total);
  assert.ok(items.every(i => i.discount >= 0 && i.discount <= i.qty * i.price));
});

test('a return makes a credit note, reduces what is owed, and takes back its points', () => {
  const { db, cust, order, row } = setup();
  const id = order(1000); // AED 10,000: earns 1,000 points
  d.setOrderStatus(db, id, 'delivered');
  assert.equal(d.balance(db, cust), 1000);
  const { id: item } = get(db, 'SELECT id FROM order_items'), { id: batch } = get(db, 'SELECT id FROM batches');
  const back = (qty, restock = 0) => d.returnItems(db, id, { reason: 'Damaged', items: [{ item_id: item, batch_id: batch, qty, restock }] });
  back(300);
  assert.deepEqual([row(id).credited, d.balance(db, cust), d.owing(db, cust)], [315000, 700, 735000]);
  assert.equal(get(db, 'SELECT qty FROM batches').qty, 4000); // not put back on the shelf
  back(100, 1);
  assert.equal(get(db, 'SELECT qty FROM batches').qty, 4100);
  assert.throws(() => back(601), /600/);
  back(600);
  assert.equal(row(id).credited, row(id).total);
  assert.equal(d.balance(db, cust), 0);
});

test('returning goods that were paid for leaves a refund due', () => {
  const { db, order } = setup();
  const id = order(100);
  d.setOrderStatus(db, id, 'delivered');
  d.recordPayment(db, id, { amount: 105000, method: 'cash' });
  const { id: item } = get(db, 'SELECT id FROM order_items'), { id: batch } = get(db, 'SELECT id FROM batches');
  d.returnItems(db, id, { reason: 'Wrong item', items: [{ item_id: item, batch_id: batch, qty: 10 }] });
  assert.deepEqual(d.refundsDue(db).map(x => x.due), [10500]);
  assert.deepEqual(d.overdue(db), []);
});

test('only delivered orders take returns', () => {
  const { db, order } = setup();
  const id = order(10);
  const { id: item } = get(db, 'SELECT id FROM order_items'), { id: batch } = get(db, 'SELECT id FROM batches');
  assert.throws(() => d.returnItems(db, id, { reason: 'x', items: [{ item_id: item, batch_id: batch, qty: 1 }] }), /delivered/);
});

test('a medicine without a price cannot be sold or quoted at the list price', () => {
  const { db, med, cust, order } = setup();
  run(db, 'UPDATE medicines SET price=0 WHERE id=?', med);
  assert.throws(() => order(1), /no price/);
  assert.throws(() => d.createQuote(db, { customer_id: cust, items: [{ medicine_id: med, qty: 1 }] }), /no price/);
  assert.ok(d.placeOrder(db, { customer_id: cust, items: [{ medicine_id: med, qty: 1, price: 0 }] })); // free goods, named on purpose
});

test('absurd quantities are refused before they break the sums', () => {
  const { db, med, cust } = setup();
  assert.throws(() => d.createQuote(db, { customer_id: cust, items: [{ medicine_id: med, qty: 9e14 }] }), /too large/);
});

test('a customer cannot earn referral points from itself', () => {
  const { db, cust, order } = setup();
  run(db, 'UPDATE customers SET referred_by=id');
  d.setOrderStatus(db, order(10), 'delivered');
  assert.equal(d.balance(db, cust), 0);
});

test('a settled customer is not shown as owing because another order awaits a refund', () => {
  const { db, cust, order } = setup();
  order(100); // owes 1,050
  const paid = order(100);
  d.recordPayment(db, paid, { amount: 105000, method: 'cash' });
  d.setOrderStatus(db, paid, 'cancelled');
  assert.equal(d.owing(db, cust), 105000);
});
