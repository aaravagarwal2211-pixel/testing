"""Can you look into the shut helmet through a seam?  A head stands inside; the helmet is drawn from 44 sides behind and above at 8 dots per mm, and every dot where the head shows is counted.
The two air vents in the crown and the exhaust slits at the back are openings on purpose: they are closed for this check."""
from look import *
import ctypes, view
from concurrent.futures import ThreadPoolExecutor
K = 8.0; S_ = 2200
def ids(parts, az, el, centre):
    """which part each dot shows (-1: none)"""
    R = view.cam(az, el); zb = np.full(S_ * S_, -1e9, np.float32); nb = np.zeros(S_ * S_ * 3, np.float32); cb = np.full(S_ * S_, -1, np.int32); p = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    for i, (v, t) in enumerate(parts): q = (v - centre) @ R.T * K; q[:, 0] += S_ / 2; q[:, 1] = S_ / 2 - q[:, 1]; f = np.ascontiguousarray(q[t], np.float32); n = np.zeros_like(f); c = np.full(len(t), i, np.int32); view.L.rast(p(f), p(n), p(c), ctypes.c_long(len(t)), S_, S_, p(zb), p(nb), p(cb))
    return cb.reshape(S_, S_), zb.reshape(S_, S_), R
EDGE = max(V.Y.BEHIND.offset(4, V.RND, 2, 32).to_polygons(), key=len)
def inside(p):
    """points (F, z) on the back half, its seams included"""
    a, b = EDGE, np.roll(EDGE, -1, 0); out = np.zeros(len(p), bool)
    for (x0, y0), (x1, y1) in zip(a, b): out ^= ((y0 > p[:, 1]) != (y1 > p[:, 1])) & (p[:, 0] < (x1 - x0) * (p[:, 1] - y0) / ((y1 - y0) or 1e-9) + x0)
    return out
if __name__ == '__main__':
    B, L, H = V.Q.HEADS[58]; head = mf.Manifold.sphere(1, 128).scale([B / 2 - 2, L / 2 - 2, H - 37]).translate([0, 0, 35]) ^ W.box((-120, 120), (-130, 60), (2, 200)); views = [(az, el) for el in (0, 25, 50, 75) for az in range(80, 281, 20)]; front = [0]
    for name, soft in (('hard parts only', False), ('with foam tape and edge trim', True)):
        P = load(soft=soft, metal=True); P = {k: m for k, m in P.items() if not k.startswith('Soft_Pad')}; plugs = [W.box(x, (-38, 10), (150, 186)) for x in ((14, 64), (-64, -14))] + [V.whole(V.Y.from_behind(V.pill(-.5), -200, -60) ^ V.lay(1.0, 2.0, 'top'))]; T = [tris(m.simplify(.01)) for m in P.values()] + [tris(q) for q in plugs] + [tris(head)]; me = len(T) - 1; n = 0; spots = []
        front[0] = 0
        def look(a):
            c, z, R = ids(T, *a, np.array([0, -45., 60.])); y, x = np.where(c == me)
            if not len(x): return 0, None
            q = np.stack([(x - S_ / 2) / K, (S_ / 2 - y) / K, z[y, x] / K], 1) @ R + [0, -45., 60.]; o = V.along(q, view.cam(*a)[2], 0.0, 0, 200); b = inside(o[:, 1:]); front[0] += (~b).sum(); return int(b.sum()), o[b]
        with ThreadPoolExecutor(3) as ex: out = list(ex.map(look, views))
        for a, (k, q) in zip(views, out):
            if k: spots.append((k, a, np.round(q.mean(0)).tolist()))
            n += k
        print('%-30s head shows through the back half and its seams in %d dots of 1/8 mm (%d views)%s; through open screw holes of the front: %d dots' % (name, n, len(views), ', most: %s' % sorted(spots, key=lambda s: -s[0])[:6] if n else '', front[0]), flush=True)
