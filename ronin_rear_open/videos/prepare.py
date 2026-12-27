"""Collects the parts of the old and the new helmet, the head and the old linkage's positions into one file for make_videos.py.   RONIN_CACHE=folder python3 prepare.py"""
import os, sys, pickle, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'checks'))
from look import *; import head_test as HT
from scipy.ndimage import gaussian_filter
sys.argv = sys.argv[:1]; import hw
OUT = os.path.join(os.environ.get('RONIN_CACHE', HERE), 'video_assets.pkl')
new = load(); half = W.box((-200, 0), (-400, 400), (-400, 500)); mir = lambda m: m.mirror([1, 0, 0]); A = {}
def put(name, m, group):
    if m.is_empty(): return
    m = m.simplify(.06); V, T = tris(m); A[name] = (V.astype(np.float32), T.astype(np.int32), view.corner_normals(V, T).astype(np.float32), group)
def both(tag, k, m, group): put(tag + k, m, group); h = m ^ half; put(tag + 'half/' + k, h, group)
D = W.DOOR
for k, m in new.items(): g = 'door' if swings(k) else 'lever' if 'Lever' in k else 'button' if 'Button' in k else 'fix'; both('new/', k, m, g); put('new/cut/' + k, m ^ W.box((60, 200), (-120, 60), (20, D['LATCH_Z'])), g) if k in ('Side_Left', 'Door_Back', 'Striker_Left', 'Latch_Lever', 'Latch_Button', 'Latch_Frame_Left', 'Pod_Left') else None
xh = D['KNUCKLE_W'] + D['HINGE_GAP'] + D['DOG_H'] / 2
for k in ('Hinge_Front', 'Hinge_Door', 'Crown_Left', 'Crown_Right', 'Door_Top'): put('new/hinge/' + k, new[k] ^ W.box((-60, xh), (-110, 40), (140, 190)), 'door' if swings(k) else 'fix')
rename = {'Electronics': 'Electronics'}; groups = [(hw.face, 'face'), (hw.serv, 'serv'), (hw.guid, 'guid'), (hw.armm, 'armm'), (hw.rod, 'rod')]
for k, m in hw.fix.items():
    if 'flash' in k or 'washer' in k: continue
    if k in ('Rear', 'Nape'): both('old/', k, m, 'fix'); continue
    one = k in ('Electronics', 'Nano with wires', 'fan switch')          # on the wearer's right only
    if not one: both('old/', k, m, 'fix')
    both('old/', k + '_R', mir(m), 'fix')
for G, g in groups:
    for k, m in G.items():
        both('old/', k, m, g)
        if k not in ('Jaw', 'Brow'): both('old/', k + '_R', mir(m), g)
deg = np.arange(0, 101.01, .5); pose = {g: [] for _, g in groups}; probe = mf.Manifold.tetrahedron(); S = hw.S
for d in deg:
    a, C, Dd = hw.R.pose(d); C0, B, D0 = [np.array(hw.A[q]) for q in 'CBD']; g = math.atan2(*(Dd - B)[::-1]) - math.atan2(*(D0 - B)[::-1]); q = hw.Q.servo_angle(S, d); t1, s1 = hw.Q.drive_tip(S, d), hw.Q.arm_tip(S, q); way = lambda t, s: math.atan2(*((hw.Ps + s) - (hw.Ap + t))[::-1])
    for n, M in (('face', hw.T2(a, C0, C - C0)), ('serv', hw.T2(math.radians(d), hw.Ap)), ('guid', hw.T2(g, B)), ('armm', hw.T2(S['SERVO_TURN'] * math.radians(q), hw.Ps)), ('rod', hw.T2(way(t1, s1) - way(hw.t0, hw.s0), hw.Ap + hw.t0, t1 - hw.t0))): pose[n].append(M)
