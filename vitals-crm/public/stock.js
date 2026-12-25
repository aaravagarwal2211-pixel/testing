// Stock, batches, scanning, and shipments coming in.
import { productKey, batchKey, readBarcode } from './barcode.js';
import { app, h, api, can, isAdmin, aed, num, tag, code, link, signed, when, day, toast, attempt, button, table, section, page, tiles, matches,
  choices, field, values, dialog, formDialog, repeat, row } from './ui.js';

// ---------- medicines ----------
function medicineFields(m = {}) {
  return [
    { name: 'composition', label: 'Composition', type: 'textarea', value: m.composition, required: true },
    { name: 'strength', label: 'Strength', value: m.strength },
    { name: 'form', label: 'Form', value: m.form },
    { name: 'manufacturer', label: 'Manufacturer', value: m.manufacturer },
    { name: 'pack', label: 'Pack (what one unit is)', value: m.pack, hint: 'For example: box of 20 tablets' },
    ...(m.id && !isAdmin() ? [] : [{ name: 'price', label: 'Selling price per unit, before VAT (AED)', type: 'number', min: 0, step: '0.01', value: m.price === undefined ? '' : m.price / 100, required: true }]),
    ...(isAdmin() ? [{ name: 'vat_pct', label: 'VAT rate for this medicine (%)', type: 'number', min: 0, max: 100, step: '0.01', value: m.vat_pct ?? '', hint: `Blank = the usual ${app.meta.settings.vat_pct}%. Ask the accountant which medicines are 0%` }] : []),
    { name: 'barcode', label: 'Barcode number', value: m.barcode, hint: 'Filled in by Scan stock, or type it from the box' },
    { name: 'reorder_level', label: 'Warn when available is at or below', type: 'number', min: 0, value: m.reorder_level ?? 0 },
  ];
}

function newMedicine() {
  const found = h('div', { class: 'stack', 'aria-live': 'polite' });
  const details = h('div', { class: 'stack' }, medicineFields().map(field));
  const nameField = field({ name: 'name', label: 'Medicine name', required: true });
  let source = 'Typed by staff';
  const use = s => {
    for (const key of ['composition', 'strength', 'form', 'manufacturer']) if (s[key]) details.querySelector(`[name=${key}]`).value = s[key];
    source = s.via;
    found.replaceChildren(
      h('p', { class: 'error' }, `Filled in from ${s.via}. Check it against the pack before saving.`),
      h('small', {}, s.sources.filter(u => u.startsWith('https://')).slice(0, 3).map(u => h('div', {}, h('a', { href: u, target: '_blank', rel: 'noopener' }, new URL(u).hostname)))));
  };
  const search = button('Find composition', async () => {
    found.replaceChildren(h('p', { class: 'hint' }, 'Searching. This can take up to a minute.'));
    try {
      const { suggestions } = await api('lookup', { name: nameField.querySelector('input').value });
      if (!suggestions.length) found.replaceChildren(h('p', { class: 'error' }, 'Nothing reliable found. Type the composition from the pack.'));
      else if (suggestions.length === 1) use(suggestions[0]);
      else found.replaceChildren(h('p', {}, 'More than one was found. Choose the one on your pack:'),
        ...suggestions.map(s => h('div', {}, h('button', { type: 'button', class: 'quiet wrap', onclick: () => use(s) }, [s.composition, s.form].filter(Boolean).join(', ')))));
    } catch (e) { found.replaceChildren(h('p', { class: 'error' }, e.message)); }
  }, true);
  const stockFields = h('fieldset', {}, h('legend', {}, 'Stock in hand now (optional)'), row([
    { name: 'qty', label: 'Quantity (units)', type: 'number', min: 1 },
    { name: 'batch_no', label: 'Batch number' },
    { name: 'expiry', label: 'Expiry date', type: 'date' },
    { name: 'cost', label: 'Cost per unit (AED)', type: 'number', min: 0, step: '0.01' },
  ]));
  const check = field({ name: 'confirmed', label: 'I have checked the composition against the pack', type: 'checkbox' });
  dialog('Add medicine', [nameField, h('div', {}, search), found, details, stockFields, check], 'Save medicine', async v => {
    if (!v.confirmed) throw new Error('Check the composition, then tick the box.');
    if ((v.qty || v.batch_no || v.expiry) && !(v.qty && v.batch_no && v.expiry)) throw new Error('Stock needs a quantity, a batch number and an expiry date.');
    const { qty, batch_no, expiry, cost, confirmed, ...medicine } = v;
    const { id } = await api('medicines', { ...medicine, source });
    if (qty) {
      // The medicine is saved at this point, so report a stock problem separately.
      try { await api('stock', { medicine_id: id, qty, batch_no, expiry, cost }); }
      catch (e) { toast(`Medicine saved, but stock was not added: ${e.message}`); }
    }
    location.hash = `#/medicines/${id}`;
  });
}

