#!/usr/bin/env python3
"""Outer surface of the new back half (back piece and side strips), and the lines along which the helmet is split.

The surface is given as a distance from the point C0 in every direction: a smooth body (base/body_fit.npz, fitted to the old outside), plus the sculpted
details below.  The fixed front shell is blended into the same surface near the seams (base/make_base.py), so there is no step where the parts meet.
Axes: x = wearer's left, F = forward from the ear canal, z = up.  Millimetres."""
import hashlib, math, os
import numpy as np, manifold3d as mf
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); _f = np.load(os.path.join(HERE, 'base', 'body_fit.npz')); COEF, DEG, C0 = _f['c'], int(_f['deg']), _f['C0']
RND, MIT = mf.JoinType.Round, mf.JoinType.Miter
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def step(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k / 4

# ============================================================================================ smooth body
def r0(n):
    """smooth body: distance from C0 in the directions n"""
    X, Y, Z = n[..., 0] ** 2, n[..., 1], n[..., 2]; out = np.zeros(n.shape[:-1]); q = 0; py = [np.ones_like(Y)]; pz = [np.ones_like(Z)]
    for _ in range(DEG): py.append(py[-1] * Y); pz.append(pz[-1] * Z)
    px = np.ones_like(X)
    for i in range(DEG // 2 + 1):
        for j in range(DEG - 2 * i + 1):
            for k in range(DEG - 2 * i - j + 1): out += COEF[q] * px * py[j] * pz[k]; q += 1
        px = px * X
    return np.clip(out, 60, 215)

# ============================================================================================ lines seen from the side (F, z) and from behind (x, z)
def outline(pts, ro=0, ri=0, mirror=False):
    if mirror: pts = list(pts) + [(-x, y) for x, y in reversed(pts) if x > 1e-6]
    c = mf.CrossSection([[tuple(map(float, p)) for p in pts]], mf.FillRule.NonZero)
    if ro: c = c.offset(-ro, RND, 2, 96).offset(ro, RND, 2, 96)
    if ri: c = c.offset(ri, RND, 2, 96).offset(-ri, RND, 2, 96)
    return c
def sd(c, a, b):
    """signed distance (inside negative) of the points (a, b) to an outline"""
    q = np.stack([np.ravel(a), np.ravel(b)], 1); best = np.full(len(q), 1e18); ins = np.zeros(len(q), bool)
    for p in c.to_polygons():
        n = np.roll(p, -1, 0)
        for (x1, y1), (x2, y2) in zip(p, n):
            dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy
            if L < 1e-14: continue
            t = np.clip(((q[:, 0] - x1) * dx + (q[:, 1] - y1) * dy) / L, 0, 1); best = np.minimum(best, (q[:, 0] - x1 - t * dx) ** 2 + (q[:, 1] - y1 - t * dy) ** 2)
            if y1 != y2: k = (y1 > q[:, 1]) != (y2 > q[:, 1]); ins ^= k & (q[:, 0] < x1 + (q[:, 1] - y1) * dx / (dy if dy else 1))
    return (np.sqrt(best) * np.where(ins, -1, 1)).reshape(np.shape(a))
def prism(cs, x0=-200, x1=200): return cs.extrude(x1 - x0).transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float))          # outline (F, z), along x
def from_behind(cs, f0=-200, f1=200): return cs.mirror([1, 0]).extrude(f1 - f0).transform(np.array([[-1, 0, 0, 0], [0, 0, 1, f0], [0, 1, 0, 0]], float))          # outline (x, z), along F
def corner(p, c, q, r, n=28):
    """points of the line p - c - q with a radius r at c"""
    p, c, q = [np.array(v, float) for v in (p, c, q)]; u, v = unit(p - c), unit(q - c); half = math.acos(np.clip(u @ v, -1, 1)) / 2; d = r / math.tan(half); m = c + unit(u + v) * r / math.sin(half); a, e = c + u * d - m, c + v * d - m; t = np.linspace(0, 1, n); an = math.atan2(a[1], a[0]); w = (math.atan2(e[1], e[0]) - an + math.pi) % (2 * math.pi) - math.pi
    return [tuple(m + r * np.array([math.cos(an + w * k), math.sin(an + w * k)])) for k in t]
