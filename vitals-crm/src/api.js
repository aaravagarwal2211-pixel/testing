import { productKey } from '../public/barcode.js';
import { all, get, run, insert, tx, DEFAULTS } from './db.js';
import * as d from './domain.js';
import { hashPassword } from './auth.js';
import { validPassword, clearTwoStep } from './account.js';
import { lookup } from './lookup.js';
import { parse, toCsv } from './csv.js';

const { UserError } = d;
const need = (c, m) => { if (!c) throw new UserError(m); };
const SALES = ['admin', 'sales'], STORE = ['admin', 'warehouse'], ANY = ['admin', 'sales', 'warehouse'], ADMIN = ['admin'];
const fils = aed => { const n = Number(aed); need(Number.isFinite(n) && n >= 0, 'Price must be a number, 0 or more'); return Math.round(n * 100); };
const pick = (body, cols) => Object.fromEntries(cols.filter(c => body[c] !== undefined).map(c => {
  need(body[c] === null || typeof body[c] !== 'object', `${c} is not valid`);
  return [c, body[c] === '' ? null : body[c]];
}));

// Simple records: table -> who may write, and which columns a browser may set.
const TABLES = {
  customers: { write: SALES, cols: ['name', 'type', 'status', 'contact', 'phone', 'email', 'address', 'emirate', 'trn', 'licence_no', 'licence_expiry', 'credit_limit', 'payment_days', 'rep_id', 'consent', 'referred_by'] },
  medicines: { write: STORE, cols: ['name', 'composition', 'strength', 'form', 'manufacturer', 'pack', 'price', 'reorder_level', 'source', 'barcode'] },
  suppliers: { write: STORE, cols: ['name', 'contact', 'phone', 'email'] },
  tasks: { write: SALES, cols: ['customer_id', 'rep_id', 'title', 'due', 'done'] },
  deals: { write: SALES, cols: ['customer_id', 'rep_id', 'title', 'value', 'stage'] },
  interactions: { write: SALES, cols: ['customer_id', 'kind', 'body'] },
};

function record(table, body) {
  const row = pick(body, TABLES[table].cols);
  if (row.price !== undefined) row.price = fils(row.price);
  if (row.value !== undefined) row.value = fils(row.value ?? 0);
  if (row.phone !== undefined && table === 'customers') row.phone = d.normalizePhone(row.phone);
  if (row.barcode !== undefined) row.barcode = productKey(row.barcode) || null;
  if (row.licence_expiry !== undefined) {
    row.licence_expiry ||= null;
    need(!row.licence_expiry || d.isDate(row.licence_expiry), 'Licence expiry must be a date written as YYYY-MM-DD');
  }
  if (row.reorder_level === null) row.reorder_level = 0;
  if (row.credit_limit != null) row.credit_limit = fils(row.credit_limit);
  if (row.payment_days != null) {
    row.payment_days = Number(row.payment_days);
    need(Number.isInteger(row.payment_days) && row.payment_days >= 0 && row.payment_days <= 365, 'Days to pay must be a whole number up to 365');
  }
  return row;
}

const customerRows = db => all(db, `SELECT c.*, u.name rep,
  (SELECT COUNT(*) FROM orders o WHERE o.customer_id=c.id AND o.status<>'cancelled') orders
  FROM customers c LEFT JOIN users u ON u.id=c.rep_id ORDER BY c.name`)
  .map(c => ({ ...c, segment: d.segment(db, c.id), points: d.balance(db, c.id), tier: d.tier(db, c.id).name, owing: d.owing(db, c.id) }));

const orderRows = (db, where = '1', ...p) => all(db, `SELECT o.*, c.name customer, u.name rep FROM orders o
  JOIN customers c ON c.id=o.customer_id LEFT JOIN users u ON u.id=o.rep_id WHERE ${where} ORDER BY o.id DESC`, ...p);

