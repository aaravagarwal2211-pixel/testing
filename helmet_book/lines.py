"""Turns the real 3D parts into technical line drawings.  Used by make_drawings.py.

Axes of the helmet: x = left as you look at the face, F = forward, z = up, millimetres.  A view is seen from (az, el):  az 0 = the face, 90 = the wearer's right side, 180 = the back."""
import ctypes, math, os, sys
import numpy as np
from PIL import Image
import cv2
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); OLD = os.path.join(REPO, 'ronin_helmet_project'); NEW = os.path.join(REPO, 'ronin_split_back')
sys.path[:0] = [os.path.join(OLD, 'checks'), os.path.join(OLD, 'rebuild')]
import view
cam = view.cam; ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)


def corner_normals(v, t, crease=38, most=.8):
    """normal at every corner of every triangle: mean of the faces around it that are bent less than `crease` against its own face"""
    p = v[t]; n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); a = np.linalg.norm(n, axis=1); n = n / np.maximum(a, 1e-12)[:, None]; w = np.minimum(a, most)
    f = np.repeat(np.arange(len(t)), 3); c = t.ravel(); o = np.argsort(c, kind='stable'); f, c = f[o], c[o]
    cnt = np.bincount(c, minlength=len(v)); start = np.concatenate([[0], np.cumsum(cnt)[:-1]]); val = cnt[c]; i = np.repeat(np.arange(len(c)), val); j = np.arange(len(i)) - np.repeat(np.cumsum(val) - val, val) + np.repeat(start[c], val)
    ok = (n[f[i]] * n[f[j]]).sum(1) > math.cos(math.radians(crease)); s = np.zeros((len(c), 3)); q = n[f[j]] * w[f[j]][:, None] * ok[:, None]
    for x in range(3): s[:, x] = np.bincount(i, q[:, x], len(c))
    s += n[f] * 1e-6; s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-12); out = np.empty_like(s); out[o] = s; return out.reshape(-1, 3, 3)


def buffers(parts, R, centre, k, W, H):
    """depth (mm, towards the viewer), direction of the surface and number of the part for every pixel; parts = [(v, t, corner normals)]"""
    zb = np.full(W * H, -1e9, np.float32); nb = np.zeros(W * H * 3, np.float32); cb = np.full(W * H, -1, np.int32); c0 = np.asarray(centre, float)
    for i, (v, t, n) in enumerate(parts):
        q = (v - c0) @ R.T; q[:, 0] = q[:, 0] * k + W / 2; q[:, 1] = H / 2 - q[:, 1] * k
        b0, b1 = q.min(0), q.max(0)
        if b1[0] < 0 or b1[1] < 0 or b0[0] > W or b0[1] > H: continue
        view.L.rast(ptr(np.ascontiguousarray(q[t], np.float32)), ptr(np.ascontiguousarray(n @ R.T, np.float32)), ptr(np.full(len(t), i, np.int32)), ctypes.c_long(len(t)), W, H, ptr(zb), ptr(nb), ptr(cb))
    z, n, c = zb.reshape(H, W), nb.reshape(H, W, 3), cb.reshape(H, W); n = n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9); return z, np.where(n[..., 2:3] < 0, -n, n), c


def shift(a, d):
    """a moved by d = (rows, columns), edge values repeated"""
    q = np.roll(a, d, (0, 1))
    if d[0] > 0: q[:d[0]] = a[:1]
    if d[0] < 0: q[d[0]:] = a[-1:]
    if d[1] > 0: q[:, :d[1]] = a[:, :1]
    if d[1] < 0: q[:, d[1]:] = a[:, -1:]
    return q


def specks(m, least):
    """takes away spots of fewer than `least` pixels"""
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8); ok = st[:, cv2.CC_STAT_AREA] >= least; ok[0] = False; return ok[lab]


def grown(m, r): return cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5) <= r          # everything within r pixels of the mask
def thick(m, w): return m if w <= 1 else grown(m, (w - 1) / 2 + .05)          # a line one pixel wide made w pixels wide


