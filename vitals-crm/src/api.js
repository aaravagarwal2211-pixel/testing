// What signed-in staff can do, and who may do it.
import { all, get, run, insert, tx } from './db.js';
import * as d from './domain.js';
import { hashPassword } from './auth.js';
import { validPassword, clearTwoStep } from './account.js';
import { reports } from './reports.js';
import { importCsv } from './import.js';
import { lookup } from './lookup.js';
import { toCsv } from './csv.js';
import { backupCopy } from './backup.js';
import { need, record, isEmail, taxNumber } from './records.js';
import { SETTINGS, COMPANY } from '../public/settings.js';

const SALES = ['admin', 'sales'], STORE = ['admin', 'warehouse'], ANY = ['admin', 'sales', 'warehouse'], ADMIN = ['admin'];
const isAdmin = user => user.role === 'admin';
const cost = v => (v === undefined || v === null || v === '' ? 0 : d.toFils(v));
const objects = (items, what) => { need(Array.isArray(items) && items.every(i => i && typeof i === 'object'), what); return items; };

/** The saved record, or a "not found" answer. */
function saved(db, table, id, what = 'Record') {
  const row = get(db, `SELECT * FROM ${table} WHERE id=?`, id);
  if (!row) throw new d.NotFound(`${what} not found`);
  return row;
}

/** Keeps who changed what. Only the fields that really changed are stored. */
function logChanges(db, user, name, id, now, was = {}) {
  for (const [field, value] of Object.entries(now)) {
    const before = was[field] ?? null, after = value ?? null;
    if (String(before) !== String(after)) insert(db, 'changes', { user_id: user.id, record: name, record_id: id, field, was: before === null ? null : String(before), now: after === null ? null : String(after) });
  }
}
function update(db, user, table, id, row, was) {
  const keys = Object.keys(row);
  need(keys.length, 'Nothing to save');
  run(db, `UPDATE ${table} SET ${keys.map(k => `${k}=?`)} WHERE id=?`, ...keys.map(k => row[k]), id);
  if (['customers', 'medicines', 'suppliers', 'users'].includes(table)) logChanges(db, user, table, id, row, was);
}

// ---------- what each list shows ----------
const ORDER = `SELECT o.id, o.customer_id, c.name customer, u.name rep, o.status, o.created_at, o.invoiced_at, o.delivered_at, o.due_date, o.total, o.credited, o.paid
  FROM orders o JOIN customers c ON c.id=o.customer_id LEFT JOIN users u ON u.id=o.rep_id`;
const ORDER_STATUS = { open: "o.status IN('reserved','dispatched')", unpaid: "o.status='delivered' AND o.paid<o.total-o.credited",
  ...Object.fromEntries(['reserved', 'dispatched', 'delivered', 'cancelled'].map(s => [s, `o.status='${s}'`])) };

