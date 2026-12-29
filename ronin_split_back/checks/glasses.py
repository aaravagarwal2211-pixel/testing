"""Do XREAL One glasses fit inside, and does anything touch them?     python3 checks/glasses.py [folder with another parts.pkl]
Uses the stand-in of xreal_one.py (sizes from the data sheet, shape from pictures, good to about 2 mm) on the simple heads of head_test.py.
Works out the half at x > 0: helmet, head and glasses are mirror images of themselves, only the plug is mirrored to that half.
1  in place: air around the glasses and around the head, for heads that sit further back or further forward
2  putting the helmet on and taking it off with the glasses on the nose
3  temples, plug and cable while the back piece opens
4  the way of the cable out of the shut helmet
5  what the eyes see past the helmet
6  the same as 1 with the glasses worn a little differently: 2 mm higher, lower, further out, closer, and the temples set to their other two positions"""
from look import *
import look, head_test as T, xreal_one as X, json, math
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt, map_coordinates
from scipy.spatial import cKDTree
from concurrent.futures import ProcessPoolExecutor
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
if __name__ == '__main__' and len(sys.argv) > 1: look.HERE = os.path.abspath(sys.argv[1])
HEADS = (54, 56, 58, 60); LARGEST = 58; NOSE = np.array([-28.0, 16.5]); TILT = 6.0; LIFT = 1.0; CABLE = 2.0; DIP = 3.5          # nose pads of the glasses (F, z); how much the glasses lean; the head sits this much higher than in the first version; radius of the cable; steps of the hinges of the temples (data sheet)
H = 1.0; LO = np.array([-6., -140, -125]); N = np.array([134, 290, 290])          # grid: left half of the helmet and the middle
def eye(cm): return .509 * W.Q.HEADS[cm][1] - 10.5, 25.0          # front of the eye (F, z) of a head that is not moved
def spread(cm):
    """degrees by which a head pushes the temples outwards"""
    B, L, Hh = W.Q.HEADS[cm]; lo, hi = 0.0, 25.0
    def free(s): q = worn_points(tris(X.arm(s))[0], cm); q = q[q[:, 1] > eye(cm)[0] - 95]; return ((q[:, 0] / (B / 2 - 1)) ** 2 + (q[:, 1] / (L / 2 - 1)) ** 2 + ((q[:, 2] - 35) / (Hh - 36)) ** 2).min() >= 1
    for _ in range(8): m = (lo + hi) / 2; lo, hi = (lo, m) if free(m) else (m, hi)
    return hi
def frame(cm, lean=0.0):
    """turn and shift from the glasses' own axes to a head that is not moved"""
    t = math.radians(TILT + lean); c, s = math.cos(t), math.sin(t); f, z = eye(cm); a = np.array([[1, 0, 0], [0, c, -s], [0, s, c]]); n = np.array([0, *NOSE]); return a, n - a @ n + [0, f - X.EYE[0], z - X.EYE[1]]
def worn_points(p, cm): a, b = frame(cm); return p @ a.T + b
def worn(cm, s, dip=0.0): a, b = frame(cm, -dip); return {k: m.transform(np.column_stack([a, b])) for k, m in X.glasses(s, dip=dip, side=1).items()}          # the temples stay on the ears, so the front leans when their hinges are set differently
def fill(ms):
    """solids on the grid"""
    out = np.zeros(tuple(N[::-1]), bool)
    for m in ms:
        b = m.bounding_box()
        for k in range(max(0, int((b[2] - LO[2]) / H) - 1), min(N[2], int((b[5] - LO[2]) / H) + 2)):
            for p in m.slice(float(LO[2] + (k + .5) * H)).to_polygons():
                a = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); im = Image.new('1', (int(N[0]), int(N[1]))); ImageDraw.Draw(im).polygon([(float((x - LO[0]) / H - .5), float((y - LO[1]) / H - .5)) for x, y in p], fill=1); im = np.asarray(im); out[k] = out[k] | im if a > 0 else out[k] & ~im
    return out.transpose(2, 1, 0)
