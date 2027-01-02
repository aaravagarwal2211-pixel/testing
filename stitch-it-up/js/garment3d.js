// Builds the garment in 3D from the same spec and measurements as the pattern, wrapped in the real fabric photo.
// Units are cm. y = 0 is where the shoulder meets the neck; everything hangs down from there. +z faces you.
import { bodice, hasWaistSeam, draft, bounds } from './draft.js';

const PI = Math.PI, TAU = PI * 2;
const lerp = (a, b, t) => a + (b - a) * t;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const smooth = (t) => t * t * (3 - 2 * t);
// half-width of an ellipse with circumference c and depth/width ratio r
const halfWidth = (c, r) => c / (PI * (3 * (1 + r) - Math.sqrt((3 + r) * (1 + 3 * r))));
// keys: [[y, value], ...] from top (high y) to bottom
function along(keys, y) {
  if (y >= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const [y1, v1] = keys[i], [y0, v0] = keys[i - 1];
    if (y >= y1) return lerp(v0, v1, smooth((y0 - y) / (y0 - y1)));
  }
  return keys.at(-1)[1];
}

export function createViewer(THREE, canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(26, 1, 10, 4000);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x9db5ad, 1.9));
  const sun = new THREE.DirectionalLight(0xfff4e0, 2.3); sun.position.set(-120, 160, 220); scene.add(sun);
  const back = new THREE.DirectionalLight(0xffffff, 1.1); back.position.set(160, 80, -200); scene.add(back);
  let current = null, yaw = 0.5, pitch = 0.08, zoom = 1, textures = new Map();

  // ---------- surfaces ----------
  // f(u, v) -> [x, y, z]; uv(u, v) -> cm along the cloth
  function surface(nu, nv, f, uv, material, closed = true) {
    const pos = [], tex = [], idx = [];
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { pos.push(...f(i / nu, j / nv)); tex.push(...uv(i / nu, j / nv)); }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + nu + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(tex, 2));
    g.setIndex(idx); g.computeVertexNormals();
    if (closed) { // average the normals where the tube closes, so there is no visible line
      const n = g.attributes.normal;
      for (let j = 0; j <= nv; j++) {
        const a = j * (nu + 1), b = a + nu, v = [0, 1, 2].map((k) => n.array[a * 3 + k] + n.array[b * 3 + k]), l = Math.hypot(...v) || 1;
        n.setXYZ(a, ...v.map((x) => x / l)); n.setXYZ(b, ...v.map((x) => x / l));
      }
    }
    return new THREE.Mesh(g, material);
  }
  function stitch(points, color) {
    const g = new THREE.BufferGeometry().setFromPoints(points.map((p) => new THREE.Vector3(...p)));
    const line = new THREE.Line(g, new THREE.LineDashedMaterial({ color, dashSize: 1.1, gapSize: 0.7, transparent: true, opacity: 0.85 }));
    line.computeLineDistances(); return line;
  }

  function fabric(spec, photo, tileCm) {
    const key = photo || `${spec.pattern}${spec.main}${spec.accent}`;
    let t = textures.get(key);
    if (!t) {
      const c = photo ? photo : paintFabric(spec);
      t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
      t.wrapS = t.wrapT = photo ? THREE.MirroredRepeatWrapping : THREE.RepeatWrapping;
      textures.set(key, t);
      if (textures.size > 24) { const [k, old] = textures.entries().next().value; old.dispose(); textures.delete(k); }
    }
    t.repeat.set(1 / tileCm, 1 / tileCm);
    return t;
  }

  // ---------- body ----------
  function shape(body) {
    const k = body.height / 168, sh = body.bust * 0.1 + 10;
    const [bR, wR, hR] = [0.74, 0.76, 0.78];
    const bw = halfWidth(body.bust, bR), ww = halfWidth(body.waist, wR), hw = halfWidth(body.hip, hR), nk = body.bust * 0.04 + 2;
    const Y = { bust: -27 * k, waist: -42 * k, hip: -62 * k, crotch: -68 * k };
    return {
      k, Y, sh,
      rx: [[9 * k, nk * 0.95], [1, nk * 1.08], [-1.5, nk * 1.5], [-4.6, sh * 0.93], [-10, sh * 0.96], [-20 * k, bw * 0.99], [Y.bust, bw], [Y.waist, ww], [Y.hip, hw], [Y.crotch, hw * 0.97], [Y.crotch - 6, hw * 0.8]],
      rz: [[9 * k, nk * 0.95], [1, nk * 1.05], [-1.5, nk * 1.15], [-4.6, bw * 0.5], [-10, bw * 0.62], [-20 * k, bw * bR * 0.96], [Y.bust, bw * bR], [Y.waist, ww * wR], [Y.hip, hw * hR], [Y.crotch, hw * hR * 0.97], [Y.crotch - 6, hw * hR * 0.8]],
    };
  }
  function dressForm(body, floor, cutAt) {
    const g = new THREE.Group(), S = shape(body);
    const linen = new THREE.MeshStandardMaterial({ color: 0xe9e2d3, roughness: 1 }), wood = new THREE.MeshStandardMaterial({ color: 0x8a5a34, roughness: 0.6 });
    const top = 9 * S.k, bot = cutAt ?? S.Y.crotch - 6;
    g.add(surface(48, 50, (u, v) => { const y = lerp(bot, top, v), a = u * TAU; return [(along(S.rx, y) - 0.4) * Math.cos(a), y, (along(S.rz, y) - 0.4) * Math.sin(a)]; }, (u, v) => [u, v], linen));
    const cap = (r1, r2, h, y, m) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, 32), m); c.position.y = y; g.add(c); };
    const nr = along(S.rx, top);
    cap(nr * 0.9, nr, 1.6, top + 0.8, wood); cap(1.2, 1.2, 4, top + 3, wood);
    cap(along(S.rx, bot) * 0.96, along(S.rx, bot) * 0.96, 0.6, bot, linen);
    g.children.at(-1).scale.z = along(S.rz, bot) / along(S.rx, bot); // hips are oval
    cap(1.5, 1.5, bot - floor, (bot + floor) / 2, wood); cap(15, 17, 2, floor + 1, wood);
    return g;
  }

  // ---------- garments ----------
  function build(spec, body, look) {
    const g = new THREE.Group(), S = shape(body);
    look.drop = 0;
    const map = fabric(spec, look.photo, look.tileCm || 18);
    const cloth = new THREE.MeshStandardMaterial({ map, side: THREE.DoubleSide, roughness: 0.92 });
    const plain = new THREE.MeshStandardMaterial({ color: spec.accent, side: THREE.DoubleSide, roughness: 0.8 });
    const thread = spec.accent;
    const torso = spec.kind === 'top' || spec.kind === 'dress';

    // A hanging tube around the body. circ: [[y, circumference]], edge(angle) -> top y
    const tube = (circ, bottom, edge, ripple, rowsAtTop) => {
      const r = (y, a) => {
        const c = along(circ, y), w = halfWidth(c, 0.76);
        const onShoulder = torso ? clamp((y + 20 * S.k) / (20 * S.k - 7)) : 0; // near the shoulders the cloth rests on the body
        const bx = along(S.rx, y) + 0.7, bz = along(S.rz, y) + 0.7;
        let x = Math.max(bx, lerp(w, bx + look.drop, smooth(onShoulder))), z = Math.max(bz, lerp(w * 0.76, bz, smooth(onShoulder)));
        if (ripple) { const m = 1 + ripple.size * clamp((ripple.top - y) / ripple.over) * Math.sin(a * ripple.n); x *= m; z *= m; }
        return [x, z];
      };
      const at = (u, v) => { const a = u * TAU, t = rowsAtTop ? 1 - (1 - v) ** 1.9 : v, y = lerp(bottom, edge(a), t), [x, z] = r(y, a); return [x * Math.cos(a), y, z * Math.sin(a)]; };
      const wide = along(circ, bottom);
      // Above the armholes, keep the cloth's stripes vertical instead of fanning in towards the neck.
      const chestW = torso ? halfWidth(circ[0][1], 0.76) : 0;
      const grain = (u, v) => {
        const p = at(u, v);
        if (torso && p[1] > circ[0][0]) { const q = Math.acos(clamp(p[0] / chestW, -1, 1)) / TAU; u = u <= 0.5 ? q : 1 - q; }
        return [u * Math.min(wide, 260), p[1]];
      };
      g.add(surface(192, 64, at, grain, cloth));
      const ring = (v) => Array.from({ length: 193 }, (_, i) => { const p = at(i / 192, v); return [p[0] * 1.012, p[1], p[2] * 1.012]; });
      g.add(stitch(ring(0.02), thread));
      return { at, ring };
    };

    if (torso) {
      const b = bodice(spec, body);
      look.drop = b.drop;
      // Neckline: for each direction around the neck, slide down the shoulder until we meet the drawn neckline curve.
      const neckAt = (front) => (y) => { // half-width of the neck hole at depth -y
        const d = front ? b.neckD : b.backD, t = clamp(-y / d);
        if (front && spec.neckline === 'v') return b.neckW * (1 - t);
        if (front && spec.neckline === 'square') return t >= 1 ? 0 : b.neckW;
        return b.neckW * Math.sqrt(Math.max(0, 1 - t ** 2.2));
      };
      const edge = (a) => {
        const hole = neckAt(Math.sin(a) >= 0), c = Math.abs(Math.cos(a));
        let lo = -(Math.sin(a) >= 0 ? b.neckD : b.backD), hi = 0.6;
        for (let i = 0; i < 26; i++) { const y = (lo + hi) / 2; if ((along(S.rx, y) + 0.7) * c > hole(y)) lo = y; else hi = y; }
        return lo;
      };
      const ease = b.ease, chest = body.bust + ease;
      let circ, bottom, ripple;
      if (spec.kind === 'top') {
        bottom = -spec.length;
        circ = [[-b.scye, chest], [S.Y.waist, chest], [Math.min(bottom, S.Y.hip) - 1, spec.length > b.waistY + 10 ? Math.max(chest, body.hip + ease - 4) : chest]];
      } else {
        const waist = Math.min(chest, body.waist + ease + (spec.fit === 'close' ? 2 : 8));
        bottom = hasWaistSeam(spec) ? S.Y.waist : -spec.length;
        circ = [[-b.scye, chest], [S.Y.waist, waist]];
        if (!hasWaistSeam(spec)) {
          const hip = Math.max(waist, body.hip + ease);
          circ.push([S.Y.hip, hip], [Math.min(bottom, S.Y.hip - 2), hip + (spec.skirtShape === 'aline' ? Math.max(0, spec.length - b.hipY) * 1.28 : 0)]);
          if (spec.skirtShape === 'aline') ripple = { top: S.Y.hip, over: 50, size: 0.035, n: 9 };
        }
      }
      const main = tube(circ, bottom, edge, ripple, true);
      if (spec.collar === 'none') g.add(stitch(main.ring(0.985), thread));
      if (hasWaistSeam(spec)) skirt(along(circ, S.Y.waist), S.Y.waist + 0.5, -spec.length);
      if (spec.sleeve > 0) for (const s of [-1, 1]) sleeve(s, b);
      if (spec.collar === 'shirt' || spec.collar === 'stand') collar(edge, main);
      if (spec.collar === 'hood') hood(b);

      const frontAt = (x, y, lift = 0.35) => { // a point on the front of the garment
        const c = along(circ, y), onSh = clamp((y + 20 * S.k) / (20 * S.k - 7)), w = halfWidth(c, 0.76);
        const rx = Math.max(along(S.rx, y) + 0.7, lerp(w, along(S.rx, y) + 0.7, smooth(onSh))), rz = Math.max(along(S.rz, y) + 0.7, lerp(w * 0.76, along(S.rz, y) + 0.7, smooth(onSh)));
        return [x, y, rz * Math.sqrt(Math.max(0, 1 - (x / rx) ** 2)) + lift];
      };
      if (spec.opening !== 'none') {
        const zs = spec.kind === 'dress' && spec.opening === 'zip' ? -1 : 1, topY = -(zs > 0 ? b.neckD : b.backD) - 1.5;
        const line = (x) => Array.from({ length: 40 }, (_, i) => { const p = frontAt(x, lerp(topY, bottom + 0.5, i / 39), 0.5); return [p[0], p[1], p[2] * zs]; });
        if (spec.opening === 'zip') { for (const x of [-0.45, 0.45]) g.add(stitch(line(x), thread)); g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(line(0).map((p) => new THREE.Vector3(...p))), 60, 0.35, 6), plain)); }
        else {
          for (const x of [-1.6, 1.6]) g.add(stitch(line(x), thread));
          const n = Math.max(3, Math.round((-bottom - b.neckD) / 9));
          for (let i = 0; i < n; i++) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.75, 0.35, 20), plain); m.position.set(...frontAt(0, lerp(topY - 1, bottom + 8, i / (n - 1)), 0.6)); m.rotation.x = PI / 2; g.add(m); }
        }
      }
      patchPockets(frontAt, spec.kind === 'top' && spec.pockets <= 2 ? [[8, -b.scye + 2], [-8, -b.scye + 2], [9, S.Y.waist - 4], [-9, S.Y.waist - 4]] : [[11, S.Y.waist - 8], [-11, S.Y.waist - 8], [8, -b.scye + 2], [-8, -b.scye + 2]], spec.kind === 'top' && spec.pockets <= 2 ? 5.5 : 7.5, hasWaistSeam(spec));
    } else if (spec.kind === 'skirt') {
      skirt(spec.waist === 'elastic' ? body.waist + 2 : body.waist + 2, S.Y.waist + 1.5, S.Y.waist + 1.5 - spec.length, true);
    } else if (spec.kind === 'trousers') trousers();
    else if (spec.kind === 'apron') apron();
    else if (spec.kind === 'tote') tote();
    else if (spec.kind === 'cushion' || spec.kind === 'pouch') pillow();
    else hanging();

    function patchPockets(frontAt, spots, half, skip) {
      if (skip) return;
      spots.slice(0, spec.pockets).forEach(([cx, cy]) => {
        const at = (u, v) => frontAt(cx + (u - 0.5) * 2 * half, cy - v * half * 2.3, 0.45);
        g.add(surface(10, 10, at, (u, v) => { const p = at(u, v); return [p[0] + 3, p[1] + 4]; }, cloth, false));
        g.add(stitch([[0, 0], [0, 1], [1, 1], [1, 0], [0, 0]].flatMap(([u, v], i, all) => (i ? Array.from({ length: 9 }, (_, k) => at(lerp(all[i - 1][0], u, k / 8), lerp(all[i - 1][1], v, k / 8))) : [])).map((p) => [p[0], p[1], p[2] + 0.2]), thread));
      });
    }

    function skirt(waist, top, bottom, band) {
      const L = top - bottom, hip = body.hip + 5, full = spec.skirtShape;
      const hem = { straight: hip, aline: hip + L * 1.28, gathered: Math.max(hip + 14, waist * 1.7), circle: waist + L * 4.2 }[full];
      const hipY = Math.max(bottom + 1, Math.min(S.Y.hip, top - 12));
      const circ = full === 'circle' || full === 'gathered'
        ? [[top, waist], [lerp(top, bottom, 0.3), Math.max(hip + 4, lerp(waist, hem, 0.36))], [bottom, full === 'circle' ? hem * 0.72 : hem]]
        : [[top, waist], [hipY, hip], [bottom, hem]];
      tube(circ, bottom, () => top, { straight: null, aline: { top: hipY, over: 50, size: 0.035, n: 9 }, gathered: { top: top + 2, over: 30, size: 0.045, n: 26 }, circle: { top, over: 45, size: 0.14, n: 11 } }[full]);
      if (band) {
        const el = spec.waist === 'elastic', r = (a) => halfWidth(waist, 0.76) + 1.2 + (el ? 0.25 * Math.sin(a * 60) : 0);
        const at = (u, v) => [r(u * TAU) * Math.cos(u * TAU), top - 3.5 + v * 3.9, r(u * TAU) * 0.76 * Math.sin(u * TAU)];
        g.add(surface(360, 3, at, (u, v) => [u * waist, v * 4 + 50], cloth));
        if (!el) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 0.9, 0.4, 20), plain); m.position.set(-halfWidth(waist, 0.76) - 1.5, top - 1.5, 0); m.rotation.z = PI / 2; g.add(m); }
      }
      if (spec.kind === 'skirt') {
        const fa = (x, y, lift) => { const w = halfWidth(along(circ, y), 0.76), rx = Math.max(w, along(S.rx, y) + 0.7), rz = Math.max(w * 0.76, along(S.rz, y) + 0.7); return [x, y, rz * 1.04 * Math.sqrt(Math.max(0, 1 - (x / rx) ** 2)) + lift]; };
        patchPockets(fa, [[11, S.Y.hip + 8], [-11, S.Y.hip + 8]], 7.5, full === 'circle');
      }
    }

    function sleeve(s, b) {
      const piece = draft(spec, body).pieces.find((p) => p.id === 'sleeve');
      const L = Math.max(spec.sleeve, piece.capH + 3) - 3, lean = L > 34 ? 0.3 : 0.5;
      const dir = [Math.sin(lean), -Math.cos(lean)], n = [Math.cos(lean), Math.sin(lean)];
      const puff = spec.sleeveShape === 'puff', bell = spec.sleeveShape === 'bell';
      const arm = Math.min(9.5, (piece.halfW * 2) / TAU / (puff ? 1.25 : 1)), hem = (piece.halfHem * 2) / TAU / (puff ? 1.7 : 1);
      // Start as a slot from shoulder tip to armpit, then turn into a round tube that hangs at an angle.
      const tip = [b.shoulder + 0.2 - 1.4, -5.1], pit = [halfWidth(body.bust + b.ease, 0.76) - 1.5, -b.scye - 0.5];
      const c0 = [tip[0] + 3.4 - n[0] * arm, tip[1] - 0.6 - n[1] * arm];
      const at = (u, v) => {
        const t = 1 - v, a = u * TAU, j = smooth(clamp((t * L) / 9));
        let r = lerp(arm, hem, t) * (puff ? 1 + 0.75 * Math.max(0, Math.sin(PI * t)) ** 0.8 : 1);
        if (bell) r = lerp(arm * 0.95, hem * 1.5, t ** 2.2);
        r *= 1 + 0.03 * t * Math.sin(a * (bell || puff ? 9 : 3) + t * 9);
        const c = [c0[0] + dir[0] * t * L, c0[1] + dir[1] * t * L];
        const top = [0, 1].map((k) => lerp(tip[k] + [0.9, -0.3][k] * t * L, c[k] + n[k] * r, j));
        const low = [0, 1].map((k) => lerp(pit[k], c[k] - n[k] * r, j));
        const q = (Math.cos(a) + 1) / 2, dz = lerp(along(S.rz, -12) * 0.85, r * 0.95, j);
        return [s * lerp(low[0], top[0], q), lerp(low[1], top[1], q), Math.sin(a) * dz];
      };
      g.add(surface(48, 44, at, (u, v) => [u * piece.halfW * 2 + 7, v * L], cloth));
      g.add(stitch(Array.from({ length: 49 }, (_, i) => { const p = at(i / 48, 0.035), m = at((i / 48 + 0.5) % 1, 0.035); return p.map((q, k) => q + (q - m[k]) * 0.015); }), thread));
    }

    function collar(edge, main) {
      const high = spec.collar === 'stand' ? 3.6 : 6.2, gap = spec.opening === 'none' ? 0 : 0.03;
      const at = (u, v) => {
        const a = PI / 2 + lerp(gap, 1 - gap, u) * TAU, [x, y, z] = main.at(((a / TAU) % 1 + 1) % 1, 1);
        const d = Math.hypot(x, z) || 1, nx = x / d, nz = z / d;
        if (spec.collar === 'stand') return [x - nx * v * 0.8, y + v * high, z - nz * v * 0.8];
        // stands up first, then folds over and out
        const up = Math.min(v / 0.4, 1), over = clamp((v - 0.4) / 0.6), point = 1 + 0.5 * Math.abs(u - 0.5) * 2 * over;
        return [x + nx * (over * 3 * point - up * 0.5), y + up * 3.2 - over * high * 0.72 * point, z + nz * (over * 2.6 * point - up * 0.5) + (Math.sin(a) > 0 ? over * 0.8 : 0)];
      };
      g.add(surface(80, 14, at, (u, v) => [u * 42, v * 8 + 30], cloth, false));
      g.add(stitch(Array.from({ length: 81 }, (_, i) => { const p = at(i / 80, 0.94); return [p[0] * 1.02, p[1] + 0.15, p[2] * 1.02]; }), thread));
    }

    function hood(b) { // lying down behind the neck
      const at = (u, v) => {
        const a = PI * (1 + 1.5 * (u - 0.5)) + PI / 2, t = v, r = b.neckW + 1.2;
        const sag = Math.sin(PI * t), back = clamp(-Math.sin(a));
        return [Math.cos(a) * (r + sag * (4 + 3 * back)), -1.2 + 5.5 * Math.sin(t * PI * 0.8) * (0.6 + 0.4 * back) - t * t * 13 * back - t * 5 * (1 - back), Math.sin(a) * (r * 0.95 + sag * 6 * back + 1) + (Math.sin(a) > 0 ? -1 : 0) - t * back * 3];
      };
      g.add(surface(64, 26, at, (u, v) => [u * 60, v * 34], cloth, false));
      for (const s of [-1, 1]) { const c = new THREE.CatmullRomCurve3([[3 * s, -b.neckD + 1, 11], [3.3 * s, -b.neckD - 6, 13.5], [3.1 * s, -b.neckD - 15, 15.5]].map(([x, y, z]) => new THREE.Vector3(x, y, Math.max(z, along(S.rz, y) + 1.8 + b.ease * 0.06)))); g.add(new THREE.Mesh(new THREE.TubeGeometry(c, 20, 0.3, 6), plain)); }
    }

    function trousers() {
      const ps = draft(spec, body).pieces, width = (id) => bounds(ps.find((p) => p.id === id).poly).w;
      const top = S.Y.waist + 1.5, floor = top - spec.length, cr = S.Y.crotch - 1;
      const hipC = body.hip + 6, hx = halfWidth(hipC, 0.78), hz = hx * 0.78;
      tube([[top, body.waist + 3], [S.Y.hip, hipC], [cr, hipC]], cr, () => top, null);
      g.children.at(-1).visible = false; // no hem stitching where the legs join
      g.add(surface(64, 8, (u, v) => [hx * 0.98 * v * Math.cos(u * TAU), cr + 1.2 * (1 - v), hz * 0.98 * v * Math.sin(u * TAU)], (u, v) => [u * 20, v * 20], cloth));
      const thigh = (width('legfront') + width('legback')) * 0.92, hemC = (() => { const k = { slim: 36, straight: 46, wide: 66 }[spec.legShape] * (body.hip / 102) ** 0.6; return lerp(thigh * 0.97, k, clamp(spec.length / (body.height * 0.58))); })();
      for (const s of [-1, 1]) {
        const at = (u, v) => {
          const t = 1 - v, a = u * TAU, r = lerp(thigh, hemC, t ** 0.9) / TAU, j = smooth(clamp(t * (cr - floor) / 16));
          // Each leg starts as exactly half of the hip shape, then rounds off into a tube.
          const w = 1 + 0.02 * Math.sin(a * 3 + t * 14) * j, out = Math.cos(a) * s;
          return [lerp(s * hx * 0.995 * Math.max(0, out), s * (hx * 0.49 + t * 2.2) + Math.cos(a) * r * w, j), lerp(cr + 1.5, floor, t), Math.sin(a) * lerp(hz * 0.995, r * 1.04 * w, j)];
        };
        g.add(surface(56, 50, at, (u, v) => [u * thigh + 9 * s, v * (cr - floor)], cloth));
        g.add(stitch(Array.from({ length: 57 }, (_, i) => { const p = at(i / 56, 0.03); return [p[0] + Math.cos((i / 56) * TAU) * 0.15, p[1], p[2] * 1.02]; }), thread));
      }
      const wv = (u) => halfWidth(body.waist + 3, 0.76) + 1.1 + (spec.waist === 'elastic' ? 0.25 * Math.sin(u * TAU * 60) : 0);
      g.add(surface(360, 3, (u, v) => [wv(u) * Math.cos(u * TAU), top - 3.4 + v * 3.8, wv(u) * 0.76 * Math.sin(u * TAU)], (u, v) => [u * 90, v * 4 + 40], cloth));
      const fa = (x, y, lift) => { const c = along([[top, body.waist + 3], [S.Y.hip, hipC], [cr, hipC]], y), rx = halfWidth(c, 0.78); return [x, y, rx * 0.8 * Math.sqrt(Math.max(0, 1 - (x / rx) ** 2)) + lift]; };
      patchPockets((x, y, l) => fa(x, Math.max(y, cr - 2), l), [[10, S.Y.hip + 15], [-10, S.Y.hip + 15]], 6.2);
    }

    function apron() {
      const w = spec.width / 2, bib = w * 0.4, bibH = Math.min(28, spec.height * 0.36), top = -14;
      const half = (d) => (d < bibH ? lerp(bib, w, clamp((d / bibH - 0.35) / 0.65) ** 2.4) : w);
      const at = (u, v) => {
        const d = (1 - v) * spec.height, y = top - d, q = (u - 0.5) * 2, out = smooth(clamp((d - 12) / 34));
        const big = (keys) => { const here = along(keys, Math.max(y, S.Y.hip)); return Math.max(here, lerp(here, along(keys, S.Y.hip), out)) + 1.6; };
        const rx = big(S.rx), rz = big(S.rz), a = (q * half(d)) / ((rx + rz) / 2);
        return [Math.sin(a) * rx, y, Math.cos(a) * rz];
      };
      g.add(surface(64, 60, at, (u, v) => { const d = (1 - v) * spec.height; return [(u - 0.5) * 2 * half(d), -d]; }, cloth, false));
      for (const u of [0.02, 0.98]) g.add(stitch(Array.from({ length: 50 }, (_, i) => { const p = at(u, i / 49); return [p[0] * 1.01, p[1], p[2] * 1.02]; }), thread));
      const rope = (pts) => g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p))), 60, 0.7, 8), cloth));
      const c1 = at(0.04, 1), c2 = at(0.96, 1), n = along(S.rx, 2) + 1.2;
      rope([c1, [-n, -2, 4], [-n * 0.9, 2.5, -3], [0, 3, -n], [n * 0.9, 2.5, -3], [n, -2, 4], c2]);
      const wy = S.Y.waist, wr = along(S.rx, wy) + 1.6, e = at(0.0, 1 - (top - wy) / spec.height);
      rope([e, [-wr, wy, -2], [-wr * 0.5, wy, -wr * 0.72], [0, wy, -wr * 0.8], [wr * 0.5, wy, -wr * 0.72], [wr, wy, -2], [-e[0], e[1], e[2]]]);
      patchPockets((x, y, l) => { const d = top - y, p = at(0.5 + x / half(d) / 2, 1 - d / spec.height); return [p[0] * 1.01, p[1], p[2] + l]; }, [[10, S.Y.hip + 8], [-10, S.Y.hip + 8]], 7.5);
    }

    function tote() {
      const W = spec.width / 2, D = Math.max(spec.depth, 3) / 2, H = spec.height;
      const ring = (a, k) => { const c = Math.cos(a), s = Math.sin(a), e = 0.32; return [Math.sign(c) * Math.abs(c) ** e * W, Math.sign(s) * Math.abs(s) ** e * D * k]; };
      const at = (u, v) => { const [x, z] = ring(u * TAU, lerp(1, 0.55, v)); return [x * (1 - 0.02 * Math.sin(v * PI)), v * H, z + 0.5 * Math.sin(u * TAU * 2 + v * 4)]; };
      g.add(surface(128, 30, at, (u, v) => { const p = at(u, v); return [p[0] + (p[2] > 0 ? 0 : 50), v * H]; }, cloth));
      g.add(surface(64, 6, (u, v) => { const [x, z] = ring(u * TAU, 1); return [x * v, 0.1, z * v]; }, (u, v) => [u * 20, v * 20], cloth));
      g.add(stitch(Array.from({ length: 129 }, (_, i) => { const p = at(i / 128, 0.93); return [p[0] * 1.01, p[1], p[2] * 1.06]; }), thread));
      for (const s of [-1, 1]) {
        const x = W * 0.45, z = D * 0.58 * s;
        const path = new THREE.CatmullRomCurve3([[-x, H - 5, z + 0.5 * s], [-x, H + 6, z + 0.5 * s], [-x * 0.72, H + 20, z * 1.3], [0, H + 25, z * 1.5], [x * 0.72, H + 20, z * 1.3], [x, H + 6, z + 0.5 * s], [x, H - 5, z + 0.5 * s]].map((p) => new THREE.Vector3(...p)));
        g.add(surface(4, 80, (u, v) => { const p = path.getPoint(v), t = path.getTangent(v), o = (u - 0.5) * 2.8; return [p.x - t.y * o, p.y + t.x * o, p.z + 0.35 * s]; }, (u, v) => [u * 3, v * 60], cloth, false));
      }
      patchPockets((x, y, l) => [x, y, D * lerp(1, 0.55, y / H) + 0.5 + l], [[0, H * 0.68], [W * 0.5, H * 0.68], [-W * 0.5, H * 0.68]], Math.min(7.5, W * 0.45));
    }

    function pillow() {
      const W = spec.width / 2, H = spec.height / 2, T = spec.kind === 'pouch' ? Math.min(W, H) * 0.3 : Math.min(W, H) * 0.42;
      for (const s of [-1, 1]) {
        const at = (u, v) => { const x = u * 2 - 1, y = v * 2 - 1, p = (1 - x ** 4) * (1 - y ** 4), pinch = 1 - 0.07 * (1 - x * x) * y * y, pinch2 = 1 - 0.07 * (1 - y * y) * x * x; return [x * W * pinch2, y * H * pinch, s * T * Math.max(0, p) ** 0.55]; };
        g.add(surface(48, 48, at, (u, v) => [u * W * 2 + (s < 0 ? 40 : 0), v * H * 2], cloth, false));
        if (s < 0 && spec.kind === 'cushion') g.add(stitch(Array.from({ length: 50 }, (_, i) => { const p = at(i / 49, 0.56); return [p[0], p[1], p[2] - 0.3]; }), thread));
      }
      if (spec.kind === 'pouch') {
        const z = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, W * 1.92, 8), plain); z.rotation.z = PI / 2; z.position.y = H * 0.94; g.add(z);
        const pull = new THREE.Mesh(new THREE.TorusGeometry(1, 0.28, 8, 20), plain); pull.position.set(W * 0.8, H * 0.94, 1.2); g.add(pull);
      }
    }

    function hanging() {
      const W = spec.width, H = spec.height, rod = new THREE.MeshStandardMaterial({ color: 0x8a5a34, roughness: 0.6 });
      const many = Math.min(spec.count, 4), gap = Math.max(3, W * 0.12), span = many * W + (many - 1) * gap;
      for (let i = 0; i < many; i++) {
        const cx = -span / 2 + W / 2 + i * (W + gap), amp = Math.min(3, W * 0.05);
        const at = (u, v) => [cx + (u - 0.5) * W, -(1 - v) * H, amp * Math.sin(u * 9 + i) * (0.3 + 0.7 * (1 - v))];
        g.add(surface(60, 30, at, (u, v) => [u * W + i * 23, v * H], cloth, false));
        g.add(stitch(Array.from({ length: 60 }, (_, k) => { const p = at(k / 59, 0.03); return [p[0], p[1], p[2] + 0.3]; }), thread));
      }
      const r = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 0.9, span + 14, 16), rod); r.rotation.z = PI / 2; r.position.y = 0.8; g.add(r);
    }

    const box = new THREE.Box3().setFromObject(g);
    const worn = torso || ['skirt', 'trousers', 'apron'].includes(spec.kind);
    if (worn) {
      const floor = Math.min(box.min.y - 12, shape(body).Y.crotch - 22);
      // Trousers hide the lower half of the form, which would otherwise show between the legs.
      const form = dressForm(body, floor, spec.kind === 'trousers' ? shape(body).Y.hip + 6 : undefined);
      if (spec.kind === 'trousers' && spec.length >= 60) form.children.slice(-2).forEach((m) => form.remove(m));
      g.add(form);
      box.setFromObject(g);
    }
    g.userData.box = box;
    return g;
  }

  function dispose(group) { group.traverse((o) => { o.geometry?.dispose(); if (o.material) o.material.dispose(); }); }

  function frame(group, w, h, y, p, z = 1) {
    const box = group.userData.box, c = box.getCenter(new THREE.Vector3()), s = box.getSize(new THREE.Vector3());
    camera.aspect = w / h; camera.updateProjectionMatrix();
    const t = Math.tan((camera.fov * PI) / 360), flat = Math.hypot(s.x, s.z) * 0.9;
    const d = (Math.max(s.y / 2 / t, Math.max(s.x, flat * 0.9) / 2 / t / camera.aspect) * 1.12 + s.z / 2) / z;
    camera.position.set(c.x + d * Math.sin(y) * Math.cos(p), c.y + d * Math.sin(p), c.z + d * Math.cos(y) * Math.cos(p));
    camera.lookAt(c);
  }
  function render() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.setSize(w, h, false);
    if (current) frame(current, w, h, yaw, pitch, zoom);
    renderer.render(scene, camera);
  }

  return {
    show(spec, body, look = {}) { if (current) { scene.remove(current); dispose(current); } current = build(spec, body, { ...look }); scene.add(current); render(); },
    // A still picture from one angle, as a data URL. Leaves the live view as it was.
    still(spec, body, look, angle, w = 300, h = 380) {
      const g = build(spec, body, { ...look }), keep = current;
      if (keep) scene.remove(keep);
      scene.add(g); renderer.setPixelRatio(1); renderer.setSize(w, h, false);
      frame(g, w, h, angle, 0.05); renderer.render(scene, camera);
      const url = canvas.toDataURL('image/png');
      scene.remove(g); dispose(g);
      if (keep) scene.add(keep);
      render();
      return url;
    },
    turn(dy, dp) { yaw += dy; pitch = clamp(pitch + dp, -0.5, 1.2); render(); },
    zoomBy(k) { zoom = clamp(zoom * k, 0.7, 3); render(); },
    face(y) { yaw = y; pitch = 0.05; zoom = 1; render(); },
    get yaw() { return yaw; },
    render,
  };
}

