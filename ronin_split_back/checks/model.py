"""The whole helmet as one moving 3D model.   python3 model.py scene.npz [small.glb]     (scene.npz: from scene.py; needs the package meshoptimizer)
../model/helmet.glb: opens in Blender and most 3D viewers, with an animation "Open and shut".  small.glb: the same with short numbers, for the 3D page (viewer.py)."""
from pictures import *
import ctypes, struct
from meshoptimizer._loader import lib
from scipy.spatial.transform import Rotation
OUTSIDE, HIDDEN = (.10, 60), (.15, 30)          # how far the lighter copy may differ, mm, and how many mm a wrong shading counts (1 = 57 degrees)
THIN, PTR, N_ = lib.meshopt_simplifyWithAttributes, ctypes.c_void_p, ctypes.c_size_t; THIN.restype = N_; THIN.argtypes = [PTR, PTR, N_, PTR, N_, N_, PTR, N_, PTR, N_, PTR, N_, ctypes.c_float, ctypes.c_uint, PTR]
SEEN = SHELL + ('Tray', 'Pod', 'Mount', 'Ribbed', 'Tab', 'Button', 'Cap', 'Vent', 'Lock_Slide')
COLOUR = dict(shell=(.085, .088, .092, .45, 0), inside=(.030, .030, .033, .85, 0), black=(.018, .018, .020, .55, 0), silver=(.62, .63, .65, .25, 1), red=(.52, .012, .010, .40, 0), rubber=(.010, .010, .011, .65, 0), light=(.36, .365, .372, 1, 0), pad=(.075, .077, .084, 1, 0), axle=(.03, .03, .032, .35, .6), detail=(.022, .023, .025, .50, 0), trim=(.098, .100, .104, .55, 0))
def outside_name(k): return k[:-6] + '_Left' if k.endswith('_Right') else k + '_Right' if k in PAIRS else V.named(k)          # left and right as the wearer sees them, like the file names
def file_of(k): return None if k.startswith(('Metal', 'Soft')) else os.path.basename(print_list()[k.replace('_Right', '') if k.replace('_Right', '') in PAIRS else V.named(k)]['file'])[:-4]
def lighter(k, f):
    """a copy of a part with far fewer triangles that catches the light in the same way: positions, normals, {material: triangles}"""
    v, t, n, m = [f[k + '|' + c] for c in 'vtnm']; c = t.ravel(); n = n.reshape(-1, 3).astype(float); bad = ~np.isfinite(n).all(1); mean = np.stack([np.bincount(c[~bad], n[~bad, x], len(v)) for x in range(3)], 1); n[bad] = mean[c[bad]]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); m = np.repeat(m, 3)
    _, first, i = np.unique(np.concatenate([c[:, None], np.round(n * 50), m[:, None]], 1).astype(np.int32), axis=0, return_index=True, return_inverse=True); p, n, m = np.ascontiguousarray(v[c[first]], '<f4'), np.ascontiguousarray(n[first], '<f4'), m[first]
    far, light = OUTSIDE if k.startswith(SEEN) else HIDDEN; i = i.ravel().astype('<u4'); out = np.zeros_like(i); w = np.full(3, light / np.ptp(p, axis=0).max(), '<f4'); t = out[:THIN(out.ctypes.data, i.ctypes.data, len(i), p.ctypes.data, len(p), 12, n.ctypes.data, 12, w.ctypes.data, 3, None, 0, far, 4, None)].reshape(-1, 3)
    q = p[t]; t = t[np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1) > 1e-7]; used, j = np.unique(t, return_inverse=True); j = j.reshape(-1, 3); g = m[t[:, 0]]; return p[used], n[used], {int(x): j[g == x] for x in np.unique(g)}
def clip():
    """the movement: time, (tipped, swung, pulled) for opening, a stop, shutting"""
    import film as F; dt = 1 / F.FPS; up = [SHUT] + F.PULLED + F.SWING + F.LIFT; down = F.DOWN + F.PRESS + F.SNAP; seq = up + [UP] * 30 + down + [SHUT] * 20; return np.arange(len(seq)) * dt, [tuple(map(float, q)) for q in seq], (len(up) - 1) * dt, len(F.PULLED) * dt, (len(F.PULLED) + len(F.SWING)) * dt