air = lambda v: ((edt(~v) - edt(v)) * H).astype(np.float32)          # distance to a solid, negative inside
def at(f, p): return map_coordinates(f, ((p - LO) / H - .5).T, order=1, mode='nearest')
def points(m, step=2.0, cell=1.0):
    v = tris(m.refine_to_length(step))[0]; v = v[v[:, 0] > -3]; return v[np.unique(np.floor(v / cell).astype(int), axis=0, return_index=True)[1]].astype(np.float32)
KIND = lambda k: 'cord' if k == 'Soft_Seal_Brow' else 'foam' if k.startswith('Soft') else 'hard'
def head(cm): T.H, T.lo, T.N = H, LO + H / 2, N; return T.head(cm)
SEATS = (2, 0, -1, -2, -3, -4, -5, -6, -8)
def place(cm):
    """1: air for every seat of the head, then the best one"""
    s = spread(cm); G = worn(cm, s); g = air(fill(G.values())); h = head(cm); out = []; ks = [k for k in PTS if not k.startswith(('Pod', 'Plug', 'Ribbed', 'Tab', 'Fan'))]
    for dF in SEATS:
        r = {}
        for k in ks: q = PTS[k] - [0, dF, LIFT]; r[k] = (float(at(g, q).min()), float(at(h, q).min()))
        pick = lambda kind, i, only=None: min([(v[i], k) for k, v in r.items() if KIND(k) == kind and (only is None or only(k))] or [(99.0, '-')]); back = lambda k: PTS[k][:, 1].mean() < 20
        out.append((dF, pick('hard', 0, lambda k: k != 'Glasses_Guide'), pick('cord', 0), pick('foam', 0), r.get('Glasses_Guide', (99, 99)), pick('hard', 1, back), pick('hard', 1, lambda k: not back(k)), r.get('Forehead_Rest', (99, 99))[1]))
    good = lambda o: min(o[1][0] - 2, o[2][0] - .5, o[4][0] - 1, o[5][0] - 3); best = max(out, key=good); return cm, s, out, best[0]
def travel(cm, dF, s):
    """2: best way on and off with the glasses on the nose; 3: temples, plug and cable while the back piece moves"""
    T.H, T.lo, T.N = 2.0, np.array([-104., -170, -240]), np.array([105, 160, 200]); hd = T.head(cm); G = worn(cm, s); gl = np.zeros(tuple(T.N), bool)
    for m in [m for k, m in G.items() if k not in ('Plug', 'Temple_Other')]:
        b = m.bounding_box()
        for k in range(int((b[2] - T.lo[2]) / 2) - 1, int((b[5] - T.lo[2]) / 2) + 2):
            for p in m.slice(float(T.lo[2] + 2 * k)).to_polygons(): im = Image.new('1', (int(T.N[0]), int(T.N[1]))); ImageDraw.Draw(im).polygon([(float((x - T.lo[0]) / 2), float((y - T.lo[1]) / 2)) for x, y in p], fill=1); gl[:, :, k] |= np.asarray(im).T
    gl |= gl[::-1]; gd = ((edt(~gl) - edt(gl)) * 2).astype(np.float32); path, inside, w, spot = T.search(np.minimum(hd, gd), OPEN - [0, dF, LIFT], 2.5, -70, -170); r = lambda D, p: map_coordinates(D, ((OPEN - [0, dF, LIFT] - [0, 0, -20.] - [0, p[0], p[1]]) @ T_(p[2]).T + [0, 0, -20.] - T.lo).T / 2, order=1, mode='constant', cval=99.0).min()
    return cm, w, spot, min(r(hd, p) for p in path), min(r(gd, p) for p in path)
