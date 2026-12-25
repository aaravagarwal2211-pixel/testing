import { DatabaseSync } from 'node:sqlite';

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
`;

export const DEFAULTS = {
  vat_pct: 5, bulk_min_aed: 5000, aed_per_point: 10, point_value_fils: 10, expiry_days: 365,
  max_redeem_pct: 20, payment_days: 30, quote_days: 14, lead_days: 14, cover_days: 60, referral_points: 100, silver_aed: 50000, gold_aed: 150000, silver_mult: 1.25, gold_mult: 1.5,
};

export function open(path = ':memory:') {
  const db = new DatabaseSync(path);
  db.exec('PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON;');
  db.exec(SCHEMA);
  // Older databases gain newer columns on first start.
  const added = {
    batches: ['recalled_at TEXT', 'recall_reason TEXT'], medicines: ['barcode TEXT'],
    customers: ['licence_no TEXT', 'licence_expiry TEXT', 'credit_limit INTEGER', 'payment_days INTEGER'], orders: ['due_date TEXT'],
    users: ['totp_secret TEXT', 'totp_pending TEXT', 'totp_step INTEGER', 'recovery TEXT'],
  };
  for (const [table, columns] of Object.entries(added)) {
    const have = db.prepare(`PRAGMA table_info(${table})`).all().map(c => c.name);
    for (const col of columns) if (!have.includes(col.split(' ')[0])) db.exec(`ALTER TABLE ${table} ADD COLUMN ${col}`);
  }
  db.exec('CREATE UNIQUE INDEX IF NOT EXISTS medicine_barcode ON medicines(barcode)');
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