def write(path, meshes, small):
    U = 100.0 if small else 1.0; blob, views, acc, mesh, nodes, mats = bytearray(), [], [], [], [], []; names = list(MAT)
    def put(a, target=None, **more):
        blob.extend(b'\0' * (-len(blob) % 4)); comp = {'f4': 5126, 'i2': 5122, 'u2': 5123, 'u4': 5125}[a.dtype.str[1:]]; stride = a.shape[1] * a.itemsize if a.ndim > 1 else 0; view_ = dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, **(dict(target=target) if target else {}), **(dict(byteStride=stride) if target == 34962 else {})); blob.extend(a.tobytes()); views.append(view_)
        acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=len(a), type='SCALAR' if a.ndim == 1 else more.pop('type', 'VEC%d' % a.shape[1]), **more)); return len(acc) - 1
    for n in names: r, g, b, ro, me = COLOUR[n]; mats.append(dict(name=n, pbrMetallicRoughness=dict(baseColorFactor=[r, g, b, 1], roughnessFactor=ro, metallicFactor=me)))
    ex = away(WHOLE); groups = {q: [] for q in ('fixed', 'rear', 'strip_L', 'strip_R', 'slide_L', 'slide_R', 'mid', 'side')}
    for k, (p, n, T) in meshes.items():
        if small: pos = np.zeros((len(p), 4), '<i2'); pos[:, :3] = np.round(p * U); nor = np.zeros((len(p), 4), '<i2'); nor[:, :3] = np.round(n * 32767); A = dict(POSITION=put(pos, 34962, type='VEC3', min=pos[:, :3].min(0).tolist(), max=pos[:, :3].max(0).tolist()), NORMAL=put(nor, 34962, type='VEC3', normalized=True))
        else: pos = p.astype('<f4'); A = dict(POSITION=put(pos, 34962, min=pos.min(0).tolist(), max=pos.max(0).tolist()), NORMAL=put(n.astype('<f4'), 34962))
        mesh.append(dict(name=outside_name(k), primitives=[dict(attributes=A, indices=put(t.ravel().astype('<u2' if len(p) < 65535 else '<u4'), 34963), material=g) for g, t in T.items()]))
        x = [e for e in XRAY if k.startswith(e)]; info = dict(words=word(k) + side(outside_name(k), False), file=file_of(k), apart=[round(float(e) * U, 2) for e in np.array(ex[k])[:3, 3]] if k in ex else [0, 0, 0]); info.update(dict(colour=list(XRAY[max(x, key=len)])) if x else {}); nodes.append(dict(name=outside_name(k), mesh=len(mesh) - 1, extras=info)); g = V.group(k); lr = k[-5:].startswith('Right') and 'R' or 'L'; groups['fixed' if g is None else ('slide_' if 'Slide' in k else 'strip_') + lr if g == 'strip' else g].append(len(nodes) - 1)
    base = len(nodes); order = list(groups); at = {g: base + i for i, g in enumerate(order)}; title = dict(fixed='Front shell (never moves)', rear='Back piece', strip_L='Strip, right', strip_R='Strip, left', slide_L='Red slide, right', slide_R='Red slide, left', mid='Middle bands', side='Side bands')
    child = {'rear': ['strip_L', 'strip_R'], 'strip_L': ['slide_L'], 'strip_R': ['slide_R']}; [nodes.append(dict(name=title[g], children=groups[g] + [at[c] for c in child.get(g, [])])) for g in order]
    nodes.append(dict(name='Ronin helmet that opens at the back', scale=[.001 / U] * 3, rotation=[-math.sqrt(.5), 0, 0, math.sqrt(.5)], children=[at[g] for g in ('fixed', 'rear', 'mid', 'side')]))
    time_, poses, t_open, t_tabs, t_strips = clip(); ti = put(time_.astype('<f4'), min=[0.0], max=[float(time_[-1])]); ch, sa = [], []
    of = dict(rear=lambda q: matrix('Rear_Shell', q[0], 0, 0), mid=lambda q: matrix('Band_Left', q[0], 0, 0), side=lambda q: matrix('Side_Band_Left', q[0], 0, 0), **{'strip_' + s[0]: (lambda q, s=s: matrix('Strip_' + s, 0, q[1], 0)) for s in ('Left', 'Right')}, **{'slide_' + s[0]: (lambda q, s=s: matrix('Lock_Slide_' + s, 0, 0, q[2])) for s in ('Left', 'Right')})
    for g, f in of.items():
        M = np.stack([f(q) for q in poses]); R_ = Rotation.from_matrix(M[:, :3, :3]).as_quat(); R_ *= np.where((R_ * R_[:1]).sum(1) < 0, -1, 1)[:, None]
        for path_, a in (('rotation', R_), ('translation', M[:, :3, 3] * U)):
            if np.ptp(a, axis=0).max() > 1e-9 or np.abs(a - a[0]).max() > 1e-9: sa.append(dict(input=ti, output=put(np.ascontiguousarray(a, '<f4')), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=at[g], path=path_)))
    js = dict(asset=dict(version='2.0', copyright='Outer surface after "Devtac Ronin Respirator Helmet" by Just/SDA, CC-BY-4.0, changed. Costume model, not protective headgear.'), scene=0, scenes=[dict(nodes=[len(nodes) - 1], extras=dict(open=t_open, tabs=t_tabs, strips=t_strips, unit=U))], nodes=nodes, meshes=mesh, materials=mats, animations=[dict(name='Open and shut', channels=ch, samplers=sa)], accessors=acc, bufferViews=views)
    if small: js.update(extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'])
    blob.extend(b'\0' * (-len(blob) % 4)); js['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(js, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob)); print('%s: %d parts, %.0f thousand triangles, %.1f MB' % (os.path.basename(path), len(meshes), sum(len(t) for *_, T in meshes.values() for t in T.values()) / 1e3, (len(js) + len(blob)) / 1e6), flush=True)
if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    f = dict(np.load(sys.argv[1])); names = sorted({k[:-2] for k in f}); os.makedirs(os.path.join(ROOT, 'model'), exist_ok=True)
    with ThreadPoolExecutor(3) as ex: meshes = dict(zip(names, ex.map(lambda k: lighter(k, f), names)))
    write(os.path.join(ROOT, 'model', 'helmet.glb'), meshes, False)
    if len(sys.argv) > 2: write(sys.argv[2], meshes, True)
