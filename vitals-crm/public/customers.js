// Customers, follow-ups, pipeline and messages.
import { app, h, api, can, isAdmin, aed, num, tag, code, link, signed, when, day, capital, button, table, section, page, tiles, matches,
  choices, formDialog, dialog, attempt, repOptions, opts, whatsapp } from './ui.js';
import { newOrder, newQuote, orderTable } from './sales.js';

const customerFields = (c = {}) => [
  { name: 'name', label: 'Business name', value: c.name, required: true },
  { name: 'type', label: 'Type', type: 'select', value: c.type ?? 'pharmacy', options: opts('pharmacy', 'clinic', 'hospital', 'distributor', 'other') },
  { name: 'status', label: 'Stage', type: 'select', value: c.status ?? 'lead', options: opts('lead', 'active', 'inactive') },
  { name: 'contact', label: 'Contact person', value: c.contact },
  { name: 'phone', label: 'Phone (WhatsApp)', type: 'tel', value: c.phone },
  { name: 'email', label: 'Email', type: 'email', value: c.email },
  { name: 'address', label: 'Address', value: c.address },
  { name: 'emirate', label: 'Emirate', type: 'select', value: c.emirate, options: [['', 'Not set'], ...['Abu Dhabi', 'Dubai', 'Sharjah', 'Ajman', 'Umm Al Quwain', 'Ras Al Khaimah', 'Fujairah'].map(e => [e, e])] },
  { name: 'trn', label: 'Tax registration number (TRN)', value: c.trn, hint: '15 digits, printed on their invoices' },
  { name: 'licence_no', label: 'Trade or pharmacy licence number', value: c.licence_no },
  ...(c.licence_expiry && !isAdmin() ? [] : [{ name: 'licence_expiry', label: 'Licence expiry date', type: 'date', value: c.licence_expiry, hint: 'Orders are blocked after this date' }]),
  ...(isAdmin() ? [
    { name: 'credit_limit', label: 'Credit limit (AED)', type: 'number', min: 0, step: '0.01', value: c.credit_limit == null ? '' : c.credit_limit / 100, hint: 'Most they can owe. Blank = no limit' },
    { name: 'payment_days', label: 'Days to pay after delivery', type: 'number', min: 0, max: 365, value: c.payment_days ?? '', hint: `Blank = ${app.meta.settings.payment_days} days` },
  ] : []),
  ...(isAdmin() || !c.rep_id || c.rep_id === app.me.id ? [{ name: 'rep_id', label: 'Sales representative', type: 'select', value: c.id ? c.rep_id : app.me.id, options: repOptions() }] : []),
  { name: 'consent', label: 'Agreed to receive offers', type: 'checkbox', value: c.consent },
];

async function showQr(ref, who) {
  const { link: url, image } = await api(`qr${ref ? `?ref=${ref}` : ''}`);
  dialog(who ? `Referral code: ${who}` : 'Sign-up code', [h('img', { class: 'qr', src: image, alt: 'QR code for the sign-up form' }), h('p', {}, code(url))], 'Done', async () => {});
}

// Within 60 days of expiry counts as "soon", matching the dashboard list.
export const licenceTag = c => {
  if (!c.licence_expiry) return null;
  if (c.licence_expiry < app.meta.today) return tag('Licence expired, orders blocked', true);
  const days = (Date.parse(c.licence_expiry) - Date.parse(app.meta.today)) / 864e5;
  return days <= 60 ? tag(days ? `Licence ends in ${days} days` : 'Licence ends today', true) : null;
};

const SEGMENTS = ['No orders yet', 'Active', 'At risk', 'Lapsed'];
export async function customersPage() {
  const all = await api('customers'), full = can('sales');
  const out = h('div');
  const q = h('input', { type: 'search', placeholder: 'Search name or phone', 'aria-label': 'Search customers', oninput: () => draw() });
  const seg = full && h('select', { 'aria-label': 'Which customers', onchange: () => draw() }, [['', 'All customers'], ['mine', 'Assigned to me'], ['owing', 'Owe money'], ...SEGMENTS.map(x => [x, x])].map(([v, t]) => h('option', { value: v }, t)));
  const fits = c => { const v = seg?.value; return !v || (v === 'mine' ? c.rep_id === app.me.id : v === 'owing' ? c.owing > 0 : c.segment === v); };
  function draw() {
    const digits = q.value.replace(/[\s+-]/g, '').replace(/^0/, '');
    const rows = all.filter(c => fits(c) && (matches(`${c.name} ${c.contact ?? ''}`, q.value) || (/^\d{3,}$/.test(digits) && (c.phone ?? '').includes(digits))));
    out.replaceChildren(full ? table(['Customer', 'Type', 'Segment', 'Tier', 'Points', 'Owes', 'Representative'], rows.map(c => () => [
      h('span', {}, link(`#/customers/${c.id}`, c.name), ' ', c.status === 'lead' ? tag('Lead') : null, ' ', licenceTag(c)),
      capital(c.type), c.segment, c.tier, num(c.points), aed(c.owing), c.rep ?? 'Not assigned',
    ]), 'No customers found.') : table(['Customer', 'Phone', 'Address', 'Emirate'], rows.map(c => () => [
      h('span', {}, link(`#/customers/${c.id}`, c.name), ' ', licenceTag(c)), c.phone ? link(`tel:${c.phone}`, c.phone) : '', c.address ?? '', c.emirate ?? '',
    ]), 'No customers found.'));
  }
  draw();
  return page('Customers', full && [button('Add customer', () => formDialog('Add customer', customerFields(), 'Save customer', async v => { const { id } = await api('customers', v); location.hash = `#/customers/${id}`; })),
    button('Sign-up QR code', () => showQr(), true)], h('div', { class: 'row' }, q, seg), out);
}

