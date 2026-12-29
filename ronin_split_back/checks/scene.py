"""Prepares the helmet for the pictures: finer meshes, clean normals, one material number per triangle.   python3 scene.py out.npz [edge length]     (then render.py, with Blender's python)"""
from look import *
import ctypes, json, math, view
from concurrent.futures import ThreadPoolExecutor
MAT = dict(shell=0, inside=1, black=2, silver=3, red=4, rubber=5, light=6, pad=7, axle=8, detail=9, trim=10)
SHELL = ('Crown_L', 'Crown_R', 'Side_L', 'Side_R', 'Jaw', 'Brow', 'Rear_Shell', 'Strip')
def material(k):
    if k.startswith(('Plug', 'Metal_Face', 'Metal_Knee_Rear_Axle', 'Metal_Crown_Axle', 'Metal_Back', 'Metal_Front', 'Metal_Knee_Rear_Side')): return 'axle'
    if k.startswith(('Metal', 'Button')): return 'silver'
    if 'Slide' in k: return 'red'
    if k.startswith(('Soft_Nape', 'Soft_Strip_Pad')): return 'light'
    if k.startswith(('Soft_Strip_Trim', 'Soft_Rear_Trim')): return 'trim'
    if k.startswith(('Soft_Pad', 'Soft_Rear_Pad')): return 'pad'
    if k.startswith('Soft'): return 'rubber'
    if k.startswith(('Pod', 'Tab', 'Mount')): return 'detail'
    return 'inside' if k.startswith(SHELL + ('Tray',)) else 'black'
def corner_normals(v, t, crease=38, most=.8):
    """normal at every corner: mean of the faces around it that are bent less than `crease` against its own face"""
    p = v[t]; n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); a = np.linalg.norm(n, axis=1); n = n / np.maximum(a, 1e-12)[:, None]; w = np.minimum(a, most); f = np.repeat(np.arange(len(t)), 3); c = t.ravel(); o = np.argsort(c, kind='stable'); f, c = f[o], c[o]
    cnt = np.bincount(c, minlength=len(v)); start = np.concatenate([[0], np.cumsum(cnt)[:-1]]); val = cnt[c]; i = np.repeat(np.arange(len(c)), val); j = np.arange(len(i)) - np.repeat(np.cumsum(val) - val, val) + np.repeat(start[c], val)
    ok = (n[f[i]] * n[f[j]]).sum(1) > math.cos(math.radians(crease)); s = np.zeros((len(c), 3)); q = n[f[j]] * w[f[j]][:, None] * ok[:, None]
    for x in range(3): s[:, x] = np.bincount(i, q[:, x], len(c))
    s += n[f] * 1e-6; s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-12); out = np.empty_like(s); out[o] = s; return out.reshape(-1, 3, 3)
def analytic(p):
    """outward normals of the sculpted outside, and how deep each point lies under it"""
    def f(q): d = np.linalg.norm(q, axis=1); return d - V.Y.radius(q / d[:, None])
    q = p - V.Y.C0; e = .8; g = np.stack([f(q + np.eye(3)[i] * e) - f(q - np.eye(3)[i] * e) for i in range(3)], 1); m = np.linalg.norm(g, axis=1, keepdims=True); return g / m, -f(q) / np.maximum(m[:, 0] / (2 * e), 1)
def seen(parts, views, S=1500, k=4.6, centre=(0, 10, 25)):
    """which triangles of the first parts can be seen from any of the views"""
    t0 = np.cumsum([0] + [len(t) for _, t in parts]); vis = np.zeros(t0[-1], bool)
    def one(a):
        R = view.cam(*a); zb = np.full(S * S, -1e9, np.float32); nb = np.zeros(S * S * 3, np.float32); cb = np.full(S * S, -1, np.int32); p = lambda x: x.ctypes.data_as(ctypes.c_void_p)
        for i, (v, t) in enumerate(parts): q = (v - centre) @ R.T * k; q[:, 0] += S / 2; q[:, 1] = S / 2 - q[:, 1]; f = np.ascontiguousarray(q[t], np.float32); n = np.zeros_like(f); c = np.arange(t0[i], t0[i + 1], dtype=np.int32); view.L.rast(p(f), p(n), p(c), ctypes.c_long(len(t)), S, S, p(zb), p(nb), p(cb))
        return np.unique(cb[cb >= 0])
    with ThreadPoolExecutor(4) as ex:
        for u in ex.map(one, views): vis[u] = True
    return [vis[a:b] for a, b in zip(t0, t0[1:])]