SEAM_F = -52.0                                  # crown seam: upright part
SEAM_Z, SLOPE, SEAM_R = 60.0, 46.0, 38.0        # height of its corner, slope of the slanted part (degrees), radius of the corner
FRONT_END, END_R = (61.0, 50.0, -84.0), 9.0     # front end of the strip: F at its top, F and z at its foot; radius
_t = math.tan(math.radians(SLOPE)); diag = lambda F: SEAM_Z - (F - SEAM_F) * _t
_a, _b = (FRONT_END[0], diag(FRONT_END[0])), FRONT_END[1:]; _e = unit(np.subtract(_b, _a))
SEAM = [(SEAM_F, 230.0)] + corner((SEAM_F, 200), (SEAM_F, SEAM_Z), _a, SEAM_R) + corner((SEAM_F, SEAM_Z), _a, _b, END_R) + [tuple(np.array(_b) + _e * 30)]          # from the crown down to the chin
BEHIND = outline(SEAM + [(-220, SEAM[-1][1]), (-220, 230)])          # everything behind and below the crown seam: back piece and strips
KNEE = (np.array([-31.0, diag(-31.0)]), np.array([-81.0, -41.5]))          # line between back piece and strip
RIM = [(-150, -33.0), (-104, -33.0), (-92, -36.0), (-81, -40.5), (-70, -46.5), (-50, -52.6), (-30, -57.3), (-10, -62.4), (10, -67.9), (30, -73.2), (44, -76.5), (52, -78.2), (66, -81.2)]          # lower edge; in front it ends at the lower corner of the jaw
def _smooth(p, n=6):
    p = np.array(p, float)
    for _ in range(3): q = np.empty((2 * len(p) - 2, 2)); q[0::2] = .75 * p[:-1] + .25 * p[1:]; q[1::2] = .25 * p[:-1] + .75 * p[1:]; p = np.vstack([p[:1], q, p[-1:]])
    return [tuple(v) for v in p]
RIM = _smooth(RIM); ABOVE = outline(RIM + [(66, 300), (-150, 300)])
rim_z = lambda F: np.interp(F, *np.array(RIM).T)
NAPE_ARCH = (-22.0, -41.6, 57.0, 40.0)          # lower edge of the back piece, seen from behind: height in the middle, height at the hinge, half width there, roundness
def nape_z(x): a, b, w, r = NAPE_ARCH; g = lambda q: np.sqrt(1 + (q / r) ** 2) - 1; return a + (b - a) * g(np.abs(x)) / g(w)
ABOVE_NAPE = outline([(float(x), float(nape_z(x))) for x in np.linspace(-100, 100, 201)] + [(200, -300), (200, 300), (-200, 300), (-200, -300)])

# ============================================================================================ sculpted details
def curve(pts, n=240):
    """smooth closed curve through points of its right half"""
    from scipy.interpolate import splprep, splev
    p = np.array(list(pts) + [(-x, y) for x, y in reversed(pts) if x > 1e-6], float); p = np.vstack([p, p[:1]]); t, _ = splprep(p.T, s=0, per=True); q = np.array(splev(np.linspace(0, 1, n, endpoint=False), t)).T; return outline([tuple(v) for v in q])
