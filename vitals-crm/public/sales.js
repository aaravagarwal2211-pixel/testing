// Orders, invoices, returns and quotations.
import { invoiceSums } from './money.js';
import { app, h, api, can, isAdmin, aed, num, tag, code, link, day, capital, toast, button, table, section, page,
  choices, field, values, dialog, formDialog, repeat, row, whatsapp, print, letterhead, addressee } from './ui.js';

const METHODS = [['bank', 'Bank transfer'], ['cash', 'Cash'], ['cheque', 'Cheque'], ['card', 'Card'], ['other', 'Other']];
const methodName = m => Object.fromEntries(METHODS)[m] ?? 'Not recorded';

// ---------- a new order or quotation ----------
/** Medicine lines with the stock and price of each, and the total as it is typed. */
async function saleForm(customerId, points) {
  const [customers, medicines] = await Promise.all([api('customers'), api('medicines')]);
  const s = app.meta.settings;
  const sold = medicines.filter(m => !m.archived && m.price > 0);
  if (!customers.length || !sold.length) { toast('Add a customer and a medicine with a price first.'); return null; }
  const people = choices(customers.map(c => [c.id, c.name, c]));
  const list = choices(sold.map(m => [m.id, [m.name, m.strength].filter(Boolean).join(' '), m]));
  const about = h('p', { class: 'hint', 'aria-live': 'polite' }), sums = h('p', { class: 'hint num', 'aria-live': 'polite' });
  const redeem = points && field({ name: 'redeem', label: 'Use loyalty points', type: 'number', min: 0, value: 0, hint: `1 point = ${aed(s.point_value_fils)}. At most ${s.max_redeem_pct}% of an order.` });
  const customer = field({ name: 'customer_id', label: 'Customer', type: 'pick', list: people, required: true, value: customerId, onpick: c => {
    const expired = c?.licence_expiry && c.licence_expiry < app.meta.today;
    about.className = expired ? 'error' : 'hint';
    about.textContent = !c ? '' : [expired && `Licence expired on ${c.licence_expiry}, orders are blocked`, `Owes ${aed(c.owing)}${c.credit_limit === null ? '' : ` of a ${aed(c.credit_limit)} limit`}`, points && `${c.points} points`].filter(Boolean).join('. ');
  } });
  const chosen = new WeakMap();
  const items = repeat('Medicine', 'Add another medicine', block => {
    const note = h('p', { class: 'hint', 'aria-live': 'polite' });
    return [field({ name: 'medicine_id', label: 'Medicine', type: 'pick', list, required: true, onpick: m => {
      chosen.set(block, m);
      note.textContent = m ? `${m.available} available, ${aed(m.price)} each, VAT ${m.vat_pct ?? s.vat_pct}%${m.pack ? `, ${m.pack}` : ''}` : '';
      note.className = m && m.available <= 0 ? 'error' : 'hint';
    } }), row([
      { name: 'qty', label: 'Units', type: 'number', min: 1, required: true },
      ...(isAdmin() ? [{ name: 'price', label: 'Price (AED), blank = list', type: 'number', min: 0, step: '0.01' }] : []),
    ]), note];
  });
  const total = () => {
    const lines = [...items.box.children].map(block => ({ m: chosen.get(block), v: values(block) })).filter(x => x.m && x.v.qty > 0)
      .map(({ m, v }) => ({ amount: v.qty * (v.price ? Math.round(v.price * 100) : m.price), vat_pct: m.vat_pct ?? s.vat_pct }));
    const x = invoiceSums(lines, points ? Math.round(Number(values(redeem).redeem || 0) * s.point_value_fils) : 0);
    sums.replaceChildren(...(lines.length ? [`Before VAT ${aed(x.subtotal)}`, x.discount ? `, points −${aed(x.discount)}` : '', `, VAT ${aed(x.vat)}. `, h('b', {}, `Total ${aed(x.total)}`)] : []));
  };
  const body = h('div', { class: 'stack', oninput: () => queueMicrotask(total), onchange: () => queueMicrotask(total) }, people.el, list.el, customer, about, items.el, redeem, sums);
  return { body, read: () => ({ customer_id: values(customer).customer_id, ...(points && { redeem: values(redeem).redeem }), items: items.read() }) };
}

