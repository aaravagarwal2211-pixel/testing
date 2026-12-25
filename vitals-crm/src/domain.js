import { all, get, run, insert, tx, DEFAULTS } from './db.js';

export class UserError extends Error {}
const need = (cond, msg) => { if (!cond) throw new UserError(msg); };
const posInt = (v, what) => { const n = Number(v); need(Number.isSafeInteger(n) && n > 0, `${what} must be a whole number above 0`); return n; };
export const isDate = s => /^\d{4}-\d{2}-\d{2}$/.test(s ?? '') && !Number.isNaN(Date.parse(s)) && new Date(s).toISOString().startsWith(s);

/** Calendar date in the UAE (UTC+4), optionally shifted by whole days. */
export const today = (plusDays = 0) => new Date(Date.now() + 4 * 3600e3 + plusDays * 864e5).toISOString().slice(0, 10);

export const settings = db => ({ ...DEFAULTS, ...Object.fromEntries(all(db, 'SELECT key,value FROM settings').map(r => [r.key, r.value])) });

// ---------- stock ----------
const RESERVED = `COALESCE((SELECT SUM(a.qty) FROM allocations a JOIN order_items i ON i.id=a.item_id JOIN orders o ON o.id=i.order_id
  WHERE a.batch_id=b.id AND o.status IN('reserved','dispatched')),0)`;

export const batchesFor = (db, medicineId) =>
  all(db, `SELECT b.*, ${RESERVED} reserved FROM batches b WHERE medicine_id=? ORDER BY expiry, id`, medicineId);

/** Every medicine with on_hand, reserved, expired and available units. */
export function stock(db, q = '') {
  const like = `%${q}%`;
  return all(db, `SELECT m.*,
      COALESCE(SUM(s.qty),0) on_hand,
      COALESCE(SUM(s.reserved),0) reserved,
      COALESCE(SUM(CASE WHEN s.expiry<=?1 THEN s.qty ELSE 0 END),0) expired,
      COALESCE(SUM(CASE WHEN s.expiry>?1 AND s.recalled_at IS NULL THEN s.qty-s.reserved ELSE 0 END),0) available,
      COALESCE(SUM(CASE WHEN s.recalled_at IS NOT NULL THEN s.qty ELSE 0 END),0) recalled,
      MIN(CASE WHEN s.qty>0 AND s.expiry>?1 AND s.recalled_at IS NULL THEN s.expiry END) next_expiry
    FROM medicines m LEFT JOIN (SELECT b.*, ${RESERVED} reserved FROM batches b) s ON s.medicine_id=m.id
    WHERE m.name LIKE ?2 OR m.composition LIKE ?2 GROUP BY m.id ORDER BY m.name`, today(), like);
}

function putBatch(db, { medicine_id, batch_no, expiry, qty, cost = 0 }, reason, userId) {
  const n = posInt(qty, 'Quantity');
  const code = String(batch_no ?? '').trim();
  need(code, 'Batch number is required');
  need(isDate(expiry), 'Expiry date is required');
  need(get(db, 'SELECT 1 FROM medicines WHERE id=?', medicine_id), 'Medicine not found');
  const old = get(db, 'SELECT * FROM batches WHERE medicine_id=? AND batch_no=?', medicine_id, code);
  need(!old || old.expiry === expiry, `Batch ${code} is already recorded with expiry ${old?.expiry}`);
  need(!old?.recalled_at, `Batch ${code} has been recalled and cannot take more stock`);
  const id = old ? old.id : insert(db, 'batches', { medicine_id, batch_no: code, expiry, qty: 0, cost: Math.max(0, Math.round(cost) || 0) });
  run(db, 'UPDATE batches SET qty=qty+? WHERE id=?', n, id);
  insert(db, 'movements', { batch_id: id, delta: n, reason, user_id: userId ?? null });
  return id;
}

export const addStock = (db, data, userId) => tx(db, () => putBatch(db, data, 'Stock added', userId));

