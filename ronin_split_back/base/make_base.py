#!/usr/bin/env python3
"""Fixed front shell and face for the version whose back splits like the ROOF Djagger.  Reads the approved outer shape, blends it into the new back half
near the seams (no step), cuts it along the crown seam and into printable parts, writes base_parts.npz.  Only needed if the shape or the seams change (12 minutes)."""
import gc, os, sys, time, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', '..', 'ronin_rear_open'), os.path.join(HERE, '..')]
import numpy as np, manifold3d as mf, rear_open as W, shape as Y
from concurrent.futures import ThreadPoolExecutor
from scipy.ndimage import gaussian_filter, map_coordinates, median_filter, spline_filter
from scipy.sparse import csr_matrix
R, Q, S = W.R, W.Q, W.S; GAP = 0.15          # half of the gap along the seams
FC = Y.SEAM_F + GAP; S['REAR_CUT'] = FC; W.FC, W.FD = FC, FC - .5; W.DOOR['BUTTON'] = (-12.5, -0.49)
Q.PINS['crown'] = [(90, 9), (92, 31), (43, 95), (80, -34)]; BLEND = 22.0          # the old outside goes over into the new one within this distance from the seam
POCKET = Y.outline([(13, 2.5), (13, 112), (84, 112), (84, -3), (36, -3), (34, 2.5)])          # the pods' seat stays as it is

def cast(g, f):
    """outside of a solid, as distances from C0 in all directions"""
    a, e = np.radians(np.arange(0, 150.01, .4)), np.radians(np.arange(-56, 90.01, .4)); n = Y.dirs(*np.meshgrid(a, e, indexing='ij')); rs = np.arange(70, 195, .4); out = np.zeros(n.shape[:2])
    for i in range(0, len(a), 25):
        p = Y.C0 + n[i:i + 25, :, None, :] * rs[None, None, :, None]; v = map_coordinates(f, [(np.abs(p[..., 0]) - g.o[0]) / g.h, (p[..., 1] - g.o[1]) / g.h, (p[..., 2] - g.o[2]) / g.h], order=1, mode='constant', cval=3.6); neg = v < 0; k = neg.shape[2] - 1 - np.argmax(neg[:, :, ::-1], 2)
        I, J = np.ogrid[:v.shape[0], :v.shape[1]]; q0, q1 = v[I, J, k], v[I, J, np.minimum(k + 1, len(rs) - 1)]; up = q1 > q0 + 1e-6; out[i:i + 25] = np.where(neg.any(2), rs[k] + .4 * np.where(up, np.clip(-q0 / np.where(up, q1 - q0, 1), 0, 1), .5), np.nan)
    return a, e, n, out