const stockTags = m => (m.archived ? [tag('No longer sold')] : [
  m.available <= 0 ? tag('Out of stock', true) : m.available <= m.reorder_level ? tag('Low, reorder now', true) : null,
  m.price === 0 ? tag('No price yet', true) : null,
  m.expired > 0 ? tag(`${m.expired} expired, remove`, true) : null,
  m.recalled > 0 ? tag(`${m.recalled} recalled, do not sell`, true) : null,
]).filter(Boolean).flatMap(t => [' ', t]);

export async function medicinesPage() {
  const all = await api('medicines');
  const out = h('div');
  const search = h('input', { type: 'search', placeholder: 'Search by name or composition', 'aria-label': 'Search stock', oninput: () => draw() });
  const show = h('select', { 'aria-label': 'Which medicines', onchange: () => draw() }, [['', 'All sold now'], ['low', 'Low or out of stock'], ['blocked', 'Expired or recalled units'], ['archived', 'No longer sold']].map(([v, t]) => h('option', { value: v }, t)));
  const wanted = { '': m => !m.archived, low: m => !m.archived && m.available <= m.reorder_level, blocked: m => m.expired > 0 || m.recalled > 0, archived: m => m.archived };
  const draw = () => {
    const rows = all.filter(m => wanted[show.value](m) && matches(`${m.name} ${m.composition} ${m.strength ?? ''} ${m.barcode ?? ''}`, search.value));
    out.replaceChildren(table(['Medicine', 'Composition', 'Price', 'Available', 'Reserved', 'Next expiry'], rows.map(m => () => [
      h('span', {}, link(`#/medicines/${m.id}`, m.name), stockTags(m)),
      m.composition, aed(m.price), num(m.available), num(m.reserved), code(m.next_expiry ?? 'none'),
    ]), 'No medicines found.'));
  };
  draw();
  return page('Stock', can('warehouse') && [button('Add medicine', newMedicine), h('a', { class: 'button quiet', href: '#/scan' }, 'Scan stock')], h('div', { class: 'row' }, search, show), out);
}

const FIELD_NAMES = { added: 'Added', price: 'Price', vat_pct: 'VAT rate', composition: 'Composition', name: 'Name', reorder_level: 'Warning level', archived: 'No longer sold', source: 'Composition source' };

