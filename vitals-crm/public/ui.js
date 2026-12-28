// The pieces every screen is built from. Text is always set with textContent, never parsed as HTML.
export const $ = s => document.querySelector(s);
export function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (v !== false && v !== null && v !== undefined) el.setAttribute(k, v === true ? '' : v);
  }
  el.append(...kids.flat(Infinity).filter(k => k !== null && k !== undefined && k !== false));
  return el;
}

/** Who is signed in, and what the server last said about settings, staff and today's date. `redraw` is set by app.js. */
export const app = { me: null, meta: null, redraw: async () => {} };

export async function api(path, body, method = body ? 'POST' : 'GET') {
  const res = await fetch(`/api/${path}`, { method, headers: body ? { 'content-type': 'application/json' } : {}, body: body && JSON.stringify(body) })
    .catch(() => { throw new Error('No connection to the server. Check the internet, then try again.'); });
  const data = await res.json().catch(() => ({ error: 'The server did not answer properly. Try again.' }));
  if (res.status === 401 && app.me) { app.me = null; closeDialog(); app.redraw(); }
  if (!res.ok) throw Object.assign(new Error(data.error), { needCode: data.needCode, status: res.status });
  return data;
}

export const can = (...roles) => app.me.role === 'admin' || roles.includes(app.me.role);
export const isAdmin = () => app.me.role === 'admin';
export const aed = fils => `${fils < 0 ? '−' : ''}AED\u00a0${(Math.abs(fils) / 100).toLocaleString('en-AE', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
export const num = n => h('span', { class: 'num' }, Number(n).toLocaleString('en-AE'));
export const tag = (text, urgent) => h('span', { class: urgent ? 'tag urgent' : 'tag' }, text);
export const code = text => h('span', { class: /^\d{4}-\d\d-\d\d/.test(text) ? 'code date' : 'code' }, text ?? '');
export const link = (href, text) => h('a', { href }, text);
export const capital = s => s[0].toUpperCase() + s.slice(1);
export const signed = n => code(n > 0 ? `+${n}` : String(n).replace('-', '−'));

// The server keeps UTC. Everyone who uses this is in the UAE, so that is the time shown, whatever the device is set to.
export const when = at => (at ? new Date(Date.parse(`${at.replace(' ', 'T')}Z`) + 4 * 3600e3).toISOString().slice(0, 16).replace('T', ' ') : '');
export const day = at => when(at).slice(0, 10);

let toastTimer;
export function toast(text) {
  const t = $('#toast');
  t.textContent = text;
  t.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('show'), Math.max(4000, text.length * 70));
}
export const attempt = async fn => { try { await fn(); } catch (e) { toast(e.message); } };
/** A button is off while its work runs, so a second tap cannot do it twice. */
export function button(text, onclick, quiet) {
  const el = h('button', { type: 'button', class: quiet && 'quiet', onclick: async () => {
    el.disabled = true;
    await attempt(onclick);
    el.disabled = false;
  } }, text);
  return el;
}
export const outside = (href, text) => h('a', { class: 'button quiet', target: '_blank', rel: 'noopener', href }, text);
export const whatsapp = (phone, text, label) => outside(`https://wa.me/${phone.replace(/\D/g, '')}?text=${encodeURIComponent(text)}`, label);

