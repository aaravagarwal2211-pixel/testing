"""Stress in the small parts at a costume-size load (voxel finite elements, solid PLA), and what it takes to keep the back piece up.   python3 strength.py [stud|arms|lock|click]
Says nothing about protection."""
from look import *
import fem
from scipy.spatial import cKDTree
P = load(); A1, B1, A2, B2 = V.A1, V.B1, V.A2, V.B2; what = sys.argv[1:] or ['stud', 'arms', 'lock', 'click']; p0 = np.array(V.LOCK['P']); t = np.radians(V.LOCK['TILT']); w = np.array([np.cos(t), -np.sin(t), 0]); u = np.array([np.sin(t), np.cos(t), 0])
def run(n, m, h, fix, loads, layer, away=None):
    v, o = fem.voxels(m, h); p, x, s, c, it, ne = fem.solve(v, o, h, fix, loads); vm = fem.mises(s); la = fem.across(s, np.array(layer, float)); ok = ~fix(c) if away is None else ~(fix(c) | away(c)); print('  %-58s %5.1f MPa along the layers, %4.1f across them, moves %.2f mm' % (n, np.percentile(vm[ok], 99.9), np.percentile(la[ok], 99.9), np.abs(x).max()), flush=True)
near = lambda q, r: (lambda p: np.hypot(p[:, 1] - q[0], p[:, 2] - q[1]) < r)
def skin(ks, b): T = cKDTree(np.concatenate([tris((P[k] ^ W.box(*b)).refine_to_length(1.0))[0] for k in ks])); return lambda p: T.query(p)[0] < 1.0
loc = lambda p: ((p - p0) @ u, p[:, 2] - p0[2], (p - p0) @ w)
if what[0] != 'click': print('PLA gives way at about 45 MPa along the layers, 20 across them') if 'stud' in what else None
if 'stud' in what:
    fix = skin(('Side_Left', 'Jaw'), ((60, 135), (8, 45), (-50, 5))); neck = lambda p: (lambda a, b, c: (np.hypot(a, b) < 4.6) & (c > 1) & (c < 8))(*loc(p))
    for n, f in (('back piece pulled back, 100 N on the two studs', (0, -50, 0)), ('back piece lifted, 100 N on the two studs', (0, 0, 50)), ('strip pulled outwards, 50 N on one stud', tuple(50 * w))): run(n, P['Stud_Arm_Left'], .8, fix, [(neck, f)], (0, 0, 1))
if 'arms' in what:
    U1, U2 = [(b - a) / np.hypot(*(b - a)) for a, b in ((A1, B1), (A2, B2))]; F = 50
    for n, k, a, b in (('upper arm pushed sideways, 10 N at its end', 'Arm_Upper_Left', A1, B1), ('lower arm pushed sideways, 10 N at its end', 'Arm_Lower_Left', A2, B2)): run(n, P[k], .6, near(a, 2.2), [(near(b, 2.2), (10, 0, 0))], (1, 0, 0), lambda c, a=a, b=b: near(a, 2.8)(c) | near(b, 2.8)(c))
    run('front bracket, 50 N along each arm', P['Arm_Base_Left'], .9, skin(('Side_Left',), ((60, 135), (-55, 0), (40, 100))), [(near(A1, 2.4), (0, *(U1 * F))), (near(A2, 2.4), (0, *(U2 * F)))], (1, 0, 0), lambda c: near(A1, 2.8)(c) | near(A2, 2.8)(c))
    run('rear bracket, 50 N along each arm', P['Knee_Rear_Left'], .9, skin(('Door_Back',), ((60, 135), (-90, -40), (-10, 70))), [(near(B1, 2.4), (0, *(-U1 * F))), (near(B2, 2.4), (0, *(-U2 * F)))], (0, 0, 1), lambda c: near(B1, 2.8)(c) | near(B2, 2.8)(c))
if 'lock' in what:
    lip = lambda p: (lambda a, b, c: (np.hypot(a, b) < 6.3) & (c > 7.2))(*loc(p)); side_ = lambda p: (lambda a, b, c: abs(a) > 8.0)(*loc(p)); run('red slide, 50 N on its lip', P['Lock_Slide_Left'], .5, side_, [(lip, tuple(50 * w))], w)
    K0, K1 = np.array(V.KNEE['P0']), np.array(V.KNEE['P1']); ax = W.Q.unit(K1 - K0); pin = lambda p: (lambda q: np.linalg.norm(q - np.outer(q @ ax, ax), axis=1) < 1.9)(p - K0)
    run('knee, strip side, 50 N on the hinge screws', P['Knee_Strip_Left'], .7, skin(('Strip_Left',), ((60, 135), (-55, -25), (0, 60))), [(pin, (0, -50, 0))], (0, 0, 1)); run('knee, rear side, 50 N on the hinge screws', P['Knee_Rear_Left'], .9, skin(('Door_Back',), ((60, 135), (-90, -40), (-10, 70))), [(pin, (0, 50, 0))], (0, 0, 1))
if 'click' in what:
    D = {k: m for k, m in P.items() if V.group(k) in ('rear', 'strip')}
    def cg(m): v, t = tris(m); a = v[t]; w = np.einsum('ij,ij->i', a[:, 0], np.cross(a[:, 1], a[:, 2])) / 6; return (a.sum(1) / 4 * w[:, None]).sum(0) / w.sum()
    vol = sum(m.volume() for m in D.values()); c = (sum(m.volume() * cg(m) for m in D.values()) / vol)[1:]; kg = vol * 1.24e-6 + .03; h = lambda a: (lambda p, q, d: q[1] - np.sin(np.radians(d)) * (c[0] - p[0]) + np.cos(np.radians(d)) * (c[1] - p[1]))(*V.motion(a)['rear']); arm = lambda a: V.motion(a)['upper'][2]
    T = {a: kg * 9.81 * (h(a + .3) - h(a - .3)) / np.radians(arm(a + .3) - arm(a - .3)) for a in (1, 5, 10, 16, 22, 27, 31.7)}; print('back piece with strips, screws and springs: %.0f g if solid.  Weight turning the arms back down, both sides together (N mm):' % (kg * 1000), {a: round(float(x)) for a, x in T.items()})
    d = V.ARM; uu, vv, q = V.FU, V.FV, V.NOSE; root = lambda p: ((p[:, 1:] - q) @ vv > d['FINGER'][0]); nose = lambda p: np.hypot(p[:, 1] - q[0], p[:, 2] - q[1]) < 1.2
    m = P['Arm_Base_Left'] ^ W.box((83, 90.2), (-60, 10), (60, 100)); v, o = fem.voxels(m, .45); p, x, s, cc, it, ne = fem.solve(v, o, .45, root, [(nose, (0, *(uu * 1.0)))]); k = 1 / np.abs((x[nose(p)][:, 1:] @ uu)).mean(); vm = np.percentile(fem.mises(s)[~root(cc)], 99.5); n = d['NOTCH']; print('click finger: %.1f N per mm; pushed out %.2f mm it presses with %.1f N, stress %.0f MPa' % (k, n, k * n, vm * k * n)); r = d['DISC']; print('  holds about %.0f N mm on both sides together (notch flank 45 degrees, friction 0.25), needed %.0f' % (2 * k * n * r * (1 + .25) / (1 - .25), T[31.7]))
