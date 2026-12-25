import test from 'node:test';
import assert from 'node:assert/strict';
import { open, get, all, insert, run } from '../src/db.js';
import * as d from '../src/domain.js';
import { readBarcode } from '../public/barcode.js';

function setup() {
  const db = open();
  const med = insert(db, 'medicines', { name: 'Testol', composition: 'Paracetamol 500 mg', price: 1000 });
  const cust = d.createCustomer(db, { name: 'Test Pharmacy', phone: '0501234567' });
  const add = (batch_no, qty = 100, days = 300, cost) => d.addStock(db, { medicine_id: med, batch_no, expiry: d.today(days), qty, cost });
  const order = qty => d.placeOrder(db, { customer_id: cust, items: [{ medicine_id: med, qty }] });
  const line = () => d.stock(db)[0];
  const shipment = qty => {
    const s = insert(db, 'suppliers', { name: 'Maker' });
    const id = d.createShipment(db, { supplier_id: s, items: [{ medicine_id: med, qty }] });
    return { id, item: get(db, 'SELECT id FROM shipment_items WHERE shipment_id=?', id).id };
  };
  return { db, med, cust, add, order, line, shipment };
}

test('a recalled batch cannot come back under another spelling', () => {
  const { db, add, line } = setup();
  d.recallBatch(db, add('LOT-9a'), 'Supplier notice');
  for (const spelling of ['lot-9a', 'LOT 9A', 'Lot9a', ' LOT-9A ', 'ＬＯＴ-9a', 'LOT–9A']) assert.throws(() => add(spelling), /recalled/, spelling);
  assert.equal(line().available, 0);
});

test('one batch typed two ways stays one batch', () => {
  const { db, add } = setup();
  assert.equal(add('AB-1', 10), add('ab 1', 5));
  assert.deepEqual(all(db, 'SELECT batch_no, qty FROM batches').map(b => [b.batch_no, b.qty]), [['AB-1', 15]]);
  assert.throws(() => add('--'), /Batch number/);
});

test('counting a batch allows for units that are out for delivery', () => {
  const { db, med, add, order, line } = setup();
  add('B1');
  const id = order(50);
  d.setOrderStatus(db, id, 'dispatched');
  d.countBatch(db, { medicine_id: med, batch_no: 'b1', expiry: d.today(300), counted: 50 });
  assert.equal(line().available, 50);
  d.setOrderStatus(db, id, 'delivered');
  assert.equal(line().on_hand, 50);
});

test('a count cannot drop below what is promised to orders, and notices a wrong expiry', () => {
  const { db, med, add, order } = setup();
  add('B1');
  order(30);
  const count = (counted, days = 300) => d.countBatch(db, { medicine_id: med, batch_no: 'B1', expiry: d.today(days), counted });
  assert.throws(() => count(20), /reserved/);
  assert.throws(() => count(60, 200), /recorded with expiry/);
  assert.throws(() => count(''), /whole number/);
  count(60);
  assert.equal(get(db, 'SELECT qty FROM batches').qty, 60);
});

test('goods that expired on the road cannot be delivered', () => {
  const { db, add, order } = setup();
  const batch = add('B1');
  const id = order(10);
  d.setOrderStatus(db, id, 'dispatched');
  run(db, 'UPDATE batches SET expiry=? WHERE id=?', d.today(), batch);
  assert.throws(() => d.setOrderStatus(db, id, 'delivered'), /expired/);
});

test('a shipment books what arrived, in the batches it arrived in', () => {
  const { db, line, shipment } = setup();
  const { id, item } = shipment(100);
  d.setShipmentStatus(db, id, 'received', [
    { id: item, qty: 60, batch_no: 'X1', expiry: d.today(300) }, { id: item, qty: 30, batch_no: 'X2', expiry: d.today(400) }]);
  assert.equal(line().on_hand, 90);
  assert.equal(get(db, 'SELECT received_qty FROM shipment_items').received_qty, 90);
});