/** Shows the first rows, then more on request, so a list of thousands opens at once. */
export function table(heads, rows, empty = 'Nothing here yet.', first = 100) {
  if (!rows.length) return h('div', { class: 'table' }, h('p', { class: 'empty' }, empty));
  const body = h('tbody'), more = h('div', { class: 'more' });
  let shown = 0;
  const grow = n => {
    body.append(...rows.slice(shown, shown + n).map(r => h('tr', {}, (typeof r === 'function' ? r() : r).map((cell, i) => h('td', { 'data-label': heads[i] }, cell)))));
    shown = Math.min(shown + n, rows.length);
    more.replaceChildren(...(shown < rows.length ? [button(`Show more (${(rows.length - shown).toLocaleString('en-AE')} left)`, () => grow(Math.max(first, 100)), true)] : []));
  };
  grow(first);
  return h('div', { class: 'table' }, h('table', {}, h('thead', {}, h('tr', {}, heads.map(x => h('th', { scope: 'col' }, x || h('span', { class: 'unseen' }, 'Actions'))))), body), more);
}
export const section = (title, ...kids) => h('section', {}, h('h2', {}, title), ...kids);
export const page = (title, actions, ...kids) => [h('header', { class: 'page' }, h('h1', { tabindex: '-1' }, title), h('div', { class: 'actions' }, actions)), ...kids];
export const tiles = items => h('div', { class: 'tiles' }, items.filter(Boolean).map(([label, value]) => h('div', { class: 'tile' }, h('small', {}, label), h('b', {}, value))));
export const matches = (text, q) => q.toLowerCase().split(/\s+/).every(word => text.toLowerCase().includes(word));

// ---------- forms ----------
/** A list to pick from by typing part of a name. `items` are [id, label, extra]; put `.el` anywhere on the page. */
let lists = 0;
export function choices(items) {
  const id = `list-${++lists}`, byLabel = new Map();
  for (const [value, label, extra] of items) {
    const name = byLabel.has(label) ? `${label} (${value})` : label;
    byLabel.set(name, { value, label: name, extra });
  }
  return { id, byLabel, byValue: new Map([...byLabel.values()].map(x => [String(x.value), x])),
    el: h('datalist', { id }, [...byLabel.keys()].map(value => h('option', { value }))) };
}

function pickField({ name, label, list, value, required, hint, onpick }) {
  const hidden = h('input', { type: 'hidden', name, value: value ?? '' });
  const input = h('input', { list: list.id, autocomplete: 'off', placeholder: 'Type to search', required, value: list.byValue.get(String(value ?? ''))?.label ?? '' });
  const choose = final => {
    const text = input.value.trim();
    let hit = list.byLabel.get(text);
    if (!hit && final && text) { // one possible match is taken as the choice
      const near = [...list.byLabel.values()].filter(x => matches(x.label, text));
      if (near.length === 1) { hit = near[0]; input.value = hit.label; }
    }
    hidden.value = hit?.value ?? '';
    input.setCustomValidity(text && !hit ? 'Choose one from the list' : '');
    onpick?.(hit?.extra ?? null);
  };
  input.addEventListener('input', () => choose(false));
  input.addEventListener('change', () => choose(true));
  if (value) queueMicrotask(() => choose(false));
  return h('label', {}, label, input, hidden, hint && h('small', {}, hint));
}

export function field(f) {
  const { name, label, type = 'text', value, options, required, hint, ...rest } = f;
  if (type === 'pick') return pickField(f);
  let input;
  if (type === 'select') input = h('select', { name, required, ...rest }, options.map(([v, t]) => h('option', { value: v, selected: String(v) === String(value ?? '') }, t)));
  else if (type === 'textarea') input = h('textarea', { name, required }, value ?? '');
  else if (type === 'checkbox') return h('label', { class: 'check' }, h('input', { type, name, checked: Boolean(value) }), label);
  else input = h('input', { name, type, value: value ?? '', required, ...(type === 'number' && { inputmode: rest.step ? 'decimal' : 'numeric' }), ...rest });
  // Rolling the mouse wheel over a number would change it without anyone noticing.
  if (type === 'number') input.addEventListener('wheel', () => input.blur());
  return h('label', {}, label, input, hint && h('small', {}, hint));
}
export const values = root => {
  const out = {};
  for (const el of root.querySelectorAll('[name]')) out[el.name] = el.type === 'checkbox' ? (el.checked ? 1 : 0) : el.value.trim();
  return out;
};
export const closeDialog = () => { if ($('#dialog').open) $('#dialog').close(); };
/** `onSubmit` gets every value, then only the ones that were changed here. Edits send just those, so a window left open
    cannot undo what a colleague saved meanwhile. `stay` leaves the window open afterwards: the next step decides what happens to it. */
