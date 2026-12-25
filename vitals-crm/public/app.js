// Screens for Vitals CRM. Text is always set with textContent, never parsed as HTML.
import { productKey, readBarcode } from './barcode.js';
const $ = s => document.querySelector(s);
function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (v !== false && v !== null && v !== undefined) el.setAttribute(k, v === true ? '' : v);
  }
  el.append(...kids.flat(Infinity).filter(k => k !== null && k !== undefined && k !== false));
  return el;
}

let me, meta;
async function api(path, body, method = body ? 'POST' : 'GET') {
  const res = await fetch(`/api/${path}`, { method, headers: body ? { 'content-type': 'application/json' } : {}, body: body && JSON.stringify(body) });
  const data = await res.json();
  if (res.status === 401 && me) { me = null; render(); }
  if (!res.ok) throw Object.assign(new Error(data.error), { needCode: data.needCode });
  return data;
}

const can = (...roles) => me.role === 'admin' || roles.includes(me.role);
const aed = fils => `AED ${(fils / 100).toLocaleString('en-AE', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
const num = n => h('span', { class: 'num' }, Number(n).toLocaleString('en-AE'));
const tag = (text, urgent) => h('span', { class: urgent ? 'tag urgent' : 'tag' }, text);
const code = text => h('span', { class: 'code' }, text ?? '');
const link = (href, text) => h('a', { href }, text);

let toastTimer;
function toast(text) {
  const t = $('#toast');
  t.textContent = text;
  t.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('show'), 4000);
}
const attempt = async fn => { try { await fn(); } catch (e) { toast(e.message); } };
const button = (text, onclick, quiet) => h('button', { type: 'button', class: quiet ? 'quiet' : '', onclick: () => attempt(onclick) }, text);

function table(heads, rows, empty = 'Nothing here yet.') {
  if (!rows.length) return h('div', { class: 'table' }, h('p', { class: 'empty' }, empty));
  return h('div', { class: 'table' }, h('table', {},
    h('thead', {}, h('tr', {}, heads.map(x => h('th', { scope: 'col' }, x)))),
    h('tbody', {}, rows.map(r => h('tr', {}, r.map((cell, i) => h('td', { 'data-label': heads[i] }, cell)))))));
}
const section = (title, ...kids) => h('section', {}, h('h2', {}, title), ...kids);
const page = (title, actions, ...kids) => [h('header', { class: 'page' }, h('h1', {}, title), h('div', { class: 'actions' }, actions)), ...kids];
const tiles = items => h('div', { class: 'tiles' }, items.map(([label, value]) => h('div', { class: 'tile' }, h('small', {}, label), h('b', {}, value))));

// ---------- forms ----------
function field({ name, label, type = 'text', value, options, required, hint, ...rest }) {
  let input;
  if (type === 'select') input = h('select', { name, required }, options.map(([v, t]) => h('option', { value: v, selected: String(v) === String(value ?? '') }, t)));
  else if (type === 'textarea') input = h('textarea', { name, required }, value ?? '');
  else if (type === 'checkbox') return h('label', { class: 'check' }, h('input', { type, name, checked: Boolean(value) }), label);
  else input = h('input', { name, type, value: value ?? '', required, ...rest });
  return h('label', {}, label, input, hint && h('small', {}, hint));
}
const values = root => {
  const out = {};
  for (const el of root.querySelectorAll('[name]')) out[el.name] = el.type === 'checkbox' ? (el.checked ? 1 : 0) : el.value.trim();
  return out;
};
const closeDialog = () => $('#dialog').close();
function dialog(title, body, submitText, onSubmit, stay) {
  const error = h('p', { class: 'error', role: 'alert' });
  const submit = h('button', { type: 'submit' }, submitText);
  const form = h('form', {
    onsubmit: async e => {
      e.preventDefault();
      submit.disabled = true;
      error.textContent = '';
      try {
        await onSubmit(values(form), form);
        if (!stay) {
          closeDialog();
          await render();
        }
      } catch (err) { error.textContent = err.message; }
      submit.disabled = false;
    },
  }, h('h2', {}, title), body, error, h('div', { class: 'actions' }, submit, button('Close', closeDialog, true)));
  $('#dialog').replaceChildren(form);
  if (!$('#dialog').open) $('#dialog').showModal();
}
const formDialog = (title, fields, submitText, onSubmit) => dialog(title, fields.map(field), submitText, onSubmit);
/** One step of several: the next step (or onSubmit itself) decides what happens to the dialog. */
const formDialogStay = (title, body, submitText, onSubmit) => dialog(title, body, submitText, onSubmit, true);

/** A repeatable block of fields, for order and shipment lines. */
function lines(makeFields) {
  const box = h('div', { class: 'stack' });
  const add = () => {
    const row = h('fieldset', {}, h('legend', {}, 'Medicine'), h('div', { class: 'row' }, makeFields().map(field)),
      h('div', {}, button('Remove', () => row.remove(), true)));
    box.append(row);
  };
  add();
  return { el: [box, h('div', {}, button('Add another medicine', add, true))], read: () => [...box.children].map(values) };
}

const repOptions = () => [['', 'Not assigned'], ...meta.users.filter(u => u.active && u.role !== 'warehouse').map(u => [u.id, u.name])];
const opts = (...list) => list.map(x => [x, x[0].toUpperCase() + x.slice(1)]);

// ---------- medicines ----------
function medicineFields(m = {}) {
  return [
    { name: 'composition', label: 'Composition', type: 'textarea', value: m.composition, required: true },
    { name: 'strength', label: 'Strength', value: m.strength },
    { name: 'form', label: 'Form', value: m.form },
    { name: 'manufacturer', label: 'Manufacturer', value: m.manufacturer },
    { name: 'pack', label: 'Pack (what one unit is)', value: m.pack, hint: 'For example: box of 20 tablets' },
    { name: 'price', label: 'Selling price per unit (AED)', type: 'number', min: 0, step: '0.01', value: m.price === undefined ? '' : m.price / 100, required: true },
    { name: 'barcode', label: 'Barcode number', value: m.barcode, hint: 'Filled in by Scan stock, or type it from the box' },
    { name: 'reorder_level', label: 'Warn when available is at or below', type: 'number', min: 0, value: m.reorder_level ?? 0 },
  ];
}

function newMedicine() {
  const found = h('div', { class: 'stack', 'aria-live': 'polite' });
  const details = h('div', { class: 'stack' }, medicineFields().map(field));
  const nameField = field({ name: 'name', label: 'Medicine name', required: true });
  let source = 'Typed by staff';
  const search = button('Find composition', async () => {
    const name = nameField.querySelector('input').value.trim();
    search.disabled = true;
    found.replaceChildren(h('p', { class: 'hint' }, 'Searching. This can take up to a minute.'));
    try {
      const { suggestion: s } = await api('lookup', { name });
      if (!s) return found.replaceChildren(h('p', { class: 'error' }, 'Nothing reliable found. Type the composition from the pack.'));
      for (const key of ['composition', 'strength', 'form', 'manufacturer']) if (s[key]) details.querySelector(`[name=${key}]`).value = s[key];
      source = s.via;
      found.replaceChildren(
        h('p', { class: 'error' }, `Filled in from ${s.via}. Check it against the pack before saving.`),
        h('small', {}, s.sources.filter(u => u.startsWith('https://')).slice(0, 3).map(u => h('div', {}, h('a', { href: u, target: '_blank', rel: 'noopener' }, new URL(u).hostname)))));
    } catch (e) {
      found.replaceChildren(h('p', { class: 'error' }, e.message));
    } finally { search.disabled = false; }
  }, true);
  const stockFields = h('fieldset', {}, h('legend', {}, 'Stock in hand now (optional)'), h('div', { class: 'row' }, [
    { name: 'qty', label: 'Quantity (units)', type: 'number', min: 1 },
    { name: 'batch_no', label: 'Batch number' },
    { name: 'expiry', label: 'Expiry date', type: 'date' },
    { name: 'cost', label: 'Cost per unit (AED)', type: 'number', min: 0, step: '0.01' },
  ].map(field)));
  const check = field({ name: 'confirmed', label: 'I have checked the composition', type: 'checkbox' });
  dialog('Add medicine', [nameField, h('div', {}, search), found, details, stockFields, check], 'Save medicine', async v => {
    if (!v.confirmed) throw new Error('Check the composition, then tick the box.');
    if (v.qty && (!v.batch_no || !v.expiry)) throw new Error('Stock needs a batch number and expiry date.');
    const { qty, batch_no, expiry, cost, confirmed, ...medicine } = v;
    const { id } = await api('medicines', { ...medicine, source: `${source}, confirmed by ${me.name}` });
    if (qty) {
      // The medicine is saved at this point, so report a stock problem separately.
      try { await api('stock', { medicine_id: id, qty, batch_no, expiry, cost }); }
      catch (e) { toast(`Medicine saved, but stock was not added: ${e.message}`); }
    }
    location.hash = `#/medicines/${id}`;
  });
}