export async function newOrder(customerId) {
  const form = await saleForm(customerId, true);
  if (form) dialog('New order', form.body, 'Place order', async () => {
    const { id } = await api('orders', form.read());
    location.hash = `#/orders/${id}`;
  });
}
export async function newQuote(customerId) {
  const form = await saleForm(customerId, false);
  if (form) dialog('New quotation', [form.body, h('p', { class: 'hint' }, `Valid for ${app.meta.settings.quote_days} days. No stock is reserved.`)], 'Save quotation', async () => {
    const { id } = await api('quotes', form.read());
    location.hash = `#/quotes/${id}`;
  });
}

// ---------- orders ----------
const left = o => o.total - o.credited - o.paid;
const STATUS = { reserved: 'To send', dispatched: 'Out for delivery', delivered: 'Delivered', cancelled: 'Cancelled' };
const orderStatus = o => h('span', {}, tag(STATUS[o.status]),
  o.status === 'delivered' && left(o) > 0 ? [' ', tag(`${aed(left(o))} unpaid`, true)] : null,
  o.credited > 0 ? [' ', tag('Goods returned')] : null);
const orderRow = o => [link(`#/orders/${o.id}`, `#${o.id}`), o.customer, code(day(o.created_at)), aed(o.total), orderStatus(o)];
const ORDER_HEADS = ['Order', 'Customer', 'Date', 'Total', 'Status'];
export const orderTable = orders => table(ORDER_HEADS, orders.map(orderRow), 'No orders yet.', 20);

const view = { q: '', status: '' }; // kept, so coming back from an order shows the same list
export async function ordersPage() {
  const out = h('div');
  let turn = 0;
  const draw = async (rows = []) => {
    const mine = ++turn;
    const data = await api(`orders?${new URLSearchParams({ ...view, offset: rows.length })}`);
    if (mine !== turn) return; // a newer search won
    rows = [...rows, ...data.rows];
    out.replaceChildren(table(ORDER_HEADS, rows.map(orderRow), view.q || view.status ? 'No orders match.' : 'No orders yet.', Infinity));
    if (rows.length < data.total) out.append(h('div', { class: 'more' }, button(`Show more (${(data.total - rows.length).toLocaleString('en-AE')} left)`, () => draw(rows), true)));
  };
  let wait;
  const again = () => { clearTimeout(wait); wait = setTimeout(() => draw().catch(e => toast(e.message)), 200); };
  await draw();
  return page('Orders', can('sales') && button('New order', () => newOrder()),
    h('div', { class: 'row' },
      h('input', { type: 'search', placeholder: 'Search customer or order number', 'aria-label': 'Search orders', value: view.q, oninput: e => { view.q = e.target.value; again(); } }),
      h('select', { 'aria-label': 'Which orders', onchange: e => { view.status = e.target.value; again(); } },
        [['', 'All orders'], ['open', 'To send or on the way'], ['unpaid', 'Delivered, not fully paid'], ['delivered', 'Delivered'], ['cancelled', 'Cancelled']]
          .map(([v, t]) => h('option', { value: v, selected: v === view.status }, t)))), out);
}

const name = i => [i.name, i.strength].filter(Boolean).join(' ');
const billed = i => i.qty * i.price - i.discount;