ARCH = curve([(0, 121.5), (20, 120), (37, 113), (50, 99.5), (60, 80), (68, 58), (74.5, 34), (79, 12), (79.5, -1), (75, -8), (68, -6), (52, 3), (28, 14), (0, 18.5)])          # edge of the recess, seen from behind
PANEL = outline([(0, 108), (33, 107), (35, 101), (24.5, 34), (21, 30), (0, 29)], 4, 0, True)
CREASE = np.array([(-96, -14.0), (-64, -24.0), (-30, -36.0), (0, -47.5), (30, -58.5), (70, -76.0)])          # below this line the strip turns under
LEAVES = [((-76, 60), (-57.5, -2), (-32, -45), 7.0, .9, 1.3), ((-21, 9), (5.5, -19.5), (31, -47), 5.2, 1.1, 0)]          # shallow leaves, one across the knee and one beside the button: from, over, to; half width; depth; how much deeper away from the hinge
def polyline(p, a, b):
    """distance to a line of points, positive on its left; and how far along it (0..1)"""
    p = np.asarray(p, float); best = np.full(np.shape(a), 1e18); sgn = np.zeros(np.shape(a)); at = np.zeros(np.shape(a)); L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    for i, ((x1, y1), (x2, y2)) in enumerate(zip(p[:-1], p[1:])):
        dx, dy = x2 - x1, y2 - y1; l2 = dx * dx + dy * dy; t = ((a - x1) * dx + (b - y1) * dy) / l2; t = np.clip(t, 0 if i else -9, 1 if i < len(p) - 2 else 9); d = (a - x1 - t * dx) ** 2 + (b - y1 - t * dy) ** 2; k = d < best; best = np.where(k, d, best); sgn = np.where(k, np.sign(dx * (b - y1) - dy * (a - x1)), sgn); at = np.where(k, (L[i] + t * math.sqrt(l2)) / L[-1], at)
    return np.sqrt(best) * sgn, at
def bent(p, c, q, n=24): t = np.linspace(0, 1, n)[:, None]; p, c, q = [np.array(v, float) for v in (p, c, q)]; h = 2 * c - .5 * (p + q); return (1 - t) ** 2 * p + 2 * t * (1 - t) * h + t * t * q
def details(P):
    """how far the surface stands out from (or in from) the smooth body at the points P"""
    X, F, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; back = step(-40, -60, F); far = step(-54, -76, F); s = np.where(F > -30, 40.0, sd(ARCH, X, z)); up = np.exp(-(X / 44) ** 2) * step(66, 116, z); low = step(24, 8, z)
    rise = (2.6 + 4.6 * up + far * (6.6 + 3.8 * up)) * (1 - low) + (2.4 + 3.0 * far) * low; wide = 21 + 7 * up + far * (4 + 5 * up - 9 * low); out = rise * np.exp(-(np.maximum(s, 0) / wide) ** 2)          # ridge round the recess, highest at the top like a small spoiler; a round roll below it
    pn = sd(PANEL, X, z); floor = -7.2 + 2.0 * step(-6, -34, s) + 3.0 * step(2.4, -2.4, pn); w = 5.4 + 5.6 * up; e = .2 + .28 * low; t = (.6 + 1.2 * low - s) / w; t = np.clip((t + np.sqrt(t * t + .0016)) / 2, 0, 1); t = np.clip((np.sqrt(t * t + e * e) - e * (1 - t)) / np.sqrt(1 + e * e), 0, 1); k = t * (2 - t); d = out * (1 - k) + floor * k          # crisp upper edge with a radius of about 1 mm, hollow wall
    d = d * back; h = (F + 66) / 9.0; q = (X - 23 - 1.1 * (-58 - F)) / 6.0; d = d - 1.8 * step(1, .2, np.abs(h)) * step(-1.0, .5, q) * step(1.15, .7, q) * step(120, 130, z)          # two shallow leaves on top, beside the middle
    c, _ = polyline(CREASE, F, z); under = np.maximum(-c, 0); under = np.sqrt(under ** 2 + 1.2 ** 2) - 1.2; d = d - math.tan(math.radians(20)) * under * step(-100, -62, F) * step(56, 24, F)          # lower part of the strip leans in below the crease
    return d