const stockTags = m => [
  m.available <= 0 ? tag('Out of stock', true) : m.available <= m.reorder_level ? tag('Low, reorder now', true) : null,
  m.expired > 0 ? tag(`${m.expired} expired, remove`, true) : null,
  m.recalled > 0 ? tag(`${m.recalled} recalled, do not sell`, true) : null,
];

async function medicinesPage() {
  const all = await api('medicines');
  const out = h('div');
  const draw = (q = '') => {
    const rows = all.filter(m => `${m.name} ${m.composition}`.toLowerCase().includes(q.toLowerCase()));
    out.replaceChildren(table(['Medicine', 'Composition', 'Price', 'Available', 'Reserved', 'Next expiry'], rows.map(m => [
      h('span', {}, link(`#/medicines/${m.id}`, m.name), ' ', stockTags(m)),
      m.composition, aed(m.price), num(m.available), num(m.reserved), code(m.next_expiry ?? 'none'),
    ]), 'No medicines found.'));
  };
  draw();
  return page('Stock', can('warehouse') && button('Add medicine', newMedicine),
    h('input', { type: 'search', placeholder: 'Search by name or composition', 'aria-label': 'Search stock', oninput: e => draw(e.target.value) }), out);
}

async function medicinePage(id) {
  const { medicine: m, batches, movements } = await api(`medicines/${id}`);
  const edit = () => formDialog('Edit medicine', [{ name: 'name', label: 'Medicine name', value: m.name, required: true }, ...medicineFields(m)], 'Save changes',
    v => api(`medicines/${id}`, v, 'PATCH'));
  const add = () => formDialog(`Add stock: ${m.name}`, [
    { name: 'qty', label: 'Quantity (units)', type: 'number', min: 1, required: true },
    { name: 'batch_no', label: 'Batch number', required: true },
    { name: 'expiry', label: 'Expiry date', type: 'date', required: true },
    { name: 'cost', label: 'Cost per unit (AED)', type: 'number', min: 0, step: '0.01' },
  ], 'Add stock', v => api('stock', { ...v, medicine_id: id }));
  const adjust = b => formDialog(`Correct batch ${b.batch_no}`, [
    { name: 'delta', label: 'Change in units (use a minus sign to remove)', type: 'number', required: true },
    { name: 'reason', label: 'Reason', required: true, hint: 'For example: damaged, expired, count correction' },
  ], 'Save correction', v => api(`batches/${b.id}/adjust`, v));
  return page(m.name, can('warehouse') && [button('Add stock', add), button('Edit', edit, true)],
    h('p', {}, m.composition, h('br'), h('small', {}, [m.strength, m.form, m.pack, m.manufacturer].filter(Boolean).join(', '))),
    h('p', {}, stockTags(m)),
    tiles([['Available to sell', num(m.available)], ['Reserved for orders', num(m.reserved)], ['In the building', num(m.on_hand)], ['Price per unit', aed(m.price)]]),
    section('Batches', table(['Batch', 'Expiry', 'Units', 'Reserved', ''], batches.map(b => [
      code(b.batch_no), h('span', {}, code(b.expiry), ' ', b.expiry <= meta.today && b.qty ? tag('Expired', true) : null),
      num(b.qty), num(b.reserved), h('div', { class: 'actions' }, b.recalled_at ? tag('Recalled', true) : null,
        link(`#/batches/${b.id}`, 'Trace or recall'), can('warehouse') && button('Correct', () => adjust(b), true)),
    ]))),
    section('History', table(['When', 'Batch', 'Change', 'Why', 'Who'], movements.map(v => [
      code(v.at.slice(0, 16)), code(v.batch_no), code(v.delta > 0 ? `+${v.delta}` : String(v.delta)), v.reason, v.user ?? 'System',
    ]))),
    m.source && h('small', {}, `Composition source: ${m.source}`));
}

async function batchPage(id) {
  const { batch: b, buyers } = await api(`batches/${id}`);
  const recall = () => formDialog(`Recall batch ${b.batch_no}`, [
    { name: 'reason', label: 'Reason', required: true, hint: 'The batch stops being sold at once. Notices are queued for buyers; staff send them from Messages.' },
  ], 'Recall batch', async v => {
    const r = await api(`batches/${id}/recall`, v);
    toast(`Batch recalled. Notices queued: ${r.notified}.`);
  });
  const undo = async () => {
    if (!confirm(`Allow batch ${b.batch_no} to be sold again?`)) return;
    await api(`batches/${id}/unrecall`, {});
    await render();
  };
  const reached = buyers.filter(x => x.status !== 'reserved');
  return page(`${b.medicine}, batch ${b.batch_no}`,
    b.recalled_at ? me.role === 'admin' && button('Cancel recall', undo, true) : can('warehouse') && button('Recall this batch', recall),
    b.recalled_at && h('p', { class: 'error' }, `Recalled on ${b.recalled_at.slice(0, 10)}: ${b.recall_reason}. Do not sell or deliver it.`),
    tiles([['Units still in the building', num(b.qty)], ['Units sent to customers', num(reached.reduce((n, x) => n + x.qty, 0))],
      ['Customers who received it', num(new Set(reached.map(x => x.customer_id)).size)]]),
    section('Orders with this batch', table(['Customer', 'Phone', 'Order', 'Units', 'Status'], buyers.map(x => [
      link(`#/customers/${x.customer_id}`, x.customer), x.phone ? link(`tel:${x.phone}`, x.phone) : 'No phone number',
      link(`#/orders/${x.order_id}`, `#${x.order_id}`), num(x.qty),
      x.status === 'reserved' ? tag(b.recalled_at ? 'Not sent: cancel order' : 'Reserved, not sent', Boolean(b.recalled_at)) : x.status,
    ]), 'No order has used this batch.')),
    h('p', {}, link(`#/medicines/${b.medicine_id}`, `Back to ${b.medicine}`)));
}

