import { all, get, run, insert, tx, DEFAULTS } from './db.js';
import { batchKey } from '../public/barcode.js';
import { invoiceSums } from '../public/money.js';

export class UserError extends Error {}
export class NotFound extends UserError {}
const need = (cond, msg) => { if (!cond) throw new UserError(msg); };
const posInt = (v, what) => { const n = Number(v); need(Number.isSafeInteger(n) && n > 0, `${what} must be a whole number above 0`);
  need(n <= 1e7, `${what} is too large`); return n; };
/** AED as typed, to whole fils. */
export const toFils = aed => {
  const n = Number(aed);
  need(String(aed ?? '').trim() !== '' && Number.isFinite(n) && n >= 0 && n <= 1e8, 'An amount must be a number, 0 or more');
  return Math.round(n * 100);
};
const money = fils => `AED ${(fils / 100).toFixed(2)}`;
export const isDate = s => /^\d{4}-\d{2}-\d{2}$/.test(s ?? '') && !Number.isNaN(Date.parse(s)) && new Date(s).toISOString().startsWith(s);

/** Calendar date in the UAE (UTC+4), optionally shifted by whole days. */
export const today = (plusDays = 0) => new Date(Date.now() + 4 * 3600e3 + plusDays * 864e5).toISOString().slice(0, 10);

export const settings = db => ({ ...DEFAULTS, ...Object.fromEntries(all(db, 'SELECT key,value FROM settings').map(r => [r.key, r.value])) });

/** The supplier's own details, printed on invoices. */
const COMPANY = { name: 'Vitals Drug Store LLC', trn: '', address: '', phone: '', email: '', licence_no: '', bank: '' };
export const company = db => ({ ...COMPANY, ...Object.fromEntries(all(db, 'SELECT key,value FROM company').map(r => [r.key, r.value])) });

// ---------- stock ----------
const RESERVED = `COALESCE((SELECT SUM(a.qty) FROM allocations a JOIN order_items i ON i.id=a.item_id JOIN orders o ON o.id=i.order_id
  WHERE a.batch_id=b.id AND o.status IN('reserved','dispatched')),0)`;

export const batchesFor = (db, medicineId) =>
  all(db, `SELECT b.*, ${RESERVED} reserved FROM batches b WHERE medicine_id=? ORDER BY expiry, id`, medicineId);

/** Every medicine with on_hand, reserved, in_transit, expired, recalled and available units. All the words searched for must match. */
export function stock(db, q = '') {
  const words = String(q).split(/\s+/).filter(Boolean).slice(0, 10).map(w => `%${w.replace(/[\\%_]/g, '\\$&')}%`);
  return all(db, `WITH held AS (SELECT a.batch_id, SUM(a.qty) reserved, SUM(CASE WHEN o.status='dispatched' THEN a.qty ELSE 0 END) sent
      FROM orders o JOIN order_items i ON i.order_id=o.id JOIN allocations a ON a.item_id=i.id WHERE o.status IN('reserved','dispatched') GROUP BY a.batch_id),
    s AS (SELECT b.*, COALESCE(h.reserved,0) reserved, COALESCE(h.sent,0) sent FROM batches b LEFT JOIN held h ON h.batch_id=b.id)
    SELECT m.*,
      COALESCE(SUM(s.qty),0) on_hand,
      COALESCE(SUM(s.reserved),0) reserved,
      COALESCE(SUM(s.sent),0) in_transit,
      COALESCE(SUM(CASE WHEN s.expiry<=? THEN s.qty ELSE 0 END),0) expired,
      COALESCE(SUM(CASE WHEN s.expiry>? AND s.recalled_at IS NULL THEN s.qty-s.reserved ELSE 0 END),0) available,
      COALESCE(SUM(CASE WHEN s.recalled_at IS NOT NULL THEN s.qty ELSE 0 END),0) recalled,
      MIN(CASE WHEN s.qty>s.reserved AND s.expiry>? AND s.recalled_at IS NULL THEN s.expiry END) next_expiry
    FROM medicines m LEFT JOIN s ON s.medicine_id=m.id
    WHERE ${words.map(() => "(m.name || ' ' || m.composition || ' ' || COALESCE(m.strength,'')) LIKE ? ESCAPE '\\'").join(' AND ') || '1'} GROUP BY m.id ORDER BY m.name COLLATE NOCASE`,
  today(), today(), today(), ...words);
}

