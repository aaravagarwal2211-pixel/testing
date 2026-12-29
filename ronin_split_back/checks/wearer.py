"""A 58 cm head with the stand-in of the XREAL One and its cable, for the pictures.   python3 wearer.py out.npz     (glasses.py first: it finds the seat and the way of the cable)
Writes out.npz (same form as from scene.py) and out_eye.png: what the wearer's right eye sees, looking straight ahead."""
import json
from scene import *
import glasses as G, head_test as T
from PIL import Image, ImageDraw
from scipy.interpolate import splev, splprep
from scipy.ndimage import gaussian_filter
CM = 58; HOW = json.load(open(os.path.join(HERE, 'results', 'glasses_place.json')))[str(CM)]; SHIFT = [0, HOW['seat'], G.LIFT]
def dummy(glasses):
    """the simple head of head_test.py, its skin smoothed, with a groove where the glasses lie (in the check their ends press about 1 mm into it)"""
    from skimage.measure import marching_cubes
    T.H, T.lo, T.N = 1.0, np.array([-104., -170, -190]), np.array([209, 320, 340]); G.H, G.LO, G.N = 1.0, T.lo - .5, T.N; d = gaussian_filter(T.head(CM), 3.6); d = gaussian_filter(np.maximum(d, 1.2 - G.air(G.fill(glasses))), .7); d[:, :, 0] = 5; v, t, *_ = marching_cubes(d, 0.0, gradient_direction='ascent'); return v * T.H + T.lo, t.astype(np.int64)
def wire(plug):
    """the cable: from the plug at the wearer's left temple down behind the jaw and out"""
    v = tris(plug)[0] + SHIFT; tip = v[v[:, 2] < v[:, 2].min() + 1.5].mean(0); d = tip - v.mean(0); d /= np.linalg.norm(d); p = np.array(HOW['cable']) * [-1, 1, 1]; p = p[p[:, 2] < tip[2] - 22]; p = np.concatenate([[tip - 3 * d, tip + 3 * d, tip + 9 * d], p, p[-1:] + [0, -4, -45]]); c, _ = splprep(p.T, w=np.r_[[20] * 3, [1] * (len(p) - 3)], s=len(p) * 1.5); q = np.stack(splev(np.linspace(0, 1, 140), c), 1); b = mf.Manifold.sphere(2.0, 20); return V.add([mf.Manifold.batch_hull([b.translate(x.tolist()), b.translate(y.tolist())]) for x, y in zip(q, q[1:])])
def eye_view(path, size=(1200, 900), k=5.0):
    """the helmet from the inside, seen from one eye; the glasses themselves are left out, only the edge of their picture is drawn"""
    P = load(soft=True); f, z = G.eye(CM); e = np.array([32.0, f + HOW['seat'] - 3, z + G.LIFT]); parts = []
    for n, m in P.items():
        if V.group(n) is not None: continue
        m = (m.simplify(.05) ^ V.box((-140, 140), (e[1] + 6, 240), (-150, 170))).refine_to_length(12)
        if not m.is_empty(): v, t = tris(m); q = v - e; parts.append((np.column_stack([q[:, 0] / q[:, 1] * 100, -1000 / q[:, 1], q[:, 2] / q[:, 1] * 100]), t, (58, 60, 66) if n.startswith('Soft') else (196, 160, 210) if n.startswith('Forehead') else (150, 154, 160)))
    im = view.render(parts, 180, 0, size=size, scale=k, centre=(0, 0, 0), bg=(214, 232, 246)); d = ImageDraw.Draw(im); w, h = [50 * a / math.hypot(16, 9) / 2 for a in (16, 9)]; x, y = [math.tan(math.radians(a)) * 100 * k for a in (w, h)]; c = (size[0] / 2, size[1] / 2); n = 22
    for i in range(n):
        for a, b in (((-x + 2 * x * i / n, -y), (-x + 2 * x * (i + .55) / n, -y)), ((-x + 2 * x * i / n, y), (-x + 2 * x * (i + .55) / n, y)), ((-x, -y + 2 * y * i / n), (-x, -y + 2 * y * (i + .55) / n)), ((x, -y + 2 * y * i / n), (x, -y + 2 * y * (i + .55) / n))): d.line([c[0] + a[0], c[1] + a[1], c[0] + b[0], c[1] + b[1]], fill=(206, 40, 30), width=5)
    im.save(path)
if __name__ == '__main__':
    a, b = G.frame(CM); X = {'Xreal_' + k: m.transform(np.column_stack([a, b])) for k, m in G.X.glasses(HOW['spread'], side=-1).items()}; parts = {'Head': dummy(X.values()), 'Cable_Wire': tris(wire(X['Xreal_Plug'])), **{k: tris(m) for k, m in X.items()}}
    D = {}
    for k, (v, t) in parts.items(): v = np.asarray(v, float) + (SHIFT if k != 'Cable_Wire' else 0); D[k + '|v'], D[k + '|t'], D[k + '|n'], D[k + '|m'] = v.astype(np.float32), t.astype(np.int32), corner_normals(v, t).astype(np.float32), np.full(len(t), MAT['black'], np.int8)
    np.savez(sys.argv[1], **D); eye_view(sys.argv[1][:-4] + '_eye.png'); print(len(parts), 'parts,', sum(len(D[k + '|t']) for k in parts), 'triangles')