def soft_lines(n, hit, stop, K, wide=.9, high=.085, low=.045, least=7.0):
    """thin lines along rounded edges: where the surface turns fastest (like Canny, on the direction of the surface).  high, low: radians per mm"""
    q = 2 if K > 8 else 1; k = K / q; N = cv2.resize(np.where(hit[..., None], n, 0), None, fx=1 / q, fy=1 / q, interpolation=cv2.INTER_AREA); s = max(wide * k, .8); N = cv2.GaussianBlur(N, (0, 0), s)
    gx, gy = cv2.Sobel(N, cv2.CV_32F, 1, 0, ksize=3) / 8 * k, cv2.Sobel(N, cv2.CV_32F, 0, 1, ksize=3) / 8 * k; a, b, c = (gx * gx).sum(2), (gy * gy).sum(2), (gx * gy).sum(2); root = np.sqrt(((a - b) / 2) ** 2 + c * c); m = np.sqrt((a + b) / 2 + root); t = .5 * np.arctan2(2 * c, a - b)
    y, x = np.mgrid[:m.shape[0], :m.shape[1]].astype(np.float32); r = 1.0; dx, dy = (np.cos(t) * r).astype(np.float32), (np.sin(t) * r).astype(np.float32); at = lambda s_: cv2.remap(m, x + s_ * dx, y + s_ * dy, cv2.INTER_LINEAR); top = (m >= at(1)) & (m > at(-1))
    clear = cv2.resize((~grown(stop | ~hit, 1.6 * wide * K)).astype(np.uint8), (m.shape[1], m.shape[0]), interpolation=cv2.INTER_AREA) > 0; w = top & (m > low) & clear; num, lab = cv2.connectedComponents(w.astype(np.uint8), connectivity=8); strong = np.zeros(num, bool); strong[lab[w & (m > high)]] = True; strong[0] = False; w = specks(strong[lab], int(least * k)); return cv2.resize(w.astype(np.float32), (hit.shape[1], hit.shape[0]), interpolation=cv2.INTER_LINEAR)


def edges(z, n, c, k, step=.7, bend=30.0, least=2.5):
    """masks of the outline, the big steps, the small steps, the creases and the borders between parts"""
    far = -1e8; hit = c >= 0; out = {q: np.zeros(z.shape, bool) for q in ('outline', 'big', 'small', 'crease', 'border')}; zz = np.where(hit, z, far); cosb = math.cos(math.radians(bend))
    for d in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a, b = shift(zz, d), shift(zz, (-d[0], -d[1])); low = np.minimum(a, b); drop = zz - low; second = np.abs(a + b - 2 * zz)
        out['outline'] |= hit & (low < far / 2); real = hit & (low > far / 2); edge = real & (second > step) & (drop > step); out['big'] |= edge & (drop > 6); out['small'] |= edge & (drop <= 6)
        na, nb = shift(n, d), shift(n, (-d[0], -d[1])); dot = (na * nb).sum(2); same = real & (second < step); out['crease'] |= same & (dot < cosb); ca = shift(c, d); out['border'] |= same & (ca != c) & (ca >= 0)
    L = int(least * k); out['border'] = specks(out['border'] | out['small'], L) & out['border']; out['crease'] &= ~grown(out['border'] | out['big'] | out['outline'], .45 * k); out['crease'] = specks(out['crease'] | out['small'], L) & out['crease']; out['small'] = specks(out['small'] | out['big'] | out['outline'], L) & out['small']; return out


def draw(parts, az, el, centre=(0, 20, 20), k=6.0, size=(300, 340), ss=2, weight=1.0, tone=.20, fill=None, ink=(24, 27, 33), bend=30.0, step=.7, paper=(255, 255, 255), crease=.62, soft=.34, R=None):
    """picture of `size` mm at k pixels per mm; weight = thickness of the lines; tone = how dark the shadows are; fill = colour of each part (white if none)"""
    K = k * ss; W, H = int(round(size[0] * K)), int(round(size[1] * K)); R = cam(az, el) if R is None else R; z, n, c = buffers([p[:3] for p in parts], R, centre, K, W, H); hit = c >= 0; E = edges(z, n, c, K, step, bend)
    lam = lambda l: np.clip((n * (np.array(l, float) / np.linalg.norm(l))).sum(2), 0, 1)
    sh = .30 + .48 * lam((-.45, .75, .6)) + .30 * lam((.7, .15, .7)); zz = np.where(hit, z, z[hit].min() if hit.any() else 0); r = 1.6 * K; box = (int(r) | 1, int(r) | 1); near = np.clip((cv2.blur(cv2.blur(zz.astype(np.float32), box), box) - zz) / 9, 0, 1)
    sh = np.clip(sh, 0, 1) * (1 - .35 * near); col = np.array([list(f) for f in fill] + [[255, 255, 255]], float) if fill is not None else np.full((len(parts) + 1, 3), 255.0); img = col[c] * (1 - tone * (1 - sh))[..., None]; img[~hit] = paper
    px = weight * ss; dark = np.zeros(z.shape, np.float32)
    for q, w, a in (('border', 1.0, .75), ('crease', 1.0, crease), ('small', 1.5, .95), ('big', 2.1, 1.0), ('outline', 3.4, 1.0)): dark = np.maximum(dark, thick(E[q], w * px) * a)
    if soft: dark = np.maximum(dark, np.clip(cv2.dilate(soft_lines(n, hit, E['outline'] | E['big'] | E['small'] | E['crease'] | E['border'], K), np.ones((2, 2), np.uint8)), 0, 1) * soft)
    img = img * (1 - dark[..., None]) + np.array(ink, float) * dark[..., None]; out = (int(round(size[0] * k)), int(round(size[1] * k)))
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize(out, Image.LANCZOS), dict(z=z, c=c, K=K, R=R, mask=Image.fromarray(((hit | (dark > .5)) * 255).astype(np.uint8)).resize(out, Image.BILINEAR))