function orderList(db, query) {
  const q = (query.get('q') ?? '').trim(), status = query.get('status') ?? '', where = [], values = [];
  if (status) { need(Object.hasOwn(ORDER_STATUS, status), 'Unknown order status'); where.push(ORDER_STATUS[status]); }
  if (/^#?\d{1,9}$/.test(q)) { where.push('o.id=?'); values.push(Number(q.replace('#', ''))); }
  else if (q) { where.push("c.name LIKE ? ESCAPE '\\'"); values.push(`%${q.replace(/[\\%_]/g, '\\$&')}%`); }
  const sql = where.length ? `WHERE ${where.join(' AND ')}` : '';
  const whole = (name, usual, max) => { const n = Number(query.get(name) ?? usual); need(Number.isInteger(n) && n >= 0 && n <= max, `${name} is not valid`); return n; };
  return { rows: all(db, `${ORDER} ${sql} ORDER BY o.id DESC LIMIT ? OFFSET ?`, ...values, whole('limit', 100, 500), whole('offset', 0, 1e9)),
    total: get(db, `SELECT COUNT(*) n FROM orders o JOIN customers c ON c.id=o.customer_id ${sql}`, ...values).n };
}

const quoteRows = (db, where = '1', ...p) => all(db, `SELECT q.*, c.name customer, c.phone, u.name rep,
  (SELECT SUM(qty*price) FROM quote_items i WHERE i.quote_id=q.id) subtotal
  FROM quotes q JOIN customers c ON c.id=q.customer_id LEFT JOIN users u ON u.id=q.rep_id WHERE ${where} ORDER BY q.id DESC`, ...p);

function shipmentRows(db, user) {
  const items = Object.groupBy(all(db, 'SELECT i.*, m.name medicine FROM shipment_items i JOIN medicines m ON m.id=i.medicine_id ORDER BY i.id'), i => i.shipment_id);
  return all(db, 'SELECT s.*, p.name supplier FROM shipments s JOIN suppliers p ON p.id=s.supplier_id ORDER BY s.id DESC')
    .map(s => ({ ...s, items: (items[s.id] ?? []).map(i => withoutCost(user, i)) }));
}

/** What was paid for stock is for those who buy it. */
const withoutCost = (user, { cost: paid, ...row }) => (user.role === 'sales' ? row : { ...row, cost: paid });

/** The warehouse needs to know where goods go, not what a customer owes, earned or said. */
const DELIVERY = ['id', 'name', 'type', 'status', 'contact', 'phone', 'address', 'emirate', 'licence_no', 'licence_expiry'];
const customersFor = (db, user, id = null) => {
  const rows = d.customers(db, id);
  return user.role === 'warehouse' ? rows.map(c => Object.fromEntries(DELIVERY.map(k => [k, c[k]]))) : rows;
};

// Order and quotation lines from a browser. Blank means the list price; only an administrator may name another.
function priced(user, items = []) {
  const out = objects(items, 'Add at least one medicine').map(i => ({ ...i, price: i.price === '' || i.price === null || i.price === undefined ? undefined : d.toFils(i.price) }));
  need(isAdmin(user) || out.every(i => i.price === undefined), 'Only an administrator can change a price');
  return out;
}

const orderDetail = (db, id) => {
  const o = saved(db, 'orders', id, 'Order');
  return {
    order: { ...o, rep: o.rep_id && get(db, 'SELECT name FROM users WHERE id=?', o.rep_id).name, redeemed_lots: undefined },
    customer: get(db, 'SELECT id, name, contact, phone, address, emirate, trn, licence_no, licence_expiry FROM customers WHERE id=?', o.customer_id),
    items: all(db, `SELECT i.*, m.name, m.strength, m.pack,
        (SELECT GROUP_CONCAT(b.batch_no || ' × ' || a.qty || ' (exp ' || b.expiry || ')' || IIF(b.recalled_at IS NULL, '', ' RECALLED, do not use'), ', ') FROM allocations a JOIN batches b ON b.id=a.batch_id WHERE a.item_id=i.id) batches
      FROM order_items i JOIN medicines m ON m.id=i.medicine_id WHERE order_id=? ORDER BY i.id`, id),
    // Batches that stop this order from leaving.
    blocked: ['reserved', 'dispatched'].includes(o.status) ? all(db, `SELECT DISTINCT b.batch_no, b.recalled_at IS NOT NULL recalled FROM allocations a JOIN batches b ON b.id=a.batch_id
      JOIN order_items i ON i.id=a.item_id WHERE i.order_id=? AND (b.recalled_at IS NOT NULL OR b.expiry<=?)`, id, d.today()) : [],
    payments: all(db, 'SELECT p.*, u.name user FROM payments p LEFT JOIN users u ON u.id=p.user_id WHERE order_id=? ORDER BY p.id', id),
    credit_notes: all(db, 'SELECT n.*, u.name user FROM credit_notes n LEFT JOIN users u ON u.id=n.user_id WHERE order_id=? ORDER BY n.id', id).map(n => ({ ...n,
      items: all(db, `SELECT x.*, m.name, m.strength, b.batch_no, i.vat_pct, i.price FROM credit_note_items x JOIN order_items i ON i.id=x.item_id JOIN medicines m ON m.id=i.medicine_id
        JOIN batches b ON b.id=x.batch_id WHERE credit_note_id=? ORDER BY x.id`, n.id) })),
    returnable: o.status === 'delivered' ? d.returnable(db, id).filter(x => x.returnable > 0) : [],
    refund_due: d.refundsDue(db, id)[0]?.due ?? 0,
  };
};

// ---------- taking data out ----------
const uae = at => at && new Date(Date.parse(`${at.replace(' ', 'T')}Z`) + 4 * 3600e3).toISOString().slice(0, 16).replace('T', ' ');
const MONEY = ['price', 'cost', 'subtotal', 'discount', 'vat', 'total', 'paid', 'amount', 'net', 'credited', 'credited_net', 'credit_limit', 'owing'];
/** Times in UAE time and money in AED, so a spreadsheet shows what the screens show. */
const readable = row => Object.fromEntries(Object.entries(row).map(([k, v]) => [MONEY.includes(k) ? `${k}_aed` : k,
  MONEY.includes(k) ? v === null ? '' : (v / 100).toFixed(2) : k === 'at' || k.endsWith('_at') ? uae(v) : v]));
const EXPORTS = {
  stock: db => d.stock(db),
  batches: db => all(db, 'SELECT b.id, m.name medicine, b.batch_no, b.expiry, b.qty, b.cost, b.recalled_at, b.recall_reason FROM batches b JOIN medicines m ON m.id=b.medicine_id ORDER BY m.name, b.expiry'),
  customers: db => d.customers(db),
  orders: db => all(db, 'SELECT o.id, c.name customer, u.name rep, o.status, o.created_at, o.invoiced_at, o.delivered_at, o.due_date, o.subtotal, o.discount, o.vat, o.total, o.credited, o.paid, o.redeemed, o.earned FROM orders o JOIN customers c ON c.id=o.customer_id LEFT JOIN users u ON u.id=o.rep_id ORDER BY o.id DESC'),
  payments: db => all(db, 'SELECT p.id, p.order_id, c.name customer, p.kind, p.amount, p.method, p.reference, p.paid_on, u.name recorded_by, p.at FROM payments p JOIN orders o ON o.id=p.order_id JOIN customers c ON c.id=o.customer_id LEFT JOIN users u ON u.id=p.user_id ORDER BY p.id'),
  returns: db => all(db, `SELECT n.id credit_note, n.order_id, c.name customer, n.at, n.reason, m.name medicine, b.batch_no, x.qty, x.restocked, x.net, x.vat FROM credit_note_items x JOIN credit_notes n ON n.id=x.credit_note_id
    JOIN orders o ON o.id=n.order_id JOIN customers c ON c.id=o.customer_id JOIN batches b ON b.id=x.batch_id JOIN medicines m ON m.id=b.medicine_id ORDER BY x.id`),
  movements: db => all(db, 'SELECT v.id, v.at, m.name medicine, b.batch_no, v.delta, v.reason, u.name user FROM movements v JOIN batches b ON b.id=v.batch_id JOIN medicines m ON m.id=b.medicine_id LEFT JOIN users u ON u.id=v.user_id ORDER BY v.id'),
  points: db => all(db, 'SELECT p.id, c.name customer, p.at, p.delta, p.remaining, p.reason, p.order_id, p.expires FROM points p JOIN customers c ON c.id=p.customer_id ORDER BY p.id'),
};

/** Changes that would get round a control: prices, tax, the date that blocks sales, credit terms, and who earns a bonus or a sale. */
function adminOnlyChanges(user, table, row, was) {
  if (isAdmin(user)) return;
  const changed = key => row[key] !== undefined && String(row[key]) !== String(was[key] ?? null);
  const only = (key, what) => need(!changed(key), `Only an administrator can change ${what}`);
  if (table === 'medicines') { only('price', 'a price'); only('vat_pct', 'a VAT rate'); only('archived', 'whether a medicine is sold'); }
  if (table !== 'customers') return;
  if (was.licence_expiry) only('licence_expiry', 'a licence expiry date');
  only('credit_limit', 'credit terms'); only('payment_days', 'credit terms'); only('referred_by', 'who referred a customer');
  if (was.rep_id && was.rep_id !== user.id) only('rep_id', "another person's customer");
}

/** [method, path pattern, roles, handler]. Handler gets {db, user, body, id, name, query}. */
export const routes = [
  ['GET', 'meta', ANY, ({ db, user, backups }) => ({
    settings: d.settings(db), company: d.company(db), today: d.today(),
    users: all(db, `SELECT id, name, role, active${isAdmin(user) ? ', email, totp_secret IS NOT NULL two_step' : ''} FROM users ORDER BY name`),
    ...(isAdmin(user) && { ai_lookup: Boolean(process.env.ANTHROPIC_API_KEY), bot_ready: Boolean(process.env.BOT_API_KEY), backups }),
  })],

  // ---------- stock ----------
  ['GET', 'medicines', ANY, ({ db, query }) => d.stock(db, query.get('q') ?? '')],
  ['GET', 'medicines/:id', ANY, ({ db, user, id }) => {
    saved(db, 'medicines', id, 'Medicine');
    return {
      medicine: d.stock(db).find(m => m.id === id),
      batches: d.batchesFor(db, id).map(b => withoutCost(user, b)),
      movements: all(db, `SELECT v.*, b.batch_no, u.name user FROM movements v JOIN batches b ON b.id=v.batch_id LEFT JOIN users u ON u.id=v.user_id
        WHERE b.medicine_id=? ORDER BY v.id DESC LIMIT 100`, id),
      changes: all(db, "SELECT x.*, u.name user FROM changes x LEFT JOIN users u ON u.id=x.user_id WHERE record='medicines' AND record_id=? ORDER BY x.id DESC LIMIT 50", id),
    };
  }],
  ['POST', 'medicines', STORE, ({ db, user, body }) => tx(db, () => {
    const row = record('medicines', body);
    need(isAdmin(user) || (row.vat_pct ?? null) === null, 'Only an administrator can set a VAT rate');
    const from = String(typeof body.source === 'string' && body.source.trim() || 'Typed by staff').slice(0, 200);
    const id = insert(db, 'medicines', { ...row, source: `${from}, confirmed by ${user.name}` });
    logChanges(db, user, 'medicines', id, { added: row.name });
    return { id };
  })],
  ['PATCH', 'medicines/:id', STORE, ({ db, user, body, id }) => tx(db, () => {
    const was = saved(db, 'medicines', id, 'Medicine'), row = record('medicines', body, was);
    adminOnlyChanges(user, 'medicines', row, was);
    if (row.composition !== undefined && row.composition !== was.composition) row.source = `Changed by ${user.name} on ${d.today()}`;
    update(db, user, 'medicines', id, row, was);
  })],
  ['POST', 'lookup', STORE, async ({ body }) => {
    const name = String(body.name ?? '').trim().slice(0, 120);
    need(name.length >= 3, 'Type at least 3 letters of the name');
    return { suggestions: await lookup(name) };
  }],
  ['POST', 'stock', STORE, ({ db, user, body }) => ({ id: d.addStock(db, { ...body, cost: cost(body.cost) }, user.id) })],
  ['POST', 'stock/count', STORE, ({ db, user, body }) => ({ id: d.countBatch(db, body, user.id) })],
  ['POST', 'batches/:id/adjust', STORE, ({ db, user, body, id }) => d.adjustStock(db, id, body.delta, body.reason, user.id)],
  ['GET', 'batches/:id', ANY, ({ db, user, id }) => {
    saved(db, 'batches', id, 'Batch');
    const { batch, buyers } = d.traceBatch(db, id);
    return { batch: withoutCost(user, batch), buyers };
  }],
  ['POST', 'batches/:id/recall', STORE, ({ db, user, body, id }) => d.recallBatch(db, id, body.reason, user.id)],
  ['POST', 'batches/:id/unrecall', ADMIN, ({ db, user, id }) => d.cancelRecall(db, id, user.id)],
  ['GET', 'reorder', STORE, ({ db }) => d.reorderList(db)],
  ['GET', 'shipments', ANY, ({ db, user }) => shipmentRows(db, user)],
  ['POST', 'shipments', STORE, ({ db, body }) => ({ id: d.createShipment(db, { ...body, items: objects(body.items ?? [], 'Add at least one medicine').map(i => ({ ...i, cost: cost(i.cost) })) }) })],
  ['POST', 'shipments/:id/status', STORE, ({ db, user, body, id }) => d.setShipmentStatus(db, id, body.status, objects(body.items ?? [], 'Those lines are not valid'), user.id)],
  ['GET', 'suppliers', STORE, ({ db }) => all(db, 'SELECT * FROM suppliers ORDER BY name COLLATE NOCASE')],

  // ---------- selling ----------
  ['GET', 'quotes', SALES, ({ db }) => quoteRows(db)],
  ['GET', 'quotes/:id', SALES, ({ db, id }) => {
    const { customer_id } = saved(db, 'quotes', id, 'Quotation'), usual = d.settings(db).vat_pct;
    const items = all(db, 'SELECT i.*, m.name, m.strength, m.pack, COALESCE(m.vat_pct,?) vat_pct FROM quote_items i JOIN medicines m ON m.id=i.medicine_id WHERE quote_id=? ORDER BY i.id', usual, id)
      .map(i => ({ ...i, vat: Math.round(i.qty * i.price * i.vat_pct / 100) }));
    return { quote: quoteRows(db, 'q.id=?', id)[0], customer: get(db, 'SELECT id, name, contact, phone, address, emirate, trn FROM customers WHERE id=?', customer_id), items };
  }],
  ['POST', 'quotes', SALES, ({ db, user, body }) => ({ id: d.createQuote(db, { customer_id: body.customer_id, items: priced(user, body.items), rep_id: user.id }) })],
  ['POST', 'quotes/:id/order', SALES, ({ db, id }) => ({ id: d.orderQuote(db, id) })],
  ['POST', 'quotes/:id/cancel', SALES, ({ db, id }) => d.cancelQuote(db, id)],

  ['GET', 'orders', ANY, ({ db, query }) => orderList(db, query)],
  ['GET', 'orders/:id', ANY, ({ db, id }) => orderDetail(db, id)],
  ['POST', 'orders', SALES, ({ db, user, body }) => ({ id: d.placeOrder(db, { customer_id: body.customer_id, redeem: body.redeem, items: priced(user, body.items), rep_id: (isAdmin(user) && body.rep_id) || user.id }) })],
  ['POST', 'orders/:id/status', ANY, ({ db, user, body, id }) => {
    need(user.role !== 'sales' || body.status === 'cancelled', 'Only warehouse staff can dispatch or deliver');
    d.setOrderStatus(db, id, body.status, user.id);
  }],
  ['POST', 'orders/:id/reallocate', ANY, ({ db, id }) => d.reallocate(db, id)],
  ['POST', 'orders/:id/returns', STORE, ({ db, user, body, id }) => ({ id: d.returnItems(db, id, { reason: body.reason, items: objects(body.items ?? [], 'Enter how many units came back') }, user.id) })],
  ['POST', 'orders/:id/payment', SALES, ({ db, user, body, id }) => {
    need(body.kind !== 'correction' || isAdmin(user), 'Only an administrator can correct a payment');
    d.recordPayment(db, id, { ...body, amount: d.toFils(body.amount) }, user.id);
  }],

  // ---------- customers ----------
  ['GET', 'customers', ANY, ({ db, user }) => customersFor(db, user)],
  ['GET', 'customers/:id', ANY, ({ db, user, id }) => {
    saved(db, 'customers', id, 'Customer');
    const orders = all(db, `${ORDER} WHERE o.customer_id=? ORDER BY o.id DESC LIMIT 500`, id), customer = customersFor(db, user, id)[0];
    if (user.role === 'warehouse') return { customer, orders };
    return { customer, orders,
      interactions: all(db, 'SELECT i.*, u.name user FROM interactions i LEFT JOIN users u ON u.id=i.user_id WHERE customer_id=? ORDER BY i.id DESC LIMIT 500', id),
      tasks: all(db, 'SELECT t.*, u.name rep FROM tasks t LEFT JOIN users u ON u.id=t.rep_id WHERE customer_id=? ORDER BY done, due', id),
      points: all(db, 'SELECT * FROM points WHERE customer_id=? ORDER BY id DESC LIMIT 500', id) };
  }],
  ['POST', 'customers', SALES, ({ db, user, body }) => tx(db, () => {
    const row = record('customers', body);
    if (!isAdmin(user)) for (const key of ['credit_limit', 'payment_days', 'referred_by']) delete row[key];
    const id = d.addCustomer(db, row);
    logChanges(db, user, 'customers', id, { added: row.name });
    return { id };
  })],
  ['PATCH', 'customers/:id', SALES, ({ db, user, body, id }) => tx(db, () => {
    const was = saved(db, 'customers', id, 'Customer'), row = record('customers', body, was);
    adminOnlyChanges(user, 'customers', row, was);
    need(row.referred_by !== id, 'A customer cannot refer itself');
    update(db, user, 'customers', id, row, was);
    if (was.consent && row.consent === 0) run(db, "UPDATE messages SET status='withdrawn' WHERE customer_id=? AND kind='Campaign' AND status='queued'", id);
  })],
  ['POST', 'interactions', SALES, ({ db, user, body }) => ({ id: insert(db, 'interactions', { ...record('interactions', body), user_id: user.id }) })],
  ['PATCH', 'interactions/:id', SALES, ({ db, user, body, id }) => {
    const was = saved(db, 'interactions', id, 'Note');
    need(was.user_id === user.id, 'Only the person who wrote a note can change it');
    update(db, user, 'interactions', id, record('interactions', { kind: body.kind, body: body.body }, was), was);
  }],

  // ---------- follow-ups, pipeline, messages ----------
  ['GET', 'tasks', SALES, ({ db }) => all(db, `SELECT * FROM (SELECT t.*, c.name customer, u.name rep FROM tasks t LEFT JOIN customers c ON c.id=t.customer_id
    LEFT JOIN users u ON u.id=t.rep_id WHERE t.done=0 ORDER BY t.due) UNION ALL SELECT * FROM (SELECT t.*, c.name, u.name FROM tasks t LEFT JOIN customers c ON c.id=t.customer_id
    LEFT JOIN users u ON u.id=t.rep_id WHERE t.done=1 ORDER BY t.id DESC LIMIT 50)`)],
  ['GET', 'deals', SALES, ({ db }) => all(db, `SELECT x.*, c.name customer, u.name rep FROM deals x JOIN customers c ON c.id=x.customer_id
    LEFT JOIN users u ON u.id=x.rep_id ORDER BY x.id DESC`)],
  ['GET', 'messages', SALES, ({ db }) => all(db, `SELECT m.*, c.name customer, c.phone, c.email FROM messages m JOIN customers c ON c.id=m.customer_id
    WHERE m.status<>'withdrawn' ORDER BY m.status, m.kind<>'Recall', m.id DESC LIMIT 1000`)],
  ['POST', 'messages/:id/sent', SALES, ({ db, id }) => { need(run(db, "UPDATE messages SET status='sent' WHERE id=? AND status='queued'", id).changes, 'That message is no longer waiting'); }],
  ['POST', 'messages/:id/discard', SALES, ({ db, id }) => {
    need(saved(db, 'messages', id, 'Message').kind !== 'Recall', 'A recall notice has to be sent');
    need(run(db, "UPDATE messages SET status='withdrawn' WHERE id=? AND status='queued'", id).changes, 'That message is no longer waiting');
  }],
  ['POST', 'broadcast', SALES, ({ db, body }) => tx(db, () => {
    const text = String(body.body ?? '').trim();
    need(text && text.length <= 2000, text ? 'The message is too long' : 'Write the message');
    const to = d.customers(db).filter(c => c.consent && (!body.segment || c.segment === body.segment));
    need(to.length, 'No customer with marketing consent matches');
    for (const c of to) d.queueMessage(db, c.id, 'Campaign', text);
    return { queued: to.length };
  })],

  // ---------- figures and administration ----------
  ['GET', 'reports', ANY, ({ db, user }) => reports(db, user.role)],
  ['GET', 'changes', ADMIN, ({ db }) => all(db, `SELECT x.*, u.name user, CASE x.record WHEN 'customers' THEN (SELECT name FROM customers WHERE id=x.record_id) WHEN 'medicines' THEN (SELECT name FROM medicines WHERE id=x.record_id)
    WHEN 'suppliers' THEN (SELECT name FROM suppliers WHERE id=x.record_id) WHEN 'users' THEN (SELECT name FROM users WHERE id=x.record_id) END about
    FROM changes x LEFT JOIN users u ON u.id=x.user_id ORDER BY x.id DESC LIMIT 500`)],
  ['GET', 'backup', ADMIN, ({ db, user }) => {
    logChanges(db, user, 'backup', null, { downloaded: d.today() });
    return { download: `vitals-backup-${d.today()}.db`, file: backupCopy(db) };
  }],
  ['GET', 'export/:name', ADMIN, ({ db, user, name }) => {
    need(Object.hasOwn(EXPORTS, name), 'Unknown export');
    logChanges(db, user, 'export', null, { downloaded: name });
    return { csv: toCsv(EXPORTS[name](db).map(readable)) };
  }],
  ['POST', 'import/:name', ADMIN, ({ db, user, body, name }) => {
    need(['medicines', 'customers'].includes(name), 'Unknown import');
    const out = importCsv(db, name, body.csv, user.id);
    if (out.added) logChanges(db, user, 'import', null, { [name]: `${out.added} rows` });
    return out;
  }],
  ['POST', 'settings', ADMIN, ({ db, user, body }) => tx(db, () => {
    const was = d.settings(db);
    for (const [key, { label, min = 0, max = 1e9, whole }] of Object.entries(SETTINGS)) {
      if (body[key] === undefined || body[key] === null || body[key] === '') continue;
      const v = Number(body[key]);
      need(Number.isFinite(v) && v >= min && v <= max && (!whole || Number.isInteger(v)), `${label}: enter a ${whole ? 'whole ' : ''}number from ${min} to ${max}`);
      run(db, 'INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value', key, v);
    }
    const now = d.settings(db);
    need(now.gold_aed >= now.silver_aed, 'The Gold tier must start at or above the Silver tier');
    logChanges(db, user, 'settings', null, now, was);
  })],
  ['POST', 'company', ADMIN, ({ db, user, body }) => tx(db, () => {
    const was = d.company(db);
    for (const [key, { label, required }] of Object.entries(COMPANY)) {
      if (body[key] === undefined) continue;
      let v = String(body[key] ?? '').trim();
      need(v.length <= 500, `${label} is too long`);
      need(v || !required, `${label} is required`);
      if (key === 'trn' && v) v = taxNumber(v);
      if (key === 'email' && v) need(isEmail(v), 'That email address is not valid');
      run(db, 'INSERT INTO company(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value', key, v);
    }
    logChanges(db, user, 'company', null, d.company(db), was);
  })],

  ['POST', 'users', ADMIN, ({ db, user, body }) => tx(db, () => {
    const row = staff(body);
    validPassword(body.password);
    const id = insert(db, 'users', { ...row, pass: hashPassword(String(body.password)) });
    logChanges(db, user, 'users', id, { added: `${row.name}, ${row.role}` });
    return { id };
  })],
  ['PATCH', 'users/:id', ADMIN, ({ db, user, body, id }) => tx(db, () => {
    const was = saved(db, 'users', id, 'Staff login'), row = staff(body);
    need(id !== user.id || row.role === was.role, 'You cannot change your own role');
    update(db, user, 'users', id, row, was);
  })],
  // For a forgotten password or a lost phone: a new password, and two-step sign-in off.
  ['POST', 'users/:id/reset', ADMIN, ({ db, user, body, id }) => tx(db, () => {
    need(id !== user.id, 'Change your own password under My account');
    validPassword(body.password);
    saved(db, 'users', id, 'Staff login');
    run(db, 'UPDATE users SET pass=? WHERE id=?', hashPassword(String(body.password)), id);
    clearTwoStep(db, id);
    run(db, 'DELETE FROM sessions WHERE user_id=?', id);
    logChanges(db, user, 'users', id, { sign_in: 'reset' });
  })],
  ['POST', 'users/:id/active', ADMIN, ({ db, user, body, id }) => tx(db, () => {
    need(id !== user.id, 'You cannot switch off your own account');
    update(db, user, 'users', id, { active: body.active ? 1 : 0 }, saved(db, 'users', id, 'Staff login'));
    run(db, 'DELETE FROM sessions WHERE user_id=?', id); // signs that person out
  })],
];

function staff({ name, email, role }) {
  const row = { name: String(name ?? '').trim().slice(0, 120), email: String(email ?? '').trim(), role };
  need(row.name && isEmail(row.email), 'Name and a valid email are required');
  need(ANY.includes(role), 'Choose a role');
  return row;
}

// The records with no rules of their own.
for (const [table, roles, what] of [['suppliers', STORE, 'Supplier'], ['tasks', SALES, 'Task'], ['deals', SALES, 'Opportunity']]) {
  routes.push(['POST', table, roles, ({ db, body }) => ({ id: insert(db, table, record(table, body)) })]);
  routes.push(['PATCH', `${table}/:id`, roles, ({ db, user, body, id }) => tx(db, () => {
    const was = saved(db, table, id, what);
    update(db, user, table, id, record(table, body, was), was);
  })]);
}