const quoteRows = (db, where = '1', ...p) => all(db, `SELECT q.*, c.name customer, c.phone, u.name rep,
  (SELECT SUM(qty*price) FROM quote_items i WHERE i.quote_id=q.id) subtotal
  FROM quotes q JOIN customers c ON c.id=q.customer_id LEFT JOIN users u ON u.id=q.rep_id WHERE ${where} ORDER BY q.id DESC`, ...p);

// Order and quotation lines from a browser. Blank means the list price; only an administrator may name another.
function priced(user, items = []) {
  need(Array.isArray(items), 'Add at least one medicine');
  const out = items.map(i => ({ ...i, price: i.price === '' || i.price === undefined ? undefined : fils(i.price) }));
  need(user.role === 'admin' || out.every(i => i.price === undefined), 'Only an administrator can change a price');
  return out;
}

const shipmentRows = db => all(db, `SELECT s.*, p.name supplier FROM shipments s JOIN suppliers p ON p.id=s.supplier_id ORDER BY s.id DESC`)
  .map(s => ({ ...s, items: all(db, `SELECT i.*, m.name medicine FROM shipment_items i JOIN medicines m ON m.id=i.medicine_id WHERE shipment_id=?`, s.id) }));

function reports(db) {
  const one = sql => get(db, sql).n ?? 0;
  const delivered = "FROM orders WHERE status='delivered'";
  // Dubai calendar months, oldest first, including months with no sales.
  const [year, month] = d.today().split('-').map(Number);
  const months = [5, 4, 3, 2, 1, 0].map(back => new Date(Date.UTC(year, month - 1 - back, 1)).toISOString().slice(0, 7));
  const sold = Object.fromEntries(all(db, `SELECT substr(datetime(delivered_at,'+4 hours'),1,7) month, SUM(total)/100.0 aed ${delivered} GROUP BY month`)
    .map(r => [r.month, r.aed]));
  const medicines = d.stock(db);
  return {
    monthly_sales: months.map(m => ({ month: m, sales_aed: sold[m] ?? 0 })),
    stock_levels: medicines.map(m => ({ name: m.name, available: m.available, low: m.available <= m.reorder_level }))
      .sort((a, b) => b.available - a.available),
    pipeline: all(db, "SELECT stage, COUNT(*) deals, SUM(value)/100.0 value_aed FROM deals WHERE stage<>'lost' GROUP BY stage"),
    totals: {
      customers: one('SELECT COUNT(*) n FROM customers'),
      new_leads_30d: one("SELECT COUNT(*) n FROM customers WHERE created_at>datetime('now','-30 days')"),
      leads_converted_pct: Math.round(100 * one("SELECT COUNT(*) n FROM customers WHERE status='active'") / (one('SELECT COUNT(*) n FROM customers') || 1)),
      orders: one("SELECT COUNT(*) n FROM orders WHERE status<>'cancelled'"),
      open_orders: one("SELECT COUNT(*) n FROM orders WHERE status IN('reserved','dispatched')"),
      repeat_customers: one(`SELECT COUNT(*) n FROM (SELECT customer_id ${delivered} GROUP BY customer_id HAVING COUNT(*)>1)`),
      sales_aed: one(`SELECT SUM(total) n ${delivered}`) / 100,
      average_order_aed: Math.round(one(`SELECT AVG(total) n ${delivered}`)) / 100,
      unpaid_aed: one(`SELECT SUM(total-paid) n ${delivered}`) / 100,
      stock_value_cost_aed: one('SELECT SUM(qty*cost) n FROM batches') / 100,
      whatsapp_enquiries: one("SELECT COUNT(*) n FROM interactions WHERE kind='whatsapp'"),
      loyalty_members: one('SELECT COUNT(DISTINCT customer_id) n FROM points'),
      active_loyalty_members_90d: one("SELECT COUNT(DISTINCT customer_id) n FROM points WHERE at>datetime('now','-90 days')"),
      points_issued: one('SELECT SUM(delta) n FROM points WHERE delta>0 AND expires IS NOT NULL'),
      points_redeemed: one("SELECT SUM(redeemed) n FROM orders WHERE status<>'cancelled'"),
    },
    low_stock: medicines.filter(m => m.available <= m.reorder_level).map(m => ({ id: m.id, name: m.name, available: m.available, reorder_level: m.reorder_level })),
    overdue: d.overdue(db),
    licences: all(db, 'SELECT id, name, licence_no, licence_expiry FROM customers WHERE licence_expiry<=? ORDER BY licence_expiry', d.today(60)),
    expiring: all(db, `SELECT m.name, b.batch_no, b.expiry, b.qty FROM batches b JOIN medicines m ON m.id=b.medicine_id WHERE b.qty>0 AND b.expiry<=? ORDER BY b.expiry`, d.today(90)),
    reps: all(db, `SELECT u.name, COUNT(o.id) orders, COALESCE(SUM(o.total),0)/100.0 sales_aed,
      (SELECT COUNT(*) FROM tasks t WHERE t.rep_id=u.id AND t.done=0) open_tasks
      FROM users u LEFT JOIN orders o ON o.rep_id=u.id AND o.status='delivered' WHERE u.role IN('sales','admin') AND u.active=1 GROUP BY u.id ORDER BY sales_aed DESC`),
    top_medicines: all(db, `SELECT m.name, SUM(i.qty) units, SUM(i.qty*i.price)/100.0 value_aed FROM order_items i JOIN orders o ON o.id=i.order_id
      JOIN medicines m ON m.id=i.medicine_id WHERE o.status='delivered' GROUP BY m.id ORDER BY units DESC LIMIT 10`),
  };
}

