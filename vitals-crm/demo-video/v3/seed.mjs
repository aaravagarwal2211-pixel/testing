// Fills a THROWAWAY database with a made-up medicine supplier that has six months of history. Never run it on real data.
//   node seed.mjs /tmp/somewhere/base.db
import { open, get, run, insert } from '../../src/db.js';
import * as d from '../../src/domain.js';
import { hashPassword } from '../../src/auth.js';

const path = process.argv[2];
if (!path || /vitals\.db$/.test(path)) throw new Error('Give the path of a new throwaway file');
const db = open(path);
if (get(db, 'SELECT 1 FROM users')) throw new Error('That file already has data');

const pass = hashPassword('demo-password-local');
const user = (name, email, role) => insert(db, 'users', { name, email, pass, role });
const admin = user('Layla (admin)', 'admin@example.test', 'admin'), omar = user('Omar (sales)', 'sales@example.test', 'sales');
const nadia = user('Nadia (sales)', 'nadia@example.test', 'sales'), store = user('Yusuf (store)', 'store@example.test', 'warehouse');

for (const [k, v] of Object.entries({ address: 'Sample Building 4, Dubai', phone: '+971 4 000 0000', trn: '100123456789012', bank: 'Sample Bank, IBAN AE00 0000 0000 0000 0000 000', licence_no: 'SAMPLE-0001' })) {
  run(db, 'INSERT INTO company(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value', k, v);
}

const med = {};
for (const [name, composition, strength, form, pack, price, level] of [
  ['Paracetamol', 'Paracetamol 500 mg', '500 mg', 'tablet', 'box of 24 tablets', 850, 400],
  ['Amoxicillin', 'Amoxicillin 500 mg', '500 mg', 'capsule', 'box of 21 capsules', 2400, 150],
  ['Ibuprofen', 'Ibuprofen 400 mg', '400 mg', 'tablet', 'box of 30 tablets', 1200, 200],
  ['Cetirizine', 'Cetirizine hydrochloride 10 mg', '10 mg', 'tablet', 'box of 10 tablets', 950, 100],
  ['Metformin', 'Metformin hydrochloride 850 mg', '850 mg', 'tablet', 'box of 30 tablets', 1800, 150],
  ['Omeprazole', 'Omeprazole 20 mg', '20 mg', 'capsule', 'box of 14 capsules', 2150, 120],
  ['Azithromycin', 'Azithromycin 250 mg', '250 mg', 'tablet', 'box of 6 tablets', 3250, 80],
  ['Salbutamol inhaler', 'Salbutamol 100 micrograms per puff', '100 mcg', 'inhaler', '1 inhaler, 200 puffs', 1650, 60],
  ['Rehydration salts', 'Oral rehydration salts', '20.5 g', 'powder', 'box of 10 sachets', 700, 100],
]) med[name] = insert(db, 'medicines', { name, composition, strength, form, pack, price, reorder_level: level, source: 'Typed by staff, confirmed by Yusuf (store)' });
run(db, "UPDATE medicines SET vat_pct=0 WHERE name='Metformin'"); // shows that a medicine can have its own rate

const stock = (m, batch_no, days, qty, cost) => d.addStock(db, { medicine_id: med[m], batch_no, expiry: d.today(days), qty, cost }, store);
stock('Paracetamol', 'PA-0901', 420, 9000, 500); stock('Paracetamol', 'PA-1102', 700, 2500, 510);
stock('Amoxicillin', 'AM-0342', 75, 900, 1500); stock('Amoxicillin', 'AM-0510', 540, 600, 1520);
stock('Ibuprofen', 'IB-1108', 330, 1750, 700);
stock('Cetirizine', 'CE-2207', 610, 1400, 520); stock('Metformin', 'ME-0415', 480, 1300, 1050);
stock('Omeprazole', 'OM-3310', 365, 900, 1300); stock('Azithromycin', 'AZ-7781', 290, 420, 2100);
stock('Salbutamol inhaler', 'SA-0067', 450, 260, 980); stock('Rehydration salts', 'RS-5120', 200, 700, 380);

run(db, "UPDATE movements SET at=datetime('now','-175 days')"); // the opening stock came before the first sale