// ---------- follow-ups ----------
const taskFields = (t = {}) => [
  { name: 'title', label: 'What needs doing', required: true, value: t.title },
  { name: 'due', label: 'Due date', type: 'date', value: t.id ? t.due : app.meta.today },
  { name: 'rep_id', label: 'Who', type: 'select', value: t.id ? t.rep_id : app.me.id, options: repOptions() },
];
export const taskTable = (tasks, withCustomer, first) => table(['Task', ...(withCustomer ? ['Customer'] : []), 'Due', 'Who', ''], tasks.map(t => () => {
  const set = done => async () => { await api(`tasks/${t.id}`, { done }, 'PATCH'); await app.redraw(); };
  return [t.title, ...(withCustomer ? [t.customer_id ? link(`#/customers/${t.customer_id}`, t.customer) : ''] : []),
    h('span', {}, code(t.due ?? 'no date'), ' ', !t.done && t.due && t.due < app.meta.today ? tag('Overdue', true) : !t.done && t.due === app.meta.today ? tag('Due today', true) : null),
    t.rep ?? 'Not assigned',
    h('div', { class: 'actions' }, t.done ? button('Reopen', set(0), true) : [button('Mark done', set(1), true), button('Edit', () => formDialog('Edit task', taskFields(t), 'Save task', (_, changed) => api(`tasks/${t.id}`, changed, 'PATCH')), true)])];
}), 'No tasks.', first);

let whose = 'mine';
export async function tasksPage() {
  const tasks = await api('tasks');
  const out = h('div', { class: 'stack' });
  const draw = () => {
    const list = tasks.filter(t => whose === 'all' || t.rep_id === app.me.id || (whose === 'mine' && t.rep_id === null));
    out.replaceChildren(taskTable(list.filter(t => !t.done), true), section('Done lately', taskTable(list.filter(t => t.done), true, 10)));
  };
  draw();
  return page('Follow-ups', button('Add task', () => formDialog('Add task', taskFields(), 'Save task', v => api('tasks', v))),
    h('div', { class: 'narrow' }, h('select', { 'aria-label': 'Whose follow-ups', onchange: e => { whose = e.target.value; draw(); } },
      [['mine', 'Mine, and those nobody has'], ['all', "Everyone's"]].map(([v, t]) => h('option', { value: v, selected: v === whose }, t)))), out);
}

export async function customerPage(id) {
  const { customer: c, orders, interactions, tasks, points } = await api(`customers/${id}`);
  const lead = [h('p', {}, [c.contact, c.phone && link(`tel:${c.phone}`, c.phone), c.email, c.address, c.emirate].filter(Boolean).flatMap((x, i) => (i ? [', ', x] : [x]))),
    h('p', {}, c.licence_expiry ? [`Licence ${c.licence_no || '(no number)'}, expires `, code(c.licence_expiry), ' ', licenceTag(c)] : tag('No licence expiry on file'))];
  if (!can('sales')) return page(c.name, null, lead, section('Orders', orderTable(orders)));
  const contact = (i = {}) => formDialog(i.id ? 'Edit note' : 'Log contact', [
    { name: 'kind', label: 'How', type: 'select', value: i.kind, options: opts('call', 'visit', 'whatsapp', 'email', 'note') },
    { name: 'body', label: 'What was said', type: 'textarea', required: true, value: i.body },
  ], 'Save', v => (i.id ? api(`interactions/${i.id}`, v, 'PATCH') : api('interactions', { ...v, customer_id: id })));
  return page(c.name, [
    button('New order', () => newOrder(id)), button('New quotation', () => newQuote(id), true), button('Log contact', () => contact(), true),
    button('Add task', () => formDialog('Add task', taskFields(), 'Save task', v => api('tasks', { ...v, customer_id: id })), true),
    button('Edit', () => formDialog('Edit customer', customerFields(c), 'Save changes', (_, changed) => api(`customers/${id}`, changed, 'PATCH')), true),
    button('Referral QR', () => showQr(id, c.name), true),
  ], lead,
  tiles([['Unpaid', aed(c.owing)], ['Credit limit', c.credit_limit == null ? 'No limit' : aed(c.credit_limit)], ['Orders', num(c.orders)],
    ['Segment', c.segment], ['Loyalty tier', c.tier], ['Points balance', num(c.points)]]),
  section('Tasks and follow-ups', taskTable(tasks, false, 10)),
  section('Orders', orderTable(orders)),
  section('Contact history', table(['When', 'How', 'Notes', 'Who', ''], interactions.map(i => [code(when(i.at)), capital(i.kind), h('blockquote', {}, i.body), i.user ?? 'WhatsApp bot',
    i.user_id === app.me.id ? button('Edit', () => contact(i), true) : '']), 'Nothing logged yet.', 20)),
  section('Loyalty history', table(['When', 'Points', 'Why', 'Expires'], points.map(p => [code(day(p.at)), signed(p.delta), p.reason, code(p.expires ?? '')]), 'No points yet.', 20)));
}

