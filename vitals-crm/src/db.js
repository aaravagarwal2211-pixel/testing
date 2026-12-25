import { DatabaseSync } from 'node:sqlite';
import { existsSync } from 'node:fs';
import { batchKey } from '../public/barcode.js';
import { spread } from '../public/money.js';

const SCHEMA = `
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE COLLATE NOCASE,
  pass TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN('admin','sales','warehouse')), active INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), expires INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY, name TEXT NOT NULL, type TEXT NOT NULL DEFAULT 'pharmacy',
  status TEXT NOT NULL DEFAULT 'lead', contact TEXT, phone TEXT UNIQUE, email TEXT, address TEXT, emirate TEXT, trn TEXT,
  rep_id INTEGER REFERENCES users(id), consent INTEGER NOT NULL DEFAULT 0, referred_by INTEGER REFERENCES customers(id),
  created_at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS interactions(id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id),
  user_id INTEGER REFERENCES users(id), kind TEXT NOT NULL DEFAULT 'note', body TEXT NOT NULL, at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, customer_id INTEGER REFERENCES customers(id),
  rep_id INTEGER REFERENCES users(id), title TEXT NOT NULL, due TEXT, done INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS deals(id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id),
  rep_id INTEGER REFERENCES users(id), title TEXT NOT NULL, value INTEGER NOT NULL DEFAULT 0,
  stage TEXT NOT NULL DEFAULT 'new' CHECK(stage IN('new','qualified','proposal','won','lost')));
CREATE TABLE IF NOT EXISTS medicines(id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE COLLATE NOCASE, composition TEXT NOT NULL,
  strength TEXT, form TEXT, manufacturer TEXT, pack TEXT, price INTEGER NOT NULL CHECK(price>=0),
  reorder_level INTEGER NOT NULL DEFAULT 0, source TEXT);
CREATE TABLE IF NOT EXISTS batches(id INTEGER PRIMARY KEY, medicine_id INTEGER NOT NULL REFERENCES medicines(id),
  batch_no TEXT NOT NULL, expiry TEXT NOT NULL, qty INTEGER NOT NULL CHECK(qty>=0), cost INTEGER NOT NULL DEFAULT 0,
  UNIQUE(medicine_id,batch_no));
CREATE TABLE IF NOT EXISTS movements(id INTEGER PRIMARY KEY, batch_id INTEGER NOT NULL REFERENCES batches(id), delta INTEGER NOT NULL,
  reason TEXT NOT NULL, user_id INTEGER, at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS suppliers(id INTEGER PRIMARY KEY, name TEXT NOT NULL, contact TEXT, phone TEXT, email TEXT);
CREATE TABLE IF NOT EXISTS shipments(id INTEGER PRIMARY KEY, supplier_id INTEGER NOT NULL REFERENCES suppliers(id),
  status TEXT NOT NULL DEFAULT 'ordered', expected TEXT, tracking TEXT, created_at TEXT NOT NULL DEFAULT (datetime('now')), received_at TEXT);
CREATE TABLE IF NOT EXISTS shipment_items(id INTEGER PRIMARY KEY, shipment_id INTEGER NOT NULL REFERENCES shipments(id),
  medicine_id INTEGER NOT NULL REFERENCES medicines(id), qty INTEGER NOT NULL CHECK(qty>0), cost INTEGER NOT NULL DEFAULT 0,
  batch_no TEXT, expiry TEXT);
CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id), rep_id INTEGER REFERENCES users(id),
  status TEXT NOT NULL DEFAULT 'reserved', subtotal INTEGER NOT NULL, discount INTEGER NOT NULL, vat INTEGER NOT NULL, total INTEGER NOT NULL,
  paid INTEGER NOT NULL DEFAULT 0, redeemed INTEGER NOT NULL DEFAULT 0, redeemed_lots TEXT NOT NULL DEFAULT '[]', earned INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT (datetime('now')), delivered_at TEXT);
CREATE TABLE IF NOT EXISTS order_items(id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id),
  medicine_id INTEGER NOT NULL REFERENCES medicines(id), qty INTEGER NOT NULL CHECK(qty>0), price INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS allocations(id INTEGER PRIMARY KEY, item_id INTEGER NOT NULL REFERENCES order_items(id),
  batch_id INTEGER NOT NULL REFERENCES batches(id), qty INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS points(id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id), delta INTEGER NOT NULL,
  remaining INTEGER NOT NULL DEFAULT 0, reason TEXT NOT NULL, order_id INTEGER, expires TEXT, at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id), kind TEXT NOT NULL,
  body TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'queued', at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS quotes(id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id), rep_id INTEGER REFERENCES users(id),
  status TEXT NOT NULL DEFAULT 'open' CHECK(status IN('open','ordered','cancelled')), valid_until TEXT NOT NULL, order_id INTEGER REFERENCES orders(id),
  created_at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS quote_items(id INTEGER PRIMARY KEY, quote_id INTEGER NOT NULL REFERENCES quotes(id),
  medicine_id INTEGER NOT NULL REFERENCES medicines(id), qty INTEGER NOT NULL CHECK(qty>0), price INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value REAL NOT NULL);
CREATE TABLE IF NOT EXISTS company(key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id), amount INTEGER NOT NULL,
  kind TEXT NOT NULL CHECK(kind IN('payment','refund','correction')), method TEXT NOT NULL, reference TEXT, paid_on TEXT NOT NULL,
  user_id INTEGER REFERENCES users(id), at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS credit_notes(id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id), reason TEXT NOT NULL,
  net INTEGER NOT NULL DEFAULT 0, vat INTEGER NOT NULL DEFAULT 0, points INTEGER NOT NULL DEFAULT 0,
  user_id INTEGER REFERENCES users(id), at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS credit_note_items(id INTEGER PRIMARY KEY, credit_note_id INTEGER NOT NULL REFERENCES credit_notes(id),
  item_id INTEGER NOT NULL REFERENCES order_items(id), batch_id INTEGER NOT NULL REFERENCES batches(id), qty INTEGER NOT NULL CHECK(qty>0),
  restocked INTEGER NOT NULL DEFAULT 0, net INTEGER NOT NULL, vat INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS changes(id INTEGER PRIMARY KEY, at TEXT NOT NULL DEFAULT (datetime('now')), user_id INTEGER REFERENCES users(id),
  record TEXT NOT NULL, record_id INTEGER, field TEXT NOT NULL, was TEXT, now TEXT);
`;

