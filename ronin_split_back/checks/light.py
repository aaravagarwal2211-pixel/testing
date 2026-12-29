"""Can you look into the shut helmet through the front half?  The helmet is drawn from 65 sides in front and above at 5 dots per mm, with a dark body inside, and every spot where that body shows is measured.
On purpose open: the eyes, the two vents in the crown, the neck.  Everything else is a leak, and so is every spot at the eyes that is small (under 20 mm2) and not at the edge of a big one.          python3 light.py"""
import seams as S
from seams import *
from scipy import ndimage
S.K = K = 5.0; S.S_ = N = 1700; C = np.array([0, 10, 20.])
BODY = [V.whole(V.deep(14.0)) ^ W.box((-200, 200), (-200, 5), (-200, 250)), mf.Manifold.sphere(1, 96).scale([78, 100, 100]).translate([0, 0, 30]), mf.Manifold.sphere(1, 64).scale([48, 58, 62]).translate([0, 46, -60]), mf.Manifold.cylinder(70, 58, 58, 48).translate([0, -5, -140])]
def spots(T, me, a):
    """area in mm2 and place of every small spot where the body shows"""
    c, z, R = S.ids(T, *a, C); lab, n = ndimage.label(c >= me); out = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        w = lab[sl] == i + 1; k = int(w.sum())
        if 3 <= k <= 200 * K * K: y, x = np.where(w); j = len(y) // 2; y, x = y[j] + sl[0].start, x[j] + sl[1].start; q = np.array([(x - N / 2) / K, (N / 2 - y) / K, z[y, x] / K]) @ R + C; out.append((k / K / K, a, V.along(q, view.cam(*a)[2], 0.0, 0, 200) if abs(q[0]) < 200 else q))
    return out
if __name__ == '__main__':
    views = [(az, el) for el in (-20, 0, 15, 30, 50) for az in range(-90, 91, 15)]; D = [tris(m) for m in BODY]
    for name, soft in (('hard parts only', False), ('with the foam cord in the forehead seam', True)):
        P = {k: m for k, m in load(soft=True, metal=True).items() if soft or not k.startswith('Soft')}; P = {k: m for k, m in P.items() if not k.startswith(('Soft_Pad', 'Soft_Rear_Pad', 'Soft_Nape'))}; T = [tris(m.simplify(.03)) for m in P.values()]; A = []
        with ThreadPoolExecutor(3) as ex:
            for q in ex.map(lambda a: spots(T + D, len(T), a), views): A += q
        big = [q[2] for q in A if q[2][1] > 120 and q[2][2] < 90 and q[0] >= 20]; eyes = lambda q: min([np.linalg.norm(q[2] - p) for p in big], default=99) < 6; open_ = [q for q in A if eyes(q) or (q[2][2] > 160 and -40 < q[2][1] < 12) or q[2][2] < -100]; A = [q for q in A if not any(q is w for w in open_)]; G = []
        for k, a, p in sorted(A, key=lambda q: -q[0]):
            p = np.array([abs(p[0]), p[1], p[2]]); g = [g for g in G if np.linalg.norm(g[0] - p) < 9]; g[0][1].append((k, a)) if g else G.append((p, [(k, a)]))
        print('%-42s %d leaks, together %.1f mm2 in %d views (and %d times one of the openings that are there on purpose)' % (name, len(G), sum(q[0] for q in A), len(views), len(open_)), flush=True)
        for p, g in sorted(G, key=lambda g: -g[1][0][0]): print('     %5.1f mm2 at |x| %.0f, F %.0f, z %.0f, seen from %d sides, most from %s' % (g[0][0], *p, len(g), g[0][1]))