// ---------- scan stock ----------
/** Points the back camera at a box until a barcode is read. Stops when the screen is left. */
async function watchCamera(video, onCode) {
  if (!('BarcodeDetector' in window) || !navigator.mediaDevices) throw new Error('This browser cannot scan. Use Chrome on the Android phone, or type the number below.');
  const supported = await BarcodeDetector.getSupportedFormats();
  const detector = new BarcodeDetector({ formats: ['data_matrix', 'ean_13', 'ean_8', 'upc_a', 'code_128', 'qr_code'].filter(x => supported.includes(x)) });
  const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
  const stop = () => { stream.getTracks().forEach(t => t.stop()); video.hidden = true; };
  video.srcObject = stream;
  video.hidden = false;
  await video.play();
  const look = async () => {
    if (!video.isConnected || video.hidden) return stop();
    const [found] = await detector.detect(video).catch(() => []);
    if (!found) return setTimeout(look, 200);
    stop();
    navigator.vibrate?.(80);
    onCode(found.rawValue);
  };
  look();
}

function scanPage() {
  const video = h('video', { class: 'scanner', muted: true, playsinline: true, hidden: true });
  const result = h('div', { class: 'stack' });
  const typed = h('input', { inputmode: 'numeric', autocomplete: 'off', 'aria-label': 'Barcode number' });
  const read = raw => attempt(() => found(readBarcode(raw)));

  async function found(scan) {
    if (!scan.code) return;
    const medicines = await api('medicines');
    const m = medicines.find(x => x.barcode && productKey(x.barcode) === scan.code);
    if (m) return count(m, scan);
    // First time this box is seen: say which medicine it is, and it is remembered.
    const pick = field({ name: 'medicine', label: 'Which medicine is this?', type: 'select',
      options: [['', 'Choose'], ...medicines.filter(x => !x.barcode).map(x => [x.id, x.name])] });
    result.replaceChildren(h('p', {}, 'New barcode: ', code(scan.code)), pick,
      h('p', { class: 'hint' }, 'Not in the list? Add it under Stock first, then scan the box again.'),
      h('div', {}, button('Link barcode', async () => {
        const id = Number(pick.querySelector('select').value);
        if (!id) return toast('Choose a medicine.');
        await api(`medicines/${id}`, { barcode: scan.code }, 'PATCH');
        await found(scan);
      })));
  }

  async function count(m, scan) {
    const { batches } = await api(`medicines/${m.id}`);
    const form = h('form', {},
      field({ name: 'qty', label: 'Number of units', type: 'number', min: 0, required: true, inputmode: 'numeric' }),
      field({ name: 'batch_no', label: 'Batch number', value: scan.batch_no, required: true }),
      field({ name: 'expiry', label: 'Expiry date', type: 'date', value: scan.expiry, required: true }),
      field({ name: 'mode', label: 'This number is', type: 'select', options: [['add', 'New units to add'], ['count', 'The total I counted for this batch']] }),
      h('button', { type: 'submit' }, 'Save stock'));
    form.addEventListener('submit', e => {
      e.preventDefault();
      attempt(async () => {
        const v = values(form), qty = Number(v.qty);
        const old = batches.find(b => b.batch_no === v.batch_no.trim());
        if (v.mode === 'count' && old) {
          if (qty !== old.qty) await api(`batches/${old.id}/adjust`, { delta: qty - old.qty, reason: 'Counted by barcode scan' });
        } else await api('stock', { ...v, medicine_id: m.id });
        toast(`${m.name}, batch ${v.batch_no.trim()} saved.`);
        result.replaceChildren(h('p', {}, 'Saved. Scan the next box.'));
      });
    });
    result.replaceChildren(h('h2', {}, m.name), h('p', {}, `${m.available} units available now.`), form);
    form.querySelector('input').focus();
  }

  return page('Scan stock', null,
    h('div', { class: 'stack narrow' },
      h('div', {}, button('Scan a box', () => watchCamera(video, read))), video,
      h('form', { onsubmit: e => { e.preventDefault(); read(typed.value); } },
        h('label', {}, 'Or type the barcode number', typed), h('div', {}, h('button', { type: 'submit', class: 'quiet' }, 'Find'))),
      result));
}

// ---------- orders ----------
async function newOrder(customerId) {
  const [customers, medicines] = await Promise.all([api('customers'), api('medicines')]);
  if (!customers.length || !medicines.length) return toast('Add a customer and a medicine first.');
  const items = lines(() => [
    { name: 'medicine_id', label: 'Medicine', type: 'select', required: true,
      options: [['', 'Choose'], ...medicines.map(m => [m.id, `${m.name}: ${m.available} available, ${aed(m.price)}`])] },
    { name: 'qty', label: 'Units', type: 'number', min: 1, required: true },
    ...(me.role === 'admin' ? [{ name: 'price', label: 'Price (AED), blank = list', type: 'number', min: 0, step: '0.01' }] : []),
  ]);
  const s = meta.settings;
  const customer = field({ name: 'customer_id', label: 'Customer', type: 'select', required: true, value: customerId,
    options: [['', 'Choose'], ...customers.map(c => [c.id, `${c.name} (${c.points} points)`])] });
  dialog('New order', [customer, items.el,
    field({ name: 'redeem', label: 'Use loyalty points', type: 'number', min: 0, value: 0,
      hint: `1 point = ${aed(s.point_value_fils)}. At most ${s.max_redeem_pct}% of an order. VAT ${s.vat_pct}% is added.` })],
  'Place order', async () => {
    const v = values(customer.parentElement);
    const { id } = await api('orders', { customer_id: v.customer_id, redeem: v.redeem, items: items.read() });
    location.hash = `#/orders/${id}`;
  });
}

const orderStatus = o => h('span', {}, tag(o.status[0].toUpperCase() + o.status.slice(1)), ' ',
  o.status === 'delivered' && o.paid < o.total ? tag(`${aed(o.total - o.paid)} unpaid`, true) : null);
const orderTable = orders => table(['Order', 'Customer', 'Date', 'Total', 'Status'], orders.map(o => [
  link(`#/orders/${o.id}`, `#${o.id}`), o.customer, code(o.created_at.slice(0, 10)), aed(o.total), orderStatus(o),
]), 'No orders yet.');

async function ordersPage() {
  return page('Orders', can('sales') && button('New order', () => newOrder()), orderTable(await api('orders')));
}