export const adjustStock = (db, batchId, delta, reason, userId) => tx(db, () => {
  const d = Number(delta);
  need(Number.isSafeInteger(d) && d !== 0, 'Change must be a whole number, not 0');
  need(String(reason ?? '').trim(), 'Say why the stock is being changed');
  const b = get(db, `SELECT b.*, ${RESERVED} reserved FROM batches b WHERE id=?`, batchId);
  need(b, 'Batch not found');
  need(b.qty + d >= b.reserved, `Only ${b.qty - b.reserved} units can be removed; the rest are reserved for orders`);
  run(db, 'UPDATE batches SET qty=qty+? WHERE id=?', d, batchId);
  insert(db, 'movements', { batch_id: batchId, delta: d, reason: String(reason).trim(), user_id: userId ?? null });
});

// ---------- batch recall ----------
/** The batch, its medicine, and every order line that drew on it (cancelled orders never received it). */
export function traceBatch(db, batchId) {
  const batch = get(db, `SELECT b.*, m.name medicine FROM batches b JOIN medicines m ON m.id=b.medicine_id WHERE b.id=?`, batchId);
  need(batch, 'Batch not found');
  const buyers = all(db, `SELECT o.id order_id, o.status, COALESCE(o.delivered_at,o.created_at) at, c.id customer_id, c.name customer, c.phone,
      SUM(a.qty) qty FROM allocations a JOIN order_items i ON i.id=a.item_id JOIN orders o ON o.id=i.order_id JOIN customers c ON c.id=o.customer_id
    WHERE a.batch_id=? AND o.status<>'cancelled' GROUP BY o.id ORDER BY o.id DESC`, batchId);
  return { batch, buyers };
}

const recallNotice = b => `Urgent recall from Vitals Drug Store: ${b.medicine}, batch ${b.batch_no}. Please stop selling or using it and contact us to return it.`;
const recallTask = b => `Recall: confirm return of ${b.medicine} batch ${b.batch_no}`;
const note = (db, batchId, reason, userId) => insert(db, 'movements', { batch_id: batchId, delta: 0, reason, user_id: userId ?? null });

/** Stops the batch being sold, and queues a notice and a follow-up for every customer it was sent to. */
export const recallBatch = (db, batchId, reason, userId) => tx(db, () => {
  const { batch, buyers } = traceBatch(db, batchId);
  const why = String(reason ?? '').trim();
  need(why, 'Say why the batch is being recalled');
  need(!batch.recalled_at, 'This batch is already recalled');
  run(db, "UPDATE batches SET recalled_at=datetime('now'), recall_reason=? WHERE id=?", why, batchId);
  note(db, batchId, `Recalled: ${why}`, userId);
  const sent = new Set(buyers.filter(x => x.status !== 'reserved').map(x => x.customer_id));
  for (const id of sent) {
    queueMessage(db, id, 'Recall', recallNotice(batch));
    insert(db, 'tasks', { customer_id: id, rep_id: get(db, 'SELECT rep_id FROM customers WHERE id=?', id).rep_id, title: recallTask(batch), due: today() });
  }
  return { notified: sent.size };
});

/** For a recall entered by mistake: the batch can be sold again, and unsent notices are withdrawn. */
export const cancelRecall = (db, batchId, userId) => tx(db, () => {
  const { batch } = traceBatch(db, batchId);
  need(batch.recalled_at, 'This batch is not recalled');
  run(db, 'UPDATE batches SET recalled_at=NULL, recall_reason=NULL WHERE id=?', batchId);
  note(db, batchId, 'Recall cancelled', userId);
  run(db, "UPDATE messages SET status='withdrawn' WHERE status='queued' AND body=?", recallNotice(batch));
  run(db, 'UPDATE tasks SET done=1 WHERE title=?', recallTask(batch));
});

// ---------- incoming shipments ----------
export const createShipment = (db, { supplier_id, expected, tracking, items }) => tx(db, () => {
  need(get(db, 'SELECT 1 FROM suppliers WHERE id=?', supplier_id), 'Choose a supplier');
  need(Array.isArray(items) && items.length, 'Add at least one medicine');
  const id = insert(db, 'shipments', { supplier_id, expected: expected || null, tracking: tracking || null });
  for (const it of items) {
    need(get(db, 'SELECT 1 FROM medicines WHERE id=?', it.medicine_id), 'Medicine not found');
    insert(db, 'shipment_items', {
      shipment_id: id, medicine_id: it.medicine_id, qty: posInt(it.qty, 'Quantity'),
      cost: Math.max(0, Math.round(it.cost) || 0), batch_no: it.batch_no || null, expiry: it.expiry || null,
    });
  }
  return id;
});