export function dialog(title, body, submitText, onSubmit, stay) {
  const error = h('p', { class: 'error', role: 'alert' });
  const submit = h('button', { type: 'submit' }, submitText);
  const form = h('form', {
    onsubmit: async e => {
      e.preventDefault();
      if (submit.disabled) return;
      submit.disabled = true;
      error.textContent = '';
      try {
        const now = values(form);
        await onSubmit(now, Object.fromEntries(Object.entries(now).filter(([k, v]) => v !== before[k])));
        if (!stay) {
          closeDialog();
          await app.redraw();
        }
      } catch (err) {
        error.textContent = err.message;
        error.scrollIntoView({ block: 'nearest' });
      }
      submit.disabled = false;
    },
  }, h('h2', { id: 'dialog-title' }, title), body, error, h('div', { class: 'actions' }, submit, button('Close', closeDialog, true)));
  $('#dialog').replaceChildren(form);
  const before = values(form);
  if (!$('#dialog').open) $('#dialog').showModal();
  $('#dialog').scrollTop = 0;
}
export const formDialog = (title, fields, submitText, onSubmit) => dialog(title, fields.map(f => (f instanceof Node ? f : field(f))), submitText, onSubmit);
export const formDialogStay = (title, body, submitText, onSubmit) => dialog(title, body, submitText, onSubmit, true);

/** A form that stays on the page. */
export const inlineForm = (body, submitText, onSubmit) => {
  const submit = h('button', { type: 'submit' }, submitText);
  return h('form', { class: 'panel', onsubmit: async e => {
    e.preventDefault();
    submit.disabled = true;
    await attempt(() => onSubmit(values(e.target)));
    submit.disabled = false;
  } }, body, h('div', {}, submit));
};

/** A repeatable block of fields. `makeRow` returns the contents of one block. */
export function repeat(title, addText, makeRow, start = 1) {
  const box = h('div', { class: 'stack' });
  const add = () => {
    const row = h('fieldset', {}, h('legend', {}, title));
    row.append(...makeRow(row), h('div', {}, button('Remove', () => { row.remove(); box.dispatchEvent(new Event('input', { bubbles: true })); }, true)));
    box.append(row);
  };
  for (let i = 0; i < start; i++) add();
  return { el: [box, h('div', {}, button(addText, add, true))], box, read: () => [...box.children].map(values) };
}

export const repOptions = () => [['', 'Not assigned'], ...app.meta.users.filter(u => u.active && u.role !== 'warehouse').map(u => [u.id, u.name])];
export const opts = (...list) => list.map(x => [x, capital(x)]);
export const row = fields => h('div', { class: 'row' }, fields.map(field));

/** Prints one document of a page and leaves the rest out. */
export function print(doc) {
  doc.classList.add('print-now');
  document.body.classList.add('print-one');
  addEventListener('afterprint', () => { doc.classList.remove('print-now'); document.body.classList.remove('print-one'); }, { once: true });
  window.print();
}
/** The company's own details at the top of a document. */
export const letterhead = () => {
  const c = app.meta.company;
  return h('p', {}, h('b', {}, c.name), [c.address, [c.phone, c.email].filter(Boolean).join(', '), c.trn && `TRN ${c.trn}`, c.licence_no && `Licence ${c.licence_no}`].filter(Boolean).map(x => [h('br'), x]));
};
export const addressee = c => h('p', {}, h('b', {}, c.name), [[c.address, c.emirate].filter(Boolean).join(', '), c.phone, c.trn && `TRN ${c.trn}`].filter(Boolean).map(x => [h('br'), x]));