export async function medicinePage(id) {
  const { medicine: m, batches, movements, changes } = await api(`medicines/${id}`);
  const edit = () => formDialog('Edit medicine', [{ name: 'name', label: 'Medicine name', value: m.name, required: true }, ...medicineFields(m)], 'Save changes',
    (_, changed) => api(`medicines/${id}`, changed, 'PATCH'));
  const add = () => formDialog(`Add stock: ${m.name}`, [
    { name: 'qty', label: 'Quantity (units)', type: 'number', min: 1, required: true },
    { name: 'batch_no', label: 'Batch number', required: true },
    { name: 'expiry', label: 'Expiry date', type: 'date', required: true },
    { name: 'cost', label: 'Cost per unit (AED)', type: 'number', min: 0, step: '0.01' },
  ], 'Add stock', v => api('stock', { ...v, medicine_id: id }));
  const correct = b => formDialog(`Take out or put back units, batch ${b.batch_no}`, [
    { name: 'delta', label: 'Change in units (use a minus sign to take out)', required: true, inputmode: 'text', pattern: '[+\\-]?[0-9]+', title: 'A whole number, such as -5' },
    { name: 'reason', label: 'Reason', required: true, hint: 'For example: damaged, expired and destroyed, found on another shelf' },
  ], 'Save', v => api(`batches/${b.id}/adjust`, v));
  const count = b => formDialog(`Count batch ${b.batch_no}`, [
    { name: 'counted', label: 'Units on the shelf now', type: 'number', min: 0, required: true, hint: 'Units already out for delivery are allowed for' },
  ], 'Save count', v => api('stock/count', { ...v, medicine_id: id, batch_no: b.batch_no }));
  const archive = async () => {
    if (!m.archived && !confirm(`Stop selling ${m.name}? It stays in the records and can be sold again later.`)) return;
    await api(`medicines/${id}`, { archived: m.archived ? 0 : 1 }, 'PATCH');
    await app.redraw();
  };
  const sorted = [...batches.filter(b => b.qty), ...batches.filter(b => !b.qty)];
  return page(m.name, can('warehouse') && [button('Add stock', add), button('Edit', edit, true), isAdmin() && button(m.archived ? 'Sell again' : 'Stop selling', archive, true)],
    h('div', {}, h('p', {}, m.composition), h('small', {}, [m.strength, m.form, m.pack, m.manufacturer].filter(Boolean).join(', ')), h('p', {}, stockTags(m))),
    tiles([['Available to sell', num(m.available)], ['Reserved for orders', num(m.reserved)], ['In the building', num(m.on_hand - m.in_transit)],
      m.in_transit > 0 && ['Out for delivery', num(m.in_transit)], ['Price per unit, before VAT', aed(m.price)], ['VAT', `${m.vat_pct ?? app.meta.settings.vat_pct}%`]]),
    section('Batches', table(['Batch', 'Expiry', 'Units', 'Reserved', ''], sorted.map(b => [
      h('span', {}, code(b.batch_no), b.recalled_at ? [' ', tag('Recalled', true)] : null), h('span', {}, code(b.expiry), ' ', b.expiry <= app.meta.today && b.qty ? tag('Expired', true) : null),
      num(b.qty), num(b.reserved), h('div', { class: 'actions' }, can('warehouse') && [button('Count', () => count(b), true), button('Correct', () => correct(b), true)],
        h('a', { class: 'button quiet', href: `#/batches/${b.id}` }, 'Trace or recall')),
    ]), 'No stock has been added yet.', 20)),
    section('Stock history', table(['When', 'Batch', 'Change', 'Why', 'Who'], movements.map(v => [code(when(v.at)), code(v.batch_no), signed(v.delta), v.reason, v.user ?? 'System']), 'Nothing yet.', 20)),
    changes.length > 0 && section('Changes to details', table(['When', 'What', 'Was', 'Now', 'Who'], changes.map(x => {
      const show = v => (v === null ? 'blank' : x.field === 'price' ? aed(Number(v)) : x.field === 'archived' ? (v === '1' ? 'yes' : 'no') : v);
      return [code(when(x.at)), FIELD_NAMES[x.field] ?? x.field, x.field === 'added' ? '' : show(x.was), show(x.now), x.user ?? 'System'];
    }), '', 10)),
    m.source && h('small', {}, `Composition source: ${m.source}`));
}

