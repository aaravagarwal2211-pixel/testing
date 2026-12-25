// The simple records people type in: which columns a browser may set, and what counts as a sensible value.
import { productKey } from '../public/barcode.js';
import * as d from './domain.js';

export const need = (c, m) => { if (!c) throw new d.UserError(m); };
const COLS = {
  customers: ['name', 'type', 'status', 'contact', 'phone', 'email', 'address', 'emirate', 'trn', 'licence_no', 'licence_expiry', 'credit_limit', 'payment_days', 'rep_id', 'consent', 'referred_by'],
  medicines: ['name', 'composition', 'strength', 'form', 'manufacturer', 'pack', 'price', 'vat_pct', 'reorder_level', 'barcode', 'archived'],
  suppliers: ['name', 'contact', 'phone', 'email'],
  tasks: ['customer_id', 'rep_id', 'title', 'due', 'done'],
  deals: ['customer_id', 'rep_id', 'title', 'value', 'stage'],
  interactions: ['customer_id', 'kind', 'body'],
};
export const CHOICES = {
  type: ['pharmacy', 'clinic', 'hospital', 'distributor', 'other'], status: ['lead', 'active', 'inactive'],
  kind: ['call', 'visit', 'whatsapp', 'email', 'note'], stage: ['new', 'qualified', 'proposal', 'won', 'lost'],
};
const NAMES = { name: 'Name', composition: 'Composition', title: 'Title', body: 'Notes', price: 'Price', type: 'Type', status: 'Stage', kind: 'Kind of contact', stage: 'Stage' };
const REQUIRED = ['name', 'composition', 'title', 'body', 'price', ...Object.keys(CHOICES)];

const number = (v, what, { min = 0, max = 1e7, whole } = {}) => {
  const n = Number(v);
  need(Number.isFinite(n) && n >= min && n <= max && (!whole || Number.isInteger(n)), `${what} must be a ${whole ? 'whole ' : ''}number from ${min} to ${max}`);
  return n;
};
export const isEmail = s => /^[^\s@?&,;<>]+@[^\s@?&,;<>]+\.[^\s@?&,;<>]+$/.test(s);
/** 15 digits, with any spaces or dashes taken out. */
export const taxNumber = v => { const t = String(v).replace(/[\s-]/g, ''); need(/^\d{15}$/.test(t), 'A UAE tax registration number (TRN) has 15 digits'); return t; };
const date = (v, what) => { need(d.isDate(v), `${what} must be a date written as YYYY-MM-DD`); return v; };

/**
 * Checks one record from a browser or a file and returns the columns to save.
 * `was` is the saved record: a value that is not being changed is never refused, so older records can still be edited.
 */
export function record(table, body, was = null) {
  const row = {};
  for (const col of COLS[table]) {
    let v = body[col];
    if (v === undefined) continue;
    need(v === null || typeof v !== 'object', `${NAMES[col] ?? col} is not valid`);
    if (typeof v === 'string') { v = v.trim(); need(v.length <= 5000, `${NAMES[col] ?? col} is too long`); }
    if (v === '' || v === null) {
      need(!REQUIRED.includes(col), `${NAMES[col]} is required`);
      row[col] = null;
      continue;
    }
    if (was && String(was[col]) === String(v) && !['price', 'value', 'credit_limit'].includes(col)) { row[col] = was[col]; continue; }
    if (CHOICES[col] && (col !== 'status' || table === 'customers')) need(CHOICES[col].includes(v), `${NAMES[col]} must be one of: ${CHOICES[col].join(', ')}`);
    if (['price', 'value', 'credit_limit'].includes(col)) v = d.toFils(v);
    if (col === 'vat_pct') v = number(v, 'VAT', { max: 100 });
    if (col === 'reorder_level') v = number(v, 'Warning level', { whole: true });
    if (col === 'payment_days') v = number(v, 'Days to pay', { max: 365, whole: true });
    if (['done', 'archived', 'consent'].includes(col)) v = Number(v) ? 1 : 0;
    if (['rep_id', 'customer_id', 'referred_by'].includes(col)) v = number(v, 'That choice', { min: 1, max: 1e12, whole: true });
    if (col === 'due') v = date(v, 'Due date');
    if (col === 'licence_expiry') v = date(v, 'Licence expiry');
    if (col === 'trn') v = taxNumber(v);
    if (col === 'email') need(isEmail(v), 'That email address is not valid');
    if (col === 'barcode') v = productKey(v) || null;
    if (col === 'phone') {
      if (table === 'customers') v = d.normalizePhone(v);
      if (!was || was.phone !== v) need(/^\+?\d{7,15}$/.test(String(v).replace(/[\s-]/g, '')), 'That phone number is not valid');
    }
    row[col] = v;
  }
  if (!was) for (const col of { customers: ['name'], medicines: ['name', 'composition', 'price'], suppliers: ['name'], tasks: ['title'], deals: ['customer_id', 'title'], interactions: ['customer_id', 'body'] }[table]) {
    need(row[col] !== undefined && row[col] !== null, `${NAMES[col] ?? 'Customer'} is required`);
  }
  // Columns that cannot be empty in the database.
  for (const [col, empty] of [['reorder_level', 0], ['value', 0], ['done', 0], ['archived', 0], ['consent', 0]]) if (row[col] === null) row[col] = empty;
  return row;
}