def blend(g, F, D):
    """moves the outside of shell and face, with the walls behind it, onto the new surface along the seam"""
    a, e, n, old = cast(g, np.minimum(D['shell'], D['face'])); new = Y.radius(n); old = np.where(np.isfinite(old), old, new); old = median_filter(old, 7); P = Y.C0 + n * old[..., None]; d = np.maximum(Y.sd(Y.BEHIND, P[..., 1], P[..., 2]), 0); fine = gaussian_filter(old, 2.5); fine += gaussian_filter(old - fine, 2.5); old = old + Y.step(2.0, 7.0, d) * (fine - old); away = np.maximum(Y.sd(POCKET, P[..., 1], P[..., 2]), 0)
    w = 1 - Y.step(.4, 1.0, np.maximum(d / BLEND, d / (d + away + 1e-6))); shift = np.clip(w * (new - old), -9, 9); reach = old + shift; ha, he = a[1] - a[0], e[1] - e[0]
    print('blend: largest shift within 12 mm of the seam %.1f mm, on average %.1f mm' % (np.abs(shift[d < 12]).max(), np.abs(shift[(d < 12) & (d > 0)]).mean()))
    def slab(i0, i1):
        x, f, z = np.meshgrid(np.abs(g.x[i0:i1]), g.f - Y.C0[1], g.z - Y.C0[2], indexing='ij'); r = np.sqrt(x * x + f * f + z * z) + 1e-9; q = [np.arctan2(x, -f) / ha, (np.arcsin(np.clip(z / r, -1, 1)) - e[0]) / he]; s = map_coordinates(shift, q, order=1, mode='nearest'); rr = map_coordinates(reach, q, order=1, mode='nearest')
        s = s * Y.step(rr - 16, rr - 6, r); k = np.abs(s) > .004; t = 1 - s[k] / r[k]; pos = [(x[k] * t - g.o[0]) / g.h, (f[k] * t + Y.C0[1] - g.o[1]) / g.h, (z[k] * t + Y.C0[2] - g.o[2]) / g.h]; res = {}
        for nm, src in (('F', F), ('D', D)):
            for part in ('shell', 'face'): o = src[part][i0:i1].copy(); o[k] = map_coordinates(src[part], pos, order=1, mode='nearest'); res[nm, part] = o
        return i0, i1, res
    out = {'F': {k: np.empty_like(F[k]) for k in ('shell', 'face')}, 'D': {k: np.empty_like(D[k]) for k in ('shell', 'face')}}; b = list(range(0, len(g.x), 15)) + [len(g.x)]
    with ThreadPoolExecutor(4) as pool:
        for i0, i1, res in pool.map(lambda q: slab(*q), zip(b[:-1], b[1:])):
            for (nm, part), v in res.items(): out[nm][part][i0:i1] = v
    F, D = {**F, **out['F']}, {**D, **out['D']}; gf, gz = np.meshgrid(g.f, g.z, indexing='ij'); behind = -Y.sd(Y.BEHIND, gf, gz).astype(np.float32) - 2.4
    for k in ('shell', 'face'): F[k] = np.maximum(F[k], behind[None])          # nothing stays behind the seam
    return F, D
def finer(c, n, ax):
    """cubic spline (coefficients c, one spare row at each end) read n times as fine along one axis"""
    c = np.moveaxis(c, ax, 0); m = len(c) - 2; out = np.empty(((m - 1) * n + 1,) + c.shape[1:], np.float32)
    for k in range(n): t = k / n; w = (1 - t) ** 3 / 6, (4 - 6 * t * t + 3 * t ** 3) / 6, (1 + 3 * t + 3 * t * t - 3 * t ** 3) / 6, t ** 3 / 6; r = m - (k > 0); out[k::n] = sum(np.float32(w[j]) * c[j:j + r] for j in range(4 if k else 3))
    return np.moveaxis(out, 0, ax)
def straight(w, h, part=400000):
    """takes the last waves out of edges: averages a softened field along each edge (about 2 mm to both sides), never across it"""
    n = np.stack(np.gradient(w)).astype(np.float32); n /= np.sqrt((n * n).sum(0)) + 1e-3; near = np.abs(w) < 2.2; at = np.argwhere(near); T = np.empty((len(at), 3, 3), np.float32)
    for i in range(3):
        for j in range(i, 3): T[:, i, j] = T[:, j, i] = gaussian_filter(n[i] * n[j], 2.0 / h, truncate=3)[near]          # which way the surface looks around here
    c = spline_filter(w, order=3, output=np.float32); val = w[near]; q = np.arange(-2.4, 2.41, .4); G = np.exp(-q * q / 2); G /= G.sum(); out = w.copy()
    for a in range(0, len(at), part):
        l, v = np.linalg.eigh(T[a:a + part]); s = np.clip(1 - 8 * l[:, 0] / np.maximum(l[:, 1], 1e-9), 0, 1) * np.clip(l[:, 1] / .008 - .5, 0, 1); k = np.where(s > .02)[0]          # 0 on faces, corners and small round things, 1 on edges
        p = at[a + k].astype(np.float32); t = v[k, :, 0] * (1.8 / h * s[k])[:, None]; val[a + k] = sum(g * map_coordinates(c, (p + u * t).T, order=3, prefilter=False, mode='nearest') for u, g in zip(q, G))
    out[near] = val; return out