async function orderPage(id) {
  const { order: o, customer: c, items } = await api(`orders/${id}`);
  const open = ['reserved', 'dispatched'].includes(o.status);
  const move = status => async () => {
    if (status === 'cancelled' && !confirm(`Cancel order #${id}? The reserved units go back into stock.`)) return;
    await api(`orders/${id}/status`, { status });
    await render();
  };
  const pay = () => formDialog(`Record payment for order #${id}`, [
    { name: 'amount', label: 'Amount received (AED)', type: 'number', min: '0.01', step: '0.01', value: (o.total - o.paid) / 100, required: true },
  ], 'Record payment', v => api(`orders/${id}/payment`, v));
  return page(`Order #${id}`, [
    open && can('warehouse') && o.status === 'reserved' && button('Mark dispatched', move('dispatched')),
    open && can('warehouse') && button('Mark delivered', move('delivered')),
    can('sales') && o.status !== 'cancelled' && o.paid < o.total && button('Record payment', pay, true),
    button('Print invoice', () => window.print(), true),
    open && can('sales') && button('Cancel order', move('cancelled'), true),
  ],
  h('div', { class: 'invoice stack' },
    h('div', {}, h('h2', {}, o.status === 'cancelled' ? 'Cancelled order' : 'Tax invoice'), h('p', {}, 'Vitals Drug Store LLC'),
      h('p', {}, `Invoice ${String(o.id).padStart(5, '0')}, ${o.created_at.slice(0, 10)}`)),
    h('p', {}, h('b', {}, c.name), h('br'), [c.address, c.emirate, c.phone, c.trn && `TRN ${c.trn}`].filter(Boolean).join(', ')),
    table(['Medicine', 'Batch', 'Units', 'Price', 'Amount'], items.map(i => [
      [i.name, i.strength].filter(Boolean).join(' '), code(i.batches), num(i.qty), aed(i.price), aed(i.qty * i.price),
    ])),
    h('div', { class: 'totals num' },
      h('p', {}, `Subtotal ${aed(o.subtotal)}`),
      o.discount > 0 && h('p', {}, `Loyalty discount (${o.redeemed} points) −${aed(o.discount)}`),
      h('p', {}, `VAT ${aed(o.vat)}`), h('p', {}, h('mark', {}, `Total ${aed(o.total)}`)), h('p', {}, `Paid ${aed(o.paid)}`), o.due_date && o.paid < o.total && h('p', {}, `Payment due ${o.due_date}`))),
  h('p', {}, orderStatus(o), ' ', o.earned > 0 && `Earned ${o.earned} loyalty points.`));
}

// ---------- quotations ----------
async function newQuote(customerId) {
  const [customers, medicines] = await Promise.all([api('customers'), api('medicines')]);
  if (!customers.length || !medicines.length) return toast('Add a customer and a medicine first.');
  const items = lines(() => [
    { name: 'medicine_id', label: 'Medicine', type: 'select', required: true,
      options: [['', 'Choose'], ...medicines.map(m => [m.id, `${m.name}: ${m.available} available, ${aed(m.price)}`])] },
    { name: 'qty', label: 'Units', type: 'number', min: 1, required: true },
    ...(me.role === 'admin' ? [{ name: 'price', label: 'Price (AED), blank = list', type: 'number', min: 0, step: '0.01' }] : []),
  ]);
  const customer = field({ name: 'customer_id', label: 'Customer', type: 'select', required: true, value: customerId,
    options: [['', 'Choose'], ...customers.map(c => [c.id, c.name])] });
  dialog('New quotation', [customer, items.el, h('p', { class: 'hint' }, `Valid for ${meta.settings.quote_days} days. No stock is reserved.`)],
    'Save quotation', async () => {
      const { id } = await api('quotes', { customer_id: values(customer.parentElement).customer_id, items: items.read() });
      location.hash = `#/quotes/${id}`;
    });
}

const quoteStatus = q => q.status === 'open'
  ? (q.valid_until < meta.today ? tag('Ran out') : tag('Open'))
  : tag(q.status === 'ordered' ? 'Ordered' : 'Cancelled');

async function quotesPage() {
  const quotes = await api('quotes');
  return page('Quotations', button('New quotation', () => newQuote()),
    table(['Quotation', 'Customer', 'Valid until', 'Before VAT', 'Status'], quotes.map(q => [
      link(`#/quotes/${q.id}`, `Q${q.id}`), q.customer, code(q.valid_until), aed(q.subtotal), quoteStatus(q),
    ]), 'No quotations yet.'));
}

async function quotePage(id) {
  const { quote: q, customer: c, items, vat_pct } = await api(`quotes/${id}`);
  const vat = Math.round(q.subtotal * vat_pct / 100);
  const usable = q.status === 'open' && q.valid_until >= meta.today;
  const text = [`Quotation Q${q.id} from Vitals Drug Store LLC for ${c.name}`,
    ...items.map(i => `${i.name}: ${i.qty} x ${aed(i.price)}`), `Total with VAT: ${aed(q.subtotal + vat)}`, `Valid until ${q.valid_until}`].join('\n');
  return page(`Quotation Q${q.id}`, [
    usable && button('Turn into order', async () => {
      const r = await api(`quotes/${id}/order`, {});
      location.hash = `#/orders/${r.id}`;
    }),
    q.status === 'open' && c.phone && h('a', { class: 'button quiet', target: '_blank', rel: 'noopener', href: `https://wa.me/${c.phone.replace(/\D/g, '')}?text=${encodeURIComponent(text)}` }, 'Send on WhatsApp'),
    button('Print', () => window.print(), true),
    q.status === 'open' && button('Cancel quotation', async () => {
      if (!confirm(`Cancel quotation Q${q.id}?`)) return;
      await api(`quotes/${id}/cancel`, {});
      await render();
    }, true),
  ],
  h('div', { class: 'invoice stack' },
    h('div', {}, h('h2', {}, 'Quotation'), h('p', {}, 'Vitals Drug Store LLC'), h('p', {}, `Q${q.id}, ${q.created_at.slice(0, 10)}. Valid until ${q.valid_until}.`)),
    h('p', {}, h('b', {}, c.name), h('br'), [c.address, c.emirate, c.phone, c.trn && `TRN ${c.trn}`].filter(Boolean).join(', ')),
    table(['Medicine', 'Units', 'Price', 'Amount'], items.map(i => [[i.name, i.strength].filter(Boolean).join(' '), num(i.qty), aed(i.price), aed(i.qty * i.price)])),
    h('div', { class: 'totals num' }, h('p', {}, `Subtotal ${aed(q.subtotal)}`), h('p', {}, `VAT ${aed(vat)}`), h('p', {}, h('mark', {}, `Total ${aed(q.subtotal + vat)}`)))),
  h('p', {}, quoteStatus(q), ' ', q.order_id && link(`#/orders/${q.order_id}`, `Order #${q.order_id}`)));
}

// ---------- my account ----------
function accountPage() {
  const change = () => formDialog('Change password', [
    { name: 'current', label: 'Current password', type: 'password', required: true, autocomplete: 'current-password' },
    { name: 'password', label: 'New password (10 characters or more)', type: 'password', required: true, minlength: 10, autocomplete: 'new-password' },
    { name: 'again', label: 'New password again', type: 'password', required: true, autocomplete: 'new-password' },
  ], 'Change password', async v => {
    if (v.password !== v.again) throw new Error('The two new passwords are not the same.');
    await api('account/password', v);
    toast('Password changed. Other devices have been signed out.');
  });
  const ask = { name: 'password', label: 'Your password', type: 'password', required: true, autocomplete: 'current-password' };
  const confirmStep = ({ secret, image }) => formDialogStay('Scan with your authenticator app', [
    h('p', {}, 'Open Google Authenticator or Microsoft Authenticator, add an account, and scan this.'),
    h('img', { class: 'qr', src: image, alt: 'QR code for your authenticator app' }),
    h('p', {}, 'Or type this key: ', code(secret)),
    field({ name: 'code', label: '6-digit code from the app', required: true, inputmode: 'numeric', autocomplete: 'one-time-code' }),
  ], 'Turn on', async v => showBackup((await api('account/two-step/confirm', v)).backup));
  const showBackup = backup => formDialogStay('Save your backup codes', [
    h('p', {}, 'If you lose your phone, each of these works once instead of the app code. Write them down now; they are not shown again.'),
    h('p', {}, backup.map(c => h('div', {}, code(c)))),
  ], 'I have saved them', async () => { me.two_step = 1; closeDialog(); await render(); });
  const start = () => formDialogStay('Turn on two-step sign-in', [field(ask)], 'Continue', async v => confirmStep(await api('account/two-step/start', v)));
  const off = () => formDialog('Turn off two-step sign-in', [ask], 'Turn off', async v => { await api('account/two-step/off', v); me.two_step = 0; });
  return page('My account', null,
    h('p', {}, me.name, h('br'), h('small', {}, me.email)),
    section('Password', h('div', {}, button('Change password', change))),
    section('Two-step sign-in',
      h('p', {}, me.two_step ? 'On. Signing in needs your password and a code from your phone.' : 'Off. Turning it on means a stolen password alone is not enough to sign in.'),
      h('div', {}, me.two_step ? button('Turn off', off, true) : button('Turn on', start))));
}

