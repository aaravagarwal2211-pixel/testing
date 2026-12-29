// The moving 3D model: opens, shuts, shows its inside, comes apart.  Built into a page by viewer.py.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const $ = id => document.getElementById(id), stage = $('stage'), still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const dir = (az, el) => { const a = az * Math.PI / 180, e = el * Math.PI / 180; return new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)); };   // 0 = from the front, 180 = from the back
const VIEWS = [[226, 4], [270, 2], [180, 2], [330, 6], [206, -28], [40, 34]], MIDDLE = new THREE.Vector3(0, .07, -.024), APART = new THREE.Vector3(0, -.085, -.016);
const TAGS = { Band_Left: 'middle bands', Side_Band_Left: 'side band', Knee_Rear_Left: 'hinge of the strip', Lock_Slide_Left: 'lock with red tab', Stud_Base_Left: 'steel stud', Side_Bracket_Left: 'clicks here when open', Back_Bracket: 'back bracket' };
const S = { t: 0, way: 0, apart: 0, inside: false, plain: false, view: 0, back: false };

async function bytes() {          // the model: inside this page, or in a file next to it
  const e = document.getElementById('model');
  if (e) return Uint8Array.from(atob(e.textContent.trim()), c => c.charCodeAt(0)).buffer;
  const r = await fetch('helmet.glb'), all = SIZE, box = []; let n = 0;
  if (!r.ok) throw new Error('the model file did not load');
  for (const q = r.body.getReader(); ;) { const { done, value } = await q.read(); if (done) break; box.push(value); n += value.length; $('bar').style.width = Math.min(100, n / all * 100) + '%'; }
  return new Blob(box).arrayBuffer();
}
function twill(n = 256) {          // 2 x 2 carbon twill, one repeat
  const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d'), d = g.createImageData(n, n), m = x => ((x % 4) + 4) % 4;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const u = (x + .5) / n * 4, v = (y + .5) / n * 4, i = Math.floor(u), j = Math.floor(v), top = m(i - j) < 2, t = top ? m(v - i + 1) : m(u - j - 2), q = top ? u % 1 : v % 1;
    const h = Math.sqrt(Math.max(0, 1 - .9 * (2 * q - 1) ** 2)) * (1 - .38 * (t - 1) ** 2), a = Math.max(0, Math.min(1, (top ? .125 : .062) * (.45 + .55 * h) * 7.6)), k = (y * n + x) * 4; d.data[k] = d.data[k + 1] = d.data[k + 2] = Math.sqrt(a) * 255; d.data[k + 3] = 255;
  }
  g.putImageData(d, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t;
}
function carbon(unit) {          // the weave is laid on from three sides, so the model needs no picture coordinates
  const m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: .5, metalness: .2, clearcoat: .3, clearcoatRoughness: .2 }), pic = { value: twill() }, on = { value: 1 }, k = { value: 1 / (6.4 * unit) };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { pic, on, k });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP; varying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position; vO = normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vP; varying vec3 vO; uniform sampler2D pic; uniform float on; uniform float k;').replace('#include <color_fragment>', '#include <color_fragment>\nvec3 w3 = pow(abs(normalize(vO)), vec3(8.)); w3 /= w3.x + w3.y + w3.z; float l3 = texture2D(pic, vP.yz * k).r * w3.x + texture2D(pic, vP.xz * k).r * w3.y + texture2D(pic, vP.xy * k).r * w3.z; diffuseColor.rgb = mix(vec3(.105, .108, .113), vec3(l3 * l3 * .17), on);');
  };
  m.userData.on = on; return m;
}

