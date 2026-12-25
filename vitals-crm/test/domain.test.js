import test from 'node:test';
import assert from 'node:assert/strict';
import { open, get, insert, run } from '../src/db.js';
import * as d from '../src/domain.js';

function setup() {
  const db = open();
  const med = insert(db, 'medicines', { name: 'Testol 500', composition: 'Paracetamol 500mg', price: 1000 });
  const cust = d.createCustomer(db, { name: 'Al Test Pharmacy', phone: '050 123 4567' });
  d.addStock(db, { medicine_id: med, batch_no: 'B1', expiry: d.today(400), qty: 600 });
  d.addStock(db, { medicine_id: med, batch_no: 'B2', expiry: d.today(100), qty: 400 });
  const line = () => d.stock(db)[0];
  const order = (qty, redeem) => d.placeOrder(db, { customer_id: cust, items: [{ medicine_id: med, qty }], redeem });
  return { db, med, cust, line, order };
}

test('a recalled batch is traced, cannot be sold or delivered, and buyers are told', () => {
  const { db, cust, line, order } = setup();
  const batch = get(db, "SELECT id FROM batches WHERE batch_no='B2'").id; // earliest expiry, so sold first
  const delivered = order(100);
  d.setOrderStatus(db, delivered, 'delivered');
  const waiting = order(50);
  assert.deepEqual(d.recallBatch(db, batch, 'Supplier notice'), { notified: 1 });
  assert.deepEqual(d.traceBatch(db, batch).buyers.map(x => [x.order_id, x.customer_id, x.qty]), [[waiting, cust, 50], [delivered, cust, 100]]);
  assert.equal(line().available, 600);
  assert.equal(line().recalled, 300);
  assert.throws(() => d.setOrderStatus(db, waiting, 'delivered'), /recalled/);
  assert.throws(() => order(601), /Not enough stock/);
  d.setOrderStatus(db, waiting, 'cancelled');
  d.cancelRecall(db, batch);
  assert.equal(line().available, 900);
  assert.equal(get(db, "SELECT status FROM messages WHERE kind='Recall'").status, 'withdrawn');
});

test('an expired licence blocks new orders and delivery, but not cancelling', () => {
  const { db, cust, order } = setup();
  const expire = date => run(db, 'UPDATE customers SET licence_expiry=? WHERE id=?', date, cust);
  expire(d.today());
  const id = order(10); // still valid on the expiry date itself
  expire(d.today(-1));
  assert.throws(() => order(10), /licence expired/);
  assert.throws(() => d.setOrderStatus(db, id, 'delivered'), /licence expired/);
  d.setOrderStatus(db, id, 'cancelled');
});

test('order reserves, delivery removes, earliest expiry first', () => {
  const { db, line, order } = setup();
  const id = order(500);
  assert.equal(line().on_hand, 1000);
  assert.equal(line().available, 500);
  d.setOrderStatus(db, id, 'delivered');
  assert.equal(line().on_hand, 500);
  assert.equal(get(db, "SELECT qty FROM batches WHERE batch_no='B2'").qty, 0);
  assert.throws(() => d.setOrderStatus(db, id, 'delivered'), /cannot be marked/);
});

test('cannot oversell, and a failed order changes nothing', () => {
  const { db, line, order } = setup();
  assert.throws(() => order(1001), /Not enough stock/);
  assert.equal(line().available, 1000);
  assert.equal(get(db, 'SELECT COUNT(*) n FROM orders').n, 0);
  assert.throws(() => order(-1), /whole number/);
  assert.throws(() => order(1.5), /whole number/);
});

test('expired stock is not available', () => {
  const { db, med, line, order } = setup();
  d.addStock(db, { medicine_id: med, batch_no: 'OLD', expiry: d.today(-1), qty: 50 });
  assert.equal(line().expired, 50);
  assert.equal(line().available, 1000);
  assert.throws(() => order(1001), /Not enough stock/);
});