export async function batchPage(id) {
  const { batch: b, buyers } = await api(`batches/${id}`);
  const recall = () => formDialog(`Recall batch ${b.batch_no}`, [
    { name: 'reason', label: 'Reason', required: true, hint: 'The batch stops being sold at once. Notices are queued for buyers; staff send them from Messages.' },
  ], 'Recall batch', async v => {
    const r = await api(`batches/${id}/recall`, v);
    toast(`Batch recalled. Notices queued: ${r.notified}.`);
  });
  const undo = async () => {
    if (!confirm(`Allow batch ${b.batch_no} to be sold again? Customers already told will be sent a correction.`)) return;
    await api(`batches/${id}/unrecall`, {});
    await app.redraw();
  };
  const reached = buyers.filter(x => x.status !== 'reserved'), out = buyers.filter(x => x.status === 'dispatched').reduce((n, x) => n + x.qty, 0);
  const returned = reached.reduce((n, x) => n + x.returned, 0);
  const state = x => {
    if (x.status === 'reserved') return tag(b.recalled_at ? 'Not sent: pick other batches' : 'Reserved, not sent', Boolean(b.recalled_at));
    if (x.returned >= x.qty) return tag('All returned');
    return b.recalled_at && x.returned ? tag(`${x.qty - x.returned} still out`, true) : { dispatched: 'Out for delivery', delivered: 'Delivered' }[x.status];
  };
  return page(`${b.medicine}, batch ${b.batch_no}`,
    b.recalled_at ? isAdmin() && button('Cancel recall', undo, true) : can('warehouse') && button('Recall this batch', recall),
    b.recalled_at && h('p', { class: 'error' }, `Recalled on ${day(b.recalled_at)}: ${b.recall_reason}. Do not sell or deliver it.`),
    tiles([['Expiry', code(b.expiry)], ['Units still in the building', num(b.qty - out)], ['Units sent to customers', num(reached.reduce((n, x) => n + x.qty, 0))],
      returned > 0 && ['Units returned', num(returned)], ['Customers who received it', num(new Set(reached.map(x => x.customer_id)).size)]]),
    section('Orders with this batch', table(['Customer', 'Phone', 'Order', 'Units', 'Returned', 'Status'], buyers.map(x => [
      link(`#/customers/${x.customer_id}`, x.customer), x.phone ? link(`tel:${x.phone}`, x.phone) : 'No phone number',
      link(`#/orders/${x.order_id}`, `#${x.order_id}`), num(x.qty), num(x.returned), state(x),
    ]), 'No order has used this batch.')),
    h('p', {}, link(`#/medicines/${b.medicine_id}`, `Back to ${b.medicine}`)));
}

// ---------- scan stock ----------
/** Points the back camera at a box until a barcode is read. Stops when the screen is left. */
async function watchCamera(video, onCode) {
  if (!('BarcodeDetector' in window) || !navigator.mediaDevices) throw new Error('This browser cannot scan. Use Chrome on the Android phone, or type the number below.');
  const supported = await BarcodeDetector.getSupportedFormats();
  const detector = new BarcodeDetector({ formats: ['data_matrix', 'ean_13', 'ean_8', 'upc_a', 'code_128', 'qr_code'].filter(x => supported.includes(x)) });
  const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } })
    .catch(() => { throw new Error('The camera could not be opened. Allow the camera for this site, or type the number below.'); });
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

