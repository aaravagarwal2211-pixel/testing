// Dashboard, settings and the signed-in person's own account.
import { SETTINGS, COMPANY } from './settings.js';
import { app, h, api, can, isAdmin, aed, num, tag, code, link, when, capital, toast, button, table, section, page, tiles,
  field, inlineForm, formDialog, formDialogStay, closeDialog, whatsapp } from './ui.js';
import { licenceTag, taskTable } from './customers.js';

// ---------- dashboard ----------
const LABELS = {
  sales_aed: 'Delivered sales, before VAT', average_order_aed: 'Average order, before VAT', unpaid_aed: 'Unpaid', stock_value_cost_aed: 'Sellable stock at cost', blocked_stock_cost_aed: 'Expired or recalled stock at cost',
  orders: 'Orders', open_orders: 'Orders to deliver', customers: 'Customers', new_leads_30d: 'New customers, 30 days', leads_converted_pct: 'Customers who have bought',
  repeat_customers: 'Repeat customers', customer_value_aed: 'Sales per buying customer', orders_per_customer: 'Orders per buying customer',
  whatsapp_enquiries: 'WhatsApp enquiries', loyalty_members: 'Loyalty members', active_loyalty_members_90d: 'Active members, 90 days', points_issued: 'Points issued', points_redeemed: 'Points redeemed',
};
// Charts have one series each, so one colour and no legend. Every value is also written as text.
const compact = n => Intl.NumberFormat('en', { notation: 'compact', maximumFractionDigits: 1 }).format(n);
const bar = (side, share) => {
  const el = h('i', { 'aria-hidden': 'true' });
  el.style[side] = `${Math.min(Math.max(share, 0), 1) * 100}%`; // set from script: the security policy blocks style attributes
  return el;
};
const chartCard = (title, note, rows, body, empty) => h('section', { class: 'chart' }, h('h2', {}, title), h('small', {}, note), rows.length ? body : h('p', { class: 'empty' }, empty));

function columns(title, note, rows, empty) {
  const max = Math.max(...rows.map(r => r.value));
  return chartCard(title, note, max > 0 ? rows : [], h('ul', { class: 'columns' }, rows.map(r =>
    h('li', { title: `${r.label}: ${r.text}` },
      h('span', { class: 'plot' }, h('span', { class: 'num' }, compact(r.value)), bar('height', r.value / (max || 1))),
      h('span', {}, r.label)))), empty);
}
function bars(title, note, rows, empty) {
  const max = Math.max(...rows.map(r => r.value), 1);
  return chartCard(title, note, rows, h('ul', { class: 'bars' }, rows.map(r =>
    h('li', { title: `${r.label}: ${r.text}` },
      h('span', {}, r.label, r.flag && [' ', tag(r.flag, true)]),
      h('span', { class: 'num' }, r.text),
      h('span', { class: 'track' }, bar('width', r.value / max))))), empty);
}
function charts(r) {
  const monthName = m => new Date(`${m}-01T00:00:00Z`).toLocaleDateString('en', { month: 'short', timeZone: 'UTC' });
  const units = n => `${n.toLocaleString('en-AE')} units`;
  return h('div', { class: 'charts' },
    r.monthly_sales && columns('Sales by month', 'Delivered orders before VAT, less returns, AED', r.monthly_sales.map(x => ({ label: monthName(x.month), value: x.sales_aed, text: aed(x.sales_aed * 100) })), 'No delivered sales yet.'),
    r.monthly_customers && columns('New customers by month', 'Customers added in the last 6 months', r.monthly_customers.map(x => ({ label: monthName(x.month), value: x.customers, text: String(x.customers) })), 'No customers yet.'),
    bars('Stock available', 'Units free to sell, up to 8 medicines with the most', r.stock_levels.slice(0, 8).map(x => ({ label: x.name, value: x.available, text: units(x.available), flag: x.low && 'Low' })), 'No medicines yet.'),
    r.top_medicines && bars('Top medicines', 'Delivered to date before VAT, less returns', r.top_medicines.slice(0, 8).map(x => ({ label: x.name, value: x.value_aed, text: `${aed(x.value_aed * 100)} (${units(x.units)})` })), 'No deliveries yet.'),
    r.pipeline && bars('Sales pipeline', 'Expected value by stage', ['new', 'qualified', 'proposal', 'won'].flatMap(stage => r.pipeline.filter(x => x.stage === stage))
      .map(x => ({ label: `${capital(x.stage)} (${x.deals})`, value: x.value_aed, text: aed(x.value_aed * 100) })), 'No opportunities yet.'));
}

