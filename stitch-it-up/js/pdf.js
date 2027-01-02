// Full-size pattern as a PDF: every piece at 1:1, split over ordinary printer pages with overlap marks.
import { SEAM } from './draft.js';

export const PAPER = { A4: [21, 29.7], Letter: [21.59, 27.94] };
const PT = 72 / 2.54, MARGIN = 1, OVERLAP = 1;
const f = (n) => (Math.round(n * 1000) / 1000).toString();
// PDF's built-in fonts only know Latin letters; anything else becomes "?"
const text = (s) => String(s).normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/[^\x20-\x7e]/g, '?').replace(/[\\()]/g, '\\$&');

const inside = ([x, y], poly) => poly.reduce((c, [x1, y1], i) => {
  const [x2, y2] = poly[(i + 1) % poly.length];
  return (y1 > y) !== (y2 > y) && x < ((x2 - x1) * (y - y1)) / (y2 - y1) + x1 ? !c : c;
}, false);
// Does any part of the piece land on this tile? Sampled every 0.5 cm, edges included.
function touches(poly, x, y, w, h) {
  if (inside([x + w / 2, y + h / 2], poly)) return true;
  return poly.some((p, i) => {
    const q = poly[(i + 1) % poly.length], n = Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / 0.5) + 1;
    for (let k = 0; k <= n; k++) {
      const a = p[0] + ((q[0] - p[0]) * k) / n, b = p[1] + ((q[1] - p[1]) * k) / n;
      if (a >= x && a <= x + w && b >= y && b <= y + h) return true;
    }
    return false;
  });
}

export function tiles(piece, paper) {
  const [pw, ph] = PAPER[paper], w = pw - 2 * MARGIN, h = ph - 2 * MARGIN;
  const sx = w - OVERLAP, sy = h - OVERLAP, out = [];
  const cols = Math.max(1, Math.ceil((piece.w - OVERLAP) / sx)), rows = Math.max(1, Math.ceil((piece.h - OVERLAP) / sy));
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++)
    if (touches(piece.cut, c * sx, r * sy, w, h)) out.push({ x: c * sx, y: r * sy, w, h, label: String.fromCharCode(65 + r) + (c + 1) });
  return out;
}

export function patternPdf(title, pieces, paper = 'A4') {
  const [pw, ph] = PAPER[paper], pages = [];
  const X = (x) => f(x * PT), Y = (y) => f((ph - y) * PT);
  const say = (x, y, size, s, bold) => `BT /F${bold ? 2 : 1} ${size} Tf ${X(x)} ${Y(y)} Td (${text(s)}) Tj ET\n`;
  const path = (pts, close) => pts.map(([x, y], i) => `${X(x)} ${Y(y)} ${i ? 'l' : 'm'}`).join(' ') + (close ? ' h S\n' : ' S\n');

  const sheets = pieces.map((p) => ({ p, t: tiles(p, paper) }));
  const total = sheets.reduce((n, s) => n + s.t.length, 0) + 1;
  let c = say(2, 3, 22, title, true) + say(2, 4, 11, 'Full-size sewing pattern');
  ['Print at 100% / "Actual size". Do not use "Fit to page".',
    'Measure the square below first. It must be exactly 5 cm.',
    'Each piece is split over pages named A1, A2, B1... Rows are letters, columns are numbers.',
    `Overlap neighbouring pages by ${OVERLAP} cm so the grey frames line up, then tape.`,
    `Solid line: cut here. Dashed line: sew here (${SEAM} cm inside the cut line).`,
    'The long arrow runs along the straight grain of the fabric.',
  ].forEach((s, i) => { c += say(2, 5.4 + i * 0.65, 10.5, s); });
  c += `1 w ${X(2)} ${Y(15)} ${f(5 * PT)} ${f(5 * PT)} re S\n` + say(2.5, 12.7, 10, '5 cm test square');
  c += say(2, 16.4, 12, 'Pieces to cut', true);
  sheets.forEach(({ p, t }, i) => { c += say(2, 17.2 + i * 0.6, 10.5, `${p.name}: cut ${p.qty}${p.pair ? ' (one mirrored)' : ''}, ${Math.round(p.w)} x ${Math.round(p.h)} cm, ${t.length} page${t.length > 1 ? 's' : ''}`); });
  pages.push(c);

  for (const { p, t } of sheets) for (const tile of t) {
    const at = ([x, y]) => [x - tile.x + MARGIN, y - tile.y + MARGIN];
    let s = `0.75 G 0.4 w ${X(MARGIN)} ${Y(ph - MARGIN)} ${f(tile.w * PT)} ${f(tile.h * PT)} re S\n`;
    s += `q ${X(MARGIN)} ${Y(ph - MARGIN)} ${f(tile.w * PT)} ${f(tile.h * PT)} re W n\n`;
    s += `0 G 1.4 w ${path(p.cut.map(at), true)}`;
    s += `0.7 w [6 4] 0 d ${path(p.poly.map(at), true)}`;
    for (const l of p.lines) s += path(l.map(at));
    s += '[] 0 d ';
    for (const d of p.dots.map(at)) s += path([[d[0] - 0.4, d[1]], [d[0] + 0.4, d[1]]]) + path([[d[0], d[1] - 0.4], [d[0], d[1] + 0.4]]);
    const g = p.w * 0.5, a = p.h * 0.3, b = p.h * 0.7, k = Math.min(0.8, (b - a) / 4);
    s += path([[g, a], [g, b]].map(at)) + path([[g - k / 2, a + k], [g, a], [g + k / 2, a + k]].map(at)) + path([[g - k / 2, b - k], [g, b], [g + k / 2, b - k]].map(at));
    s += 'Q\n' + say(MARGIN + 0.3, MARGIN + 0.55, 9, `${p.name} ${tile.label}   cut ${p.qty}${p.pair ? ' (one mirrored)' : ''}`, true);
    s += say(MARGIN + 0.3, ph - 0.45, 7.5, `${title}   page ${pages.length + 1} of ${total}`);
    pages.push(s);
  }

  // assemble the file
  const objs = ['<< /Type /Catalog /Pages 2 0 R >>',
    `<< /Type /Pages /Count ${pages.length} /Kids [${pages.map((_, i) => `${5 + i * 2} 0 R`).join(' ')}] >>`,
    '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>', '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>'];
  pages.forEach((s, i) => objs.push(
    `<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${f(pw * PT)} ${f(ph * PT)}] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents ${6 + i * 2} 0 R >>`,
    `<< /Length ${s.length} >>\nstream\n${s}endstream`));
  let file = '%PDF-1.4\n';
  const at = objs.map((o, i) => { const pos = file.length; file += `${i + 1} 0 obj\n${o}\nendobj\n`; return pos; });
  const xref = file.length;
  file += `xref\n0 ${objs.length + 1}\n0000000000 65535 f \n${at.map((n) => `${String(n).padStart(10, '0')} 00000 n \n`).join('')}`;
  file += `trailer\n<< /Size ${objs.length + 1} /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF`;
  return file; // ASCII only, so string length equals byte length
}