def surface(w, o, h, n=4, soft=.6, slab=12):
    """surface of a field.  The field is softened by 0.6 mm (only edges feel it) and read four times as fine, slab by slab: ridges, slots and grooves come out straight, without the grain of the grid"""
    c = np.pad(spline_filter(straight(gaussian_filter(w, soft / h).astype(np.float32), h), order=3, output=np.float32), 1, mode='edge'); size = np.array([(k - 1) * n + 1 for k in w.shape]); total = np.int64(size.prod()); keys, pts, tris, nv = [], [], [], 0
    for a in range(0, len(w) - 1, slab):
        b = min(a + slab, len(w) - 1); f = c[a:b + 3]
        if w[a:b + 1].min() > 1.6: continue
        for ax in range(3): f = finer(f, n, ax)
        f = np.where(np.abs(f) < 1e-4 * h, np.float32(1e-4 * h), f); s = f.shape; low = f < 0; cnt = np.zeros([k - 1 for k in s], np.uint8)
        for q in R.CORN: cnt += low[q[0]:s[0] - 1 + q[0], q[1]:s[1] - 1 + q[1], q[2]:s[2] - 1 + q[2]]
        cell = np.argwhere((cnt > 0) & (cnt < 8)); st = np.array([s[1] * s[2], s[2], 1]); ids = (cell @ st)[:, None] + (R.CORN @ st)[None]; val = f.ravel(); E, O = [], []; pos = lambda i: np.stack([i // st[0], i % st[0] // st[1], i % st[1]], 1)
        if not len(cell): continue
        for t in R.TETS:
            q = ids[:, t]; g = val[q] < 0; k = g.sum(1)
            for m in (1, 2, 3):
                on = k == m; u = np.take_along_axis(q[on], np.argsort(~g[on], axis=1, kind='stable'), 1); A, B, C, D = u.T; way = (pos(u[:, m:].ravel()).reshape(-1, 4 - m, 3).mean(1) - pos(u[:, :m].ravel()).reshape(-1, m, 3).mean(1)).astype(np.float32)
                for e in {1: [((A, B), (A, C), (A, D))], 2: [((A, C), (A, D), (B, D)), ((A, C), (B, D), (B, C))], 3: [((A, D), (B, D), (C, D))]}[m]: E.append(np.stack([np.stack([np.minimum(p, r), np.maximum(p, r)], 1) for p, r in e], 1)); O.append(way)
        E = np.concatenate(E); u, i = np.unique((E[..., 0] * np.int64(val.size) + E[..., 1]).ravel(), return_inverse=True); T = i.reshape(-1, 3); i, j = u // val.size, u % val.size; p, r = val[i].astype(float), val[j].astype(float); x = (p / (p - r))[:, None]; v = pos(i) * (1 - x) + pos(j) * x
        back = (np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]) * np.concatenate(O)).sum(1) < 0; T[back] = T[back][:, ::-1]; v[:, 0] += a * n; keys.append((i + a * n * st[0]) * total + j + a * n * st[0]); pts.append(v); tris.append(T + nv); nv += len(v)
    _, i, j = np.unique(np.concatenate(keys), return_index=True, return_inverse=True); v = np.concatenate(pts)[i]; T = j[np.concatenate(tris)]; i, j = T.ravel(), T[:, [1, 2, 0]].ravel(); W1 = csr_matrix((np.ones(len(i), np.float32), (i, j)), (len(v), len(v))); k = 1 / np.asarray(W1.sum(1)).ravel()[:, None]
    for q in (.5, -.53) * 20: v = v + q * ((W1 @ v) * k - v)          # evens out the sliver triangles; shape and size stay the same
    return v * (h / n) + o, T
def crop(g, f): b = Q.field_box(g, f); return np.clip(np.pad(f[b], 1, constant_values=4.0), -3.2, 3.2), g.o + (np.array([q.start for q in b]) - 1) * g.h, g.h
def fine_solid(field, sides=1):
    """field to solid.  A part with two equal sides is made as one half and its mirror image"""
    s = R.solid(*surface(*field), tol=0.006, keep=200.0)
    if sides == 2: s = s.trim_by_plane((1, 0, 0), 0); s = s + s.mirror((1, 0, 0))
    return s