// ---------- shipments ----------
async function newShipment() {
  const [suppliers, medicines] = await Promise.all([api('suppliers'), api('medicines')]);
  if (!suppliers.length || !medicines.length) return toast('Add a supplier and a medicine first.');
  const items = lines(() => [
    { name: 'medicine_id', label: 'Medicine', type: 'select', required: true, options: [['', 'Choose'], ...medicines.map(m => [m.id, m.name])] },
    { name: 'qty', label: 'Units', type: 'number', min: 1, required: true },
    { name: 'cost', label: 'Cost per unit (AED)', type: 'number', min: 0, step: '0.01' },
  ]);
  const head = h('div', { class: 'row' }, [
    { name: 'supplier_id', label: 'Supplier', type: 'select', required: true, options: [['', 'Choose'], ...suppliers.map(s => [s.id, s.name])] },
    { name: 'expected', label: 'Expected date', type: 'date' },
    { name: 'tracking', label: 'Tracking number' },
  ].map(field));
  dialog('New incoming shipment', [head, items.el], 'Save shipment', () => api('shipments', { ...values(head), items: items.read() }));
}

function receive(s) {
  const rows = s.items.map(i => h('fieldset', { 'data-id': i.id }, h('legend', {}, `${i.medicine}: ${i.qty} units`), h('div', { class: 'row' }, [
    { name: 'batch_no', label: 'Batch number', required: true },
    { name: 'expiry', label: 'Expiry date', type: 'date', required: true },
  ].map(field))));
  dialog(`Receive shipment #${s.id}`, rows, 'Add to stock',
    () => api(`shipments/${s.id}/status`, { status: 'received', items: rows.map(r => ({ id: r.dataset.id, ...values(r) })) }));
}

const supplierForm = () => formDialog('Add supplier', [
  { name: 'name', label: 'Supplier name', required: true }, { name: 'contact', label: 'Contact person' },
  { name: 'phone', label: 'Phone', type: 'tel' }, { name: 'email', label: 'Email', type: 'email' },
], 'Save supplier', v => api('suppliers', v));

async function shipmentsPage() {
  const [shipments, suppliers, reorder] = await Promise.all([api('shipments'), api('suppliers'), can('warehouse') ? api('reorder') : null]);
  const move = (s, status) => async () => {
    if (status === 'cancelled' && !confirm(`Cancel shipment #${s.id}?`)) return;
    await api(`shipments/${s.id}/status`, { status });
    await render();
  };
  return page('Incoming shipments', can('warehouse') && [button('New shipment', newShipment), button('Add supplier', supplierForm, true)],
    table(['Shipment', 'Supplier', 'Medicines', 'Expected', 'Status', ''], shipments.map(s => [
      `#${s.id}`, s.supplier, s.items.map(i => h('div', {}, `${i.medicine} × ${i.qty}`)),
      h('span', {}, code(s.expected ?? 'not set'), s.tracking && h('div', {}, code(s.tracking))),
      tag(s.status),
      can('warehouse') && ['ordered', 'shipped'].includes(s.status) ? h('div', { class: 'actions' },
        button('Receive', () => receive(s)), s.status === 'ordered' && button('Shipped', move(s, 'shipped'), true), button('Cancel', move(s, 'cancelled'), true)) : '',
    ]), 'No shipments yet.'),
    reorder && section('Suggested to order now',
      h('small', {}, `Based on recent sales. Covers a ${meta.settings.lead_days}-day delivery wait plus ${meta.settings.cover_days} days of stock, on top of the warning level.`),
      table(['Medicine', 'Available', 'On the way', 'Sold per 30 days', 'Stock lasts', 'Order'], reorder.map(x => [
        link(`#/medicines/${x.id}`, x.name), num(x.available), num(x.incoming), num(x.sold_30d),
        x.days_left === null ? 'No recent sales' : `${x.days_left} days`, num(x.order),
      ]), 'Nothing needs ordering.')),
    section('Suppliers', table(['Name', 'Contact', 'Phone', 'Email'], suppliers.map(s => [s.name, s.contact ?? '', s.phone ?? '', s.email ?? '']))));
}

// ---------- customers ----------
const customerFields = (c = {}) => [
  { name: 'name', label: 'Business name', value: c.name, required: true },
  { name: 'type', label: 'Type', type: 'select', value: c.type ?? 'pharmacy', options: opts('pharmacy', 'clinic', 'hospital', 'distributor', 'other') },
  { name: 'status', label: 'Stage', type: 'select', value: c.status ?? 'lead', options: opts('lead', 'active', 'inactive') },
  { name: 'contact', label: 'Contact person', value: c.contact },
  { name: 'phone', label: 'Phone (WhatsApp)', type: 'tel', value: c.phone },
  { name: 'email', label: 'Email', type: 'email', value: c.email },
  { name: 'address', label: 'Address', value: c.address },
  { name: 'emirate', label: 'Emirate', type: 'select', value: c.emirate, options: [['', 'Not set'], ...['Abu Dhabi', 'Dubai', 'Sharjah', 'Ajman', 'Umm Al Quwain', 'Ras Al Khaimah', 'Fujairah'].map(e => [e, e])] },
  { name: 'trn', label: 'Tax registration number (TRN)', value: c.trn },
  { name: 'licence_no', label: 'Trade or pharmacy licence number', value: c.licence_no },
  { name: 'licence_expiry', label: 'Licence expiry date', type: 'date', value: c.licence_expiry, hint: 'Orders are blocked after this date' },
  ...(me.role === 'admin' ? [
    { name: 'credit_limit', label: 'Credit limit (AED)', type: 'number', min: 0, step: '0.01', value: c.credit_limit == null ? '' : c.credit_limit / 100, hint: 'Most they can owe. Blank = no limit' },
    { name: 'payment_days', label: 'Days to pay after delivery', type: 'number', min: 0, max: 365, value: c.payment_days ?? '', hint: `Blank = ${meta.settings.payment_days} days` },
  ] : []),
  { name: 'rep_id', label: 'Sales representative', type: 'select', value: c.rep_id, options: repOptions() },
  { name: 'consent', label: 'Agreed to receive offers', type: 'checkbox', value: c.consent },
];