test('a line that did not arrive adds nothing; expired goods are refused', () => {
  const { db, line, shipment } = setup();
  const a = shipment(100);
  assert.throws(() => d.setShipmentStatus(db, a.id, 'received', [{ id: a.item, qty: 100, batch_no: 'X', expiry: d.today() }]), /already expired/);
  assert.equal(line().on_hand, 0);
  d.setShipmentStatus(db, a.id, 'received', [{ id: a.item, qty: 0 }]);
  assert.equal(line().on_hand, 0);
});

test('a waiting order can take other batches when its own is recalled', () => {
  const { db, add, order } = setup();
  const first = add('B1', 100, 100);
  add('B2', 100, 300);
  const id = order(40);
  d.recallBatch(db, first, 'Notice');
  assert.throws(() => d.setOrderStatus(db, id, 'dispatched'), /recalled/);
  d.reallocate(db, id);
  assert.equal(d.batchesFor(db, 1).find(b => b.batch_no === 'B1').reserved, 0);
  d.setOrderStatus(db, id, 'delivered');
  assert.equal(get(db, "SELECT qty FROM batches WHERE batch_no='B2'").qty, 60);
});

test('a failed delivery comes back to the warehouse without cancelling', () => {
  const { db, add, order, line } = setup();
  add('B1');
  const id = order(40);
  d.setOrderStatus(db, id, 'dispatched');
  assert.equal(line().in_transit, 40);
  d.setOrderStatus(db, id, 'reserved');
  assert.deepEqual([line().in_transit, line().reserved], [0, 40]);
});

test('cancelling a recall corrects a notice that was already sent', () => {
  const { db, add, order } = setup();
  const batch = add('B1');
  d.setOrderStatus(db, order(10), 'delivered');
  d.recallBatch(db, batch, 'Notice');
  run(db, "UPDATE messages SET status='sent' WHERE kind='Recall'");
  d.cancelRecall(db, batch);
  assert.match(get(db, "SELECT body FROM messages WHERE status='queued' AND kind='Recall'").body, /B1.*(cancelled|can be used)/i);
});

test('cost is averaged when a batch is topped up', () => {
  const { db, add } = setup();
  add('B1', 100, 300, 500);
  add('B1', 100, 300, 700);
  assert.equal(get(db, 'SELECT cost FROM batches').cost, 600);
  add('B1', 100, 300);
  assert.equal(get(db, 'SELECT cost FROM batches').cost, 600); // no cost given: nothing learned
});

test('an impossible expiry on a barcode is not turned into a later one', () => {
  assert.equal(readBarcode('01062910415002131727023110X').expiry, '');
  assert.equal(readBarcode('01062910415002131727022810X').expiry, '2027-02-28');
  assert.deepEqual(readBarcode('(01)06291041500213(17)270228(10)LP-22'), { code: '06291041500213', expiry: '2027-02-28', batch_no: 'LP-22' });
});

test('stock search takes words in any order and treats % as text', () => {
  const { db } = setup();
  assert.equal(d.stock(db, '500 testol').length, 1);
  assert.equal(d.stock(db, '%').length, 0);
});

test('a returned batch no longer counts as being with the customer', () => {
  const { db, add, order } = setup();
  const batch = add('B1');
  const id = order(40);
  d.setOrderStatus(db, id, 'delivered');
  const item = get(db, 'SELECT id FROM order_items').id;
  d.recallBatch(db, batch, 'Notice');
  d.returnItems(db, id, { reason: 'Recall', items: [{ item_id: item, batch_id: batch, qty: 40, restock: 1 }] });
  assert.equal(d.traceBatch(db, batch).buyers[0].returned, 40);
  assert.equal(d.stock(db)[0].available, 0); // back in the building, still blocked
  assert.equal(d.stock(db)[0].recalled, 100);
});
