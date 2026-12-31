"""Finds a free spot for the number of every part in an exploded view."""
import numpy as np


def places(I, items, r, far=150, keep=40, tries=400):
    """a free place for a number near every part: [(dot on the part, middle of the number)].  I: from ids(); items: numbers in I that belong to one label.  Short lines, that cross neither each other nor another number nor, if possible, another part"""
    from scipy.ndimage import distance_transform_edt as edt
    g = np.random.default_rng(4); h, w = I.shape; gap = edt(I < 0); C = []; ang = np.radians(np.arange(0, 360, 12)); rad = np.arange(r + 9, far, 7.0); step = (np.stack([np.cos(ang), np.sin(ang)], 1)[:, None] * rad[None, :, None]).reshape(-1, 2)
    for n, i in enumerate(items):
        m = I == i; y, x = np.nonzero(m); lo = np.array([x.min(), y.min()]) - 1; e = edt(np.pad(m[y.min():y.max() + 1, x.min():x.max() + 1], 1)); q = np.argwhere(e >= min(e.max() * .7, 9.0))[:, ::-1] + lo; q = q[g.choice(len(q), min(len(q), 500), replace=False)]; A = [q[np.argmin(np.abs(q - q.mean(0)).sum(1))]]
        while len(A) < min(16, len(q)): A.append(q[np.argmax(np.min([np.abs(q - a).sum(1) for a in A], 0))])
        for a in A:
            c = a + step; ok = (c > r + 6).all(1) & (c[:, 0] < w - r - 6) & (c[:, 1] < h - r - 6); c = c[ok]; c = c[gap[c[:, 1].astype(int), c[:, 0].astype(int)] > r + 3]
            if not len(c): continue
            s_ = np.linspace(0, 1, 40)[None, :, None]; l = (a + (c - a)[:, None] * s_).astype(int); on = I[l[..., 1], l[..., 0]]; cost = np.linalg.norm(c - a, axis=1) / r + .5 * ((on >= 0) & (on != i)).sum(1); o = np.argsort(cost)[:keep]; C += [(cost[z], n, *a, *c[z]) for z in o]
    C = np.array(sorted(C)); C = np.concatenate([C[C[:, 1] == n][:keep] for n in range(len(items))]); who, a, b = C[:, 1].astype(int), C[:, 2:4], C[:, 4:6]; side = lambda p, q, c: (q[..., 0] - p[..., 0]) * (c[..., 1] - p[..., 1]) - (q[..., 1] - p[..., 1]) * (c[..., 0] - p[..., 0]); a1, b1, a2, b2 = a[:, None], b[:, None], a[None], b[None]
    near = lambda p, q, c: np.linalg.norm(c - (p + (q - p) * np.clip(((c - p) * (q - p)).sum(-1, keepdims=True) / ((q - p) ** 2).sum(-1, keepdims=True), 0, 1)), axis=-1); no = (np.linalg.norm(b1 - b2, axis=-1) < 2 * r + 6) | ((side(a1, b1, a2) * side(a1, b1, b2) < 0) & (side(a2, b2, a1) * side(a2, b2, b1) < 0)); x_ = near(a1, b1, b2) < r + 5; no |= x_ | x_.T | (near(a1, b1, a2) < 6) | (near(a1, b1, a2) < 6).T; no[who[:, None] == who[None]] = False; rows = [np.nonzero(who == n)[0] for n in range(len(items))]; best = (1e9, None)
    for _ in range(tries):
        take = {}
        for n in g.permutation(len(items)):
            ok = [z for z in rows[n] if not no[z, list(take.values())].any()] if take else rows[n]
            if len(ok): take[n] = ok[0]
        for _ in range(3):
            for n in range(len(items)): rest = [z for q, z in take.items() if q != n]; ok = [z for z in rows[n] if not no[z, rest].any()]; take.update({n: ok[0]} if ok else {})
        cost = sum(C[z, 0] for z in take.values()) + 200 * (len(items) - len(take)); best = min(best, (cost, take), key=lambda q: q[0])
    return [(tuple(a[best[1][n]]), tuple(b[best[1][n]])) if n in best[1] else None for n in range(len(items))]