export const setShipmentStatus = (db, id, status, received = [], userId) => tx(db, () => {
  const s = get(db, 'SELECT * FROM shipments WHERE id=?', id);
  need(s, 'Shipment not found');
  const allowed = { ordered: ['shipped', 'received', 'cancelled'], shipped: ['received', 'cancelled'] };
  need(allowed[s.status]?.includes(status), `A ${s.status} shipment cannot be marked ${status}`);
  if (status === 'received') {
    for (const item of all(db, 'SELECT * FROM shipment_items WHERE shipment_id=?', id)) {
      const extra = received.find(r => Number(r.id) === item.id) ?? {};
      const batch_no = extra.batch_no || item.batch_no, expiry = extra.expiry || item.expiry;
      putBatch(db, { ...item, batch_no, expiry }, `Shipment #${id} received`, userId);
      run(db, 'UPDATE shipment_items SET batch_no=?, expiry=? WHERE id=?', batch_no, expiry, item.id);
    }
    run(db, "UPDATE shipments SET received_at=datetime('now') WHERE id=?", id);
  }
  run(db, 'UPDATE shipments SET status=? WHERE id=?', status, id);
});

// ---------- loyalty ----------
export const balance = (db, customerId) =>
  get(db, 'SELECT COALESCE(SUM(remaining),0) n FROM points WHERE customer_id=? AND expires>?', customerId, today()).n;

export const yearSpend = (db, customerId) =>
  get(db, `SELECT COALESCE(SUM(subtotal-discount),0) n FROM orders WHERE customer_id=? AND status='delivered' AND delivered_at>datetime('now','-365 days')`, customerId).n;

export function tier(db, customerId, s = settings(db)) {
  const aed = yearSpend(db, customerId) / 100;
  if (aed >= s.gold_aed) return { name: 'Gold', mult: s.gold_mult };
  if (aed >= s.silver_aed) return { name: 'Silver', mult: s.silver_mult };
  return { name: 'Standard', mult: 1 };
}

function earn(db, customerId, pts, reason, orderId, s) {
  if (pts > 0) insert(db, 'points', { customer_id: customerId, delta: pts, remaining: pts, reason, order_id: orderId, expires: today(s.expiry_days) });
}

export function segment(db, customerId) {
  const last = get(db, `SELECT MAX(delivered_at) d FROM orders WHERE customer_id=? AND status='delivered'`, customerId).d;
  if (!last) return 'No orders yet';
  const days = (Date.now() - Date.parse(last.replace(' ', 'T') + 'Z')) / 864e5;
  return days <= 60 ? 'Active' : days <= 180 ? 'At risk' : 'Lapsed';
}

export const queueMessage = (db, customer_id, kind, body) => insert(db, 'messages', { customer_id, kind, body });

// ---------- customers ----------
export function normalizePhone(p) {
  if (!p) return null;
  let d = String(p).replace(/[^\d+]/g, '');
  if (d.startsWith('00')) d = '+' + d.slice(2);
  if (/^0\d{8,9}$/.test(d)) d = '+971' + d.slice(1);
  if (/^971\d+$/.test(d)) d = '+' + d;
  return d || null;
}

export const createCustomer = (db, data) => tx(db, () => {
  need(String(data.name ?? '').trim(), 'Name is required');
  const phone = normalizePhone(data.phone);
  need(!phone || !get(db, 'SELECT 1 FROM customers WHERE phone=?', phone), 'A customer with this phone number already exists');
  const id = insert(db, 'customers', { ...data, name: String(data.name).trim(), phone });
  queueMessage(db, id, 'Welcome', 'Welcome to Vitals Drug Store. You earn loyalty points on bulk orders.');
  insert(db, 'tasks', { customer_id: id, rep_id: data.rep_id ?? null, title: 'First follow-up with new customer', due: today(2) });
  return id;
});