const INDEXES = `
CREATE UNIQUE INDEX IF NOT EXISTS medicine_barcode ON medicines(barcode);
CREATE INDEX IF NOT EXISTS batch_key ON batches(medicine_id, code_key);
CREATE INDEX IF NOT EXISTS movement_batch ON movements(batch_id);
CREATE INDEX IF NOT EXISTS order_customer ON orders(customer_id, status);
CREATE INDEX IF NOT EXISTS order_status ON orders(status);
CREATE INDEX IF NOT EXISTS item_order ON order_items(order_id);
CREATE INDEX IF NOT EXISTS alloc_item ON allocations(item_id);
CREATE INDEX IF NOT EXISTS alloc_batch ON allocations(batch_id);
CREATE INDEX IF NOT EXISTS points_customer ON points(customer_id);
CREATE INDEX IF NOT EXISTS points_order ON points(order_id);
CREATE INDEX IF NOT EXISTS interaction_customer ON interactions(customer_id);
CREATE INDEX IF NOT EXISTS task_customer ON tasks(customer_id);
CREATE INDEX IF NOT EXISTS shipment_item ON shipment_items(shipment_id);
CREATE INDEX IF NOT EXISTS quote_item ON quote_items(quote_id);
CREATE INDEX IF NOT EXISTS payment_order ON payments(order_id);
CREATE INDEX IF NOT EXISTS credit_order ON credit_notes(order_id);
CREATE INDEX IF NOT EXISTS credit_item ON credit_note_items(item_id);
CREATE INDEX IF NOT EXISTS credit_note_lines ON credit_note_items(credit_note_id);
CREATE INDEX IF NOT EXISTS change_record ON changes(record, record_id);
`;

export const DEFAULTS = {
  vat_pct: 5, bulk_min_aed: 5000, aed_per_point: 10, point_value_fils: 10, expiry_days: 365,
  max_redeem_pct: 20, payment_days: 30, quote_days: 14, lead_days: 14, cover_days: 60, referral_points: 100, silver_aed: 50000, gold_aed: 150000, silver_mult: 1.25, gold_mult: 1.5,
};

// Columns that came after the first release. An older database gains them when it is opened.
const ADDED = {
  batches: ['recalled_at TEXT', 'recall_reason TEXT', 'code_key TEXT'],
  medicines: ['barcode TEXT', 'vat_pct REAL', 'archived INTEGER NOT NULL DEFAULT 0'],
  customers: ['licence_no TEXT', 'licence_expiry TEXT', 'credit_limit INTEGER', 'payment_days INTEGER'],
  orders: ['due_date TEXT', 'invoiced_at TEXT', 'credited INTEGER NOT NULL DEFAULT 0', 'credited_net INTEGER NOT NULL DEFAULT 0', 'points_back INTEGER NOT NULL DEFAULT 0'],
  order_items: ['discount INTEGER NOT NULL DEFAULT 0', 'vat_pct REAL', 'vat INTEGER NOT NULL DEFAULT 0'],
  shipment_items: ['received_qty INTEGER'],
  messages: ['batch_id INTEGER'], tasks: ['batch_id INTEGER'],
  users: ['totp_secret TEXT', 'totp_pending TEXT', 'totp_step INTEGER', 'recovery TEXT'],
};

/** Raise this, and add a step to `upgrade`, whenever stored data has to change. */
const VERSION = 2;

