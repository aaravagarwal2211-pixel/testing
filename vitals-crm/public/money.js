// Invoice sums, in whole fils. The order screen and the server use this same code, so the total shown while typing is the total charged.

/** Splits a whole amount over parts by weight, so the shares always add up to it. */
export function spread(amount, weights) {
  const sum = weights.reduce((a, b) => a + b, 0);
  let seen = 0, given = 0;
  return weights.map(w => {
    seen += w;
    const upTo = sum ? Math.round(amount * seen / sum) : 0, share = upTo - given;
    given = upTo;
    return share;
  });
}

/** VAT is worked out line by line, because medicines can have different rates, and the invoice is the sum of its lines. */
export function invoiceSums(lines, discount = 0) {
  const shares = spread(discount, lines.map(l => l.amount));
  const out = lines.map((l, n) => ({ discount: shares[n], vat: Math.round((l.amount - shares[n]) * l.vat_pct / 100) }));
  const subtotal = lines.reduce((n, l) => n + l.amount, 0), vat = out.reduce((n, l) => n + l.vat, 0);
  return { lines: out, subtotal, discount, vat, total: subtotal - discount + vat };
}