def cut_parts(data, say):
    """as in ronin_occipital_open/base/make_base.py, without the parts behind the seam"""
    g, F, D = data; data.clear()
    X, Yy, Z = np.eye(3); zc = S['CROWN_CUT']; n, d = Q.face_plane(S); m, e = Q.pod_foot(S); want = max(2.45, S['WALL'] - 0.15); far = 1.5
    room = Q.free_room(g, S); deep, _ = Q.inside_depth(g, D['shell'], R.SHELL_CENTRE); shell, _ = Q.thicker(g, F['shell'], deep, room, want)
    room_f = np.minimum(np.minimum(Q.free_room(g, S, False), np.minimum(F['shell'], F['pod']) - 3.0), g.link - 1.0); deep_f, _ = Q.inside_depth(g, D['face'], R.FACE_CENTRE); face, _ = Q.thicker(g, F['face'], deep_f, room_f + 1.4, want)
    P = Q.pins(g, (deep, deep_f), S)
    for j, c, a, o, r in P:
        if j == 'face': face = R.rmin(face, np.maximum(np.maximum(Q.boss(g, c, a, o, r, S), 2.1 - deep_f), -room_f - 1.0), 1.0)
        else: shell = R.rmin(shell, np.maximum(np.maximum(Q.boss(g, c, a, o, r, S), 2.1 - deep), -room), 1.0)
    form = D['pod']; pod = F['pod']; deep_p, _ = Q.inside_depth(g, form, R.POD_CENTRE); room_p = np.minimum(np.minimum(g.move - S['MOVE_GAP'], g.link - S['LINK_IN']), np.minimum(D['shell'], F['shell']) - 0.2); pod, _ = Q.thicker(g, pod, deep_p, room_p, want)
    for f0, z0 in Q.POD_SCREWS: r = np.sqrt((g.F - f0) ** 2 + (g.Z - z0) ** 2); pod = R.rmin(pod, np.maximum(np.maximum(R.full(g, r - 4.6), S['RECESS_X'] + 1 - np.abs(g.X)), np.maximum(np.where(form > -1.8, 1.8 + np.minimum(form, 0), -9), -room_p)).astype(np.float32), 1.0)
    c, a = Q.tab_pin(S); q = [g.X - c[0], g.F - c[1], g.Z - c[2]]; h = sum(q[k] * a[k] for k in range(3)); r = np.sqrt(np.maximum(sum(k * k for k in q) - h * h, 0)); pod = R.rmin(pod, np.maximum(np.maximum(r - 2.9, np.abs(h) - 6.5), np.maximum(np.where(form > -1.4, 1.4 + np.minimum(form, 0), -9), -room_p)).astype(np.float32), 0.8)
    room_n = D['shell'] - 0.2; deep_n, _ = Q.inside_depth(g, D['nvg'], (0.0, 20.0, 60.0)); nvg, _ = Q.thicker(g, F['nvg'], deep_n, room_n, want); say('walls and pins')
    pockets = {id(a): Q.behind(g, b < 0, c) for a, b, c in ((shell, F['shell'], R.SHELL_CENTRE), (face, F['face'], R.FACE_CENTRE), (pod, F['pod'], R.POD_CENTRE), (nvg, F['nvg'], (0.0, 20.0, 60.0)))}
    centre = {id(deep): R.SHELL_CENTRE, id(deep_f): R.FACE_CENTRE, id(deep_p): R.POD_CENTRE, id(deep_n): (0.0, 20.0, 60.0)}
    todo = dict(Crown=(shell, (X, 0), [(Z, zc), (Yy, FC)], 1, 1, deep, room), Side=(shell, (-Z, -zc), [(Yy, FC), (X, 0)], -3, 1, deep, room), Jaw=(face, (-n, -d), [], -3, 2, deep_f, room_f), Brow=(face, (n, d), [], 3, 2, deep_f, room_f),
                Pod=(pod, (m, e), [(X, 60)], 3, 1, deep_p, room_p), Tab=(pod, (-m, -e), [(X, 60), (-Yy, -38.3)], -3, 1, deep_p, room_p), Mount=(nvg, (X, 0), [], 1, 1, deep_n, room_n))
    seam = Y.prism(Y.BEHIND.offset(GAP, Y.RND, 2, 64)); allowed = {}
    def field(k):
        f, bed, more, up, sides, dp, rm = todo[k]; hp = lambda b, o: Q.half_planes(g, [(bed, b)] + [(q, o) for q in more]); p = np.maximum(f, hp(0.0, far))
        g1 = Q.gussets(g, p, up, dp, rm, centre[id(dp)], Q.half_planes(g, [(q, far) for q in more]) > 0 if more else None, pockets[id(f)])
        if k not in ('Jaw', 'Brow', 'Mount') and id(dp) not in allowed: allowed[id(dp)] = Q.solid_of(g, (1.3 - dp).astype(np.float32), 2) - Q.solid_of(g, rm.astype(np.float32), 2)
        return crop(g, np.maximum(R.rmin(f, g1, 0.4), hp(3.0, 3.0))), bed, more, sides, allowed.get(id(dp))
    jobs = {k: field(k) for k in todo}; todo.clear(); pockets.clear(); del g, F, D, shell, face, pod, nvg, deep, deep_f, deep_p, deep_n, room, room_f, room_p, room_n, form, q, h, r; gc.collect(); say('fields'); out = {}          # the fine meshes need the memory
    for k, (f, bed, more, sides, free) in jobs.items():
        s = Q.cut(fine_solid(f, sides), bed, *more)
        if k in ('Side', 'Jaw', 'Crown'): s = s - seam
        s = max(s.decompose(), key=lambda q: q.volume())
        if k not in ('Jaw', 'Brow', 'Mount'): s, _ = Q.feet(s, bed[0], Q.cut(free, bed, *more) - (seam if k in ('Side', 'Crown') else mf.Manifold()))
        out[k] = [s, bed, more]; say('%-10s %6.1f cm3' % (k, s.volume() / 1000))
    return out, P