// ---------- pipeline and messages ----------
export async function pipelinePage() {
  const [deals, customers] = await Promise.all([api('deals'), api('customers')]);
  const stages = ['new', 'qualified', 'proposal', 'won', 'lost'];
  const list = choices(customers.map(c => [c.id, c.name]));
  const edit = (x = {}) => formDialog(x.id ? 'Edit opportunity' : 'New opportunity', [list.el,
    { name: 'customer_id', label: 'Customer', type: 'pick', list, required: true, value: x.customer_id },
    { name: 'title', label: 'Opportunity', required: true, value: x.title },
    { name: 'value', label: 'Expected value (AED)', type: 'number', min: 0, step: '0.01', value: x.id ? x.value / 100 : '' },
    { name: 'rep_id', label: 'Sales representative', type: 'select', value: x.id ? x.rep_id : app.me.id, options: repOptions() },
  ], 'Save', (v, changed) => (x.id ? api(`deals/${x.id}`, changed, 'PATCH') : api('deals', v)));
  return page('Sales pipeline', button('New opportunity', () => edit()),
    tiles(stages.slice(0, 4).map(s => { const at = deals.filter(x => x.stage === s); return [`${capital(s)} (${at.length})`, aed(at.reduce((n, x) => n + x.value, 0))]; })),
    table(['Opportunity', 'Customer', 'Value', 'Representative', 'Stage', ''], deals.map(x => () => [
      x.title, link(`#/customers/${x.customer_id}`, x.customer), aed(x.value), x.rep ?? 'Not assigned',
      h('select', { 'aria-label': `Stage of ${x.title}`, onchange: e => attempt(async () => { await api(`deals/${x.id}`, { stage: e.target.value }, 'PATCH'); await app.redraw(); }) },
        opts(...stages).map(([v, t]) => h('option', { value: v, selected: v === x.stage }, t))), button('Edit', () => edit(x), true),
    ]), 'No opportunities yet.'));
}

export async function messagesPage() {
  const messages = await api('messages');
  const campaign = () => formDialog('New campaign', [
    { name: 'segment', label: 'Send to', type: 'select', options: [['', 'Everyone who agreed to offers'], ...SEGMENTS.map(x => [x, x])] },
    { name: 'body', label: 'Message', type: 'textarea', required: true },
  ], 'Add to queue', v => api('broadcast', v));
  const act = (m, what) => async () => { await api(`messages/${m.id}/${what}`, {}); await app.redraw(); };
  const open = m => {
    if (m.phone) return whatsapp(m.phone, m.body, 'Open WhatsApp');
    return m.email ? h('a', { class: 'button quiet', href: `mailto:${encodeURIComponent(m.email)}?body=${encodeURIComponent(m.body)}` }, 'Open email') : h('small', {}, 'No contact details');
  };
  const list = (rows, empty) => table(['Customer', 'Kind', 'Message', ''], rows.map(m => () => [
    link(`#/customers/${m.customer_id}`, m.customer), tag(m.kind, m.kind === 'Recall' && m.status === 'queued'), h('blockquote', {}, m.body),
    m.status === 'sent' ? tag('Sent') : h('div', { class: 'actions' }, open(m), button('Mark sent', act(m, 'sent'), true), m.kind !== 'Recall' && button('Discard', act(m, 'discard'), true)),
  ]), empty, 50);
  const waiting = messages.filter(m => m.status === 'queued');
  return page('Messages', button('New campaign', campaign),
    h('p', { class: 'hint' }, 'Nothing is sent automatically yet. Open a message, send it from your own WhatsApp or email, then mark it sent.'),
    list(waiting, 'No messages waiting.'), section('Sent', list(messages.filter(m => m.status === 'sent'), 'None sent yet.')));
}