export async function dashboardPage() {
  const [r, tasks] = await Promise.all([api('reports'), can('sales') ? api('tasks') : []]);
  const sells = can('sales'), store = can('warehouse'), today = app.meta.today;
  const due = tasks.filter(t => !t.done && t.rep_id === app.me.id && t.due && t.due <= today);
  const remind = x => x.phone && whatsapp(x.phone, `Hello ${x.customer}. A reminder from ${app.meta.company.name}: ${aed(x.owed)} for invoice ${String(x.id).padStart(5, '0')} was due on ${x.due}. Thank you.`, 'Remind on WhatsApp');
  // [heading, what "nothing" is called, rows, table]. Only what needs doing takes up space.
  const todo = [
    ['Recalled units still here', 'recalled units', r.recalled, ['Medicine', 'Batch', 'Units'], x => [link(`#/batches/${x.id}`, x.name), code(x.batch_no), num(x.qty)]],
    store && ['Orders to send', 'orders to send', r.to_send, ['Order', 'Customer', 'Units', 'Status'], x => [link(`#/orders/${x.id}`, `#${x.id}`), [x.customer, x.emirate].filter(Boolean).join(', '), num(x.units), tag(x.status === 'reserved' ? 'To send' : 'Out for delivery', x.status === 'reserved')]],
    sells && ['Your follow-ups today', 'follow-ups due', due, null, null, () => taskTable(due, true, 6)],
    sells && ['Money due back to customers', 'refunds due', r.refunds, ['Customer', 'Order', 'Amount'], x => [link(`#/customers/${x.customer_id}`, x.customer), link(`#/orders/${x.id}`, `#${x.id}`), aed(x.due)]],
    sells && ['Overdue payments', 'overdue payments', r.overdue, ['Customer', 'Order', 'Due', 'Owed', ''], x => [link(`#/customers/${x.customer_id}`, x.customer), link(`#/orders/${x.id}`, `#${x.id}`), code(x.due), aed(x.owed), remind(x)]],
    ['Low stock', 'low stock', r.low_stock, ['Medicine', 'Available', 'Warning level'], m => [h('span', {}, link(`#/medicines/${m.id}`, m.name), ' ', tag(m.available <= 0 ? 'Out of stock' : 'Reorder now', true)), num(m.available), num(m.reorder_level)]],
    ['Expired, or expiring within 90 days', 'expiring stock', r.expiring, ['Medicine', 'Batch', 'Expiry', 'Units'], e => [h('span', {}, link(`#/batches/${e.id}`, e.name), ' ', tag(e.expiry <= today ? 'Expired, remove' : 'Sell first', true)), code(e.batch_no), code(e.expiry), num(e.qty)]],
    store && ['Shipments due this week', 'shipments due', r.arriving, ['Shipment', 'Supplier', 'Expected'], x => [link('#/shipments', `#${x.id}`), x.supplier, h('span', {}, code(x.expected), ' ', x.expected < today ? tag('Late', true) : null)]],
    sells && ['Customer licences ending', 'licences ending', r.licences, ['Customer', 'Licence number', 'Expiry'], c => [h('span', {}, link(`#/customers/${c.id}`, c.name), ' ', licenceTag(c)), code(c.licence_no), code(c.licence_expiry)]],
  ].filter(Boolean);
  const clear = todo.filter(x => !x[2].length).map(x => x[1]);
  const show = (k, v) => (k.endsWith('_aed') ? aed(v * 100) : k.endsWith('_pct') ? `${v}%` : num(v));
  return page('Dashboard', null,
    isAdmin() && app.meta.backups?.error && h('p', { class: 'error' }, `The daily backup failed: ${app.meta.backups.error}`),
    todo.filter(x => x[2].length).map(([title, , rows, heads, cells, own]) => section(`${title} (${rows.length})`, own ? own() : table(heads, rows.map(x => () => cells(x)), '', 6))),
    clear.length > 0 && h('p', { class: 'hint' }, `All clear: no ${clear.join(', no ')}.`),
    charts(r),
    r.totals && section('Business', tiles(Object.entries(r.totals).map(([k, v]) => [LABELS[k], show(k, v)]))),
    r.reps && section('Sales representatives', table(['Name', 'Delivered orders', 'Sales before VAT', 'Open tasks'], r.reps.map(x => [x.name, num(x.orders), aed(x.sales_aed * 100), num(x.open_tasks)]))));
}

