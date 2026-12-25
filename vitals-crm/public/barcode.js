// Reads what a medicine box's barcode says. Shared by the screens and the server.
const GS = '\x1d'; // separator a GS1 code puts after a field of variable length

/** Plain product numbers (EAN, UPC, GTIN) are kept as 14 digits so every form of one number matches. */
export const productKey = code => {
  const c = String(code ?? '').trim();
  return /^\d{8}$|^\d{12,14}$/.test(c) ? c.padStart(14, '0') : c;
};

/** Batch numbers are the same whatever the case, spaces or dashes they were typed with. */
export const batchKey = text => String(text ?? '').normalize('NFKC').toUpperCase().replace(/[^\p{L}\p{N}]/gu, '');

// YYMMDD; day 00 means the last day of that month. A date that does not exist gives nothing, so it has to be typed from the box.
const gs1Date = v => {
  if (!/^\d{6}$/.test(v)) return '';
  const year = 2000 + Number(v.slice(0, 2)), month = Number(v.slice(2, 4)), day = Number(v.slice(4, 6));
  const date = new Date(Date.UTC(year, day ? month - 1 : month, day));
  return month >= 1 && month <= 12 && date.getUTCMonth() === month - 1 ? date.toISOString().slice(0, 10) : '';
};

/** A GS1 square code carries the product, expiry and batch; any other code is just the product number. */
export function readBarcode(raw) {
  let rest = String(raw ?? '').replace(/^\](d2|C1|Q3)/, '').replace(/^\x1d/, '').trim();
  // The same code as printed under the bars, with its field numbers in brackets.
  if (rest.startsWith('(01)')) rest = rest.replace(/\((\d{2})\)/g, (_, id, at) => (at ? GS : '') + id);
  if (!/^01\d{14}/.test(rest) || rest.length === 14) return { code: productKey(rest) };
  const out = { code: rest.slice(2, 16) };
  rest = rest.slice(16).replace(/^\x1d/, '');
  while (rest) {
    const id = rest.slice(0, 2);
    if (id === '17' || id === '11') {
      if (id === '17') out.expiry = gs1Date(rest.slice(2, 8));
      rest = rest.slice(8);
    } else if (id === '10' || id === '21') {
      const end = rest.indexOf(GS);
      if (id === '10') out.batch_no = rest.slice(2, end < 0 ? undefined : end);
      rest = end < 0 ? '' : rest.slice(end);
    } else break; // a field this app does not use; what was read so far still stands
    if (rest.startsWith(GS)) rest = rest.slice(1);
  }
  return out;
}