test('points: bulk only, redeem, cancel returns them', () => {
  const { db, cust, order } = setup();
  d.setOrderStatus(db, order(100), 'delivered'); // AED 1,000: below bulk
  assert.equal(d.balance(db, cust), 0);
  d.setOrderStatus(db, order(500), 'delivered'); // AED 5,000
  assert.equal(d.balance(db, cust), 500);
  const id = order(100, 500);
  assert.equal(d.balance(db, cust), 0);
  const o = get(db, 'SELECT * FROM orders WHERE id=?', id);
  assert.deepEqual([o.discount, o.vat, o.total], [5000, 4750, 99750]);
  d.setOrderStatus(db, id, 'cancelled');
  assert.equal(d.balance(db, cust), 500);
  assert.throws(() => order(10, 500), /at most/);
});

test('shipment adds stock only when received, once', () => {
  const { db, med, line } = setup();
  const sup = insert(db, 'suppliers', { name: 'Maker' });
  const id = d.createShipment(db, { supplier_id: sup, items: [{ medicine_id: med, qty: 200 }] });
  assert.equal(line().on_hand, 1000);
  assert.throws(() => d.setShipmentStatus(db, id, 'received'), /Batch number/);
  const item = get(db, 'SELECT id FROM shipment_items').id;
  d.setShipmentStatus(db, id, 'received', [{ id: item, batch_no: 'B3', expiry: d.today(300) }]);
  assert.equal(line().on_hand, 1200);
  assert.throws(() => d.setShipmentStatus(db, id, 'received'), /cannot be marked/);
});

test('reserved units cannot be adjusted away; phones are unique', () => {
  const { db, order } = setup();
  order(400); // all of B2
  const b2 = get(db, "SELECT id FROM batches WHERE batch_no='B2'").id;
  assert.throws(() => d.adjustStock(db, b2, -1, 'damaged'), /reserved/);
  assert.throws(() => d.createCustomer(db, { name: 'Copy', phone: '+971501234567' }), /already exists/);
});

test('credit limit blocks the order that would exceed it; late payments are listed', () => {
  const { db, cust, order } = setup();
  run(db, 'UPDATE customers SET credit_limit=? WHERE id=?', 200000, cust); // AED 2,000
  const id = order(100); // AED 1,050
  assert.throws(() => order(100), /credit limit/);
  assert.equal(get(db, 'SELECT COUNT(*) n FROM orders').n, 1);
  d.setOrderStatus(db, id, 'delivered');
  assert.deepEqual(d.overdue(db), []);
  run(db, 'UPDATE orders SET due_date=? WHERE id=?', d.today(-1), id);
  assert.deepEqual(d.overdue(db).map(x => [x.id, x.owed]), [[id, 105000]]);
});

test('a quotation holds its price, reserves nothing, and becomes one order', () => {
  const { db, med, cust, line } = setup();
  const q = d.createQuote(db, { customer_id: cust, items: [{ medicine_id: med, qty: 100, price: 900 }] });
  assert.equal(line().available, 1000);
  run(db, 'UPDATE medicines SET price=2000 WHERE id=?', med);
  const id = d.orderQuote(db, q);
  assert.equal(get(db, 'SELECT subtotal FROM orders WHERE id=?', id).subtotal, 90000);
  assert.equal(line().available, 900);
  assert.throws(() => d.orderQuote(db, q), /already ordered/);
  const old = d.createQuote(db, { customer_id: cust, items: [{ medicine_id: med, qty: 1 }] });
  run(db, 'UPDATE quotes SET valid_until=? WHERE id=?', d.today(-1), old);
  assert.throws(() => d.orderQuote(db, old), /ran out/);
});

test('reorder suggestions follow sales and count what is on the way', () => {
  const { db, med, order } = setup();
  d.setOrderStatus(db, order(900), 'delivered'); // 30 a day over the minimum 30 days; 100 left
  const [x] = d.reorderList(db);
  assert.deepEqual([x.sold_30d, x.days_left, x.order], [900, 3, 30 * 74 - 100]);
  const sup = insert(db, 'suppliers', { name: 'Maker' });
  d.createShipment(db, { supplier_id: sup, items: [{ medicine_id: med, qty: 3000 }] });
  assert.deepEqual(d.reorderList(db), []);
});