// ---------- settings ----------
const IMPORTS = {
  medicines: 'name,composition,strength,form,manufacturer,pack,price,reorder_level,barcode,quantity,batch_no,expiry,cost',
  customers: 'name,type,status,contact,phone,email,address,emirate,trn,licence_no,licence_expiry,consent',
};
function importCsv(kind) {
  const file = h('input', { type: 'file', accept: '.csv,text/csv', required: true }), result = h('div', { 'aria-live': 'polite' });
  formDialogStay(`Import ${kind}`, [h('p', { class: 'hint' }, 'The first row must be column names from this list. Dates are written YYYY-MM-DD. Nothing is saved unless every row is right.'),
    h('p', { class: 'code wrap-any' }, IMPORTS[kind].replaceAll(',', ', ')), h('label', {}, 'CSV file', file), result], 'Import', async () => {
    result.replaceChildren();
    const r = await api(`import/${kind}`, { csv: await file.files[0].text() });
    if (r.failed) {
      result.replaceChildren(h('p', {}, h('b', {}, `Nothing was imported. ${r.failed} ${r.failed === 1 ? 'row needs' : 'rows need'} fixing:`)), h('ul', {}, r.errors.map(e => h('li', {}, e))));
      return;
    }
    closeDialog();
    toast(`${r.added} rows imported.`);
    await app.redraw();
  });
}
function save(blob, name) {
  const a = h('a', { href: URL.createObjectURL(blob), download: name });
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10_000);
}
async function backup() {
  const res = await fetch('/api/backup');
  if (!res.ok) throw new Error((await res.json()).error);
  save(await res.blob(), `vitals-backup-${app.meta.today}.db`);
  toast('Backup saved to this device. Keep it somewhere safe: it holds all customer details.');
}

const ROLES = [['sales', 'Sales: customers and orders'], ['warehouse', 'Warehouse: stock and deliveries'], ['admin', 'Administrator: everything']];
const RECORDS = { customers: 'Customer', medicines: 'Medicine', suppliers: 'Supplier', users: 'Staff', settings: 'Settings', company: 'Company details', backup: 'Backup', export: 'Export', import: 'Import' };
const FILS = ['price', 'credit_limit'];