// ---------- licences ----------
/** A licence is good through its expiry date. A customer with no date on file is flagged on screen, not blocked. */
function needLicence(db, customerId) {
  const c = get(db, 'SELECT name, licence_expiry FROM customers WHERE id=?', customerId);
  need(!c.licence_expiry || c.licence_expiry >= today(), `${c.name}'s licence expired on ${c.licence_expiry}. Update it before selling to them`);
}

// ---------- credit and payments ----------
/** Everything a customer has ordered and not yet paid for, in fils. */
export const owing = (db, customerId) =>
  get(db, "SELECT COALESCE(SUM(total-paid),0) n FROM orders WHERE customer_id=? AND status<>'cancelled'", customerId).n;
const paymentDays = (db, customerId, s) => get(db, 'SELECT payment_days FROM customers WHERE id=?', customerId).payment_days ?? s.payment_days;

/** Delivered orders still unpaid after their due date. Orders delivered before due dates were stored use the usual terms. */
export function overdue(db) {
  return all(db, `SELECT * FROM (SELECT o.id, o.customer_id, c.name customer, c.phone, o.total-o.paid owed,
      COALESCE(o.due_date, date(o.delivered_at,'+4 hours', '+' || CAST(COALESCE(c.payment_days,?) AS INTEGER) || ' days')) due
    FROM orders o JOIN customers c ON c.id=o.customer_id WHERE o.status='delivered' AND o.paid<o.total) WHERE due<? ORDER BY due`,
  settings(db).payment_days, today());
}

/** Called once the order is saved, so what is owed already includes it; a refusal rolls it back. */
function needCredit(db, customerId) {
  const c = get(db, 'SELECT name, credit_limit FROM customers WHERE id=?', customerId);
  if (c.credit_limit === null) return;
  const owes = owing(db, customerId);
  need(owes <= c.credit_limit, `This order would take ${c.name} to AED ${(owes / 100).toFixed(2)} unpaid. Their credit limit is AED ${(c.credit_limit / 100).toFixed(2)}`);
}

// ---------- quotations ----------
/** A price offer. It reserves no stock. */
export const createQuote = (db, { customer_id, items, rep_id }) => tx(db, () => {
  need(get(db, 'SELECT 1 FROM customers WHERE id=?', customer_id), 'Choose a customer');
  need(Array.isArray(items) && items.length, 'Add at least one medicine');
  const id = insert(db, 'quotes', { customer_id, rep_id: rep_id ?? null, valid_until: today(settings(db).quote_days) });
  for (const it of items) {
    const m = get(db, 'SELECT id, price FROM medicines WHERE id=?', it.medicine_id);
    need(m, 'Medicine not found');
    const price = it.price === undefined ? m.price : Math.round(Number(it.price));
    need(Number.isSafeInteger(price) && price >= 0, 'Price is not valid');
    insert(db, 'quote_items', { quote_id: id, medicine_id: m.id, qty: posInt(it.qty, 'Quantity'), price });
  }
  return id;
});

function openQuote(db, id) {
  const q = get(db, 'SELECT * FROM quotes WHERE id=?', id);
  need(q, 'Quotation not found');
  need(q.status === 'open', `This quotation is already ${q.status}`);
  return q;
}

/** Turns an accepted quotation into an order at the quoted prices, with the usual stock, licence and credit checks. */
export const orderQuote = (db, id) => tx(db, () => {
  const q = openQuote(db, id);
  need(q.valid_until >= today(), `This quotation ran out on ${q.valid_until}. Make a new one`);
  const items = all(db, 'SELECT medicine_id, qty, price FROM quote_items WHERE quote_id=?', id);
  const orderId = buildOrder(db, { customer_id: q.customer_id, rep_id: q.rep_id, items });
  run(db, "UPDATE quotes SET status='ordered', order_id=? WHERE id=?", orderId, id);
  return orderId;
});