let lastMode = ''; // someone counting a shelf keeps counting; the first time, they have to say which it is
export function scanPage() {
  const video = h('video', { class: 'scanner', muted: true, playsinline: true, hidden: true });
  const result = h('div', { class: 'stack', 'aria-live': 'polite' });
  const typed = h('input', { autocomplete: 'off' });
  const read = raw => attempt(() => found(readBarcode(raw)));

  async function found(scan) {
    if (!scan.code) return;
    const medicines = await api('medicines');
    const m = medicines.find(x => x.barcode && productKey(x.barcode) === scan.code);
    if (m) return count(m, scan);
    // First time this box is seen: say which medicine it is, and it is remembered.
    const list = choices(medicines.filter(x => !x.barcode && !x.archived).map(x => [x.id, [x.name, x.strength].filter(Boolean).join(' ')]));
    const pick = field({ name: 'medicine', label: 'Which medicine is this?', type: 'pick', list });
    result.replaceChildren(list.el, h('p', {}, 'New barcode: ', code(scan.code)), pick,
      h('p', { class: 'hint' }, 'Not in the list? Add it under Stock first, then scan the box again.'),
      h('div', {}, button('Link barcode', async () => {
        const { medicine } = values(pick);
        if (!medicine) throw new Error('Choose a medicine from the list.');
        await api(`medicines/${medicine}`, { barcode: scan.code }, 'PATCH');
        await found(scan);
      })));
    pick.querySelector('input').focus();
  }

  async function count(m, scan) {
    const { batches } = await api(`medicines/${m.id}`);
    const known = h('p', { class: 'hint', 'aria-live': 'polite' });
    const form = h('form', {},
      field({ name: 'mode', label: 'What are you doing?', type: 'select', required: true, value: lastMode, options: [['', 'Choose'], ['add', 'Adding new units'], ['count', 'Counting everything on the shelf']] }),
      field({ name: 'qty', label: 'Number of units', type: 'number', min: 0, required: true }),
      field({ name: 'batch_no', label: 'Batch number', value: scan.batch_no, required: true }),
      field({ name: 'expiry', label: 'Expiry date', type: 'date', value: scan.expiry, required: true }),
      known, h('button', { type: 'submit' }, 'Save stock'));
    const describe = () => {
      const v = values(form), old = batches.find(b => batchKey(b.batch_no) === batchKey(v.batch_no));
      known.className = old?.recalled_at || (v.expiry && v.expiry <= app.meta.today) ? 'error' : 'hint';
      known.textContent = old?.recalled_at ? 'This batch has been recalled. Do not sell it.' : v.expiry && v.expiry <= app.meta.today ? 'This box has expired. Do not sell it.'
        : old ? `Recorded for this batch now: ${old.qty} units, expiry ${old.expiry}.` : v.batch_no ? 'This batch is not recorded yet.' : '';
    };
    form.addEventListener('input', describe);
    form.addEventListener('submit', e => {
      e.preventDefault();
      const save = form.querySelector('[type=submit]');
      save.disabled = true;
      attempt(async () => {
        const v = values(form);
        lastMode = v.mode;
        if (v.mode === 'count') await api('stock/count', { medicine_id: m.id, batch_no: v.batch_no, expiry: v.expiry, counted: v.qty });
        else await api('stock', { medicine_id: m.id, batch_no: v.batch_no, expiry: v.expiry, qty: v.qty });
        toast(`${m.name}, batch ${v.batch_no} saved.`);
        result.replaceChildren(h('p', {}, `Saved: ${m.name}, batch ${v.batch_no}, ${v.qty} units ${v.mode === 'count' ? 'counted' : 'added'}. Scan the next box.`));
        typed.value = '';
      }).finally(() => { save.disabled = false; });
    });
    result.replaceChildren(h('h2', {}, m.name), h('p', {}, `${m.available} units available now.`), form);
    describe();
    form.querySelector(lastMode ? '[name=qty]' : 'select').focus();
  }

  return page('Scan stock', null,
    h('div', { class: 'stack narrow' },
      h('div', {}, button('Scan a box', () => watchCamera(video, read))), video,
      h('form', { onsubmit: e => { e.preventDefault(); read(typed.value); } },
        h('label', {}, 'Or type the barcode number', typed), h('div', {}, h('button', { type: 'submit', class: 'quiet' }, 'Find'))),
      result));
}

// ---------- shipments ----------
async function newShipment() {
  const [suppliers, medicines] = await Promise.all([api('suppliers'), api('medicines')]);
  if (!suppliers.length || !medicines.length) return toast('Add a supplier and a medicine first.');
  const list = choices(medicines.filter(m => !m.archived).map(m => [m.id, [m.name, m.strength].filter(Boolean).join(' ')]));
  const items = repeat('Medicine', 'Add another medicine', () => [field({ name: 'medicine_id', label: 'Medicine', type: 'pick', list, required: true }), row([
    { name: 'qty', label: 'Units', type: 'number', min: 1, required: true },
    { name: 'cost', label: 'Cost per unit (AED)', type: 'number', min: 0, step: '0.01' },
  ])]);
  const head = row([
    { name: 'supplier_id', label: 'Supplier', type: 'select', required: true, options: [['', 'Choose'], ...suppliers.map(s => [s.id, s.name])] },
    { name: 'expected', label: 'Expected date', type: 'date' },
    { name: 'tracking', label: 'Tracking number' },
  ]);
  dialog('New incoming shipment', [list.el, head, items.el], 'Save shipment', () => api('shipments', { ...values(head), items: items.read() }));
}