const customer = (name, extra) => d.createCustomer(db, { name, ...extra });
const cust = {
  palm: customer('Blue Palm Pharmacy', { phone: '0500000001', emirate: 'Dubai', address: 'Sample Street 12', contact: 'Mariam', consent: 1, rep_id: omar, trn: '100222233334444' }),
  marina: customer('Marina Gate Clinic', { type: 'clinic', phone: '0500000002', emirate: 'Dubai', address: 'Sample Walk 3', contact: 'Dr Sami', consent: 1, rep_id: omar }),
  dune: customer('Dune Street Pharmacy', { phone: '0500000003', emirate: 'Sharjah', address: 'Sample Road 8', contact: 'Huda', consent: 1, rep_id: nadia }),
  coral: customer('Coral Bay Hospital', { type: 'hospital', phone: '0500000004', emirate: 'Abu Dhabi', address: 'Sample Avenue 1', contact: 'Purchasing desk', rep_id: nadia }),
  oasis: customer('Oasis Corner Pharmacy', { phone: '0500000005', emirate: 'Ajman', address: 'Sample Lane 5', contact: 'Tariq', consent: 1, rep_id: omar }),
  lantern: customer('Lantern Pharmacy', { phone: '0500000006', emirate: 'Dubai', contact: 'Rana', rep_id: nadia }),
  falcon: customer('Falcon Road Clinic', { type: 'clinic', phone: '0500000007', emirate: 'Fujairah', rep_id: omar }),
};
const licence = (c, no, days) => run(db, 'UPDATE customers SET licence_no=?, licence_expiry=? WHERE id=?', no, d.today(days), cust[c]);
licence('palm', 'SAMPLE-44192', 610); licence('marina', 'SAMPLE-77310', 21); licence('dune', 'SAMPLE-20881', 300); licence('coral', 'SAMPLE-90014', 800);
run(db, 'UPDATE customers SET credit_limit=5000000 WHERE id=?', cust.palm); run(db, 'UPDATE customers SET credit_limit=2000000 WHERE id=?', cust.marina);
Object.values(cust).forEach((id, n) => run(db, "UPDATE customers SET created_at=datetime('now',?) WHERE id=?", `-${[170, 150, 122, 96, 61, 34, 9][n]} days`, id));

/** One finished order in the past. unpaid: leaves it owing. */
function sold(c, rep, daysAgo, items, { unpaid = false, dueDays, redeem = 0 } = {}) {
  const id = d.placeOrder(db, { customer_id: cust[c], rep_id: rep, redeem, items: items.map(([m, qty]) => ({ medicine_id: med[m], qty })) });
  d.setOrderStatus(db, id, 'delivered', store);
  if (!unpaid) d.recordPayment(db, id, { amount: get(db, 'SELECT total FROM orders WHERE id=?', id).total, method: 'bank', reference: `TT-${4400 + id}`, paid_on: d.today(-Math.max(daysAgo - 12, 0)) }, admin);
  const ago = `-${daysAgo} days`;
  run(db, "UPDATE orders SET created_at=datetime('now',?,'-1 day'), invoiced_at=datetime('now',?), delivered_at=datetime('now',?), due_date=? WHERE id=?", ago, ago, ago, d.today(dueDays ?? 30 - daysAgo), id);
  run(db, "UPDATE points SET at=datetime('now',?), expires=? WHERE order_id=?", ago, d.today(365 - daysAgo), id);
  run(db, "UPDATE movements SET at=datetime('now',?) WHERE reason LIKE ?", ago, `%#${id}%`);
  return id;
}
sold('palm', omar, 160, [['Paracetamol', 900], ['Cetirizine', 60]]);
sold('marina', omar, 140, [['Ibuprofen', 300], ['Paracetamol', 200]]);
sold('palm', omar, 128, [['Paracetamol', 1100]]);
sold('dune', nadia, 112, [['Metformin', 260], ['Omeprazole', 80]]);
sold('coral', nadia, 92, [['Paracetamol', 1200], ['Azithromycin', 60]]);
sold('palm', omar, 80, [['Paracetamol', 700], ['Ibuprofen', 400]]);
sold('marina', omar, 66, [['Salbutamol inhaler', 80], ['Cetirizine', 200]]);
sold('coral', nadia, 52, [['Paracetamol', 1300], ['Omeprazole', 200]]);
sold('dune', nadia, 45, [['Amoxicillin', 90], ['Paracetamol', 300]], { unpaid: true, dueDays: -15 });
sold('palm', omar, 30, [['Paracetamol', 1000], ['Ibuprofen', 500]], { redeem: 600 });
sold('marina', omar, 21, [['Amoxicillin', 140]]);
sold('coral', nadia, 12, [['Paracetamol', 1100], ['Ibuprofen', 450], ['Azithromycin', 90]], { unpaid: true });
sold('oasis', omar, 7, [['Amoxicillin', 60], ['Rehydration salts', 100]]);
licence('oasis', 'SAMPLE-30077', -4); // ran out after their last order