async function showQr(ref, who) {
  const { link: url, image } = await api(`qr${ref ? `?ref=${ref}` : ''}`);
  dialog(who ? `Referral code: ${who}` : 'Sign-up code', [h('img', { class: 'qr', src: image, alt: 'QR code for the sign-up form' }), h('p', {}, code(url))],
    'Done', async () => {});
}

// Within 60 days of expiry counts as "soon", matching the dashboard list.
const licenceTag = c => {
  if (!c.licence_expiry) return null;
  if (c.licence_expiry < meta.today) return tag('Licence expired, orders blocked', true);
  const days = (Date.parse(c.licence_expiry) - Date.parse(meta.today)) / 864e5;
  return days <= 60 ? tag(days ? `Licence ends in ${days} days` : 'Licence ends today', true) : null;
};

async function customersPage() {
  const all = await api('customers');
  const out = h('div');
  const q = h('input', { type: 'search', placeholder: 'Search name or phone', 'aria-label': 'Search customers', oninput: () => draw() });
  const seg = h('select', { 'aria-label': 'Segment', onchange: () => draw() }, [['', 'All segments'], ...['No orders yet', 'Active', 'At risk', 'Lapsed'].map(x => [x, x])].map(([v, t]) => h('option', { value: v }, t)));
  function draw() {
    const rows = all.filter(c => `${c.name} ${c.phone}`.toLowerCase().includes(q.value.toLowerCase()) && (!seg.value || c.segment === seg.value));
    out.replaceChildren(table(['Customer', 'Type', 'Segment', 'Tier', 'Points', 'Representative'], rows.map(c => [
      h('span', {}, link(`#/customers/${c.id}`, c.name), ' ', c.status === 'lead' ? tag('Lead') : null, ' ', licenceTag(c)),
      c.type, c.segment, c.tier, num(c.points), c.rep ?? 'Not assigned',
    ]), 'No customers found.'));
  }
  draw();
  return page('Customers', [can('sales') && button('Add customer', () => formDialog('Add customer', customerFields(), 'Save customer', v => api('customers', v))),
    button('Sign-up QR code', () => showQr(), true)], h('div', { class: 'row' }, q, seg), out);
}

const taskFields = () => [
  { name: 'title', label: 'What needs doing', required: true },
  { name: 'due', label: 'Due date', type: 'date', value: meta.today },
  { name: 'rep_id', label: 'Who', type: 'select', value: me.role === 'warehouse' ? '' : me.id, options: repOptions() },
];
const taskTable = (tasks, withCustomer) => table(['Task', ...(withCustomer ? ['Customer'] : []), 'Due', ''], tasks.map(t => [
  t.title, ...(withCustomer ? [t.customer_id ? link(`#/customers/${t.customer_id}`, t.customer) : ''] : []),
  h('span', {}, code(t.due ?? 'no date'), ' ', !t.done && t.due && t.due < meta.today ? tag('Overdue', true) : !t.done && t.due === meta.today ? tag('Due today', true) : null),
  t.done ? tag('Done') : can('sales') ? button('Mark done', async () => { await api(`tasks/${t.id}`, { done: 1 }, 'PATCH'); await render(); }, true) : '',
]), 'No tasks.');

async function customerPage(id) {
  const { customer: c, orders, interactions, tasks, points } = await api(`customers/${id}`);
  return page(c.name, [
    can('sales') && button('New order', () => newOrder(id)),
    can('sales') && button('New quotation', () => newQuote(id), true),
    can('sales') && button('Log contact', () => formDialog('Log contact', [
      { name: 'kind', label: 'How', type: 'select', options: opts('call', 'visit', 'whatsapp', 'email', 'note') },
      { name: 'body', label: 'What was said', type: 'textarea', required: true },
    ], 'Save', v => api('interactions', { ...v, customer_id: id })), true),
    can('sales') && button('Add task', () => formDialog('Add task', taskFields(), 'Save task', v => api('tasks', { ...v, customer_id: id })), true),
    can('sales') && button('Edit', () => formDialog('Edit customer', customerFields(c), 'Save changes', v => api(`customers/${id}`, v, 'PATCH')), true),
    button('Referral QR', () => showQr(id, c.name), true),
  ],
  h('p', {}, [c.contact, c.phone, c.email, c.address, c.emirate].filter(Boolean).join(', ')),
  h('p', {}, c.licence_expiry ? [`Licence ${c.licence_no || '(no number)'}, expires `, code(c.licence_expiry), ' ', licenceTag(c)] : tag('No licence expiry on file')),
  tiles([['Segment', c.segment], ['Loyalty tier', c.tier], ['Points balance', num(c.points)], ['Orders', num(c.orders)],
    ['Unpaid', aed(c.owing)], ['Credit limit', c.credit_limit == null ? 'No limit' : aed(c.credit_limit)]]),
  section('Order history', orderTable(orders)),
  section('Tasks and follow-ups', taskTable(tasks)),
  section('Contact history', table(['When', 'How', 'Notes', 'Who'], interactions.map(i => [code(i.at.slice(0, 16)), i.kind, h('blockquote', {}, i.body), i.user ?? 'WhatsApp bot']))),
  section('Loyalty history', table(['When', 'Points', 'Why', 'Expires'], points.map(p => [code(p.at.slice(0, 10)), code(p.delta > 0 ? `+${p.delta}` : String(p.delta)), p.reason, code(p.expires ?? '')]))));
}

// ---------- pipeline, tasks, messages ----------
async function pipelinePage() {
  const [deals, customers] = await Promise.all([api('deals'), api('customers')]);
  const stages = ['new', 'qualified', 'proposal', 'won', 'lost'];
  const add = () => formDialog('New opportunity', [
    { name: 'customer_id', label: 'Customer', type: 'select', required: true, options: [['', 'Choose'], ...customers.map(c => [c.id, c.name])] },
    { name: 'title', label: 'Opportunity', required: true },
    { name: 'value', label: 'Expected value (AED)', type: 'number', min: 0, step: '0.01' },
    { name: 'rep_id', label: 'Sales representative', type: 'select', value: me.id, options: repOptions() },
  ], 'Save', v => api('deals', v));
  return page('Sales pipeline', can('sales') && button('New opportunity', add),
    tiles(stages.slice(0, 4).map(s => { const list = deals.filter(x => x.stage === s); return [`${opts(s)[0][1]} (${list.length})`, aed(list.reduce((n, x) => n + x.value, 0))]; })),
    table(['Opportunity', 'Customer', 'Value', 'Representative', 'Stage'], deals.map(x => [
      x.title, link(`#/customers/${x.customer_id}`, x.customer), aed(x.value), x.rep ?? 'Not assigned',
      can('sales') ? h('select', { 'aria-label': `Stage of ${x.title}`, onchange: e => attempt(async () => { await api(`deals/${x.id}`, { stage: e.target.value }, 'PATCH'); await render(); }) },
        opts(...stages).map(([v, t]) => h('option', { value: v, selected: v === x.stage }, t))) : x.stage,
    ])));
}

async function tasksPage() {
  const tasks = await api('tasks');
  return page('Follow-ups', can('sales') && button('Add task', () => formDialog('Add task', taskFields(), 'Save task', v => api('tasks', v))),
    taskTable(tasks.filter(t => !t.done), true), section('Done', taskTable(tasks.filter(t => t.done).slice(-20), true)));
}