function invoice(o, c, items) {
  const company = app.meta.company, sent = ['dispatched', 'delivered'].includes(o.status);
  const title = o.status === 'cancelled' ? 'Cancelled order' : !sent ? 'Order confirmation' : company.trn ? 'Tax invoice' : 'Invoice';
  const no = String(o.id).padStart(5, '0');
  const lines = [sent ? `Invoice ${no}, ${day(o.invoiced_at)}` : `Order ${no}, ${day(o.created_at)}`,
    o.delivered_at && day(o.delivered_at) !== day(o.invoiced_at) && `Supplied ${day(o.delivered_at)}`, sent && o.due_date && left(o) > 0 && `Payment due ${o.due_date}`].filter(Boolean);
  const cut = items.some(i => i.discount);
  return h('div', { class: 'invoice stack' },
    h('div', { class: 'parties' }, h('div', {}, h('h2', {}, title), lines.map(x => h('p', {}, x))), letterhead(), h('div', {}, h('small', {}, 'Customer'), addressee(c))),
    table(['Medicine', 'Units', 'Unit price', ...(cut ? ['Discount'] : []), 'VAT', 'VAT amount', 'Total'], items.map(i => [
      h('div', {}, h('b', {}, name(i)), h('div', {}, h('small', {}, `Batch ${i.batches}`))), num(i.qty), h('span', { class: 'num' }, aed(i.price)), ...(cut ? [h('span', { class: 'num' }, aed(i.discount))] : []),
      `${i.vat_pct}%`, h('span', { class: 'num' }, aed(i.vat)), h('span', { class: 'num' }, aed(billed(i) + i.vat)),
    ]), '', Infinity),
    h('div', { class: 'totals num' },
      h('p', {}, `Subtotal ${aed(o.subtotal)}`),
      o.discount > 0 && h('p', {}, `Loyalty discount (${o.redeemed} points) −${aed(o.discount)}`),
      h('p', {}, `VAT ${aed(o.vat)}`), h('p', {}, h('mark', {}, `Total ${aed(o.total)}`)),
      o.credited > 0 && h('p', {}, `Returned goods −${aed(o.credited)}`), h('p', {}, `Paid ${aed(o.paid)}`),
      sent && h('p', {}, `Left to pay ${aed(Math.max(left(o), 0))}`)),
    sent && company.bank && h('p', {}, `Pay to: ${company.bank}`));
}

/** Goes with the driver: what is in the boxes and a place to sign, without prices. */
const deliveryNote = (o, c, items) => h('div', { class: 'invoice stack paper-only' },
  h('div', { class: 'parties' }, h('div', {}, h('h2', {}, 'Delivery note'), h('p', {}, `Order ${String(o.id).padStart(5, '0')}, ${day(o.invoiced_at ?? o.created_at)}`)), letterhead(), h('div', {}, h('small', {}, 'Deliver to'), addressee(c), c.contact && h('p', {}, `Ask for ${c.contact}`))),
  table(['Medicine', 'Pack', 'Batches', 'Units'], items.map(i => [name(i), i.pack ?? '', code(i.batches), num(i.qty)]), '', Infinity),
  h('p', { class: 'sign' }, 'Received by (name, signature, date):'));

const creditNote = (n, o, c) => h('div', { class: 'invoice stack' },
  h('div', { class: 'parties' }, h('div', {}, h('h2', {}, app.meta.company.trn ? 'Tax credit note' : 'Credit note'), h('p', {}, `Credit note C${String(n.id).padStart(5, '0')}, ${day(n.at)}`), h('p', {}, `For invoice ${String(o.id).padStart(5, '0')}, ${day(o.invoiced_at)}`)), letterhead(), h('div', {}, h('small', {}, 'Customer'), addressee(c))),
  h('p', {}, `Reason: ${n.reason}`),
  table(['Medicine', 'Batch', 'Units', 'Before VAT', 'VAT', 'VAT amount', 'Credit'], n.items.map(i => [name(i), h('span', {}, code(i.batch_no), h('small', { class: 'no-print' }, i.restocked ? ' back in stock' : ' not back in stock')), num(i.qty), aed(i.net), `${i.vat_pct}%`, aed(i.vat), aed(i.net + i.vat)]), '', Infinity),
  h('div', { class: 'totals num' }, h('p', {}, `Before VAT ${aed(n.net)}`), h('p', {}, `VAT ${aed(n.vat)}`), h('p', {}, h('mark', {}, `Total credit ${aed(n.net + n.vat)}`))));