// Waiting to go out, one of them on the batch that is recalled on screen; one on the road.
d.placeOrder(db, { customer_id: cust.lantern, rep_id: nadia, items: [{ medicine_id: med.Amoxicillin, qty: 40 }] });
d.placeOrder(db, { customer_id: cust.dune, rep_id: nadia, items: [{ medicine_id: med.Cetirizine, qty: 120 }, { medicine_id: med.Metformin, qty: 60 }] });
d.setOrderStatus(db, d.placeOrder(db, { customer_id: cust.marina, rep_id: omar, items: [{ medicine_id: med['Salbutamol inhaler'], qty: 40 }] }), 'dispatched', store);
// Paid, then cancelled: money is due back.
const back = d.placeOrder(db, { customer_id: cust.falcon, rep_id: omar, items: [{ medicine_id: med.Omeprazole, qty: 10 }] });
d.recordPayment(db, back, { amount: 10000, method: 'cash', paid_on: d.today(-2) }, omar); d.setOrderStatus(db, back, 'cancelled', omar);

// An expired batch still on the shelf, and an earlier recall with units still here.
stock('Rehydration salts', 'RS-4001', 5, 30, 380); run(db, "UPDATE batches SET expiry=? WHERE batch_no='RS-4001'", d.today(-6));
stock('Cetirizine', 'CE-1990', 200, 25, 520); d.recallBatch(db, get(db, "SELECT id FROM batches WHERE batch_no='CE-1990'").id, 'Supplier notice', store);

const supplier = (name, contact, phone, email) => insert(db, 'suppliers', { name, contact, phone, email });
const gulf = supplier('Sample Gulf Supplies', 'Karim', '+971500000101', 'orders@supplier.example'), north = supplier('Northline Imports (sample)', 'Elena', '+971500000102', 'sales@northline.example');
d.createShipment(db, { supplier_id: gulf, expected: d.today(4), tracking: 'SMPL-882041', items: [{ medicine_id: med.Omeprazole, qty: 300, cost: 1300 }] });
d.createShipment(db, { supplier_id: north, expected: d.today(-1), items: [{ medicine_id: med['Salbutamol inhaler'], qty: 200, cost: 980 }] });

run(db, 'DELETE FROM tasks'); // the automatic ones all carry today's date; keep the lists short and readable
const task = (title, c, rep, due, done = 0) => insert(db, 'tasks', { title, customer_id: c && cust[c], rep_id: rep, due: d.today(due), done });
task('Ask about the monthly paracetamol order', 'palm', omar, 0); task('Send the new price list', 'marina', omar, -1); task('Visit and introduce the range', 'falcon', omar, 3);
task('Collect the renewed licence', 'oasis', admin, 0); task('Call about the unpaid invoice', 'dune', nadia, 0); task('First call after sign-up', 'lantern', nadia, -5, 1);
const note = (c, u, kind, body, ago) => run(db, "INSERT INTO interactions(customer_id,user_id,kind,body,at) VALUES(?,?,?,?,datetime('now',?))", cust[c], u, kind, body, `-${ago} days`);
note('palm', omar, 'visit', 'Happy with deliveries. Wants 1,000 paracetamol every month.', 31); note('palm', omar, 'call', 'Asked for a price on Omeprazole.', 6);
note('marina', omar, 'call', 'Licence renewal is in progress.', 4); note('lantern', null, 'whatsapp', 'Do you have Azithromycin 250?', 2);
for (const [c, rep, title, value, stage] of [['palm', omar, 'Monthly paracetamol contract', 1020000, 'proposal'], ['coral', nadia, 'Yearly hospital supply', 9500000, 'qualified'],
  ['falcon', omar, 'First order', 350000, 'new'], ['lantern', nadia, 'Second branch opening', 1800000, 'new'], ['marina', omar, 'Inhaler supply', 1320000, 'won']]) insert(db, 'deals', { customer_id: cust[c], rep_id: rep, title, value, stage });
d.createQuote(db, { customer_id: cust.lantern, rep_id: nadia, items: [{ medicine_id: med.Azithromycin, qty: 30 }] });
run(db, 'DELETE FROM messages WHERE kind NOT IN (?)', 'Recall');
d.queueMessage(db, cust.dune, 'Loyalty', 'Hello Dune Street Pharmacy. Some of your loyalty points run out next month. Use them on your next order.');
console.log('sample data ready', JSON.stringify(d.reorderList(db).map(x => [x.name, x.order])), JSON.stringify(d.customers(db).map(c => [c.name, c.segment, c.tier, c.points])));
db.close();