# the head: 56 cm, the same model as in checks/head_test.py
F = HT.head(56); k = 200 / 208; G = np.meshgrid(*[HT.lo[i] + HT.H * np.arange(HT.N[i]) for i in range(3)], indexing='ij'); ell = lambda c, q: (np.sqrt(sum(((g - m) / n) ** 2 for g, m, n in zip(G, c, q))) - 1) * min(q); soft = lambda a, b, r: np.minimum(a, b) - np.maximum(r - np.abs(a - b), 0) ** 2 / (4 * r)          # softer nose and chin, for the picture only
f = soft(soft(gaussian_filter(F, 3.0), ell((0, 92, 6), (10, 21, 22)), 8), ell((0, 78, -70), (20, 14, 14)), 10); z = HT.lo[2] + HT.H * np.arange(HT.N[2]); f = np.maximum(f, (-175 - z)[None, None]); hV, hT = W.R.mesh_field(np.pad(f, 1, constant_values=4.).astype(np.float32), HT.lo - HT.H, HT.H); hd = mf.Manifold(mf.Mesh(hV.astype(np.float32), hT.astype(np.uint32))); print('head', hd.status(), hd.volume() / 1e6); both('', 'head', hd, 'head')
# strap of the old helmet: only drawn, never modelled
a0 = np.array(hw.fix['Strap_Anchor_Left'].bounding_box()); a0 = (a0[:3] + a0[3:]) / 2; print('strap anchor', a0)
# is the head's way in free?
def pts(names, move=None):
    v = np.concatenate([HT.skin([m]) for m in names]); return v if move is None else np.c_[v, np.ones(len(v))] @ np.array(move).T
sk = ('Rail', 'Mount', 'Pod', 'Tab', 'flash', 'washer', 'nut'); on = pts([m for k, m in new.items() if not swings(k) and not k.startswith(sk)]); dn = pts([W.swung(m, 115) for k, m in new.items() if swings(k)]); ds = pts([m for k, m in new.items() if swings(k)])
oo = pts([q for k, m in hw.fix.items() if not k.startswith(sk) for q in ([m, mir(m)] if k not in ('Rear', 'Nape') and k not in ('Electronics', 'Nano with wires', 'fan switch') else [mir(m)])]); face = pts([hw.face['Jaw'], hw.face['Brow']]); fo = np.c_[face, np.ones(len(face))] @ np.array(pose['face'][-1]).T
def room(P, f, z): i = np.rint((P - [0, f, z] - HT.lo) / HT.H).astype(int); ok = ((i >= 0) & (i < HT.N)).all(1); return min(30., float(F[tuple(i[ok].T)].min())) if ok.any() else 30.
print('new, door open, straight in from behind:', [(f, round(room(np.concatenate([on, dn]), f, 5), 1)) for f in range(-280, 0, 25)] + [(-5, round(room(np.concatenate([on, dn]), -5, 5), 1))])
print('old, face open, straight up:', [(z, round(room(np.concatenate([oo, fo]), -5, z), 1)) for z in range(-260, 6, 20)]); print('old shut in place', [(f, z, round(room(np.concatenate([oo, face]), f, z), 1)) for f in (-10, -5, 0) for z in (0, 5, 10)])
print('new shut, head sinking:', [(z, round(room(np.concatenate([on, ds]), -5, z), 1)) for z in range(6, -14, -1)])
way, a, b, at = HT.search(F, np.concatenate([oo, fo])); print('old, face open: in place %.1f, tightest %.1f at' % (a, b), at); print(way)
vol = lambda M: sum(m.volume() for m in M) / 1000; import common
o = {k: v for k, v in common.load_parts().items() if not k.startswith(('Pocket', 'Glasses_Guide_W', 'Servo_Tray'))}; print('old plastic cm3 %.0f' % sum(v[3] * common.man(v[0], v[1]).volume() / 1000 for v in o.values()), 'moving old', vol([hw.face['Jaw'], hw.face['Brow']]), 'door', vol([m for k, m in new.items() if swings(k)]))
pickle.dump(dict(A=A, deg=deg, pose=pose, axis=W.AX, latch=D, strap=a0, way=way), open(OUT, 'wb'), 4); print(len(A), 'pieces,', sum(len(a[1]) for a in A.values()), 'triangles')