def T_(a): t = math.radians(a); return np.array([[1, 0, 0], [0, math.cos(t), math.sin(t)], [0, -math.sin(t), math.cos(t)]])
STEPS = [SHUT, PULL] + [(0, a, TR) for a in (1, 2, 4, 6, 8, 10, 12, FL)] + [(a, FL, 0) for a in (.5, 1, 2, 3, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, END)]
def rigid(k, pose):
    """the movement of a part as matrix and shift"""
    t = mf.Manifold(mf.Mesh(np.array([[0, 0, 0], [90, 0, 0], [0, 90, 0], [0, 0, 90]], np.float32), np.array([[0, 2, 1], [0, 1, 3], [0, 3, 2], [1, 2, 3]], np.uint32))); a, b = tris(t)[0], tris(V.placed(k, t, *pose))[0]; m = np.linalg.lstsq(np.column_stack([a, np.ones(4)]), b, rcond=None)[0]; assert abs(np.linalg.det(m[:3]) - 1) < 1e-3; return m[:3], m[3]
def moving(cm, dF, s):
    G = worn(cm, s); f = {k: air(fill([m])) for k, m in G.items() if k in ('Temple_Socket', 'Plug')}; out = {k: (99.0,) for k in f}
    for p in STEPS:
        for k in PTS:
            if V.group(k) is None: continue
            a, b = rigid(k, p); q = PTS[k] @ a + b - [0, dF, LIFT]
            for n, d in f.items(): out[n] = min(out[n], (float(at(d, q).min()), k, p))
    return cm, out
def cable(cm, dF, s):
    """4: widest way from the plug down and out of the shut helmet, for a soft cable"""
    G = worn(cm, s); D = air(fill([P[k] for k in P if k in NEAR])); hd = head(cm); b = np.array(G['Plug'].translate([0, dF, LIFT]).bounding_box()); start = np.array([(b[0] + b[3]) / 2, b[1] + 3, b[2]])
    ax = [np.arange(LO[0] + H / 2, LO[0] + H * N[0], 2.0), np.arange(LO[1] + H / 2, 60, 2.0), np.arange(LO[2] + H / 2, start[2] + 6, 2.0)]; g = np.stack(np.meshgrid(*ax, indexing='ij'), -1); shape = g.shape[:3]; g = g.reshape(-1, 3); room = np.minimum(at(D, g), at(hd, g - [0, dF, LIFT])); price = 1 + (4 / np.maximum(room - CABLE + 1, .25)) ** 2; ids = np.arange(len(g)).reshape(shape); A, B, C = [], [], []
    for d in ((a, b_, c) for a in (-1, 0, 1) for b_ in (-1, 0, 1) for c in (-1, 0, 1) if (a, b_, c) > (0, 0, 0)):
        cut = lambda q, sign: q[tuple(slice(max(0, sign * e), q.shape[i] + min(0, sign * e)) for i, e in enumerate(d))]; u, v = cut(ids, -1).ravel(), cut(ids, 1).ravel(); A.append(u); B.append(v); C.append(np.linalg.norm(d) * 2 * (price[u] + price[v]) / 2)
    A, B, C = map(np.concatenate, (A, B, C)); st = int(np.linalg.norm(g - start, axis=1).argmin()); dist, prev = dijkstra(coo_matrix((C, (A, B)), shape=(len(g),) * 2).tocsr(), directed=False, indices=st, return_predecessors=True); low = np.where(g[:, 2] < -112)[0]; way = [int(low[dist[low].argmin()])]          # the shortest way that keeps away from everything
    while prev[way[-1]] >= 0: way.append(int(prev[way[-1]]))
    way = way[::-1]; xyz, r = g[way], room[way]; i = int(r.argmin()); tree = cKDTree(xyz); least = (99.0,)
    for p in STEPS:
        for k in PTS:
            if V.group(k) is None: continue
            a, b = rigid(k, p); d = float(tree.query(PTS[k] @ a + b, distance_upper_bound=30)[0].min()); least = min(least, (d, k, p))
    return cm, r[i], xyz[i], xyz, least