function importCsv(db, kind, text, userId) {
  const rows = parse(String(text ?? ''));
  need(rows.length, 'The file has no rows');
  need(rows.length <= 5000, 'Import at most 5000 rows at a time');
  const errors = [];
  let added = 0;
  rows.forEach((r, i) => {
    try {
      if (kind === 'customers') {
        d.createCustomer(db, record('customers', pick(r, ['name', 'type', 'contact', 'phone', 'email', 'address', 'emirate', 'trn', 'licence_no', 'licence_expiry'])));
      } else {
        need(r.name && r.composition, 'name and composition are required');
        const found = get(db, 'SELECT id FROM medicines WHERE name=?', r.name);
        const id = found?.id ?? insert(db, 'medicines', record('medicines', { ...r, price: r.price || 0, source: 'CSV import' }));
        if (r.quantity && Number(r.quantity) > 0) {
          d.addStock(db, { medicine_id: id, batch_no: r.batch_no, expiry: r.expiry, qty: r.quantity, cost: r.cost ? fils(r.cost) : 0 }, userId);
        }
      }
      added++;
    } catch (e) {
      errors.push(`Row ${i + 2}: ${e.message}`);
    }
  });
  return { added, errors: errors.slice(0, 50) };
}

/** [method, path pattern, roles, handler]. Handler gets {db, user, body, id, query}. */
export const routes = [
  ['GET', 'meta', ANY, ({ db }) => ({
    settings: d.settings(db),
    users: all(db, 'SELECT id,name,email,role,active,totp_secret IS NOT NULL two_step FROM users ORDER BY name'),
    today: d.today(),
    ai_lookup: Boolean(process.env.ANTHROPIC_API_KEY),
    bot_ready: Boolean(process.env.BOT_API_KEY),
  })],
  ['GET', 'medicines', ANY, ({ db, query }) => d.stock(db, query.get('q') ?? '')],
  ['GET', 'medicines/:id', ANY, ({ db, id }) => ({
    medicine: d.stock(db).find(m => m.id === id),
    batches: d.batchesFor(db, id),
    movements: all(db, `SELECT v.*, b.batch_no, u.name user FROM movements v JOIN batches b ON b.id=v.batch_id LEFT JOIN users u ON u.id=v.user_id
      WHERE b.medicine_id=? ORDER BY v.id DESC LIMIT 100`, id),
  })],
  ['POST', 'lookup', STORE, async ({ body }) => {
    need(String(body.name ?? '').trim().length >= 3, 'Type at least 3 letters of the name');
    return { suggestion: await lookup(String(body.name).trim().slice(0, 120)) };
  }],
  ['POST', 'stock', STORE, ({ db, user, body }) => ({ id: d.addStock(db, { ...body, cost: fils(body.cost || 0) }, user.id) })],
  ['POST', 'batches/:id/adjust', STORE, ({ db, user, body, id }) => d.adjustStock(db, id, body.delta, body.reason, user.id)],

  ['GET', 'batches/:id', ANY, ({ db, id }) => d.traceBatch(db, id)],
  ['POST', 'batches/:id/recall', STORE, ({ db, user, body, id }) => d.recallBatch(db, id, body.reason, user.id)],
  ['POST', 'batches/:id/unrecall', ADMIN, ({ db, user, id }) => d.cancelRecall(db, id, user.id)],

  ['GET', 'reorder', STORE, ({ db }) => d.reorderList(db)],

  ['GET', 'quotes', SALES, ({ db }) => quoteRows(db)],
  ['GET', 'quotes/:id', SALES, ({ db, id }) => ({
    quote: quoteRows(db, 'q.id=?', id)[0],
    customer: get(db, 'SELECT c.* FROM customers c JOIN quotes q ON q.customer_id=c.id WHERE q.id=?', id),
    items: all(db, 'SELECT i.*, m.name, m.strength, m.pack FROM quote_items i JOIN medicines m ON m.id=i.medicine_id WHERE quote_id=?', id),
    vat_pct: d.settings(db).vat_pct,
  })],
  ['POST', 'quotes', SALES, ({ db, user, body }) => ({ id: d.createQuote(db, { ...body, items: priced(user, body.items), rep_id: user.id }) })],
  ['POST', 'quotes/:id/order', SALES, ({ db, id }) => ({ id: d.orderQuote(db, id) })],
  ['POST', 'quotes/:id/cancel', SALES, ({ db, id }) => d.cancelQuote(db, id)],

  ['GET', 'customers', ANY, ({ db }) => customerRows(db)],
  ['GET', 'customers/:id', ANY, ({ db, id }) => ({
    customer: customerRows(db).find(c => c.id === id),
    orders: orderRows(db, 'o.customer_id=?', id),
    interactions: all(db, 'SELECT i.*, u.name user FROM interactions i LEFT JOIN users u ON u.id=i.user_id WHERE customer_id=? ORDER BY i.id DESC', id),
    tasks: all(db, 'SELECT * FROM tasks WHERE customer_id=? ORDER BY done, due', id),
    points: all(db, 'SELECT * FROM points WHERE customer_id=? ORDER BY id DESC', id),
  })],
  ['POST', 'customers', SALES, ({ db, user, body }) => {
    const row = record('customers', body);
    if (user.role !== 'admin') { delete row.credit_limit; delete row.payment_days; }
    return { id: d.createCustomer(db, row) };
  }],

  ['GET', 'orders', ANY, ({ db }) => orderRows(db)],
  ['GET', 'orders/:id', ANY, ({ db, id }) => ({
    order: orderRows(db, 'o.id=?', id)[0],
    customer: get(db, 'SELECT c.* FROM customers c JOIN orders o ON o.customer_id=c.id WHERE o.id=?', id),
    items: all(db, `SELECT i.*, m.name, m.strength, m.pack,
      (SELECT GROUP_CONCAT(b.batch_no || ' (exp ' || b.expiry || ')' || IIF(b.recalled_at IS NULL, '', ' RECALLED, do not use'), ', ') FROM allocations a JOIN batches b ON b.id=a.batch_id WHERE a.item_id=i.id) batches
      FROM order_items i JOIN medicines m ON m.id=i.medicine_id WHERE order_id=?`, id),
  })],
  ['POST', 'orders', SALES, ({ db, user, body }) => {
    return { id: d.placeOrder(db, { ...body, items: priced(user, body.items), rep_id: body.rep_id || user.id }) };
  }],
  ['POST', 'orders/:id/status', ANY, ({ db, user, body, id }) => {
    need(user.role !== 'sales' || body.status === 'cancelled', 'Only warehouse staff can dispatch or deliver');
    d.setOrderStatus(db, id, body.status, user.id);
  }],
  ['POST', 'orders/:id/payment', SALES, ({ db, body, id }) => {
    const o = get(db, "SELECT total, paid FROM orders WHERE id=? AND status<>'cancelled'", id);
    need(o, 'Order not found or cancelled');
    const amount = fils(body.amount);
    need(amount > 0 && o.paid + amount <= o.total, `Enter an amount up to AED ${((o.total - o.paid) / 100).toFixed(2)}`);
    run(db, 'UPDATE orders SET paid=paid+? WHERE id=?', amount, id);
  }],

  ['GET', 'shipments', ANY, ({ db }) => shipmentRows(db)],
  ['POST', 'shipments', STORE, ({ db, body }) => ({ id: d.createShipment(db, { ...body, items: (body.items ?? []).map(i => ({ ...i, cost: fils(i.cost || 0) })) }) })],
  ['POST', 'shipments/:id/status', STORE, ({ db, user, body, id }) => d.setShipmentStatus(db, id, body.status, body.items, user.id)],

  ['GET', 'tasks', ANY, ({ db }) => all(db, `SELECT t.*, c.name customer, u.name rep FROM tasks t LEFT JOIN customers c ON c.id=t.customer_id
    LEFT JOIN users u ON u.id=t.rep_id ORDER BY t.done, t.due`)],
  ['GET', 'deals', ANY, ({ db }) => all(db, `SELECT x.*, c.name customer, u.name rep FROM deals x JOIN customers c ON c.id=x.customer_id
    LEFT JOIN users u ON u.id=x.rep_id ORDER BY x.id DESC`)],
  ['GET', 'suppliers', ANY, ({ db }) => all(db, 'SELECT * FROM suppliers ORDER BY name')],

  ['GET', 'messages', SALES, ({ db }) => all(db, `SELECT m.*, c.name customer, c.phone, c.email FROM messages m JOIN customers c ON c.id=m.customer_id
    WHERE m.status<>'withdrawn' ORDER BY m.status, m.kind<>'Recall', m.id DESC LIMIT 500`)],
  ['POST', 'messages/:id/sent', SALES, ({ db, id }) => { run(db, "UPDATE messages SET status='sent' WHERE id=?", id); }],
  ['POST', 'broadcast', SALES, ({ db, body }) => tx(db, () => {
    const text = String(body.body ?? '').trim();
    need(text, 'Write the message');
    const to = customerRows(db).filter(c => c.consent && (!body.segment || c.segment === body.segment));
    need(to.length, 'No customer with marketing consent matches');
    for (const c of to) d.queueMessage(db, c.id, 'Campaign', text);
    return { queued: to.length };
  })],

  ['GET', 'reports', ANY, ({ db }) => reports(db)],
  ['GET', 'export/:name', ADMIN, ({ db, name }) => {
    const sources = { stock: () => d.stock(db), customers: () => customerRows(db), orders: () => orderRows(db),
      movements: () => all(db, 'SELECT * FROM movements ORDER BY id'), points: () => all(db, 'SELECT * FROM points ORDER BY id') };
    need(Object.hasOwn(sources, name), 'Unknown export');
    return { csv: toCsv(sources[name]()) };
  }],
  ['POST', 'import/:name', ADMIN, ({ db, user, body, name }) => {
    need(['medicines', 'customers'].includes(name), 'Unknown import');
    return importCsv(db, name, body.csv, user.id);
  }],

  ['POST', 'users', ADMIN, ({ db, body }) => {
    need(body.name && /^\S+@\S+\.\S+$/.test(body.email ?? ''), 'Name and a valid email are required');
    validPassword(body.password);
    need(['admin', 'sales', 'warehouse'].includes(body.role), 'Choose a role');
    return { id: insert(db, 'users', { name: body.name, email: body.email, role: body.role, pass: hashPassword(body.password) }) };
  }],
  // For a forgotten password or a lost phone: a new password, and two-step sign-in off.
  ['POST', 'users/:id/reset', ADMIN, ({ db, user, body, id }) => {
    need(id !== user.id, 'Change your own password under My account');
    validPassword(body.password);
    need(get(db, 'SELECT 1 FROM users WHERE id=?', id), 'Staff login not found');
    run(db, 'UPDATE users SET pass=? WHERE id=?', hashPassword(String(body.password)), id);
    clearTwoStep(db, id);
    run(db, 'DELETE FROM sessions WHERE user_id=?', id);
  }],
  ['POST', 'users/:id/active', ADMIN, ({ db, user, body, id }) => {
    need(id !== user.id, 'You cannot switch off your own account');
    run(db, 'UPDATE users SET active=? WHERE id=?', body.active ? 1 : 0, id);
    run(db, 'DELETE FROM sessions WHERE user_id=?', id); // signs that person out
  }],
  ['POST', 'settings', ADMIN, ({ db, body }) => tx(db, () => {
    for (const key of Object.keys(DEFAULTS)) {
      if (body[key] === undefined || body[key] === '') continue;
      const v = Number(body[key]);
      need(Number.isFinite(v) && v >= 0, `${key} must be 0 or more`);
      need(!['aed_per_point', 'point_value_fils', 'expiry_days'].includes(key) || v > 0, `${key} must be above 0`);
      need(!key.endsWith('_pct') || v <= 100, `${key} cannot be over 100`);
      run(db, 'INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value', key, v);
    }
  })],
];