/** What arrived is not always what was ordered: fewer units, none, or several batches of one medicine. */
function receive(s) {
  const lines = s.items.map(i => {
    const lots = h('div', { class: 'stack' });
    const add = first => lots.append(h('div', { class: 'row lot' }, [
      { name: 'qty', label: 'Units that arrived', type: 'number', min: 0, required: true, value: first ? i.qty : '' },
      { name: 'batch_no', label: 'Batch number', value: first ? i.batch_no : '' },
      { name: 'expiry', label: 'Expiry date', type: 'date', value: first ? i.expiry : '' },
    ].map(field)));
    add(true);
    return { id: i.id, name: i.medicine, lots, el: h('fieldset', {}, h('legend', {}, `${i.medicine}: ${i.qty} units ordered`), lots, h('div', {}, button('It came in another batch too', () => add(false), true))) };
  });
  dialog(`Receive shipment #${s.id}`, [h('p', { class: 'hint' }, 'Write what is really in the delivery. Enter 0 for a medicine that did not come.'), lines.map(l => l.el)], 'Add to stock', async () => {
    const items = lines.flatMap(l => [...l.lots.children].map(lot => ({ id: l.id, name: l.name, ...values(lot) })));
    const bad = items.find(i => Number(i.qty) > 0 && (!i.batch_no || !i.expiry));
    if (bad) throw new Error(`${bad.name}: enter the batch number and expiry date from the box.`);
    await api(`shipments/${s.id}/status`, { status: 'received', items });
    toast(`Shipment #${s.id} added to stock.`);
  });
}

const supplierForm = (s = {}) => formDialog(s.id ? 'Edit supplier' : 'Add supplier', [
  { name: 'name', label: 'Supplier name', required: true, value: s.name }, { name: 'contact', label: 'Contact person', value: s.contact },
  { name: 'phone', label: 'Phone', type: 'tel', value: s.phone }, { name: 'email', label: 'Email', type: 'email', value: s.email },
], 'Save supplier', (v, changed) => (s.id ? api(`suppliers/${s.id}`, changed, 'PATCH') : api('suppliers', v)));

export async function shipmentsPage() {
  const store = can('warehouse');
  const [shipments, suppliers, reorder] = await Promise.all([api('shipments'), store ? api('suppliers') : [], store ? api('reorder') : null]);
  const move = (s, status) => async () => {
    if (status === 'cancelled' && !confirm(`Cancel shipment #${s.id}?`)) return;
    await api(`shipments/${s.id}/status`, { status });
    await app.redraw();
  };
  const what = (s, i) => h('div', {}, s.status === 'received' && i.received_qty !== null && i.received_qty !== i.qty ? [`${i.medicine} × ${i.received_qty} `, tag(`${i.qty} ordered`, true)] : `${i.medicine} × ${i.qty}`);
  const waiting = s => ['ordered', 'shipped'].includes(s.status);
  return page('Incoming shipments', store && [button('New shipment', newShipment), button('Add supplier', () => supplierForm(), true)],
    table(['Shipment', 'Supplier', 'Medicines', 'Expected', 'Status', ''], [...shipments.filter(waiting), ...shipments.filter(s => !waiting(s))].map(s => [
      `#${s.id}`, s.supplier, h('div', {}, s.items.map(i => what(s, i))),
      h('span', {}, code(s.expected ?? 'not set'), waiting(s) && s.expected && s.expected < app.meta.today ? [' ', tag('Late', true)] : null, s.tracking && h('div', {}, code(s.tracking))),
      tag(s.status === 'received' ? `Received ${day(s.received_at)}` : s.status[0].toUpperCase() + s.status.slice(1)),
      store && waiting(s) ? h('div', { class: 'actions' },
        button('Receive', () => receive(s)), s.status === 'ordered' && button('Shipped', move(s, 'shipped'), true), button('Cancel', move(s, 'cancelled'), true)) : '',
    ]), 'No shipments yet.', 30),
    reorder && section('Suggested to order now',
      h('small', {}, `Based on recent sales. Covers a ${app.meta.settings.lead_days}-day delivery wait plus ${app.meta.settings.cover_days} days of stock, on top of the warning level.`),
      table(['Medicine', 'Available', 'On the way', 'Sold per 30 days', 'Stock lasts', 'Order'], reorder.map(x => [
        link(`#/medicines/${x.id}`, x.name), num(x.available), num(x.incoming), num(x.sold_30d),
        x.days_left === null ? 'No recent sales' : `${x.days_left} days`, num(x.order),
      ]), 'Nothing needs ordering.', 30)),
    store && section('Suppliers', table(['Name', 'Contact', 'Phone', 'Email', ''], suppliers.map(s => [s.name, s.contact ?? '', s.phone ? link(`tel:${s.phone}`, s.phone) : '', s.email ?? '', button('Edit', () => supplierForm(s), true)]), 'No suppliers yet.')));
}