def view(cm, dF):
    """5: free sight past the hard parts and the cord, from one eye through the lens"""
    f, z = eye(cm); e = np.array([32.0, f + dF - 3, z + LIFT]); m = V.both(V.add([P[k].simplify(.05) ^ V.box((-125, 125), (f + dF - 2, 200), (-120, 120)) for k in P if V.group(k) is None and k != 'Cable_Clip'])); az, el = np.arange(-70, 95, 2.5), np.arange(-60, 62.5, 2.5); free = np.zeros((len(el), len(az)), bool)
    for i, b in enumerate(np.radians(el)):
        for j, a in enumerate(np.radians(az)): d = np.array([math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b)]); free[i, j] = not m.ray_cast(e.tolist(), (e + d * 260).tolist())
    i0, j0 = int(np.argmin(abs(el))), int(np.argmin(abs(az))); run = lambda v, s: s * (int(np.argmin(v)) if not v.all() else len(v)) * 2.5; w, h = 50 * 16 / math.hypot(16, 9) / 2, 50 * 9 / math.hypot(16, 9) / 2; screen = free[np.abs(el) <= h][:, np.abs(az) <= w]
    return cm, run(free[i0:, j0], 1), run(free[i0::-1, j0], 1), run(free[i0, j0::-1], 1), run(free[i0, j0:], 1), screen.mean(), (screen | screen[:, ::-1]).mean()
def shifted(cm, dF, s):
    """6: least air to hard parts, foam cord and guides when the glasses sit differently"""
    out = []; ks = {n: [k for k in PTS if f(k)] for n, f in (('hard', lambda k: KIND(k) == 'hard' and k != 'Glasses_Guide' and not k.startswith(('Pod', 'Plug', 'Ribbed', 'Tab', 'Fan'))), ('cord', lambda k: k == 'Soft_Seal_Brow'), ('guide', lambda k: k == 'Glasses_Guide'))}
    for t, dip, ways in (('as worn', 0.0, [(0, 0)]), ('2 mm up, down, out or in', 0.0, [(0, 2), (0, -2), (2, 0), (-2, 0)]), ('hinges %+.1f degrees' % -DIP, -DIP, [(0, 0)]), ('hinges %+.1f degrees' % DIP, DIP, [(0, 0)])):
        g = air(fill(worn(cm, s, dip).values())); out.append((t, [min(float(at(g, PTS[k] - [0, dF + f, LIFT + z]).min()) for f, z in ways for k in ks[n]) for n in ('hard', 'cord', 'guide')]))
    return cm, out