export async function settingsPage() {
  const { meta, me } = app;
  const changes = await api('changes');
  const saved = text => async () => { toast(text); await app.redraw(); };
  const own = inlineForm(h('div', { class: 'row top' }, Object.entries(COMPANY).map(([name, f]) => field({ name, value: meta.company[name], ...f }))), 'Save company details',
    v => api('company', v).then(saved('Company details saved.')));
  const rules = inlineForm(h('div', { class: 'row' }, Object.entries(SETTINGS).map(([name, { label, min = 0, max, whole }]) => field({ name, label, type: 'number', min, max, step: whole ? undefined : 'any', value: meta.settings[name], required: true }))), 'Save settings',
    v => api('settings', v).then(saved('Settings saved.')));
  const person = (u = {}) => formDialog(u.id ? `Edit ${u.name}` : 'Add staff login', [
    { name: 'name', label: 'Name', required: true, value: u.name }, { name: 'email', label: 'Email', type: 'email', required: true, value: u.email },
    ...(u.id ? [] : [{ name: 'password', label: 'Password (10 characters or more)', type: 'password', required: true, minlength: 10, autocomplete: 'new-password' }]),
    { name: 'role', label: 'Role', type: 'select', value: u.role, options: u.id === me.id ? ROLES.filter(r => r[0] === u.role) : ROLES },
  ], u.id ? 'Save changes' : 'Create login', v => (u.id ? api(`users/${u.id}`, v, 'PATCH') : api('users', v)));
  const show = (x, v) => (v === null ? 'blank' : FILS.includes(x.field) ? aed(Number(v)) : v);
  return page('Settings', null,
    section('Company details on invoices', own),
    section('Tax, payments, ordering and loyalty', rules),
    section('Staff', table(['Name', 'Email', 'Role', 'Two-step sign-in', ''], meta.users.map(u => [h('span', {}, u.name, !u.active && [' ', tag('Switched off')]), u.email, capital(u.role), u.two_step ? 'On' : 'Off',
      h('div', { class: 'actions' }, button('Edit', () => person(u), true), u.id !== me.id && [
        button('Reset sign-in', () => formDialog(`Reset sign-in: ${u.name}`, [
          { name: 'password', label: 'New password (10 characters or more)', type: 'password', required: true, minlength: 10, autocomplete: 'new-password', hint: 'Also turns off their two-step sign-in and signs them out' },
        ], 'Reset', v => api(`users/${u.id}/reset`, v)), true),
        button(u.active ? 'Switch off' : 'Switch on', async () => { await api(`users/${u.id}/active`, { active: !u.active }); await app.redraw(); }, true)])])),
      h('div', {}, button('Add staff login', () => person()))),
    section('Backup', h('p', {}, meta.backups?.error ? `The daily backup failed: ${meta.backups.error}` : `A copy is kept on the server every day. The last one was made on ${meta.backups?.last}. Download one now and then as well, and keep it away from the server.`),
      h('div', {}, button('Download a backup', backup))),
    section('Bring data in', h('div', { class: 'actions' }, button('Import medicines and stock', () => importCsv('medicines'), true), button('Import customers', () => importCsv('customers'), true))),
    section('Take data out', h('div', { class: 'actions' }, ['stock', 'batches', 'customers', 'orders', 'payments', 'returns', 'movements', 'points'].map(n =>
      button(`Export ${n}`, async () => save(new Blob(['\ufeff', (await api(`export/${n}`)).csv], { type: 'text/csv' }), `vitals-${n}.csv`), true)))),
    section('Who changed what', table(['When', 'Who', 'Record', 'What', 'Was', 'Now'], changes.map(x => () => [code(when(x.at)), x.user ?? 'System', [RECORDS[x.record] ?? x.record, x.about].filter(Boolean).join(': '),
      SETTINGS[x.field]?.label ?? (x.record === 'company' ? COMPANY[x.field]?.label : null) ?? capital(x.field.replaceAll('_', ' ')), ['added', 'downloaded'].includes(x.field) ? '' : show(x, x.was), show(x, x.now)]), 'No changes yet.', 10)),
    section('Connections',
      h('p', {}, `Composition search: ${meta.ai_lookup ? 'AI web search is on.' : 'free US database only. Add ANTHROPIC_API_KEY on the server for UAE brands. That service is paid.'}`),
      h('p', {}, `WhatsApp bot feed: ${meta.bot_ready ? 'on.' : 'off. Set BOT_API_KEY on the server when the bot is ready.'}`)));
}

// ---------- my account ----------
export function accountPage() {
  const { me } = app;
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
    h('p', { class: 'wrap-any' }, 'Or type this key: ', code(secret)),
    field({ name: 'code', label: '6-digit code from the app', required: true, inputmode: 'numeric', autocomplete: 'one-time-code' }),
  ], 'Turn on', async v => showBackup((await api('account/two-step/confirm', v)).backup));
  const showBackup = codes => formDialogStay('Save your backup codes', [
    h('p', {}, 'If you lose your phone, each of these works once instead of the app code. Write them down now; they are not shown again.'),
    h('p', {}, codes.map(c => h('div', {}, code(c)))),
  ], 'I have saved them', async () => { me.two_step = 1; closeDialog(); await app.redraw(); });
  const start = () => formDialogStay('Turn on two-step sign-in', [field(ask)], 'Continue', async v => confirmStep(await api('account/two-step/start', v)));
  const off = () => formDialog('Turn off two-step sign-in', [ask], 'Turn off', async v => { await api('account/two-step/off', v); me.two_step = 0; });
  return page('My account', null,
    h('p', {}, me.name, h('br'), h('small', {}, me.email)),
    section('Password', h('div', {}, button('Change password', change))),
    section('Two-step sign-in',
      h('p', {}, me.two_step ? 'On. Signing in needs your password and a code from your phone.' : 'Off. Turning it on means a stolen password alone is not enough to sign in.'),
      h('div', {}, me.two_step ? button('Turn off', off, true) : button('Turn on', start))));
}
