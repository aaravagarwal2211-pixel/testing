"""Looks inside every printed part for hairline slits: places where two of its own surfaces face each other with less than 0.25 mm of air between them.
They come from solids that only touch instead of overlapping.  A printer turns them into weak spots or ragged holes.
Also: is every right part the mirror image of its left one, and where are walls thinner than one line of the nozzle (0.4 mm)?"""
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from look import *; both = V.both
AIR, WALL, DENSE, SPECK, NIB = .25, .45, 5.0, 3.0, 6.0          # widest slit and thinnest wall that count, mm; points per mm2; slits and thin walls smaller than this, mm2, are only counted
def filled(m, p): b = mf.Manifold.sphere(.02, 12); return (m ^ b.translate([float(q) for q in p])).volume() > b.volume() / 2
def points(m, r):
    q = m.to_mesh(); v = np.asarray(q.vert_properties)[:, :3].astype(float); t = v[np.asarray(q.tri_verts)]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(c, axis=1) / 2; ok = a > 1e-12; t, c, a = t[ok], c[ok], a[ok]
    k = r.choice(len(a), int(a.sum() * DENSE), p=a / a.sum()); s, u = np.sqrt(r.random(len(k))), r.random(len(k)); return t[k, 0] * (1 - s)[:, None] + t[k, 1] * (s * (1 - u))[:, None] + t[k, 2] * (s * u)[:, None], (c / (2 * a)[:, None])[k]
def slits(m, lo=-.004, hi=AIR, least=8):
    """(area, middle, mean width, a point in it, its direction) of every hairline slit; with lo and hi below zero: of every thin wall"""
    p, n = points(m, np.random.default_rng(3)); tree = cKDTree(p); hit = np.zeros(len(p), bool); wide = np.zeros(len(p))
    for s in range(0, len(p), 100000):
        near = tree.query(p[s:s + 100000], k=24, distance_upper_bound=.75)[1]; i = np.arange(s, s + len(near))[:, None]; ok = near < len(p); j = np.where(ok, near, 0); d = np.einsum('ijk,ijk->ij', p[j] - p[i], np.broadcast_to(n[i], p[j].shape)); face = np.einsum('ijk,ijk->ij', n[j], np.broadcast_to(n[i], p[j].shape)) < -.97; good = ok & face & (d > lo) & (d < hi); hit[i[:, 0]] = good.any(1); wide[i[:, 0]] = np.where(good, np.abs(d), 9).min(1)
    q, f = p[hit], n[hit]
    if len(q) < 3: return []
    a = np.array(list(cKDTree(q).query_pairs(.9))).reshape(-1, 2); lab = connected_components(coo_matrix((np.ones(len(a)), (a[:, 0], a[:, 1])), (len(q),) * 2), directed=False)[1]; w = wide[hit]; out = []
    for k in np.unique(lab):
        g = np.flatnonzero(lab == k); c = q[g].mean(0); i = g[np.argmin(np.linalg.norm(q[g] - c, axis=1))]
        if len(g) >= least: out.append((len(g) / DENSE / 2, c, w[g].mean(), q[i], f[i]))
    return sorted(out, key=lambda s: -s[0])
if __name__ == '__main__':
    P = load(); bad = small = thin = 0
    for k, m in sorted(P.items()):
        for a, c, w, q, n in slits(m):
            if not filled(m, q - n * .04) or not filled(m, q + n * (w + .04)): continue          # not between two walls: a hair without thickness, which no printer sees
            if a < SPECK: small += 1; continue
            bad += 1; print('%-20s slit of %6.1f mm2, %.3f mm wide, at %s' % (k, a, w, np.round(c, 1)), flush=True)
        for a, c, w, *_ in slits(m, -WALL, -.004, 18):
            if a < NIB: thin += 1; continue
            bad += 1; print('%-20s wall of %6.1f mm2, %.2f mm thick, at %s' % (k, a, w, np.round(c, 1)), flush=True)
    print('hidden slits up to %.2f mm wide: none larger than %.0f mm2, smaller ones: %d' % (AIR, SPECK, small) if not bad else 'see above'); print('walls thinner than %.2f mm: none larger than %.0f mm2, smaller ones: %d' % (WALL, NIB, thin) if not bad else 'see above')
    for k in sorted(P):
        if k.endswith('_Left') and k[:-5] + '_Right' in P:
            a, b = P[k], both(P[k[:-5] + '_Right']); d = max((a - b).volume(), (b - a).volume())
            if d > 6: bad += 1; print('%-20s left and right differ by %.1f mm3' % (k[:-5], d))
    print('%d parts looked at, left and right ones compared.  PROBLEMS: %d' % (len(P), bad)); sys.exit(bad > 0)