export const cancelQuote = (db, id) => { openQuote(db, id); run(db, "UPDATE quotes SET status='cancelled' WHERE id=?", id); };

// ---------- reordering ----------
/** What to order now: enough for the delivery wait plus the cover period, on top of the warning level. */
export function reorderList(db) {
  const s = settings(db);
  const first = get(db, "SELECT MIN(delivered_at) d FROM orders WHERE status='delivered'").d;
  // Average over the days actually recorded, between 30 and 90, so a new system does not understate sales.
  const days = Math.min(90, Math.max(30, first ? Math.ceil((Date.now() - Date.parse(`${first.replace(' ', 'T')}Z`)) / 864e5) : 0));
  const by = sql => Object.fromEntries(all(db, sql).map(r => [r.medicine_id, r.n]));
  const sold = by(`SELECT i.medicine_id, SUM(i.qty) n FROM order_items i JOIN orders o ON o.id=i.order_id
    WHERE o.status='delivered' AND o.delivered_at>datetime('now','-90 days') GROUP BY i.medicine_id`);
  const coming = by(`SELECT i.medicine_id, SUM(i.qty) n FROM shipment_items i JOIN shipments p ON p.id=i.shipment_id
    WHERE p.status IN('ordered','shipped') GROUP BY i.medicine_id`);
  return stock(db).map(m => {
    const perDay = (sold[m.id] ?? 0) / days;
    const incoming = coming[m.id] ?? 0;
    const order = Math.ceil(perDay * (s.lead_days + s.cover_days)) + m.reorder_level - m.available - incoming;
    return { id: m.id, name: m.name, available: m.available, incoming, sold_30d: Math.round(perDay * 30),
      days_left: perDay ? Math.floor(Math.max(m.available, 0) / perDay) : null, order };
  }).filter(x => x.order > 0).sort((a, b) => (a.days_left ?? 1e9) - (b.days_left ?? 1e9));
}

// ---------- orders ----------
export const placeOrder = (db, order) => tx(db, () => buildOrder(db, order));

function buildOrder(db, { customer_id, items, redeem = 0, rep_id }) {
  const s = settings(db);
  need(get(db, 'SELECT 1 FROM customers WHERE id=?', customer_id), 'Choose a customer');
  needLicence(db, customer_id);
  need(Array.isArray(items) && items.length, 'Add at least one medicine');
  const orderId = insert(db, 'orders', { customer_id, rep_id: rep_id ?? null, subtotal: 0, discount: 0, vat: 0, total: 0 });
  let subtotal = 0;
  for (const it of items) {
    const m = get(db, 'SELECT * FROM medicines WHERE id=?', it.medicine_id);
    need(m, 'Medicine not found');
    const qty = posInt(it.qty, 'Quantity');
    const price = it.price === undefined || it.price === '' ? m.price : Math.round(Number(it.price));
    need(Number.isSafeInteger(price) && price >= 0, 'Price is not valid');
    const itemId = insert(db, 'order_items', { order_id: orderId, medicine_id: m.id, qty, price });
    let left = qty;
    for (const b of batchesFor(db, m.id)) { // earliest expiry first
      const take = b.expiry > today() && !b.recalled_at ? Math.min(left, b.qty - b.reserved) : 0;
      if (take > 0) { insert(db, 'allocations', { item_id: itemId, batch_id: b.id, qty: take }); left -= take; }
    }
    need(left === 0, `Not enough stock of ${m.name}: ${qty - left} available, ${qty} asked`);
    subtotal += qty * price;
  }

  const pts = Number(redeem || 0);
  need(Number.isSafeInteger(pts) && pts >= 0, 'Points must be a whole number');
  const lots = [];
  if (pts) {
    need(pts <= balance(db, customer_id), `Customer has only ${balance(db, customer_id)} points`);
    const max = Math.floor(subtotal * s.max_redeem_pct / 100 / s.point_value_fils);
    need(pts <= max, `This order can use at most ${max} points`);
    let left = pts; // oldest points are spent first
    for (const lot of all(db, 'SELECT * FROM points WHERE customer_id=? AND remaining>0 AND expires>? ORDER BY expires,id', customer_id, today())) {
      const take = Math.min(left, lot.remaining);
      if (!take) break;
      run(db, 'UPDATE points SET remaining=remaining-? WHERE id=?', take, lot.id);
      lots.push([lot.id, take]);
      left -= take;
    }
    insert(db, 'points', { customer_id, delta: -pts, reason: `Used on order #${orderId}`, order_id: orderId });
  }
  const discount = Math.round(pts * s.point_value_fils);
  const vat = Math.round((subtotal - discount) * s.vat_pct / 100);
  run(db, 'UPDATE orders SET subtotal=?, discount=?, vat=?, total=?, redeemed=?, redeemed_lots=? WHERE id=?',
    subtotal, discount, vat, subtotal - discount + vat, pts, JSON.stringify(lots), orderId);
  needCredit(db, customer_id);
  return orderId;
}