async function start() {
  const gl = new THREE.WebGLRenderer({ antialias: true, alpha: true }); gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.25; gl.setPixelRatio(Math.min(devicePixelRatio, 2));
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(24, 1, .05, 20), hold = new OrbitControls(cam, stage); scene.environment = new THREE.PMREMGenerator(gl).fromScene(new RoomEnvironment(), .03).texture; scene.environmentIntensity = .9;
  const lamp = new THREE.DirectionalLight(0xffffff, 1.6), rim = new THREE.DirectionalLight(0xdfe8ff, 1.1); scene.add(lamp, rim, lamp.target, rim.target);
  const { scene: model, animations } = await new GLTFLoader().parseAsync(await bytes(), ''); scene.add(model); $('wait').remove(); stage.prepend(gl.domElement);
  const info = model.userData, mix = new THREE.AnimationMixer(model), act = mix.clipAction(animations[0]); act.play();
  const parts = [], shell = carbon(info.unit), glass = new THREE.MeshPhysicalMaterial({ color: 0x9aa2ac, transparent: true, opacity: .13, depthWrite: false, roughness: .4, side: THREE.DoubleSide }), bright = {};
  model.traverse(o => {          // a part is one node; its plastic outside and inside are separate pieces
    if (!o.userData.words) return; const own = o.isMesh ? [o] : o.children.filter(c => c.isMesh); o.userData.own = own; parts.push(o);
    for (const m of own) { if (m.material.name === 'shell') m.material = shell; m.userData.mine = m.material; m.userData.node = o; }
  });
  const hollow = k => /^(Crown_[LR]|Side_[LR]|Jaw|Brow|Rear_Shell|Strip_|Tray|Pod|Mount|Ribbed|Tab|Vent|Plug|Nape|Chin|Glasses|Forehead|Fan|Face)/.test(k), soft = k => k.startsWith('Soft');
  const tint = c => { const h = c.join(); return bright[h] ||= new THREE.MeshStandardMaterial({ color: new THREE.Color(...c), roughness: .5 }); };
  let chosen = null, dirty = true;
  const dress = () => { shell.userData.on.value = S.plain ? 0 : 1; for (const p of parts) { const h = hollow(p.name), i = S.inside; for (const m of p.userData.own) { m.visible = !(i && soft(p.name)); m.material = i ? (h ? glass : p.userData.colour ? tint(p.userData.colour) : m.userData.mine) : m.userData.mine; m.renderOrder = i && h ? 2 : 0; if (chosen === p && !(i && h)) { m.material = m.material.clone(); if (m.material.onBeforeCompile) m.material.onBeforeCompile = m.userData.mine === shell && !i ? shell.onBeforeCompile : () => {}; m.material.emissive = new THREE.Color(0x4a0a05); } } } for (const t of tags) t.box.hidden = !S.inside; $('lines').style.display = S.inside ? '' : 'none'; dirty = true; };
  const tags = Object.entries(TAGS).map(([k, w]) => { const node = parts.find(p => p.name === k), box = document.createElement('div'), s = document.createElement('span'), b = new THREE.Box3(); box.className = 'tag'; box.hidden = true; s.textContent = w; box.append(s); stage.append(box); const line = document.createElementNS('http://www.w3.org/2000/svg', 'line'); $('lines').append(line); for (const m of node.userData.own) { m.geometry.computeBoundingBox(); b.union(m.geometry.boundingBox); } return { node, box, s, line, at: b.getCenter(new THREE.Vector3()) }; });
  const words = () => { const t = S.t, d = S.back; return t <= 0 ? 'Shut' : t >= info.open ? 'Open: it clicks and stays up' : t <= info.tabs ? (d ? 'Click: the locks hold again' : '1. Pull both red tabs') : t <= info.strips ? (d ? '5. Press the strips in' : '2. Swing the strips out') : d ? '4. Pull the back piece down' : '3. Push the back piece up'; };
  const pose = () => { mix.setTime(S.t); for (const p of parts) p.position.fromArray(p.userData.apart).multiplyScalar(S.apart); $('say').textContent = words(); $('go').textContent = S.way ? 'Stop' : S.t > info.open / 2 ? 'Shut' : 'Open'; const v = Math.round(S.t / info.open * 1000); if (+$('open').value !== v) $('open').value = v; dirty = true; };
  const reach = a => Math.max(.222 + .10 * a, (.185 + .385 * a) / cam.aspect) / Math.tan(cam.fov * Math.PI / 360), middle = () => MIDDLE.clone().addScaledVector(APART, S.apart); const size = () => { const w = stage.clientWidth, h = stage.clientHeight; if (!w || !h) return; gl.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); dirty = true; };
  const look = (n, now) => { S.view = n % VIEWS.length; const aim = middle(), goal = dir(...VIEWS[S.view]).multiplyScalar(reach(S.apart)); if (now || still) { hold.target.copy(aim); cam.position.copy(goal).add(aim); hold.update(); dirty = true; } else fly = { from: cam.position.clone().sub(hold.target), to: goal, at: 0, t0: hold.target.clone(), t1: aim }; };
  let fly = null; size(); look(0, true); new ResizeObserver(() => { const k = cam.position.distanceTo(hold.target) / reach(S.apart); size(); cam.position.sub(hold.target).setLength(k * reach(S.apart)).add(hold.target); }).observe(stage);
  hold.enableDamping = true; hold.minDistance = .25; hold.maxDistance = 8; hold.addEventListener('change', () => dirty = true); hold.addEventListener('start', () => fly = null);
  const run = w => { S.way = w; if (w) S.back = w < 0; pose(); };
  $('go').onclick = () => { demo = 0; run(S.way ? 0 : S.t > info.open / 2 ? -1 : 1); };
  $('open').oninput = e => { demo = 0; const t = e.target.value / 1000 * info.open; S.back = t < S.t; S.t = t; S.way = 0; pose(); };
  $('apart').oninput = e => { demo = 0; fly = null; const a = S.apart, was = middle(); S.apart = e.target.value / 1000; const move = middle().sub(was); cam.position.sub(hold.target).multiplyScalar(reach(S.apart) / reach(a)).add(hold.target.add(move)); pose(); };
  for (const k of ['inside', 'plain']) $(k).onclick = e => { S[k] = !S[k]; e.currentTarget.setAttribute('aria-pressed', S[k]); dress(); };
  $('turn').onclick = () => look(S.view + 1); $('dock').onsubmit = e => e.preventDefault();
  let down = null; stage.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; }); stage.addEventListener('pointerup', e => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return; const r = stage.getBoundingClientRect(), ray = new THREE.Raycaster(); ray.setFromCamera(new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), cam);
    const hit = ray.intersectObjects(parts.flatMap(p => p.userData.own).filter(m => m.visible && m.material !== glass), false)[0]; chosen = hit ? hit.object.userData.node : null; $('part').textContent = chosen ? chosen.userData.words + (chosen.userData.file ? '. Print file: ' + chosen.userData.file + '.stl' : '. Not printed') : 'Drag to turn it. Tap a part to see its name.'; dress();
  });
  let demo = still ? 0 : 1, last = performance.now(), wait = 0;          // shows the movement once by itself
  const v = new THREE.Vector3(); dress(); pose(); if (demo) wait = .9;
  gl.setAnimationLoop(now => {
    const dt = Math.min(.05, (now - last) / 1000); last = now;
    if (demo && !S.way) { wait -= dt; if (wait <= 0) { if (demo === 1) { run(1); demo = 2; wait = 1.3; } else if (demo === 2) { run(-1); demo = 0; } } }
    if (S.way) { S.t = Math.max(0, Math.min(info.open, S.t + S.way * dt)); if (S.t <= 0 || S.t >= info.open) S.way = 0; pose(); }
    if (fly) { fly.at = Math.min(1, fly.at + dt / .7); const x = fly.at * fly.at * (3 - 2 * fly.at), a = new THREE.Spherical().setFromVector3(fly.from), b = new THREE.Spherical().setFromVector3(fly.to); let d = b.theta - a.theta; d = Math.atan2(Math.sin(d), Math.cos(d)); hold.target.lerpVectors(fly.t0, fly.t1, x); cam.position.setFromSphericalCoords(a.radius + (b.radius - a.radius) * x, a.phi + (b.phi - a.phi) * x, a.theta + d * x).add(hold.target); if (fly.at === 1) fly = null; dirty = true; }
    hold.update(); if (!dirty) return; dirty = false;
    lamp.position.copy(cam.position).sub(hold.target).applyAxisAngle(cam.up, .75).add(new THREE.Vector3(0, 1.6, 0)); rim.position.copy(cam.position).sub(hold.target).applyAxisAngle(cam.up, -2.3).add(new THREE.Vector3(0, 1, 0)); gl.render(scene, cam);
    if (S.inside) {          // names stand in a column on the side where their parts are, in the order of their height
      const w = stage.clientWidth, h = stage.clientHeight, step = 32; for (const t of tags) { v.copy(t.at); t.node.localToWorld(v).project(cam); t.x = (v.x + 1) / 2 * w; t.y = (1 - v.y) / 2 * h; t.wide ||= t.s.offsetWidth; }
      const mean = tags.reduce((a, t) => a + t.x, 0) / tags.length, small = w < 640, right = !small && mean > w * .48; for (const side of [0, 1]) {
        const L = tags.filter(t => (small ? 0 : right || t.x > w / 2 ? 1 : 0) === side).sort((a, b) => a.y - b.y); if (!L.length) continue; const edge = side ? Math.min(w - 12 - Math.max(...L.map(t => t.wide)), Math.max(...L.map(t => t.x)) + 46) : small ? 10 + Math.max(...L.map(t => t.wide)) : Math.max(12 + Math.max(...L.map(t => t.wide)), Math.min(...L.map(t => t.x)) - 46); let y = 18;
        L.forEach((t, i) => { y = Math.max(y, Math.min(t.y, h - 18 - (L.length - 1 - i) * step)); t.ly = y; y += step; }); for (const t of L) { const lx = side ? edge : small ? 10 : edge - t.wide; t.box.style.transform = `translate(${t.x}px,${t.y}px)`; t.s.style.transform = `translate(${lx - t.x}px,${t.ly - t.y - 14}px)`; for (const [k, q] of [['x1', t.x], ['y1', t.y], ['x2', small ? 10 + t.wide : edge], ['y2', t.ly]]) t.line.setAttribute(k, q); }
      }
    }
  });
}
start().catch(e => { const w = $('wait') || stage; w.textContent = 'The 3D model cannot be shown here (' + e.message + '). Please open the page in a browser with 3D graphics switched on.'; });
