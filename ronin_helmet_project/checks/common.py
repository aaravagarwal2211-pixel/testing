"""Shared by every check. Loads the DELIVERED print files (rebuild/print_parts/*.stl) and turns them back into helmet position,
using parts_index.json. To check a trial build instead: PARTS_DIR=trials/name/print_parts. Axes: x = wearer's left (+), F = forward, z = up, mm, origin about at the ear canal."""
import hashlib, json, os, pickle, sys, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REBUILD = os.path.join(ROOT, 'rebuild'); PRINT = os.path.abspath(os.environ.get('PARTS_DIR', os.path.join(REBUILD, 'print_parts'))); CACHE = os.path.join(HERE, 'cache'); INDEX = os.path.join(PRINT, 'parts_index.json')
RESULTS = os.path.join(os.path.dirname(PRINT), 'results') if 'PARTS_DIR' in os.environ else os.path.join(HERE, 'results')          # a trial keeps its own answers
sys.path[:0] = [HERE, REBUILD]
import numpy as np
np.seterr(all='ignore')
import manifold3d as mf
import ronin_helmet as R, ronin_parts as Q
if os.path.exists(INDEX): R.SIZES.update(json.load(open(INDEX))['sizes'])          # sizes given with --set when these parts were built
STL = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])

def man(V, T): return mf.Manifold(mf.Mesh(np.asarray(V, np.float32), np.asarray(T, np.uint32)))
def arr(m): q = m.to_mesh(); return np.asarray(q.vert_properties)[:, :3].astype(float), np.asarray(q.tri_verts).astype(np.int64)
def read_stl(p):
    v = np.fromfile(p, STL, offset=84)['v'].reshape(-1, 3); u, i = np.unique(v, axis=0, return_inverse=True); t = i.reshape(-1, 3).astype(np.int64); return u.astype(float), t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]          # a few triangles have no size after rounding: left out
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def load_parts(low_profile=False):
    """{name: (points, triangles, print-up direction, how many)} in helmet position. Parts printed twice (links, rail, ...) are the left one."""
    if not os.path.exists(INDEX): sys.exit('No parts index: run  python3 setup_project.py  (fresh copy) or  python3 checks/build.py  (after changing the source)')
    ix = json.load(open(INDEX))['parts']; k0 = sha(INDEX)[:16]; c = os.path.join(CACHE, 'parts_%s.pkl' % k0)
    for k, d in ix.items():
        if sha(os.path.join(PRINT, d['file'])) != d['sha256']: sys.exit('%s is not the file that parts_index.json describes: run  python3 checks/build.py' % d['file'])
    if os.path.exists(c): out = pickle.load(open(c, 'rb'))
    else:
        out = {}
        for k, d in ix.items(): V, T = read_stl(os.path.join(PRINT, d['file'])); out[k] = ((V - d['shift']) @ Q.frame(d['up']), T, np.array(d['up'], float), d['count'])
        os.makedirs(CACHE, exist_ok=True); t = c + '.%d' % os.getpid(); pickle.dump(out, open(t, 'wb'), 4); os.replace(t, c)
    return out if low_profile else {k: v for k, v in out.items() if not k.startswith(('Servo_Tray', 'Pocket_Box', 'Glasses_Guide_Wide'))}          # trays: only for flat servos; wide guides: instead of the normal ones; the box is not on the helmet

# ------------------------------------------------------------------ helpers from the splitting work
def turn(u):
    """matrix that puts direction u upwards"""
    u = np.array(u, float); u /= np.linalg.norm(u); a = np.array([1, 0, 0]) if abs(u[0]) < .9 else np.array([0, 1, 0]); r = np.cross(a, u); r /= np.linalg.norm(r); M = np.stack([np.cross(u, r) * -1, r, u]); return M if np.linalg.det(M) > 0 else np.stack([np.cross(u, r), r, u])
def lay(m, u): M = turn(u); q = m.transform(np.column_stack([M, np.zeros(3)])); b = q.bounding_box(); return q.translate([0, 0, -b[2]]), M, -b[2]
def past(m, ang=45):
    """area leaning out further than ang degrees from vertical, cm2"""
    V, T = arr(m); P = V[T]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); A = np.linalg.norm(n, axis=1) / 2; d = n[:, 2] / np.maximum(2 * A, 1e-12); k = (d < -np.sin(np.radians(ang))) & (P[:, :, 2].min(1) > 0.3); return A[k].sum() / 100, P[k].mean(1), A[k]
def hang(m, h=0.4, free=0.8):
    """area in each layer further than one layer height (45 deg) out from the layer below, ignoring slivers thinner than `free`"""
    from concurrent.futures import ThreadPoolExecutor
    z1 = m.bounding_box()[5]; zs = np.arange(h / 2, z1, h); S = [m.slice(float(z)) for z in zs]; J = mf.JoinType.Round; out = []
    def one(k):
        d = S[k] - S[k - 1].offset(h * 1.05, J, 2, 16); d = d.offset(-free / 2, J, 2, 16).offset(free / 2, J, 2, 16); return [(p.area(), *(np.array(p.bounds()).reshape(2, 2).mean(0)), zs[k]) for p in d.decompose() if p.area() > 0.3]
    with ThreadPoolExecutor(4) as p: [out.extend(q) for q in p.map(one, range(1, len(zs)))]
    return sum(q[0] for q in out) / 100, out, S[0].area() / 100
