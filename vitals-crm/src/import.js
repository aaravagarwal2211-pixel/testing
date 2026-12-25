// Bringing in a CSV file. Nothing is saved unless every row is right, so a corrected file can simply be sent again.
import { get, insert, tx } from './db.js';
import * as d from './domain.js';
import { batchKey } from '../public/barcode.js';
import { parse } from './csv.js';
import { need, record } from './records.js';

export const COLUMNS = {
  medicines: ['name', 'composition', 'strength', 'form', 'manufacturer', 'pack', 'price', 'reorder_level', 'barcode', 'quantity', 'batch_no', 'expiry', 'cost'],
  customers: ['name', 'type', 'status', 'contact', 'phone', 'email', 'address', 'emirate', 'trn', 'licence_no', 'licence_expiry', 'consent'],
};
const NEEDED = { medicines: ['name', 'composition', 'price'], customers: ['name'] };
const same = (a, b) => String(a ?? '').trim().toLowerCase() === String(b ?? '').trim().toLowerCase();

function medicineRow(db, r, userId) {
  need(r.name && r.composition, 'name and composition are required');
  const { quantity = '', batch_no, expiry, cost, ...details } = r;
  const known = get(db, 'SELECT * FROM medicines WHERE name=?', r.name);
  let id = known?.id;
  if (known) {
    // The same medicine on several rows is several batches. A row that disagrees with what is recorded is a mistake somewhere.
    for (const key of ['composition', 'strength', 'pack']) need(!r[key] || !known[key] || same(r[key], known[key]), `${r.name} is already recorded with a different ${key}: ${known[key]}`);
    need(!r.price || d.toFils(r.price) === known.price, `${r.name} is already recorded at AED ${(known.price / 100).toFixed(2)}. Change prices under Stock`);
  } else {
    need(Number(r.price) > 0, `${r.name} needs a price above 0`);
    id = insert(db, 'medicines', { ...record('medicines', details), source: 'CSV import, not checked by staff' });
  }
  if (quantity === '0') return;
  if (quantity === '') return need(!batch_no, `Batch ${batch_no} has no quantity`);
  const old = get(db, 'SELECT batch_no FROM batches WHERE medicine_id=? AND code_key=?', id, batchKey(batch_no));
  need(!old, `Batch ${old?.batch_no} of ${r.name} is already recorded. To change its count, use Correct on the medicine's page`);
  d.putBatch(db, { medicine_id: id, batch_no, expiry, qty: quantity, cost: d.toFils(cost || 0) }, 'CSV import', userId);
}

function customerRow(db, r) {
  if (r.consent !== undefined) {
    need(/^(1|0|yes|no|true|false|)$/i.test(r.consent), 'consent must be yes or no');
    r.consent = /^(1|yes|true)$/i.test(r.consent) ? 1 : 0;
  }
  for (const key of ['type', 'status']) if (r[key]) r[key] = r[key].toLowerCase(); else delete r[key];
  d.addCustomer(db, record('customers', r), true);
}

export function importCsv(db, kind, text, userId) {
  const { keys, rows } = parse(String(text ?? ''));
  need(rows.length, 'The file has no rows');
  need(rows.length <= 5000, 'Import at most 5000 rows at a time');
  const odd = keys.filter(k => !COLUMNS[kind].includes(k)), missing = NEEDED[kind].filter(k => !keys.includes(k));
  need(!odd.length, `Column "${odd[0]}" is not known. Use only: ${COLUMNS[kind].join(', ')}`);
  need(!missing.length, `The file has no "${missing[0]}" column`);
  const errors = [];
  try {
    tx(db, () => {
      rows.forEach((r, i) => {
        try { (kind === 'medicines' ? medicineRow : customerRow)(db, r, userId); }
        catch (e) {
          if (!(e instanceof d.UserError) && !/constraint/.test(e.message)) throw e;
          errors.push(`Row ${i + 2}: ${e instanceof d.UserError ? e.message : 'the same name or barcode is already used'}`);
        }
      });
      need(!errors.length, 'undo');
    });
  } catch (e) { if (!errors.length) throw e; }
  return { added: errors.length ? 0 : rows.length, failed: errors.length, errors: errors.slice(0, 50) };
}
