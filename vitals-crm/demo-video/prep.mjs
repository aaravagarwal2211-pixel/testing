// Adds history to a THROWAWAY copy of the sample data, so the charts, overdue list and recall trace have something to show.
// Called only by record-v2.mjs, with DEMO_DB pointing at a temporary file.
import { open, get, run, insert } from '../src/db.js';
import * as d from '../src/domain.js';

const db = open(process.env.DEMO_DB);
const admin = get(db, 'SELECT id FROM users').id;
const medicine = name => get(db, 'SELECT id FROM medicines WHERE name=?', name).id;
const customer = name => get(db, 'SELECT id FROM customers WHERE name=?', name).id;
const para = medicine('Sample Para 500'), amox = medicine('Sample Amox 500');
const shop = customer('Sample Al Noor Pharmacy'), clinic = customer('Sample Marina Clinic');

d.addStock(db, { medicine_id: para, batch_no: 'PA-1102', expiry: d.today(700), qty: 1500, cost: 500 });

// Licences: one fine, one ending soon, and a new pharmacy whose licence has run out.
run(db, 'UPDATE customers SET licence_no=?, licence_expiry=? WHERE id=?', 'DED-441920', d.today(900), shop);
run(db, 'UPDATE customers SET licence_no=?, licence_expiry=? WHERE id=?', 'SHJ-77310', d.today(21), clinic);
const gulf = d.createCustomer(db, { name: 'Sample Gulf Care Pharmacy', phone: '0500000003', emirate: 'Ajman', rep_id: admin });
run(db, 'UPDATE customers SET licence_no=?, licence_expiry=? WHERE id=?', 'AJM-20881', d.today(-3), gulf);

// Five earlier months of paid sales, so the sales chart has a shape.
for (const [daysAgo, units] of [[35, 400], [65, 500], [95, 180], [125, 240], [155, 120]]) {
  const id = d.placeOrder(db, { customer_id: shop, rep_id: admin, items: [{ medicine_id: para, qty: units }] });
  d.setOrderStatus(db, id, 'delivered', admin);
  run(db, "UPDATE orders SET delivered_at=datetime('now', ?), paid=total WHERE id=?", `-${daysAgo} days`, id);
}

// The clinic took Amox in the batch that gets recalled on screen, and has not paid, ten days past its due date.
const late = d.placeOrder(db, { customer_id: clinic, rep_id: admin, items: [{ medicine_id: amox, qty: 30 }] });
d.setOrderStatus(db, late, 'delivered', admin);
run(db, "UPDATE orders SET delivered_at=datetime('now','-40 days'), due_date=? WHERE id=?", d.today(-10), late);

for (const [c, title, value, stage] of [[shop, 'Quarterly restock', 1800000, 'proposal'], [clinic, 'Clinic supply contract', 2500000, 'qualified'],
  [gulf, 'New pharmacy onboarding', 900000, 'new'], [shop, 'Annual supply deal', 4200000, 'won']]) {
  insert(db, 'deals', { customer_id: c, rep_id: admin, title, value, stage });
}
db.close();