export async function orderPage(id) {
  const { order: o, customer: c, items, blocked, payments, credit_notes: credits, returnable, refund_due: refund } = await api(`orders/${id}`);
  const open = ['reserved', 'dispatched'].includes(o.status), store = can('warehouse'), sells = can('sales');
  const move = (status, question) => async () => {
    if (question && !confirm(question)) return;
    await api(`orders/${id}/status`, { status });
    await app.redraw();
  };
  const other = async () => {
    await api(`orders/${id}/reallocate`, {});
    toast('Other batches picked.');
    await app.redraw();
  };
  const money = (title, kind, most, hint) => () => formDialog(title, [
    { name: 'amount', label: 'Amount (AED)', type: 'number', min: '0.01', step: '0.01', value: kind === 'correction' ? '' : most / 100, required: true, hint },
    { name: 'method', label: kind === 'refund' ? 'How it was paid back' : 'How it was paid', type: 'select', required: true, options: [['', 'Choose'], ...METHODS] },
    { name: 'reference', label: 'Reference (optional)', hint: 'For example: transfer number, cheque number, receipt number' },
    { name: 'paid_on', label: 'Date', type: 'date', required: true, value: app.meta.today, max: app.meta.today },
  ], 'Save', v => api(`orders/${id}/payment`, { ...v, kind }));
  const giveBack = () => {
    const lots = returnable.map(x => ({ x, el: h('fieldset', {}, h('legend', {}, `${x.name}, batch ${x.batch_no}`), row([{ name: 'qty', label: `Units that came back (up to ${x.returnable})`, type: 'number', min: 0, max: x.returnable }]),
      field({ name: 'restock', label: 'Checked and fit to sell: put back in stock', type: 'checkbox' })) }));
    formDialog(`Goods returned from order #${id}`, [{ name: 'reason', label: 'Why they came back', required: true, hint: 'For example: recalled, damaged, wrong item' }, ...lots.map(l => l.el)], 'Make credit note', async v => {
      const back = lots.map(l => ({ item_id: l.x.item_id, batch_id: l.x.batch_id, ...values(l.el) })).filter(l => Number(l.qty) > 0);
      if (!back.length) throw new Error('Enter how many units came back.');
      await api(`orders/${id}/returns`, { reason: v.reason, items: back });
    });
  };
  const bill = invoice(o, c, items), note = deliveryNote(o, c, items);
  const badBatch = blocked.map(b => `${b.batch_no} ${b.recalled ? 'was recalled' : 'has expired'}`).join(', ');
  return page(`Order #${id}`, [
    store && o.status === 'reserved' && !blocked.length && button('Mark dispatched', move('dispatched')),
    store && open && !blocked.length && button('Mark delivered', move('delivered'), o.status === 'reserved'),
    o.status === 'reserved' && blocked.length > 0 && button('Pick other batches', other),
    store && o.status === 'dispatched' && button('Back to warehouse', move('reserved', `Bring order #${id} back to the warehouse?`), true),
    sells && o.status !== 'cancelled' && left(o) > 0 && button('Record payment', money(`Record payment for order #${id}`, 'payment', left(o)), true),
    sells && refund > 0 && button('Record refund', money(`Record refund for order #${id}`, 'refund', refund, `${aed(refund)} is due back to the customer`)),
    store && returnable.length > 0 && button('Goods returned', giveBack, true),
    button(o.invoiced_at ? 'Print invoice' : 'Print order', () => print(bill), true),
    o.status !== 'cancelled' && button('Print delivery note', () => print(note), true),
    sells && open && button('Cancel order', move('cancelled', `Cancel order #${id}? The reserved units go back into stock.${o.paid ? ` ${aed(o.paid)} already paid will be due back to the customer.` : ''}`), true),
  ],
  h('p', {}, orderStatus(o), o.earned - o.points_back > 0 && ` Earned ${o.earned - o.points_back} loyalty points.`),
  blocked.length > 0 && h('p', { class: 'error' }, `This order cannot leave: batch ${badBatch}. ${o.status === 'reserved' ? 'Pick other batches.' : 'Bring it back to the warehouse, then pick other batches.'}`),
  refund > 0 && h('p', { class: 'error' }, `${aed(refund)} is due back to the customer.`),
  isAdmin() && !app.meta.company.trn && o.invoiced_at && h('p', { class: 'error' }, 'Your tax registration number is missing, so this cannot be used as a tax invoice. ', link('#/settings', 'Add it in Settings')),
  bill, note, credits.map(n => { const doc = creditNote(n, o, c); return [doc, h('div', {}, button(`Print credit note C${String(n.id).padStart(5, '0')}`, () => print(doc), true))]; }),
  (payments.length > 0) && section('Payments', table(['Date', 'What', 'How', 'Reference', 'Amount', 'Recorded by'], payments.map(p => [code(p.paid_on), capital(p.kind), methodName(p.method), p.reference ?? '', h('span', { class: 'num' }, aed(p.amount)), p.user ?? 'System'])),
    isAdmin() && o.paid > 0 && h('div', {}, button('Correct a payment', money(`Correct a payment on order #${id}`, 'correction', o.paid, 'How much too much was recorded. It is taken off what is paid; both entries stay in the list'), true))));
}