/** Every recorded spelling of a batch number for one medicine, the exact one first. */
const sameBatch = (db, medicineId, batchNo) =>
  all(db, 'SELECT * FROM batches WHERE medicine_id=? AND code_key=? ORDER BY batch_no<>?, id', medicineId, batchKey(batchNo), batchNo);

export function putBatch(db, { medicine_id, batch_no, expiry, qty, cost = 0 }, reason, userId) {
  const n = posInt(qty, 'Quantity');
  const code = String(batch_no ?? '').trim();
  need(code, 'Batch number is required');
  need(isDate(expiry), expiry ? `Expiry ${expiry} must be a real date written as YYYY-MM-DD` : 'Expiry date is required');
  need(get(db, 'SELECT 1 FROM medicines WHERE id=?', medicine_id), 'Medicine not found');
  need(batchKey(code), 'Batch number is required');
  const known = sameBatch(db, medicine_id, code), old = known[0];
  const recalled = known.find(b => b.recalled_at);
  need(!recalled, `Batch ${recalled?.batch_no} has been recalled and cannot take more stock`);
  need(!old || old.expiry === expiry, `Batch ${old?.batch_no} is already recorded with expiry ${old?.expiry}`);
  const paid = Math.max(0, Math.round(cost) || 0);
  const id = old ? old.id : insert(db, 'batches', { medicine_id, batch_no: code, code_key: batchKey(code), expiry, qty: 0, cost: paid });
  // Average cost. A blank cost teaches nothing, so the known one stays.
  if (old && paid) run(db, 'UPDATE batches SET cost=? WHERE id=?', old.cost ? Math.round((old.qty * old.cost + n * paid) / (old.qty + n)) : paid, id);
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

/** Sets a batch to what was counted on the shelf. Units out for delivery are not on the shelf, so they are allowed for. */
export const countBatch = (db, { medicine_id, batch_no, expiry, counted }, userId) => tx(db, () => {
  need(/^\d{1,8}$/.test(String(counted ?? '').trim()), 'The count must be a whole number, 0 or more');
  const n = Number(counted);
  const old = sameBatch(db, medicine_id, String(batch_no ?? '').trim())[0];
  if (!old) return putBatch(db, { medicine_id, batch_no, expiry, qty: n }, 'Counted', userId);
  need(!expiry || old.expiry === expiry, `Batch ${old.batch_no} is recorded with expiry ${old.expiry}. Check the box`);
  const { waiting, out } = get(db, `SELECT COALESCE(SUM(CASE WHEN o.status='reserved' THEN a.qty END),0) waiting, COALESCE(SUM(CASE WHEN o.status='dispatched' THEN a.qty END),0) out
    FROM allocations a JOIN order_items i ON i.id=a.item_id JOIN orders o ON o.id=i.order_id WHERE a.batch_id=?`, old.id);
  need(n >= waiting, `${waiting} units of this batch are reserved for orders, but only ${n} were counted. Count again, or cancel an order first`);
  const delta = n + out - old.qty;
  run(db, 'UPDATE batches SET qty=qty+? WHERE id=?', delta, old.id);
  insert(db, 'movements', { batch_id: old.id, delta, reason: `Counted ${n}${out ? `, with ${out} out for delivery` : ''}`, user_id: userId ?? null });
  return old.id;
});

// ---------- batch recall ----------
/** The batch, its medicine, and every order line that drew on it (cancelled orders never received it). */
export function traceBatch(db, batchId) {
  const batch = get(db, `SELECT b.*, m.name medicine FROM batches b JOIN medicines m ON m.id=b.medicine_id WHERE b.id=?`, batchId);
  need(batch, 'Batch not found');
  const buyers = all(db, `SELECT o.id order_id, o.status, COALESCE(o.delivered_at,o.created_at) at, c.id customer_id, c.name customer, c.phone,
      SUM(a.qty) qty, COALESCE((SELECT SUM(r.qty) FROM credit_note_items r JOIN order_items x ON x.id=r.item_id WHERE x.order_id=o.id AND r.batch_id=a.batch_id),0) returned
    FROM allocations a JOIN order_items i ON i.id=a.item_id JOIN orders o ON o.id=i.order_id JOIN customers c ON c.id=o.customer_id
    WHERE a.batch_id=? AND o.status<>'cancelled' GROUP BY o.id ORDER BY o.id DESC`, batchId);
  return { batch, buyers };
}

const recallNotice = b => `Urgent recall from Vitals Drug Store: ${b.medicine}, batch ${b.batch_no}. Please stop selling or using it and contact us to return it.`;
const recallOver = b => `Correction from Vitals Drug Store: the recall of ${b.medicine}, batch ${b.batch_no}, has been cancelled. The batch can be used and sold.`;
const recallTask = b => `Recall: confirm return of ${b.medicine} batch ${b.batch_no}`;
const note = (db, batchId, reason, userId) => insert(db, 'movements', { batch_id: batchId, delta: 0, reason, user_id: userId ?? null });

/** Stops the batch being sold, under every spelling, and queues a notice and a follow-up for every customer who still has some. */
export const recallBatch = (db, batchId, reason, userId) => tx(db, () => {
  const { batch } = traceBatch(db, batchId);
  const why = String(reason ?? '').trim();
  need(why, 'Say why the batch is being recalled');
  need(!batch.recalled_at, 'This batch is already recalled');
  const told = new Set();
  for (const { id: twin } of sameBatch(db, batch.medicine_id, batch.batch_no).filter(b => !b.recalled_at)) {
    const { batch: b, buyers } = traceBatch(db, twin);
    run(db, "UPDATE batches SET recalled_at=datetime('now'), recall_reason=? WHERE id=?", why, twin);
    note(db, twin, `Recalled: ${why}`, userId);
    for (const id of new Set(buyers.filter(x => x.status !== 'reserved' && x.qty > x.returned).map(x => x.customer_id))) {
      told.add(id);
      insert(db, 'messages', { customer_id: id, kind: 'Recall', body: recallNotice(b), batch_id: twin });
      insert(db, 'tasks', { customer_id: id, rep_id: get(db, 'SELECT rep_id FROM customers WHERE id=?', id).rep_id, title: recallTask(b), due: today(), batch_id: twin });
    }
  }
  return { notified: told.size };
});

/** For a recall entered by mistake: the batch can be sold again, unsent notices are withdrawn, and sent ones are corrected. */
export const cancelRecall = (db, batchId, userId) => tx(db, () => {
  const { batch } = traceBatch(db, batchId);
  need(batch.recalled_at, 'This batch is not recalled');
  run(db, 'UPDATE batches SET recalled_at=NULL, recall_reason=NULL WHERE id=?', batchId);
  note(db, batchId, 'Recall cancelled', userId);
  const mine = "kind='Recall' AND (batch_id=? OR (batch_id IS NULL AND body=?))"; // older notices were stored without the batch
  const sent = all(db, `SELECT DISTINCT customer_id FROM messages WHERE status='sent' AND body<>? AND ${mine}`, recallOver(batch), batchId, recallNotice(batch));
  run(db, `UPDATE messages SET status='withdrawn' WHERE status='queued' AND ${mine}`, batchId, recallNotice(batch));
  for (const { customer_id } of sent) insert(db, 'messages', { customer_id, kind: 'Recall', body: recallOver(batch), batch_id: batchId });
  run(db, 'UPDATE tasks SET done=1 WHERE batch_id=? OR (batch_id IS NULL AND title=?)', batchId, recallTask(batch));
});

// ---------- incoming shipments ----------
export const createShipment = (db, { supplier_id, expected, tracking, items }) => tx(db, () => {
  need(get(db, 'SELECT 1 FROM suppliers WHERE id=?', supplier_id), 'Choose a supplier');
  need(Array.isArray(items) && items.length, 'Add at least one medicine');
  need(!expected || isDate(expected), 'Expected date is not valid');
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

/** `received` says what really arrived: one entry per batch, as many as needed for a line, and quantity 0 for a line that did not come. */
export const setShipmentStatus = (db, id, status, received = [], userId) => tx(db, () => {
  const s = get(db, 'SELECT * FROM shipments WHERE id=?', id);
  need(s, 'Shipment not found');
  const allowed = { ordered: ['shipped', 'received', 'cancelled'], shipped: ['received', 'cancelled'] };
  need(allowed[s.status]?.includes(status), `A ${s.status} shipment cannot be marked ${status}`);
  if (status === 'received') {
    for (const { medicine, ...item } of all(db, 'SELECT i.*, m.name medicine FROM shipment_items i JOIN medicines m ON m.id=i.medicine_id WHERE shipment_id=?', id)) {
      const lots = received.filter(r => Number(r.id) === item.id);
      if (!lots.length) lots.push({});
      let got = 0;
      for (const lot of lots) {
        const qty = lot.qty ?? item.qty;
        if (String(qty).trim() !== '' && Number(qty) === 0) continue;
        const batch_no = lot.batch_no || item.batch_no, expiry = lot.expiry || item.expiry;
        need(!isDate(expiry) || expiry > today(), `${medicine}: batch ${batch_no} has already expired. Do not take it into stock: enter 0 units and send it back`);
        try { putBatch(db, { ...item, qty, batch_no, expiry }, `Shipment #${id} received`, userId); }
        catch (e) { throw e instanceof UserError ? new UserError(`${medicine}: ${e.message}`) : e; }
        got += Number(qty);
        run(db, 'UPDATE shipment_items SET batch_no=?, expiry=? WHERE id=?', batch_no, expiry, item.id);
      }
      run(db, 'UPDATE shipment_items SET received_qty=? WHERE id=?', got, item.id);
    }
    run(db, "UPDATE shipments SET received_at=datetime('now') WHERE id=?", id);
  }
  run(db, 'UPDATE shipments SET status=? WHERE id=?', status, id);
});

// ---------- loyalty ----------
export const balance = (db, customerId) =>
  get(db, 'SELECT COALESCE(SUM(remaining),0) n FROM points WHERE customer_id=? AND expires>?', customerId, today()).n;

export const yearSpend = (db, customerId) =>
  get(db, `SELECT COALESCE(SUM(subtotal-discount-credited_net),0) n FROM orders WHERE customer_id=? AND status='delivered' AND delivered_at>datetime('now','-365 days')`, customerId).n;

const tierFor = (spend, s) => spend / 100 >= s.gold_aed ? { name: 'Gold', mult: s.gold_mult }
  : spend / 100 >= s.silver_aed ? { name: 'Silver', mult: s.silver_mult } : { name: 'Standard', mult: 1 };
export const tier = (db, customerId, s = settings(db)) => tierFor(yearSpend(db, customerId), s);

function earn(db, customerId, pts, reason, orderId, s) {
  if (pts > 0) insert(db, 'points', { customer_id: customerId, delta: pts, remaining: pts, reason, order_id: orderId, expires: today(s.expiry_days) });
}

export function segmentFor(last) {
  if (!last) return 'No orders yet';
  const days = (Date.now() - Date.parse(`${last.replace(' ', 'T')}Z`)) / 864e5;
  return days <= 60 ? 'Active' : days <= 180 ? 'At risk' : 'Lapsed';
}

/** Customers with what staff need beside them: segment, tier, points, what they owe. One customer if an id is given. */
export function customers(db, id = null) {
  const s = settings(db);
  return all(db, `SELECT c.*, u.name rep, COALESCE(o.orders,0) orders, COALESCE(o.owing,0) owing, COALESCE(p.points,0) points, o.last_delivery, COALESCE(o.year_spend,0) year_spend
    FROM customers c LEFT JOIN users u ON u.id=c.rep_id
    LEFT JOIN (SELECT customer_id, SUM(status<>'cancelled') orders, MAX(CASE WHEN status='delivered' THEN delivered_at END) last_delivery,
        SUM(CASE WHEN status<>'cancelled' THEN MAX(total-credited-paid,0) ELSE 0 END) owing,
        SUM(CASE WHEN status='delivered' AND delivered_at>datetime('now','-365 days') THEN subtotal-discount-credited_net ELSE 0 END) year_spend
      FROM orders WHERE ?1 IS NULL OR customer_id=?1 GROUP BY customer_id) o ON o.customer_id=c.id
    LEFT JOIN (SELECT customer_id, SUM(remaining) points FROM points WHERE expires>?2 AND (?1 IS NULL OR customer_id=?1) GROUP BY customer_id) p ON p.customer_id=c.id
    WHERE ?1 IS NULL OR c.id=?1 ORDER BY c.name COLLATE NOCASE`, id, today())
    .map(({ last_delivery, year_spend, ...c }) => ({ ...c, segment: segmentFor(last_delivery), tier: tierFor(year_spend, s).name }));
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

/** `imported` customers already know us, so they get no welcome message or first follow-up. */
export const createCustomer = (db, data, imported) => tx(db, () => addCustomer(db, data, imported));
export function addCustomer(db, data, imported = false) {
  need(String(data.name ?? '').trim(), 'Name is required');
  const phone = normalizePhone(data.phone);
  need(!phone || !get(db, 'SELECT 1 FROM customers WHERE phone=?', phone), 'A customer with this phone number already exists');
  const id = insert(db, 'customers', { ...data, name: String(data.name).trim(), phone });
  if (imported) return id;
  queueMessage(db, id, 'Welcome', 'Welcome to Vitals Drug Store. You earn loyalty points on bulk orders.');
  insert(db, 'tasks', { customer_id: id, rep_id: data.rep_id ?? null, title: 'First follow-up with new customer', due: today(2) });
  return id;
}

// ---------- licences ----------
/** A licence is good through its expiry date. A customer with no date on file is flagged on screen, not blocked. */
function needLicence(db, customerId) {
  const c = get(db, 'SELECT name, licence_expiry FROM customers WHERE id=?', customerId);
  need(!c.licence_expiry || c.licence_expiry >= today(), `${c.name}'s licence expired on ${c.licence_expiry}. Update it before selling to them`);
}

// ---------- credit and payments ----------
/** Everything a customer has ordered and not yet paid for, in fils. */
export const owing = (db, customerId) =>
  get(db, "SELECT COALESCE(SUM(MAX(total-credited-paid,0)),0) n FROM orders WHERE customer_id=? AND status<>'cancelled'", customerId).n;
const paymentDays = (db, customerId, s) => get(db, 'SELECT payment_days FROM customers WHERE id=?', customerId).payment_days ?? s.payment_days;

/** Delivered orders still unpaid after their due date. Orders delivered before due dates were stored use the usual terms. */
export function overdue(db) {
  return all(db, `SELECT * FROM (SELECT o.id, o.customer_id, c.name customer, c.phone, o.total-o.credited-o.paid owed,
      COALESCE(o.due_date, date(o.delivered_at,'+4 hours', '+' || CAST(COALESCE(c.payment_days,?) AS INTEGER) || ' days')) due
    FROM orders o JOIN customers c ON c.id=o.customer_id WHERE o.status='delivered' AND o.paid<o.total-o.credited) WHERE due<? ORDER BY due`,
  settings(db).payment_days, today());
}

/** Money held that belongs to the customer: paid on a cancelled order, or for goods since returned. */
export const refundsDue = (db, orderId = null) => all(db, `SELECT * FROM (SELECT o.id, o.customer_id, c.name customer, c.phone,
    o.paid-(CASE WHEN o.status='cancelled' THEN 0 ELSE o.total-o.credited END) due
  FROM orders o JOIN customers c ON c.id=o.customer_id WHERE o.paid>0 AND (?1 IS NULL OR o.id=?1)) WHERE due>0 ORDER BY id`, orderId);

export const METHODS = ['bank', 'cash', 'cheque', 'card', 'other'];
/** Money in, money back, or putting right an amount typed wrongly. `amount` is in fils and above 0. */
export const recordPayment = (db, orderId, { amount, kind = 'payment', method, reference, paid_on }, userId) => tx(db, () => {
  const o = get(db, 'SELECT * FROM orders WHERE id=?', orderId);
  need(o, 'Order not found');
  need(['payment', 'refund', 'correction'].includes(kind), 'Not a kind of payment');
  need(METHODS.includes(method), 'Choose how it was paid');
  const on = paid_on || today();
  need(isDate(on), 'Payment date is not valid');
  need(on <= today(), 'The payment date is in the future');
  need(kind !== 'payment' || o.status !== 'cancelled', 'This order is cancelled');
  const most = kind === 'payment' ? o.total - o.credited - o.paid : kind === 'correction' ? o.paid : refundsDue(db, orderId)[0]?.due ?? 0;
  need(kind !== 'refund' || most > 0, 'No refund is due on this order');
  need(most > 0, kind === 'payment' ? 'This order is already paid' : 'Nothing has been paid on this order');
  need(Number.isSafeInteger(amount) && amount > 0 && amount <= most, `Enter an amount up to ${money(most)}`);
  const signed = kind === 'payment' ? amount : -amount;
  run(db, 'UPDATE orders SET paid=paid+? WHERE id=?', signed, orderId);
  return insert(db, 'payments', { order_id: orderId, amount: signed, kind, method, reference: String(reference ?? '').trim().slice(0, 200) || null, paid_on: on, user_id: userId ?? null });
});

/** Called once the order is saved, so what is owed already includes it; a refusal rolls it back. */
function needCredit(db, customerId) {
  const c = get(db, 'SELECT name, credit_limit FROM customers WHERE id=?', customerId);
  if (c.credit_limit === null) return;
  const owes = owing(db, customerId);
  need(owes <= c.credit_limit, `This order would take ${c.name} to ${money(owes)} unpaid. Their credit limit is ${money(c.credit_limit)}`);
}

// ---------- quotations ----------
/** The named price, or the list price, which must have been filled in. */
function linePrice(m, asked) {
  const price = asked === undefined || asked === '' ? m.price : Math.round(Number(asked));
  need(Number.isSafeInteger(price) && price >= 0 && price <= 1e9, 'Price is not valid');
  need(asked !== undefined && asked !== '' || price > 0, `${m.name} has no price yet. Set one under Stock first`);
  need(!m.archived, `${m.name} is no longer sold`);
  return price;
}

/** A price offer. It reserves no stock. */
export const createQuote = (db, { customer_id, items, rep_id }) => tx(db, () => {
  need(get(db, 'SELECT 1 FROM customers WHERE id=?', customer_id), 'Choose a customer');
  need(Array.isArray(items) && items.length, 'Add at least one medicine');
  const id = insert(db, 'quotes', { customer_id, rep_id: rep_id ?? null, valid_until: today(settings(db).quote_days) });
  for (const it of items) {
    const m = get(db, 'SELECT * FROM medicines WHERE id=?', it.medicine_id);
    need(m, 'Medicine not found');
    insert(db, 'quote_items', { quote_id: id, medicine_id: m.id, qty: posInt(it.qty, 'Quantity'), price: linePrice(m, it.price) });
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
  const sold = by(`SELECT i.medicine_id, SUM(i.qty-COALESCE((SELECT SUM(qty) FROM credit_note_items r WHERE r.item_id=i.id),0)) n FROM order_items i JOIN orders o ON o.id=i.order_id
    WHERE o.status='delivered' AND o.delivered_at>datetime('now','-90 days') GROUP BY i.medicine_id`);
  const coming = by(`SELECT i.medicine_id, SUM(i.qty) n FROM shipment_items i JOIN shipments p ON p.id=i.shipment_id
    WHERE p.status IN('ordered','shipped') GROUP BY i.medicine_id`);
  return stock(db).filter(m => !m.archived).map(m => {
    const perDay = (sold[m.id] ?? 0) / days;
    const incoming = coming[m.id] ?? 0;
    const order = Math.ceil(perDay * (s.lead_days + s.cover_days)) + m.reorder_level - m.available - incoming;
    return { id: m.id, name: m.name, available: m.available, incoming, sold_30d: Math.round(perDay * 30),
      days_left: perDay ? Math.floor(Math.max(m.available, 0) / perDay) : null, order };
  }).filter(x => x.order > 0).sort((a, b) => (a.days_left ?? 1e9) - (b.days_left ?? 1e9));
}

// ---------- orders ----------
export const placeOrder = (db, order) => tx(db, () => buildOrder(db, order));

/** Holds units for an order line, earliest expiry first. Expired and recalled batches are passed over. */
function allocate(db, itemId, m, qty) {
  let left = qty;
  for (const b of batchesFor(db, m.id)) {
    const take = b.expiry > today() && !b.recalled_at ? Math.min(left, b.qty - b.reserved) : 0;
    if (take > 0) { insert(db, 'allocations', { item_id: itemId, batch_id: b.id, qty: take }); left -= take; }
  }
  need(left === 0, `Not enough stock of ${m.name}: ${qty - left} available, ${qty} asked`);
}

/** Lets a waiting order take other batches, for when one of its own was recalled or has expired. */
export const reallocate = (db, orderId) => tx(db, () => {
  const o = get(db, 'SELECT status FROM orders WHERE id=?', orderId);
  need(o, 'Order not found');
  need(o.status === 'reserved', 'Only an order still in the warehouse can take other batches');
  run(db, 'DELETE FROM allocations WHERE item_id IN(SELECT id FROM order_items WHERE order_id=?)', orderId);
  for (const i of all(db, 'SELECT i.id item, i.qty, m.id, m.name FROM order_items i JOIN medicines m ON m.id=i.medicine_id WHERE order_id=? ORDER BY i.id', orderId)) allocate(db, i.item, i, i.qty);
});

function buildOrder(db, { customer_id, items, redeem = 0, rep_id }) {
  const s = settings(db);
  need(get(db, 'SELECT 1 FROM customers WHERE id=?', customer_id), 'Choose a customer');
  needLicence(db, customer_id);
  need(Array.isArray(items) && items.length, 'Add at least one medicine');
  const orderId = insert(db, 'orders', { customer_id, rep_id: rep_id ?? null, subtotal: 0, discount: 0, vat: 0, total: 0 });
  const lines = [];
  for (const it of items) {
    const m = get(db, 'SELECT * FROM medicines WHERE id=?', it.medicine_id);
    need(m, 'Medicine not found');
    const qty = posInt(it.qty, 'Quantity');
    const price = linePrice(m, it.price);
    const id = insert(db, 'order_items', { order_id: orderId, medicine_id: m.id, qty, price, vat_pct: m.vat_pct ?? s.vat_pct });
    allocate(db, id, m, qty);
    lines.push({ id, amount: qty * price, vat_pct: m.vat_pct ?? s.vat_pct });
  }
  const subtotal = lines.reduce((n, l) => n + l.amount, 0);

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
  const sums = invoiceSums(lines, discount);
  sums.lines.forEach((l, n) => run(db, 'UPDATE order_items SET discount=?, vat=? WHERE id=?', l.discount, l.vat, lines[n].id));
  run(db, 'UPDATE orders SET subtotal=?, discount=?, vat=?, total=?, redeemed=?, redeemed_lots=? WHERE id=?',
    subtotal, discount, sums.vat, sums.total, pts, JSON.stringify(lots), orderId);
  needCredit(db, customer_id);
  return orderId;
}

export const setOrderStatus = (db, id, status, userId) => tx(db, () => {
  const s = settings(db);
  const o = get(db, 'SELECT * FROM orders WHERE id=?', id);
  need(o, 'Order not found');
  const allowed = { reserved: ['dispatched', 'delivered', 'cancelled'], dispatched: ['delivered', 'cancelled', 'reserved'] };
  need(allowed[o.status]?.includes(status), `A ${o.status} order cannot be marked ${status}`);
  const allocs = all(db, `SELECT a.*, b.expiry, b.batch_no, b.recalled_at FROM allocations a JOIN order_items i ON i.id=a.item_id
    JOIN batches b ON b.id=a.batch_id WHERE i.order_id=?`, id);
  if (['dispatched', 'delivered'].includes(status)) {
    needLicence(db, o.customer_id);
    const held = allocs.find(a => a.recalled_at);
    const bad = held ?? allocs.find(a => a.expiry <= today());
    need(!bad, `Batch ${bad?.batch_no} ${held ? 'has been recalled' : 'has expired'}. ${o.status === 'reserved' ? 'Pick other batches for this order' : 'Bring this order back to the warehouse and pick other batches'}`);
  }
  run(db, 'UPDATE orders SET status=? WHERE id=?', status, id);
  // The invoice is dated when the goods leave, not when the order was taken.
  if (status === 'reserved') run(db, 'UPDATE orders SET invoiced_at=NULL WHERE id=?', id);
  if (['dispatched', 'delivered'].includes(status)) run(db, "UPDATE orders SET invoiced_at=COALESCE(invoiced_at,datetime('now')) WHERE id=?", id);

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
  if (first && c.referred_by && c.referred_by !== c.id) earn(db, c.referred_by, s.referral_points, `Referral: ${c.name}`, id, s);
  if (earned) queueMessage(db, c.id, 'Reward', `Thank you. Order #${id} earned ${earned} points. Your balance is ${balance(db, c.id)} points.`);
  insert(db, 'tasks', { customer_id: c.id, rep_id: o.rep_id, title: `Ask about a repeat order (after #${id})`, due: today(14) });
});

// ---------- returns ----------
/** What is left to return on a delivered order, per line and batch. */
export const returnable = (db, orderId) => all(db, `SELECT i.id item_id, a.batch_id, m.name, b.batch_no, b.expiry, b.recalled_at,
    SUM(a.qty)-COALESCE((SELECT SUM(r.qty) FROM credit_note_items r WHERE r.item_id=i.id AND r.batch_id=a.batch_id),0) returnable
  FROM allocations a JOIN order_items i ON i.id=a.item_id JOIN batches b ON b.id=a.batch_id JOIN medicines m ON m.id=i.medicine_id
  WHERE i.order_id=? GROUP BY i.id, a.batch_id ORDER BY i.id, b.expiry`, orderId);

/** Goods coming back: a credit note at the price paid. Units go back on the shelf only if the person says so. */
export const returnItems = (db, orderId, { reason, items }, userId) => tx(db, () => {
  const o = get(db, 'SELECT * FROM orders WHERE id=?', orderId);
  need(o, 'Order not found');
  need(o.status === 'delivered', 'Only a delivered order can have returns');
  const why = String(reason ?? '').trim();
  need(why, 'Say why the goods came back');
  need(Array.isArray(items) && items.length, 'Enter how many units came back');
  const noteId = insert(db, 'credit_notes', { order_id: orderId, reason: why, user_id: userId ?? null });
  let net = 0, vat = 0;
  for (const it of items) {
    const qty = posInt(it.qty, 'Units returned');
    const lot = returnable(db, orderId).find(x => x.item_id === Number(it.item_id) && x.batch_id === Number(it.batch_id));
    need(lot, 'That medicine and batch is not on this order');
    need(qty <= lot.returnable, `Only ${lot.returnable} units of ${lot.name}, batch ${lot.batch_no}, are left to return`);
    const line = get(db, `SELECT i.*, COALESCE((SELECT SUM(qty) FROM credit_note_items r WHERE r.item_id=i.id),0) before FROM order_items i WHERE i.id=?`, lot.item_id);
    // Worked out from the running total, so returning everything in parts credits exactly the whole line.
    const part = amount => Math.round(amount * (line.before + qty) / line.qty) - Math.round(amount * line.before / line.qty);
    const row = { net: part(line.qty * line.price - line.discount), vat: part(line.vat) };
    net += row.net; vat += row.vat;
    const restocked = Number(it.restock) ? 1 : 0;
    insert(db, 'credit_note_items', { credit_note_id: noteId, item_id: line.id, batch_id: lot.batch_id, qty, restocked, ...row });
    if (restocked) run(db, 'UPDATE batches SET qty=qty+? WHERE id=?', qty, lot.batch_id);
    insert(db, 'movements', { batch_id: lot.batch_id, delta: restocked ? qty : 0, user_id: userId ?? null,
      reason: `${qty} returned from order #${orderId}, ${restocked ? 'put back in stock' : 'not put back in stock'}` });
  }
  // Points earned on the returned share are taken back, as far as they have not been spent.
  const creditedNet = o.credited_net + net, orderNet = o.subtotal - o.discount;
  const owed = (orderNet ? Math.floor(o.earned * creditedNet / orderNet) : 0) - o.points_back;
  let points = 0;
  for (const lot of all(db, 'SELECT * FROM points WHERE order_id=? AND customer_id=? AND delta>0 AND remaining>0', orderId, o.customer_id)) {
    const take = Math.min(owed - points, lot.remaining);
    if (take <= 0) break;
    run(db, 'UPDATE points SET remaining=remaining-? WHERE id=?', take, lot.id);
    points += take;
  }
  if (points) insert(db, 'points', { customer_id: o.customer_id, delta: -points, reason: `Goods returned from order #${orderId}`, order_id: orderId });
  run(db, 'UPDATE credit_notes SET net=?, vat=?, points=? WHERE id=?', net, vat, points, noteId);
  run(db, 'UPDATE orders SET credited=credited+?, credited_net=?, points_back=points_back+? WHERE id=?', net + vat, creditedNet, owed, orderId);
  return noteId;
});
