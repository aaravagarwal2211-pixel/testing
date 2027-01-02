// The "spec" is the one description of a garment that everything else reads:
// the AI writes it, the sliders edit it, the 3D view and the pattern are built from it.
// normalizeSpec is the trust boundary: whatever comes in, what goes out is drawable.

export const KINDS = {
  top: 'Top', dress: 'Dress', skirt: 'Skirt', trousers: 'Trousers',
  apron: 'Apron', tote: 'Tote bag', pouch: 'Zip pouch', cushion: 'Cushion cover', panel: 'Flat piece',
};
export const OPTIONS = {
  neckline: { crew: 'Round', scoop: 'Scoop', v: 'V-neck', boat: 'Boat', square: 'Square' },
  collar: { none: 'No collar', shirt: 'Shirt collar', stand: 'Stand collar', hood: 'Hood' },
  sleeveShape: { straight: 'Straight', puff: 'Puff', bell: 'Bell' },
  opening: { none: 'Pull on', buttons: 'Front buttons', zip: 'Zip' },
  fit: { close: 'Close', regular: 'Regular', loose: 'Loose', oversized: 'Oversized' },
  skirtShape: { straight: 'Straight', aline: 'A-line', gathered: 'Gathered', circle: 'Full circle' },
  waist: { elastic: 'Elastic waist', zip: 'Zip and waistband' },
  legShape: { slim: 'Slim', straight: 'Straight', wide: 'Wide' },
  pattern: { solid: 'Solid', stripes: 'Stripes', checks: 'Checks', dots: 'Dots', floral: 'Floral', print: 'Print' },
};
// [min, max, default] in cm (count and pockets are plain numbers)
const LENGTHS = { top: [38, 95, 64], dress: [75, 150, 102], skirt: [28, 110, 62], trousers: [30, 115, 100] };
const SIZES = {
  tote: { width: [18, 60, 36], height: [18, 60, 38], depth: [0, 25, 10] },
  pouch: { width: [8, 45, 22], height: [6, 35, 15], depth: [0, 0, 0] },
  cushion: { width: [20, 80, 45], height: [20, 80, 45], depth: [0, 0, 0] },
  apron: { width: [40, 95, 72], height: [45, 105, 80], depth: [0, 0, 0] },
  panel: { width: [5, 250, 40], height: [5, 300, 140], depth: [0, 0, 0] },
};

// Which controls make sense for which kind.
export const FIELDS = {
  top: ['length', 'sleeve', 'neckline', 'collar', 'sleeveShape', 'opening', 'fit', 'pockets'],
  dress: ['length', 'sleeve', 'neckline', 'collar', 'sleeveShape', 'skirtShape', 'opening', 'fit', 'pockets'],
  skirt: ['length', 'skirtShape', 'waist', 'pockets'],
  trousers: ['length', 'legShape', 'waist', 'fit', 'pockets'],
  apron: ['width', 'height', 'pockets'],
  tote: ['width', 'height', 'depth', 'pockets'],
  pouch: ['width', 'height'],
  cushion: ['width', 'height'],
  panel: ['width', 'height', 'count'],
};
export const FIELD_LABELS = {
  length: 'Length', sleeve: 'Sleeve length', neckline: 'Neckline', collar: 'Collar', sleeveShape: 'Sleeve shape',
  opening: 'Opening', fit: 'Fit', pockets: 'Pockets', skirtShape: 'Skirt shape', waist: 'Waist', legShape: 'Leg',
  width: 'Width', height: 'Height', depth: 'Depth', count: 'How many',
};

const num = (v, [lo, hi, dflt]) => {
  const n = typeof v === 'string' ? parseFloat(v) : v;
  return Number.isFinite(n) ? Math.min(hi, Math.max(lo, Math.round(n * 2) / 2)) : dflt;
};
const pick = (v, table, dflt) => (typeof v === 'string' && Object.hasOwn(table, v) ? v : dflt);
const hex = (v, dflt) => (/^#[0-9a-f]{6}$/i.test(v) ? v.toLowerCase() : dflt);

export function range(kind, field) {
  if (field === 'length') return LENGTHS[kind];
  if (field === 'sleeve') return [0, 64, 0];
  if (field === 'pockets') return [0, 4, 0];
  if (field === 'count') return [1, 12, 1];
  return SIZES[kind]?.[field];
}

export function normalizeSpec(raw) {
  const r = raw && typeof raw === 'object' ? raw : {};
  const kind = pick(r.kind, KINDS, 'top');
  const s = { kind };
  s.length = LENGTHS[kind] ? num(r.length, LENGTHS[kind]) : 0;
  s.sleeve = kind === 'top' || kind === 'dress' ? num(r.sleeve, [0, 64, 0]) : 0;
  for (const f of ['width', 'height', 'depth']) s[f] = SIZES[kind] ? num(r[f], SIZES[kind][f]) : 0;
  s.count = kind === 'panel' ? Math.round(num(r.count, [1, 12, 1])) : 1;
  s.pockets = FIELDS[kind].includes('pockets') ? Math.round(num(r.pockets, [0, 4, 0])) : 0;
  s.neckline = pick(r.neckline, OPTIONS.neckline, 'crew');
  s.collar = pick(r.collar, OPTIONS.collar, 'none');
  if (s.collar !== 'none') s.neckline = s.neckline === 'v' && s.collar === 'hood' ? 'v' : 'crew';
  s.sleeveShape = pick(r.sleeveShape, OPTIONS.sleeveShape, 'straight');
  s.opening = pick(r.opening, OPTIONS.opening, 'none');
  s.fit = pick(r.fit, OPTIONS.fit, 'regular');
  s.skirtShape = pick(r.skirtShape, OPTIONS.skirtShape, 'aline');
  s.waist = pick(r.waist, OPTIONS.waist, 'elastic');
  s.legShape = pick(r.legShape, OPTIONS.legShape, 'straight');
  s.pattern = pick(r.pattern, OPTIONS.pattern, 'solid');
  s.main = hex(r.main, '#5b7fa6');
  s.accent = hex(r.accent, '#f2f0e9');
  return s;
}

// Body sizes in cm. Starting points, every number can be edited in the app.
export const BODY_PRESETS = {
  'Kid 8': { bust: 66, waist: 58, hip: 70, height: 128 },
  XS: { bust: 82, waist: 64, hip: 90, height: 162 },
  S: { bust: 88, waist: 70, hip: 96, height: 165 },
  M: { bust: 94, waist: 76, hip: 102, height: 168 },
  L: { bust: 102, waist: 84, hip: 110, height: 171 },
  XL: { bust: 110, waist: 93, hip: 118, height: 173 },
  XXL: { bust: 120, waist: 104, hip: 128, height: 174 },
};
export function normalizeBody(b) {
  const r = b && typeof b === 'object' ? b : {};
  return {
    bust: num(r.bust, [50, 160, 94]), waist: num(r.waist, [45, 150, 76]),
    hip: num(r.hip, [50, 170, 102]), height: num(r.height, [90, 210, 168]),
  };
}
export const EASE = { close: 4, regular: 10, loose: 18, oversized: 28 };