def clip(p, n, d):
    """the part of a mesh (points, triangles, corner normals) on the side where point . n <= d: a view into a helmet cut open"""
    v, t, q = p; n = np.asarray(n, float); s = (v @ n - d)[t]; on = s <= 0; cnt = on.sum(1); P, N = [v[t[cnt == 3]]], [q[cnt == 3]]
    for c in (1, 2):
        i = np.flatnonzero(cnt == c)
        if not len(i): continue
        one = np.argmax(on[i] if c == 1 else ~on[i], axis=1); r = np.stack([one, (one + 1) % 3, (one + 2) % 3], 1); j = np.arange(len(i))[:, None]; a, w, e = v[t[i]][j, r], q[i][j, r], s[i][j, r]
        f1, f2 = (e[:, 0] / (e[:, 0] - e[:, 1]))[:, None], (e[:, 0] / (e[:, 0] - e[:, 2]))[:, None]; m1, m2 = a[:, 0] + f1 * (a[:, 1] - a[:, 0]), a[:, 0] + f2 * (a[:, 2] - a[:, 0]); u1, u2 = w[:, 0] + f1 * (w[:, 1] - w[:, 0]), w[:, 0] + f2 * (w[:, 2] - w[:, 0])
        if c == 1: P.append(np.stack([a[:, 0], m1, m2], 1)); N.append(np.stack([w[:, 0], u1, u2], 1))
        else: P += [np.stack([m1, a[:, 1], a[:, 2]], 1), np.stack([m1, a[:, 2], m2], 1)]; N += [np.stack([u1, w[:, 1], w[:, 2]], 1), np.stack([u1, w[:, 2], u2], 1)]
    P, N = np.concatenate(P), np.concatenate(N); return P.reshape(-1, 3), np.arange(3 * len(P)).reshape(-1, 3), N


def over(low, top, mask, strength=1.0): return Image.composite(top, low, mask.point(lambda q: int(q * strength)))          # one drawing laid over another


def mesh_cut(v, t, o, a, b):
    """closed lines where a mesh that need not be watertight (head, glasses) meets a plane"""
    from shapely.geometry import LineString; from shapely.ops import linemerge, unary_union
    a, b = np.asarray(a, float), np.asarray(b, float); s = (v - np.asarray(o, float)) @ np.cross(a, b); s = np.where(np.abs(s) < 1e-6, 1e-6, s); q = s[t]; on = q > 0; i = np.flatnonzero(on.any(1) & ~on.all(1)); S = []
    for x in i:
        e = [];
        for j in range(3):
            c, d = t[x, j], t[x, (j + 1) % 3]
            if (s[c] > 0) != (s[d] > 0): w = v[c] + (v[d] - v[c]) * s[c] / (s[c] - s[d]) - o; e.append((round(float(w @ a), 3), round(float(w @ b), 3)))
        if len(e) == 2 and e[0] != e[1]: S.append(LineString(e))
    m = linemerge(unary_union(S)) if S else None; return [] if m is None else [np.round(np.array(g.simplify(.05).coords), 2).tolist() for g in (m.geoms if hasattr(m, 'geoms') else [m]) if g.length > 3]