def job(a): return globals()[a[0]](*a[1:])
if __name__ == '__main__':
    P = load(soft=True, metal=True); P = {k: m for k, m in P.items() if not k.endswith('_Right') and 'Spring' not in k}; PTS = {k: points(m.simplify(.05)) for k, m in P.items()}; bad = 0
    NEAR = [k for k in P if not k.startswith(('Pod', 'Plug', 'Ribbed', 'Tab', 'Fan', 'Brow', 'Mount', 'Crown', 'Jaw', 'Vent', 'Metal'))]
    skip = ('Ribbed_Trim', 'Fan', 'Mount', 'Pod', 'Tab', 'Face_Sp', 'Soft', 'Metal'); OPEN = np.concatenate([points(V.placed(q, P[q].simplify(.1), *UP), 4.0, 3.5) for q in P if not q.startswith(skip)]); print('points on the parts', sum(map(len, PTS.values())), 'and', len(OPEN), flush=True)
    with ProcessPoolExecutor(4) as ex:
        print('\n1  IN PLACE.  Seat = how far the head sits forward (+) or back (-).  Air in mm: glasses to hard parts | to the foam cord | to other foam | to the guides at the temples || head to hard parts behind it | in front and above | to the plate behind the forehead foam')
        seat = {}
        for cm, s, out, best in ex.map(place, HEADS):
            print('head %d cm, temples pushed out %.1f degrees' % (cm, s)); seat[cm] = (best, s)
            for o in out: print('  %s seat %+d: %5.1f %-17s | %5.1f | %5.1f %-20s | %5.1f || %5.1f %-17s | %5.1f %-17s | %5.1f' % ('->' if o[0] == best else '  ', o[0], *o[1], o[2][0], *o[3], o[4][0], *o[5], *o[6], o[7]))
            b = next(o for o in out if o[0] == best); ok = b[1][0] >= 2 and b[2][0] >= .5 and b[4][0] >= 1; bad += not ok and cm <= LARGEST; print('     %s' % ('glasses free' if ok else 'glasses touch, or come closer than the stand-in is exact' + ('' if cm <= LARGEST else '.  This head is too big for the helmet anyway')), flush=True)
        a = [ex.submit(job, (n, cm, *seat[cm])) for n, hs in (('travel', HEADS), ('moving', (54, 58)), ('cable', (54, 58)), ('shifted', (54, 56, 58))) for cm in hs] + [ex.submit(job, ('view', cm, seat[cm][0])) for cm in (54, 58)]; r = [q.result() for q in a]
    print('\n2  ON AND OFF with the glasses on the nose, back piece up')
    for cm, w, spot, h, g in r[:4]: bad += g < 0 and cm <= LARGEST; print('head %d cm: best way %5.1f mm at its tightest (head moved F %+.0f, z %+.0f, tilt %+.0f; at x %.0f F %.0f z %.0f);  on this way the head has %5.1f mm, the glasses %5.1f mm' % (cm, w, *spot, h, g))
    print('\n3  WHILE THE BACK MOVES, %d positions: smallest air to a moving part' % len(STEPS))
    for cm, o in r[4:6]: bad += min(v[0] for v in o.values()) < 1; print('head %d cm: ' % cm + '   '.join('%s %.1f (%s at %s)' % (k, v[0], v[1], v[2]) for k, v in o.items()))
    print('\n4  CABLE out of the shut helmet (radius of the cable %.1f mm)' % CABLE)
    for cm, w, p, way, least in r[6:8]: bad += w < CABLE; print('head %d cm: narrowest place %.1f mm across at x %.0f F %.0f z %.0f;  way %s;  nearest moving part %.1f mm from its middle (%s at %s)' % (cm, 2 * w, *p, ' '.join('(%.0f %.0f %.0f)' % tuple(q) for q in way[::max(1, len(way) // 8)]), least[0], least[1], least[2]))
    print('\n5  SIGHT past the helmet from one eye, looking straight ahead')
    for cm, up, dn, inn, out, sc, two in r[11:]: print('head %d cm: up %.0f, down %.0f, to the nose %.0f, outwards %.0f degrees;  behind the glasses\' 50 degree picture %.0f%% of the sight is free for one eye, %.0f%% for both together' % (cm, up, dn, inn, out, 100 * sc, 100 * two))
    print('\n6  WORN A LITTLE DIFFERENTLY: least air to hard parts | to the foam cord (soft) | to the guides')
    for cm, o in r[8:11]:
        for t, (h, c, g) in o: bad += min(h, g) < 0; print('head %d cm, %-26s %5.1f | %5.1f | %5.1f' % (cm, t + ':', h, c, g))
    if len(sys.argv) < 2: json.dump({cm: dict(seat=seat[cm][0], spread=round(seat[cm][1], 2), cable=np.round(way, 1).tolist()) for cm, _, _, way, _ in r[6:8]}, open(os.path.join(HERE, 'results', 'glasses_place.json'), 'w'))          # for the pictures
    print('PROBLEMS: %d' % bad); sys.exit(bool(bad))