async function messagesPage() {
  const messages = await api('messages');
  const campaign = () => formDialog('New campaign', [
    { name: 'segment', label: 'Send to', type: 'select', options: [['', 'Everyone who agreed to offers'], ...['No orders yet', 'Active', 'At risk', 'Lapsed'].map(x => [x, x])] },
    { name: 'body', label: 'Message', type: 'textarea', required: true },
  ], 'Add to queue', v => api('broadcast', v));
  const sent = m => async () => { await api(`messages/${m.id}/sent`, {}); await render(); };
  const open = m => {
    if (m.phone) return h('a', { class: 'button quiet', target: '_blank', rel: 'noopener', href: `https://wa.me/${m.phone.replace(/\D/g, '')}?text=${encodeURIComponent(m.body)}` }, 'Open WhatsApp');
    return m.email ? h('a', { class: 'button quiet', href: `mailto:${m.email}?body=${encodeURIComponent(m.body)}` }, 'Open email') : h('small', {}, 'No contact details');
  };
  return page('Messages', button('New campaign', campaign),
    h('p', { class: 'hint' }, 'Nothing is sent automatically yet. Open a message, send it from your own WhatsApp or email, then mark it sent.'),
    table(['Customer', 'Kind', 'Message', ''], messages.map(m => [
      link(`#/customers/${m.customer_id}`, m.customer), m.kind, h('blockquote', {}, m.body),
      m.status === 'sent' ? tag('Sent') : h('div', { class: 'actions' }, open(m), button('Mark sent', sent(m), true)),
    ]), 'No messages waiting.'));
}

// ---------- dashboard and settings ----------
const LABELS = {
  customers: 'Customers', new_leads_30d: 'New leads, 30 days', leads_converted_pct: 'Leads converted', orders: 'Orders', open_orders: 'Orders to deliver',
  repeat_customers: 'Repeat customers', sales_aed: 'Delivered sales', average_order_aed: 'Average order', unpaid_aed: 'Unpaid', stock_value_cost_aed: 'Stock value at cost',
  whatsapp_enquiries: 'WhatsApp enquiries', loyalty_members: 'Loyalty members', active_loyalty_members_90d: 'Active members, 90 days', points_issued: 'Points issued', points_redeemed: 'Points redeemed',
};
// Charts have one series each, so one colour and no legend. Every value is also written as text.
const compact = n => Intl.NumberFormat('en', { notation: 'compact', maximumFractionDigits: 1 }).format(n);
const bar = (side, share) => {
  const el = h('i', { 'aria-hidden': 'true' });
  el.style[side] = `${share * 100}%`; // set from script: the security policy blocks style attributes
  return el;
};
const chartCard = (title, note, rows, body, empty) => h('section', { class: 'chart' },
  h('h2', {}, title), h('small', {}, note), rows.length ? body : h('p', { class: 'empty' }, empty));

function columns(title, note, rows) {
  const max = Math.max(...rows.map(r => r.value));
  return chartCard(title, note, max ? rows : [], h('ul', { class: 'columns' }, rows.map(r =>
    h('li', { title: `${r.label}: ${r.text}` },
      h('span', { class: 'plot' }, h('span', { class: 'num' }, r.value ? compact(r.value) : '0'), bar('height', r.value / (max || 1))),
      h('span', {}, r.label)))), 'No delivered sales yet.');
}

function bars(title, note, rows, empty) {
  const max = Math.max(...rows.map(r => r.value), 1);
  return chartCard(title, note, rows, h('ul', { class: 'bars' }, rows.map(r =>
    h('li', { title: `${r.label}: ${r.text}` },
      h('span', {}, r.label, r.flag && [' ', tag(r.flag, true)]),
      h('span', { class: 'num' }, r.text),
      h('span', { class: 'track' }, bar('width', Math.max(r.value, 0) / max))))), empty);
}

function dashboardCharts(r) {
  const monthName = m => new Date(`${m}-01T00:00:00Z`).toLocaleDateString('en', { month: 'short', timeZone: 'UTC' });
  const units = n => `${n.toLocaleString('en-AE')} units`;
  return h('div', { class: 'charts' },
    columns('Sales by month', 'Delivered orders, AED, last 6 months',
      r.monthly_sales.map(x => ({ label: monthName(x.month), value: x.sales_aed, text: aed(x.sales_aed * 100) }))),
    bars('Stock available', 'Units free to sell, up to 8 medicines with the most',
      r.stock_levels.slice(0, 8).map(x => ({ label: x.name, value: x.available, text: units(x.available), flag: x.low && 'Low' })), 'No medicines yet.'),
    bars('Top medicines', 'Value delivered to date, AED',
      [...r.top_medicines].sort((a, b) => b.value_aed - a.value_aed).slice(0, 8)
        .map(x => ({ label: x.name, value: x.value_aed, text: `${aed(x.value_aed * 100)} (${units(x.units)})` })), 'No deliveries yet.'),
    bars('Sales pipeline', 'Expected value by stage, AED', ['new', 'qualified', 'proposal', 'won'].flatMap(stage => r.pipeline.filter(x => x.stage === stage))
      .map(x => ({ label: `${x.stage[0].toUpperCase()}${x.stage.slice(1)} (${x.deals})`, value: x.value_aed, text: aed(x.value_aed * 100) })), 'No opportunities yet.'));
}

async function dashboardPage() {
  const r = await api('reports');
  const show = (k, v) => k.endsWith('_aed') ? aed(v * 100) : k.endsWith('_pct') ? `${v}%` : num(v);
  return page('Dashboard', null,
    section('Needs attention',
      table(['Medicine', 'Available', 'Warning level'], r.low_stock.map(m => [h('span', {}, link(`#/medicines/${m.id}`, m.name), ' ', tag(m.available <= 0 ? 'Out of stock' : 'Reorder now', true)), num(m.available), num(m.reorder_level)]), 'No medicine is running low.'),
      table(['Overdue payment', 'Order', 'Due', 'Owed'], r.overdue.map(x => [
        link(`#/customers/${x.customer_id}`, x.customer), link(`#/orders/${x.id}`, `#${x.id}`), h('span', {}, code(x.due), ' ', tag('Overdue', true)), aed(x.owed),
      ]), 'No payment is overdue.'),
      table(['Customer licences', 'Licence number', 'Expiry'], r.licences.map(c => [h('span', {}, link(`#/customers/${c.id}`, c.name), ' ', licenceTag(c)), code(c.licence_no), code(c.licence_expiry)]), 'No customer licence ends in the next 60 days.'),
      table(['Expiring within 90 days', 'Batch', 'Expiry', 'Units'], r.expiring.map(e => [h('span', {}, e.name, ' ', tag(e.expiry <= meta.today ? 'Expired' : 'Sell first', true)), code(e.batch_no), code(e.expiry), num(e.qty)]), 'Nothing expires in the next 90 days.')),
    dashboardCharts(r),
    section('Business', tiles(Object.entries(r.totals).map(([k, v]) => [LABELS[k], show(k, v)]))),
    section('Sales representatives', table(['Name', 'Delivered orders', 'Sales', 'Open tasks'], r.reps.map(x => [x.name, num(x.orders), aed(x.sales_aed * 100), num(x.open_tasks)]))));
}