def leaves(P):
    """shallow leaf-shaped facets that run across the knee"""
    F, z = P[..., 1], P[..., 2]; d = np.zeros(F.shape)
    for p, c, q, h, deep, more in LEAVES:
        v, t = polyline(bent(p, c, q), F, z); w = h * np.sqrt(np.sin(np.pi * np.clip(t, 0, 1)) ** 1.6 + .02); u = v / w; d -= (deep + (more * step(4.5, 15, np.abs((P * np.where(P[..., :1] < 0, np.array([-1.0, 1, 1]), 1.0) - KP) @ KS)) if more else 0)) * np.sin(np.pi * np.clip(t, 0, 1)) ** .9 * step(-1.05, .6, u) * step(1.05, .68, u) * ((t > 0) & (t < 1))
    return d
def bisect(F, z, f, lo=0.0, hi=170.0):
    """x of the surface |P - C0| = f(direction) at (F, z)"""
    F, z = np.broadcast_arrays(np.asarray(F, float), np.asarray(z, float)); lo = np.full(F.shape, lo); hi = np.full(F.shape, hi)
    def ins(x): v = np.stack([x, F, z], -1) - C0; d = np.linalg.norm(v, axis=-1); return d < f(v / d[..., None])
    for _ in range(26): m = (lo + hi) / 2; k = ins(m); lo = np.where(k, m, lo); hi = np.where(k, hi, m)
    return (lo + hi) / 2
def _knee():
    """straight hinge axis of the knee.  The surface is flattened along it, so that the axis can lie just under the outside: that keeps the joint tight"""
    h1, h2 = KNEE; q = h1 + (h2 - h1) * np.linspace(0, 1, 401)[:, None]; P = np.column_stack([bisect(q[:, 0], q[:, 1], lambda n: smooth(n)), q]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; k = np.argmin(abs(s - s[-1] * .455)); i, j = [np.argmin(abs(s - (s[k] + e))) for e in (-27, 27)]; ax = unit(P[i] - P[j]); g = np.array([[bisect(P[k, 1] + a, P[k, 2] + b, smooth) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]])[0]; n = unit([1, -(g[0] - g[1]) / 2, -(g[2] - g[3]) / 2]); n = unit(n - ax * (n @ ax)); low = min((P[i] - P[k]) @ n, (P[j] - P[k]) @ n)
    return P[k] + n * (low + .15), ax, n, P, s
def smooth(n):
    """body with the details, before the flat at the knee"""
    r = r0(n); return r + details(C0 + n * r[..., None])
KP, KA, KN, KLINE, KARC = _knee(); KS = np.cross(KA, KN); KS = KS * np.sign(KS[1])          # point on the flat over the axis, axis (upwards), outward normal, direction from back piece to strip
def radius(n, flat=True, leaf=True):
    """the finished surface: distance from C0 in the directions n (left half; the right half is its mirror image)"""
    m = n * np.where(n[..., :1] < 0, np.array([-1.0, 1, 1]), np.array([1.0, 1, 1])); r = smooth(m)
    if flat: c = m @ KN; q = np.where(c > .2, ((KP - C0) @ KN) / np.maximum(c, .2), 999.0); r = smin(r, q, 3.5)
    if leaf: r = r + leaves(C0 + m * r[..., None])
    return r

# ============================================================================================ solids
dirs = lambda a, e: np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], -1)
def grid(h=.5, amax=142, e0=-50, e1=86):
    """directions: azimuth from the back, elevation; h degrees apart where parts will be cut out"""
    half = np.concatenate([np.arange(0, amax, h), np.arange(amax + 2, 180, 4)]); a = np.concatenate([-half[:0:-1], half, [180.0]]); e = np.concatenate([np.arange(-86, e0, 4), np.arange(e0, e1, h), [e1, 88]]); return np.radians(a), np.radians(e)