export const setOrderStatus = (db, id, status, userId) => tx(db, () => {
  const s = settings(db);
  const o = get(db, 'SELECT * FROM orders WHERE id=?', id);
  need(o, 'Order not found');
  const allowed = { reserved: ['dispatched', 'delivered', 'cancelled'], dispatched: ['delivered', 'cancelled'] };
  need(allowed[o.status]?.includes(status), `A ${o.status} order cannot be marked ${status}`);
  const allocs = all(db, `SELECT a.*, b.expiry, b.batch_no, b.recalled_at FROM allocations a JOIN order_items i ON i.id=a.item_id
    JOIN batches b ON b.id=a.batch_id WHERE i.order_id=?`, id);
  if (status !== 'cancelled') {
    needLicence(db, o.customer_id);
    const held = allocs.find(a => a.recalled_at);
    need(!held, `Batch ${held?.batch_no} has been recalled. Cancel this order and place it again`);
  }
  if (status !== 'cancelled' && o.status === 'reserved') {
    const bad = allocs.find(a => a.expiry <= today());
    need(!bad, `Batch ${bad?.batch_no} has expired. Cancel this order and place it again`);
  }
  run(db, 'UPDATE orders SET status=? WHERE id=?', status, id);

  if (status === 'cancelled') {
    for (const [lot, n] of JSON.parse(o.redeemed_lots)) run(db, 'UPDATE points SET remaining=remaining+? WHERE id=?', n, lot);
    if (o.redeemed) insert(db, 'points', { customer_id: o.customer_id, delta: o.redeemed, reason: `Returned, order #${id} cancelled`, order_id: id });
  }
  if (status !== 'delivered') return;

  for (const a of allocs) {
    run(db, 'UPDATE batches SET qty=qty-? WHERE id=?', a.qty, a.batch_id);
    insert(db, 'movements', { batch_id: a.batch_id, delta: -a.qty, reason: `Order #${id} delivered`, user_id: userId ?? null });
  }
  const net = (o.subtotal - o.discount) / 100;
  const mult = tier(db, o.customer_id, s).mult; // tier before this order counts
  const earned = net >= s.bulk_min_aed ? Math.floor(net / s.aed_per_point * mult) : 0;
  const first = !get(db, `SELECT 1 FROM orders WHERE customer_id=? AND status='delivered' AND id<>?`, o.customer_id, id);
  run(db, "UPDATE orders SET delivered_at=datetime('now'), earned=?, due_date=? WHERE id=?", earned, today(paymentDays(db, o.customer_id, s)), id);
  run(db, "UPDATE customers SET status='active' WHERE id=?", o.customer_id);
  earn(db, o.customer_id, earned, `Earned on order #${id}`, id, s);
  const c = get(db, 'SELECT * FROM customers WHERE id=?', o.customer_id);
  if (first && c.referred_by) earn(db, c.referred_by, s.referral_points, `Referral: ${c.name}`, id, s);
  if (earned) queueMessage(db, c.id, 'Reward', `Thank you. Order #${id} earned ${earned} points. Your balance is ${balance(db, c.id)} points.`);
  insert(db, 'tasks', { customer_id: c.id, rep_id: o.rep_id, title: `Ask about a repeat order (after #${id})`, due: today(14) });
});