if __name__ == '__main__':
    t0 = time.time(); say = lambda *q: print('%5.0fs' % (time.time() - t0), *q, flush=True); C = os.environ.get('RONIN_CACHE'); c = C and os.path.join(C, 'fields.pkl')
    if c and os.path.exists(c): g, F, D = pickle.load(open(c, 'rb'))
    else: g, F, D = R.build(S, 0.8)
    say('shape'); F, D = blend(g, F, D); say('blended'); data = [g, F, D]; del g, F, D; M, P = cut_parts(data, say); O = W.finish(M, P); out = {}; c, al, w, n = R.rail_frame(S); rail = R.rail_solid(S, 1).trim_by_plane(n, float(n @ c) + 0.08)
    for k in ('Pod', 'Tab'): O[k + '_Left'][0] = Q.eased(O[k + '_Left'][0], [rail], 0.06); O[k + '_Right'][0] = Q.mirrored(O[k + '_Left'][0])          # flat seat of the ribbed trim
    def store(k, m, up, n): v, t = R.arrays(m); lo = v.min(0); out[k + '|v'] = np.round((v - lo) / 0.001).astype(np.uint32); out[k + '|t'] = np.stack([t[:, 0], t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]], 1).astype(np.int32); out[k + '|m'] = np.array([*lo, *up, n]); say(k, len(t), np.round(m.bounding_box(), 1))
    for k, (m, up, n) in O.items(): store(k, Q.clean(m).simplify(0.008), up, n)
    # small parts that do not change, from the first rear-opening version
    import json; D = os.path.join(HERE, '..', '..', 'ronin_rear_open', 'print_parts'); ix = json.load(open(os.path.join(D, 'parts_index.json')))['parts']
    def stl(p): b = open(p, 'rb').read(); n = int(np.frombuffer(b[80:84], '<u4')[0]); v = np.frombuffer(b[84:], np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), n)['v'].reshape(-1, 3); u, i = np.unique(v, axis=0, return_inverse=True); return mf.Manifold(mf.Mesh(u, i.reshape(-1, 3).astype(np.uint32)))
    for k in ('Glasses_Guide', 'Fan_Seat_Left', 'Fan_Seat_Right', 'Pin', 'Cable_Clip'): e = ix[k]; Fm = Q.frame(np.array(e['up'])); store(k, stl(os.path.join(D, e['file'])).translate([-q for q in e['shift']]).transform(np.column_stack([Fm.T, np.zeros(3)])), e['up'], e['count'])
    np.savez_compressed(os.path.join(HERE, 'base_parts.npz'), **out); say('written')