// ---------- quotations ----------
const quoteStatus = q => (q.status === 'open' ? tag(q.valid_until < app.meta.today ? 'Ran out' : 'Open') : tag(capital(q.status)));

export async function quotesPage() {
  const quotes = await api('quotes');
  return page('Quotations', button('New quotation', () => newQuote()),
    table(['Quotation', 'Customer', 'Valid until', 'Before VAT', 'Status'], quotes.map(q => () => [
      link(`#/quotes/${q.id}`, `Q${q.id}`), q.customer, code(q.valid_until), aed(q.subtotal), quoteStatus(q),
    ]), 'No quotations yet.'));
}

export async function quotePage(id) {
  const { quote: q, customer: c, items } = await api(`quotes/${id}`);
  const vat = items.reduce((n, i) => n + i.vat, 0);
  const usable = q.status === 'open' && q.valid_until >= app.meta.today;
  const text = [`Quotation Q${q.id} from ${app.meta.company.name} for ${c.name}`,
    ...items.map(i => `${name(i)}: ${i.qty} × ${aed(i.price)}`), `Total with VAT: ${aed(q.subtotal + vat)}`, `Valid until ${q.valid_until}`].join('\n');
  const doc = h('div', { class: 'invoice stack' },
    h('div', { class: 'parties' }, h('div', {}, h('h2', {}, 'Quotation'), h('p', {}, `Q${q.id}, ${day(q.created_at)}`), h('p', {}, `Valid until ${q.valid_until}`)), letterhead(), h('div', {}, h('small', {}, 'Customer'), addressee(c))),
    table(['Medicine', 'Units', 'Unit price', 'VAT', 'VAT amount', 'Total'], items.map(i => [h('b', {}, name(i)), num(i.qty), aed(i.price), `${i.vat_pct}%`, aed(i.vat), aed(i.qty * i.price + i.vat)]), '', Infinity),
    h('div', { class: 'totals num' }, h('p', {}, `Subtotal ${aed(q.subtotal)}`), h('p', {}, `VAT ${aed(vat)}`), h('p', {}, h('mark', {}, `Total ${aed(q.subtotal + vat)}`))));
  return page(`Quotation Q${q.id}`, [
    usable && button('Turn into order', async () => {
      const r = await api(`quotes/${id}/order`, {});
      location.hash = `#/orders/${r.id}`;
    }),
    usable && c.phone && whatsapp(c.phone, text, 'Send on WhatsApp'),
    button('Print', () => print(doc), true),
    q.status === 'open' && button('Cancel quotation', async () => {
      if (!confirm(`Cancel quotation Q${q.id}?`)) return;
      await api(`quotes/${id}/cancel`, {});
      await app.redraw();
    }, true),
  ], h('p', {}, quoteStatus(q), ' ', q.order_id && link(`#/orders/${q.order_id}`, `Order #${q.order_id}`)), doc);
}