function upgrade(db, from) {
  if (from >= 2) return;
  // Batch numbers are compared without case, spaces or dashes.
  for (const b of all(db, 'SELECT id, batch_no FROM batches')) run(db, 'UPDATE batches SET code_key=? WHERE id=?', batchKey(b.batch_no), b.id);
  // A recalled batch that was added again under another spelling is the same goods: stop it too.
  for (const b of all(db, `SELECT DISTINCT b.id, b.batch_no own, m.name medicine, r.batch_no FROM batches b JOIN medicines m ON m.id=b.medicine_id JOIN batches r ON r.medicine_id=b.medicine_id AND r.code_key=b.code_key
      AND r.recalled_at IS NOT NULL WHERE b.recalled_at IS NULL`)) {
    const why = `Same batch number as recalled batch ${b.batch_no}`;
    run(db, "UPDATE batches SET recalled_at=datetime('now'), recall_reason=? WHERE id=?", why, b.id);
    insert(db, 'movements', { batch_id: b.id, delta: 0, reason: `Recalled: ${why}` });
    // Its buyers were never told, because only the other spelling was traced.
    for (const c of all(db, `SELECT DISTINCT c.id, c.rep_id FROM allocations a JOIN order_items i ON i.id=a.item_id JOIN orders o ON o.id=i.order_id
        JOIN customers c ON c.id=o.customer_id WHERE a.batch_id=? AND o.status IN('dispatched','delivered')`, b.id)) {
      insert(db, 'messages', { customer_id: c.id, kind: 'Recall', batch_id: b.id, body: `Urgent recall from Vitals Drug Store: ${b.medicine}, batch ${b.own}. Please stop selling or using it and contact us to return it.` });
      insert(db, 'tasks', { customer_id: c.id, rep_id: c.rep_id, title: `Recall: confirm return of ${b.medicine} batch ${b.own}`, due: new Date(Date.now() + 4 * 3600e3).toISOString().slice(0, 10), batch_id: b.id });
    }
  }
  // Only a running total was kept before, so its date and method are not known.
  db.exec(`INSERT INTO payments(order_id, amount, kind, method, reference, paid_on, at)
    SELECT id, paid, 'payment', 'unknown', 'Recorded before payment history was kept', date(COALESCE(delivered_at, created_at), '+4 hours'), created_at FROM orders WHERE paid>0`);
  db.exec("UPDATE orders SET invoiced_at=created_at WHERE status IN('dispatched','delivered')"); // the date their invoices were printed with
  const usual = get(db, "SELECT value FROM settings WHERE key='vat_pct'")?.value ?? DEFAULTS.vat_pct;
  for (const o of all(db, 'SELECT id, subtotal, discount, vat FROM orders')) {
    const items = all(db, 'SELECT id, qty*price amount FROM order_items WHERE order_id=? ORDER BY id', o.id);
    const discounts = spread(o.discount, items.map(i => i.amount));
    const vats = spread(o.vat, items.map((i, n) => i.amount - discounts[n]));
    const net = o.subtotal - o.discount;
    const pct = Math.round(net * usual / 100) === o.vat ? usual : Math.round(1000 * o.vat / net) / 10;
    items.forEach((i, n) => run(db, 'UPDATE order_items SET discount=?, vat=?, vat_pct=? WHERE id=?', discounts[n], vats[n], pct, i.id));
  }
}

export function open(path = ':memory:') {
  const older = path !== ':memory:' && existsSync(path);
  const db = new DatabaseSync(path);
  db.exec('PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON; PRAGMA busy_timeout=5000;');
  const from = get(db, 'PRAGMA user_version').user_version;
  if (from > VERSION) { db.close(); throw new Error('This database was made by a newer version of Vitals CRM. Update the program before opening it'); }
  if (from < VERSION) {
    if (older && get(db, "SELECT 1 FROM sqlite_master WHERE name='users'")) {
      run(db, 'VACUUM INTO ?', `${path}.before-upgrade-${new Date().toISOString().replace(/[:.]/g, '-')}`);
    }
    tx(db, () => {
      db.exec(SCHEMA);
      for (const [table, columns] of Object.entries(ADDED)) {
        const have = all(db, `PRAGMA table_info(${table})`).map(c => c.name);
        for (const col of columns) if (!have.includes(col.split(' ')[0])) db.exec(`ALTER TABLE ${table} ADD COLUMN ${col}`);
      }
      db.exec(INDEXES);
      upgrade(db, from);
      db.exec(`PRAGMA user_version=${VERSION}`);
    });
  }
  return db;
}

export const all = (db, sql, ...p) => db.prepare(sql).all(...p);
export const get = (db, sql, ...p) => db.prepare(sql).get(...p);
export const run = (db, sql, ...p) => db.prepare(sql).run(...p);
export const insert = (db, table, row) => {
  const keys = Object.keys(row);
  return Number(run(db, `INSERT INTO ${table}(${keys}) VALUES(${keys.map(() => '?')})`, ...keys.map(k => row[k])).lastInsertRowid);
};

export function tx(db, fn) {
  db.exec('BEGIN IMMEDIATE');
  try {
    const out = fn();
    db.exec('COMMIT');
    return out;
  } catch (e) {
    db.exec('ROLLBACK');
    throw e;
  }
}
