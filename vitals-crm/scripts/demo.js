// Fills a LOCAL database with made-up sample data so the screens can be tried. Never run it on the live system.
import { mkdirSync } from 'node:fs';
import { open, get, insert, run } from '../src/db.js';
import * as d from '../src/domain.js';
import { hashPassword } from '../src/auth.js';

if (process.env.NODE_ENV === 'production') throw new Error('Demo data is for local use only');
mkdirSync('data', { recursive: true });
const path = process.env.DEMO_DB || 'data/demo.db';
const db = open(path);

if (!get(db, 'SELECT 1 FROM users')) {
  const pass = hashPassword('demo-password-local');
  const user = (name, email, role) => insert(db, 'users', { name, email, pass, role });
  const admin = user('Demo Admin', 'demo@example.test', 'admin');
  const rep = user('Demo Sales', 'sales@example.test', 'sales'), store = user('Demo Warehouse', 'store@example.test', 'warehouse');
  const med = (name, composition, price, form, pack, reorder_level) =>
    insert(db, 'medicines', { name, composition, price, form, pack, reorder_level, source: 'Demo data' });
  const a = med('Sample Para 500', 'Paracetamol 500 mg', 850, 'tablet', 'box of 24', 100);
  const b = med('Sample Amox 500', 'Amoxicillin 500 mg', 2400, 'capsule', 'box of 21', 50);
  const c = med('Sample Ibu 400', 'Ibuprofen 400 mg', 1200, 'tablet', 'box of 30', 80);
  d.addStock(db, { medicine_id: a, batch_no: 'PA-0901', expiry: d.today(500), qty: 2000, cost: 500 }, store);
  d.addStock(db, { medicine_id: b, batch_no: 'AM-0342', expiry: d.today(60), qty: 300, cost: 1500 }, store);
  d.addStock(db, { medicine_id: c, batch_no: 'IB-1108', expiry: d.today(300), qty: 40, cost: 700 }, store);
  const shop = d.createCustomer(db, { name: 'Sample Al Noor Pharmacy', phone: '0500000001', emirate: 'Dubai', consent: 1, rep_id: rep });
  d.createCustomer(db, { name: 'Sample Marina Clinic', type: 'clinic', phone: '0500000002', emirate: 'Sharjah', rep_id: rep });
  d.setOrderStatus(db, d.placeOrder(db, { customer_id: shop, rep_id: rep, items: [{ medicine_id: a, qty: 700 }] }), 'delivered', store);
  d.placeOrder(db, { customer_id: shop, rep_id: rep, items: [{ medicine_id: b, qty: 40 }] });
  run(db, "INSERT INTO company(key,value) VALUES('address','Sample address, Dubai')");
  const supplier = insert(db, 'suppliers', { name: 'Sample Supplier FZE' });
  d.createShipment(db, { supplier_id: supplier, expected: d.today(7), items: [{ medicine_id: c, qty: 500, cost: 700 }] });
  insert(db, 'tasks', { title: 'Sample follow-up for the administrator', rep_id: admin, due: d.today() });
}
db.close();

if (process.argv.includes('--serve')) {
  process.env.DB_PATH = path;
  console.log('Demo logins: demo@example.test, sales@example.test, store@example.test. Password for each: demo-password-local');
  await import('../server.js');
}