def star(r, a, e):
    """closed solid from distances r[a, e]"""
    n = dirs(*np.meshgrid(a, e, indexing='ij')); V = (C0 + n * r[..., None]).reshape(-1, 3); na, ne = r.shape; i = np.arange(na)[:, None]; j = np.arange(ne - 1)[None]; p = i * ne + j; q = ((i + 1) % na) * ne + j
    R_ = np.pad(np.concatenate([r[-1:], r, r[:2]], 0), ((0, 0), (1, 1)), mode='edge'); g = lambda x, y: R_[1 + x:1 + x + na, 1 + y:y + ne]; bend = np.abs(g(-1, -1) - g(0, 0) - g(1, 1) + g(2, 2)) - np.abs(g(2, -1) - g(1, 0) - g(0, 1) + g(-1, 2))
    d1 = np.where(np.abs(bend) < 2e-3, np.linalg.norm(V[p] - V[q + 1], axis=-1) > np.linalg.norm(V[q] - V[p + 1], axis=-1), bend > 0); T1 = np.where(d1[..., None], np.stack([p, q, p + 1], -1), np.stack([p, q, q + 1], -1)); T2 = np.where(d1[..., None], np.stack([q, q + 1, p + 1], -1), np.stack([p, q + 1, p + 1], -1)); T = np.concatenate([T1.reshape(-1, 3), T2.reshape(-1, 3)])          # diagonal along which the surface bends less, so that creases stay straight; else the shorter one
    S = len(V); V = np.vstack([V, C0 + [0, 0, -float(r[:, 0].mean())], C0 + [0, 0, float(r[:, -1].mean())]]); k = np.arange(na); k2 = (k + 1) % na; T = np.vstack([T, np.stack([np.full(na, S), k2 * ne, k * ne], 1), np.stack([np.full(na, S + 1), k * ne + ne - 1, k2 * ne + ne - 1], 1)])
    m = mf.Manifold(mf.Mesh(V.astype(np.float32), T.astype(np.uint32))); return m if m.volume() > 0 else mf.Manifold(mf.Mesh(V.astype(np.float32), T[:, ::-1].astype(np.uint32)))
class Skin:
    """the finished surface, and surfaces a given depth under it"""
    def __init__(s, h=.5): s.h = h; s.a, s.e = grid(h); s.n = dirs(*np.meshgrid(s.a, s.e, indexing='ij')); s.r = radius(s.n); s.P = C0 + s.n * s.r[..., None]; s.tree = cKDTree(s.P.reshape(-1, 3)); A, E = np.meshgrid(s.a, s.e, indexing='ij'); s.ok = (np.abs(A) < math.radians(143)) & (E > math.radians(-56)); s.made = {}
    def depth(s, t, rounds=7):
        """distances from C0 of the surface that lies t under the outside everywhere (t may be an array)"""
        keep = os.environ.get('RONIN_CACHE'); name = keep and os.path.join(keep, 'depth_%s.npy' % hashlib.md5(s.r.tobytes() + np.asarray(t, float).tobytes() + bytes([rounds])).hexdigest())
        if name and os.path.exists(name): return np.load(name)
        q = s._depth(t, rounds)
        if name: np.save(name, q)
        return q
    def _depth(s, t, rounds):
        q = s.r - t; k = s.ok; t_ = np.broadcast_to(t, s.r.shape)[k]
        for _ in range(rounds): d, _i = s.tree.query(C0 + s.n[k] * q[k][:, None], workers=-1); q[k] -= np.clip(t_ - d, -.4 * np.abs(t_), np.abs(t_)) * np.where(d < t_, 1.1, .7)
        return q
    def solid(s, t=0.0):
        """everything inside the surface at depth t (negative: outside it).  The outside itself is made on a grid twice as fine"""
        if t not in s.made: s.made[t] = s.fine() if t == 0 else star(s.r - t if t < 0 else s.depth(t), s.a, s.e)
        return s.made[t]
    def fine(s):
        a, e = grid(s.h / 2); keep = os.environ.get('RONIN_CACHE'); name = keep and os.path.join(keep, 'fine_%s.npy' % hashlib.md5(s.r.tobytes()).hexdigest())
        if name and os.path.exists(name): return star(np.load(name), a, e)
        r = np.concatenate([radius(dirs(*np.meshgrid(q, e, indexing='ij'))) for q in np.array_split(a, 12)])
        if name: np.save(name, r)
        return star(r, a, e)
    def layer(s, t0, t1): return s.solid(t0) - s.solid(t1)