// Changes that would get round a control: a price every order uses, the date that blocks sales, and credit terms.
function adminOnlyChanges(db, table, id, row) {
  if (table === 'medicines' && row.price !== undefined) {
    need(get(db, 'SELECT price FROM medicines WHERE id=?', id)?.price === row.price, 'Only an administrator can change a price');
  }
  if (table === 'customers' && row.licence_expiry !== undefined) {
    const was = get(db, 'SELECT licence_expiry FROM customers WHERE id=?', id)?.licence_expiry;
    need(!was || was === row.licence_expiry, 'Only an administrator can change a licence expiry date');
  }
  if (table === 'customers') {
    const was = get(db, 'SELECT credit_limit, payment_days FROM customers WHERE id=?', id);
    for (const key of ['credit_limit', 'payment_days']) {
      need(row[key] === undefined || row[key] === was?.[key], 'Only an administrator can change credit terms');
    }
  }
}

// Create/update routes for the simple tables (customers are created through their own rule above).
for (const [table, t] of Object.entries(TABLES)) {
  if (table !== 'customers') {
    routes.push(['POST', table, t.write, ({ db, user, body }) => {
      const row = record(table, body);
      if (table === 'interactions') row.user_id = user.id;
      need(Object.keys(row).length, 'Nothing to save');
      return { id: insert(db, table, row) };
    }]);
  }
  routes.push(['PATCH', `${table}/:id`, t.write, ({ db, user, body, id }) => {
    const row = record(table, body);
    if (user.role !== 'admin') adminOnlyChanges(db, table, id, row);
    const keys = Object.keys(row);
    need(keys.length, 'Nothing to save');
    run(db, `UPDATE ${table} SET ${keys.map(k => `${k}=?`)} WHERE id=?`, ...keys.map(k => row[k]), id);
  }]);
}