const SETTING_LABELS = {
  vat_pct: 'VAT (%)', bulk_min_aed: 'Bulk order starts at (AED)', aed_per_point: 'AED spent per point', point_value_fils: 'Value of one point (fils)',
  expiry_days: 'Points last (days)', max_redeem_pct: 'Most of an order payable with points (%)', referral_points: 'Referral bonus (points)',
  payment_days: 'Days to pay after delivery', quote_days: 'Quotations are valid (days)', lead_days: 'Supplier delivery takes (days)', cover_days: 'Order enough stock for (days)',
  silver_aed: 'Silver tier: yearly spend (AED)', gold_aed: 'Gold tier: yearly spend (AED)', silver_mult: 'Silver points multiplier', gold_mult: 'Gold points multiplier',
};
function importCsv(kind, columns) {
  const file = h('input', { type: 'file', accept: '.csv,text/csv', required: true });
  dialog(`Import ${kind}`, [h('p', { class: 'hint' }, 'First row must be the column names: ', code(columns)), h('label', {}, 'CSV file', file)], 'Import', async () => {
    const r = await api(`import/${kind}`, { csv: await file.files[0].text() });
    toast(`${r.added} rows imported. ${r.errors.length} skipped.${r.errors[0] ? ` ${r.errors[0]}` : ''}`);
  });
}
async function exportCsv(name) {
  const { csv } = await api(`export/${name}`);
  const a = h('a', { href: URL.createObjectURL(new Blob([csv], { type: 'text/csv' })), download: `vitals-${name}.csv` });
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

async function settingsPage() {
  const form = h('div', { class: 'row' }, Object.entries(SETTING_LABELS).map(([name, label]) => field({ name, label, type: 'number', min: 0, step: 'any', value: meta.settings[name] })));
  const addUser = () => formDialog('Add staff login', [
    { name: 'name', label: 'Name', required: true }, { name: 'email', label: 'Email', type: 'email', required: true },
    { name: 'password', label: 'Password (10 characters or more)', type: 'password', required: true, minlength: 10, autocomplete: 'new-password' },
    { name: 'role', label: 'Role', type: 'select', options: [['sales', 'Sales: customers and orders'], ['warehouse', 'Warehouse: stock and deliveries'], ['admin', 'Administrator: everything']] },
  ], 'Create login', v => api('users', v));
  return page('Settings', null,
    section('Loyalty, tax, payments and ordering', form, h('div', {}, button('Save settings', async () => { await api('settings', values(form)); toast('Settings saved.'); await render(); }))),
    section('Staff', table(['Name', 'Email', 'Role', 'Two-step sign-in', ''], meta.users.map(u => [u.name, u.email, u.role, u.two_step ? 'On' : 'Off',
      u.id === me.id ? 'You' : h('div', { class: 'actions' },
        button('Reset sign-in', () => formDialog(`Reset sign-in: ${u.name}`, [
          { name: 'password', label: 'New password (10 characters or more)', type: 'password', required: true, minlength: 10, autocomplete: 'new-password', hint: 'Also turns off their two-step sign-in and signs them out' },
        ], 'Reset', v => api(`users/${u.id}/reset`, v)), true),
        button(u.active ? 'Switch off' : 'Switch on', async () => { await api(`users/${u.id}/active`, { active: !u.active }); await render(); }, true))])),
      h('div', {}, button('Add staff login', addUser))),
    section('Bring data in', h('div', { class: 'actions' },
      button('Import medicines and stock', () => importCsv('medicines', 'name,composition,strength,form,manufacturer,pack,price,reorder_level,quantity,batch_no,expiry,cost'), true),
      button('Import customers', () => importCsv('customers', 'name,type,contact,phone,email,address,emirate,trn,licence_no,licence_expiry'), true))),
    section('Take data out', h('div', { class: 'actions' }, ['stock', 'customers', 'orders', 'movements', 'points'].map(n => button(`Export ${n}`, () => exportCsv(n), true)))),
    section('Connections',
      h('p', {}, `Composition search: ${meta.ai_lookup ? 'AI web search is on.' : 'free US database only. Add ANTHROPIC_API_KEY on the server for UAE brands.'}`),
      h('p', {}, `WhatsApp bot feed: ${meta.bot_ready ? 'on.' : 'off. Set BOT_API_KEY on the server when the bot is ready.'}`)));
}

// ---------- shell ----------
const PAGES = [
  ['dashboard', 'Dashboard', dashboardPage], ['medicines', 'Stock', medicinesPage, medicinePage], ['orders', 'Orders', ordersPage, orderPage],
  ['scan', 'Scan stock', scanPage, null, ['warehouse']],
  ['batches', null, medicinesPage, batchPage],
  ['quotes', 'Quotations', quotesPage, quotePage, ['sales']],
  ['shipments', 'Shipments', shipmentsPage], ['customers', 'Customers', customersPage, customerPage], ['pipeline', 'Pipeline', pipelinePage],
  ['tasks', 'Follow-ups', tasksPage], ['messages', 'Messages', messagesPage, null, ['sales']], ['settings', 'Settings', settingsPage, null, []],
  ['account', 'My account', accountPage],
];

function loginPage() {
  const error = h('p', { class: 'error', role: 'alert' });
  const second = h('div');
  return h('div', { class: 'centre' }, h('form', { class: 'card', onsubmit: async e => {
    e.preventDefault();
    try { await api('login', values(e.target)); await start(); } catch (err) {
      error.textContent = err.message;
      if (err.needCode && !second.firstChild) {
        second.append(field({ name: 'code', label: 'Code from your app, or a backup code', required: true, autocomplete: 'one-time-code' }));
        second.querySelector('input').focus();
      }
    }
  } }, h('h1', {}, 'Vitals CRM'), field({ name: 'email', label: 'Email', type: 'email', required: true, autocomplete: 'username' }),
  field({ name: 'password', label: 'Password', type: 'password', required: true, autocomplete: 'current-password' }), second, error, h('button', { type: 'submit' }, 'Sign in')));
}

let drawing = 0, shown;
async function render() {
  const turn = ++drawing;
  if (!me) return $('#app').replaceChildren(loginPage());
  const [, name = 'dashboard', id] = location.hash.split('/');
  const allowed = PAGES.filter(p => !p[4] || can(...p[4]));
  const [key, , list, detail] = allowed.find(p => p[0] === name) ?? allowed[0];
  let content;
  try {
    meta = await api('meta');
    content = id && detail ? await detail(Number(id)) : await list();
  } catch (e) {
    content = page('Could not load this page', null, h('p', { class: 'error' }, e.message));
  }
  if (turn !== drawing || !me) return; // a newer navigation won
  $('#app').replaceChildren(h('div', { class: 'shell' },
    h('nav', { 'aria-label': 'Main' }, h('strong', {}, 'Vitals CRM'),
      allowed.filter(p => p[1]).map(([k, label]) => h('a', { href: `#/${k}`, 'aria-current': k === key && 'page' }, label)),
      h('button', { type: 'button', class: 'end', onclick: () => attempt(async () => { await api('logout', {}); me = null; render(); }) }, 'Sign out')),
    // animate on arriving at a screen, not each time it redraws after a save
    h('main', { class: shown !== location.hash && 'enter' }, content)));
  shown = location.hash;
}

async function start() {
  try { me = await api('me'); } catch { me = null; }
  await render();
}
window.addEventListener('hashchange', () => { closeDialog(); render(); });
start();
