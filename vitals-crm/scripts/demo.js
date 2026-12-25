// Fills a LOCAL database with made-up sample data so the screens can be tried. Never run it on the live system.
import { mkdirSync } from 'node:fs';
import { open, get, insert } from '../src/db.js';
import * as d from '../src/domain.js';
import { hashPassword } from '../src/auth.js';

if (process.env.NODE_ENV === 'production') throw new Error('Demo data is for local use only');
mkdirSync('data', { recursive: true });
const db = open(process.env.DEMO_DB || 'data/demo.db');

if (!get(db, 'SELECT 1 FROM users')) {
  const rep = insert(db, 'users', { name: 'Demo Admin', email: 'demo@example.test', pass: hashPassword('demo-password-local'), role: 'admin' });
  const med = (name, composition, price, form, pack, reorder_level) =>
    insert(db, 'medicines', { name, composition, price, form, pack, reorder_level, source: 'Demo data' });
  const a = med('Sample Para 500', 'Paracetamol 500 mg', 850, 'tablet', 'box of 24', 100);
  const b = med('Sample Amox 500', 'Amoxicillin 500 mg', 2400, 'capsule', 'box of 21', 50);
  const c = med('Sample Ibu 400', 'Ibuprofen 400 mg', 1200, 'tablet', 'box of 30', 80);
  d.addStock(db, { medicine_id: a, batch_no: 'PA-0901', expiry: d.today(500), qty: 2000, cost: 500 });
  d.addStock(db, { medicine_id: b, batch_no: 'AM-0342', expiry: d.today(60), qty: 300, cost: 1500 });
  d.addStock(db, { medicine_id: c, batch_no: 'IB-1108', expiry: d.today(300), qty: 40, cost: 700 });
  const shop = d.createCustomer(db, { name: 'Sample Al Noor Pharmacy', phone: '0500000001', emirate: 'Dubai', consent: 1, rep_id: rep });
  d.createCustomer(db, { name: 'Sample Marina Clinic', type: 'clinic', phone: '0500000002', emirate: 'Sharjah', rep_id: rep });
  d.setOrderStatus(db, d.placeOrder(db, { customer_id: shop, rep_id: rep, items: [{ medicine_id: a, qty: 700 }] }), 'delivered', rep);
  d.placeOrder(db, { customer_id: shop, rep_id: rep, items: [{ medicine_id: b, qty: 40 }] });
  const supplier = insert(db, 'suppliers', { name: 'Sample Supplier FZE' });
  d.createShipment(db, { supplier_id: supplier, expected: d.today(7), items: [{ medicine_id: c, qty: 500, cost: 700 }] });
}
db.close();