// Draws a stand-in fabric when there is no photo to use.
export function paintFabric({ pattern, main, accent }) {
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const x = c.getContext('2d'); x.fillStyle = main; x.fillRect(0, 0, 512, 512); x.fillStyle = accent; x.strokeStyle = accent;
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  if (pattern === 'stripes') for (let i = 0; i < 8; i++) x.fillRect(i * 64, 0, 22, 512);
  if (pattern === 'checks') { x.globalAlpha = 0.5; for (let i = 0; i < 4; i++) { x.fillRect(i * 128, 0, 64, 512); x.fillRect(0, i * 128, 512, 64); } x.globalAlpha = 1; }
  if (pattern === 'dots') for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (const o of [0, 64]) { x.beginPath(); x.arc(i * 128 + 32 + o, j * 128 + 32 + o, 17, 0, TAU); x.fill(); }
  if (pattern === 'floral' || pattern === 'print') for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
    const cx = i * 128 + 64 + (rnd() - 0.5) * 40, cy = j * 128 + 64 + (rnd() - 0.5) * 40, r = 13 + rnd() * 7, n = pattern === 'floral' ? 5 : 3, a0 = rnd() * 6;
    for (let k = 0; k < n; k++) { const a = a0 + (k * TAU) / n; x.beginPath(); x.ellipse(cx + Math.cos(a) * r, cy + Math.sin(a) * r, r, pattern === 'floral' ? r * 0.62 : r * 0.35, a, 0, TAU); x.fill(); }
    x.fillStyle = main; x.beginPath(); x.arc(cx, cy, r * 0.4, 0, TAU); x.fill(); x.fillStyle = accent;
  }
  // faint weave so plain cloth doesn't look like plastic
  x.globalAlpha = 0.06; x.fillStyle = '#000'; for (let i = 0; i < 512; i += 4) x.fillRect(i, 0, 1, 512);
  x.fillStyle = '#fff'; for (let i = 0; i < 512; i += 4) x.fillRect(0, i, 512, 1);
  return c;
}
