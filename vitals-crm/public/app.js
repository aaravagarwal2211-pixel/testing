// Signing in, the menu, and moving between screens.
import { app, $, h, api, can, attempt, field, values, page, closeDialog } from './ui.js';
import { medicinesPage, medicinePage, batchPage, scanPage, shipmentsPage } from './stock.js';
import { ordersPage, orderPage, quotesPage, quotePage } from './sales.js';
import { customersPage, customerPage, pipelinePage, tasksPage, messagesPage } from './customers.js';
import { dashboardPage, settingsPage, accountPage } from './office.js';

// [address, menu name, list screen, detail screen, roles besides the administrator]. No roles means everyone.
const PAGES = [
  ['dashboard', 'Dashboard', dashboardPage], ['orders', 'Orders', ordersPage, orderPage], ['medicines', 'Stock', medicinesPage, medicinePage],
  ['scan', 'Scan stock', scanPage, null, ['warehouse']],
  ['batches', null, medicinesPage, batchPage],
  ['shipments', 'Shipments', shipmentsPage], ['customers', 'Customers', customersPage, customerPage],
  ['quotes', 'Quotations', quotesPage, quotePage, ['sales']], ['tasks', 'Follow-ups', tasksPage, null, ['sales']],
  ['pipeline', 'Pipeline', pipelinePage, null, ['sales']], ['messages', 'Messages', messagesPage, null, ['sales']],
  ['settings', 'Settings', settingsPage, null, []], ['account', 'My account', accountPage],
];

function loginPage() {
  const error = h('p', { class: 'error', role: 'alert' });
  const second = h('div'), submit = h('button', { type: 'submit' }, 'Sign in');
  return h('main', { class: 'centre' }, h('form', { class: 'card', onsubmit: async e => {
    e.preventDefault();
    submit.disabled = true;
    try { await api('login', values(e.target)); await start(); } catch (err) {
      error.textContent = err.message;
      if (err.needCode && !second.firstChild) {
        second.append(field({ name: 'code', label: 'Code from your app, or a backup code', required: true, autocomplete: 'one-time-code' }));
        second.querySelector('input').focus();
      }
    }
    submit.disabled = false;
  } }, h('h1', {}, 'Vitals CRM'), field({ name: 'email', label: 'Email', type: 'email', required: true, autocomplete: 'username' }),
  field({ name: 'password', label: 'Password', type: 'password', required: true, autocomplete: 'current-password' }), second, error, submit));
}

function menu(allowed, current) {
  const nav = h('nav', { 'aria-label': 'Main', id: 'menu' }, allowed.filter(p => p[1]).map(([k, label]) => h('a', { href: `#/${k}`, 'aria-current': k === current && 'page', onclick: () => { if (location.hash === `#/${k}`) render(); } }, label)),
    h('button', { type: 'button', class: 'end', onclick: () => attempt(async () => { await api('logout', {}); app.me = null; render(); }) }, 'Sign out'));
  const toggle = h('button', { type: 'button', class: 'menu', 'aria-expanded': 'false', 'aria-controls': 'menu', onclick: () => toggle.setAttribute('aria-expanded', nav.classList.toggle('open')) }, 'Menu');
  return h('div', { class: 'side' }, h('header', { class: 'brand' }, h('strong', {}, 'Vitals CRM'), toggle), nav);
}

let drawing = 0, shown;
async function render() {
  const turn = ++drawing;
  if (!app.me) { shown = undefined; document.title = 'Sign in · Vitals CRM'; return $('#app').replaceChildren(loginPage()); }
  const here = location.hash, [, name = 'dashboard', id] = here.split('/');
  const allowed = PAGES.filter(p => !p[4] || can(...p[4]));
  const [key, , list, detail] = allowed.find(p => p[0] === name) ?? allowed[0];
  let content;
  try {
    app.meta = await api('meta');
    content = id && detail ? await detail(Number(id)) : await list();
  } catch (e) {
    content = page(e.status === 404 ? 'Not found' : 'Could not load this page', null, h('p', { class: 'error' }, e.message), h('p', {}, h('a', { href: `#/${key === 'batches' ? 'medicines' : key}` }, 'Go to the list')));
  }
  if (turn !== drawing || !app.me) return; // a newer navigation won
  const arrived = shown !== here, scroll = scrollY;
  // The screens rise in on arrival, not each time they redraw after a save.
  $('#app').replaceChildren(h('div', { class: 'shell' }, menu(allowed, key === 'batches' ? 'medicines' : key), h('main', { class: arrived && 'enter' }, content)));
  document.title = `${$('h1').textContent} · Vitals CRM`;
  // Start at the top of a new screen and tell screen readers its name; stay put after a save.
  if (shown !== undefined && !$('#dialog').open) $('h1').focus({ preventScroll: true });
  scrollTo(0, arrived ? 0 : scroll);
  shown = here;
}
app.redraw = render;

async function start() {
  try { app.me = await api('me'); } catch { app.me = null; }
  await render();
}
window.addEventListener('hashchange', () => { closeDialog(); render(); });
// Someone else may have changed things while this tab was in the background. Anything half typed is left alone.
let left = 0;
document.addEventListener('visibilitychange', () => {
  if (document.hidden) { left = Date.now(); return; }
  const typing = $('#dialog').open || $('main form') || [...document.querySelectorAll('main input')].some(x => x.value);
  if (app.me && !typing && Date.now() - left > 30_000) render();
});
start();