def matrix(k, deg=0.0, flare=0.0, pull=0.0):
    """the same movement as split_back.placed, as a 4 x 4 matrix"""
    g = V.group(k); M = np.eye(4); s = np.array([-1.0 if k.endswith('_Right') else 1.0, 1, 1])
    if g is None: return M
    if g == 'strip':
        if pull and 'Slide' in k: M[:3, 3] = V.LV * s * pull
        t = math.radians(flare); u = np.cross(V.KS, V.KN); K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); R = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K; F = np.eye(4); F[:3, :3] = R; F[:3, 3] = V.HA - R @ V.HA; S = np.diag([*s, 1.0]); M = S @ F @ S @ M; g = 'rear'
    p, q, w = V.motion(deg)[g]; t = math.radians(-w); R = np.eye(4); R[1:3, 1:3] = [[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]; A, B = np.eye(4), np.eye(4); A[1:3, 3] = -np.asarray(p); B[1:3, 3] = q; return B @ R @ A @ M
def prepare(length=1.6):
    P = load(soft=True, metal=True); names = list(P); G = {}
    for k, m in P.items():
        shell = k.startswith(SHELL + ('Tray', 'Pod')); m = m.simplify(.004 if length < 2 else .03); m = m.refine_to_length(length if shell else 2.5) if not k.startswith(('Metal', 'Button')) else m; G[k] = tris(m)
    plug = [tris(V.whole(V.deep(16.0))), tris(mf.Manifold.sphere(1, 96).scale([80, 108, 104]).translate([0, 0, 30])), tris(mf.Manifold.sphere(1, 64).scale([48, 58, 60]).translate([0, 52, -62])), tris(mf.Manifold.cylinder(60, 60, 60, 48).translate([0, -5, -140]))]; views = [(a, e) for e in (-8, 12, 35, 60) for a in range(0, 360, 24)] + [(0, 89)]
    first = [k for k in names if k.startswith(SHELL)]; rest = [k for k in names if k not in first]; out = seen([G[k] for k in first + rest] + plug, views); outer = dict(zip(first, out))
    tray = [k for k in names if k.startswith('Tray')]; moved = lambda k: (G[k][0] @ matrix(k, *UP)[:3, :3].T + matrix(k, *UP)[:3, 3], G[k][1]); out = seen([G[k] for k in tray] + [moved(k) for k in names if k not in tray], [(a * s, e) for s in (1, -1) for a in (70, 90, 110, 130) for e in (-10, 5, 25)]); outer.update(zip(tray, out)); D = {}
    for k in names:
        v, t = G[k]; n = corner_normals(v, t); mt = np.full(len(t), MAT[material(k)], np.int8)
        if k in outer:
            fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); c = v[t].mean(1); away = c - np.stack([0 * c[:, 0], np.clip(c[:, 1], -20, 30), np.clip(c[:, 2], -60, 60)], 1); away /= np.linalg.norm(away, axis=1, keepdims=True); may = (fn * away).sum(1) > -.3; on = outer[k] & may          # a face that looks inwards is inside, even if it can be seen through the eyes
            for _ in range(6): touched = np.zeros(len(v), bool); touched[t[on]] = True; on |= may & touched[t].all(1)          # narrow valleys that no view reached
            mt[on] = MAT['shell']
            if k.startswith(('Rear_Shell', 'Strip')):          # on the sculpted outside: exact normals; the seat of the button stays black
                g, d = analytic(v); face = (g[t].mean(1) * fn).sum(1); near = (np.abs(d[t]) < .12).all(1) & (face > 0); on = near | ((np.abs(d[t]) < .8).all(1) & (face > .8)); q, a = V.button_seat(); w = v[t].mean(1) * ([-1, 1, 1] if k.endswith('_Right') else [1, 1, 1]) - q; on &= (np.linalg.norm(w - (w @ a)[:, None] * a, axis=1) > V.SEAT[0] - .1) | (k == 'Rear_Shell'); flat = near | (on & (face > .8)); n[flat] = g[t[flat]]; mt[on] = MAT['shell']; mt[~on] = MAT['inside']
        D[k + '|v'], D[k + '|t'], D[k + '|n'], D[k + '|m'] = v.astype(np.float32), t.astype(np.int32), n.astype(np.float32), mt
    return names, D
if __name__ == '__main__':
    import time; t0 = time.time(); names, D = prepare(float((sys.argv + ['1.6'])[2])); q = np.random.default_rng(1).random((40, 3)) * 50; c = mf.Manifold.cube([30, 20, 10]); worst = 0
    for k in ('Rear_Shell', 'Strip_Left', 'Strip_Right', 'Lock_Slide_Right', 'Lock_Slide_Left', 'Band_Left', 'Side_Band_Right', 'Jaw'):
        for p in (UP, (12, 20, 1.5), PULL): M = matrix(k, *p); a = V.placed(k, c, *p).bounding_box(); v = tris(c)[0] @ M[:3, :3].T + M[:3, 3]; worst = max(worst, np.abs(np.r_[v.min(0), v.max(0)] - a).max())
    print('%d parts, %.2f million triangles, movement differs by %.4f mm from split_back.py, %.0f s' % (len(names), sum(len(D[k + '|t']) for k in names) / 1e6, worst, time.time() - t0)); np.savez(sys.argv[1], **D)
