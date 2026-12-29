"""Stress in the small parts at a costume-size load (voxel finite elements, solid PLA), and what it takes to keep the back piece up.   python3 strength.py [stud|tray|bands|brackets|lock|knee|click]
Says nothing about protection."""
from look import *
import fem
from scipy.spatial import cKDTree
P = load(); LAY = {k: np.asarray(q[2], float) / np.linalg.norm(q[2]) for k, q in pickle.load(open(os.path.join(HERE, 'parts.pkl'), 'rb')).items() if q[2] is not None}          # the way each part is printed
A1, B1, A2, B2 = V.A1, V.B1, V.A2, V.B2; what = sys.argv[1:] or ['stud', 'tray', 'bands', 'brackets', 'lock', 'knee', 'click']; L = V.LINK
def run(n, m, h, fix, loads, layer, away=None):
    v, o = fem.voxels(m, h); p, x, s, c, it, ne = fem.solve(v, o, h, fix, loads); vm = fem.mises(s); la = fem.across(s, np.array(layer, float)); ok = ~fix(c) if away is None else ~(fix(c) | away(c)); a, b = np.percentile(vm[ok], 99.9), np.percentile(la[ok], 99.9)
    print('  %-66s %5.1f MPa along the layers, %4.1f across them, gives %.2f mm; breaks at about %.0f times this load' % (n, a, b, np.abs(x).max(), min(45 / a, 20 / max(b, 1e-6))), flush=True)
near = lambda q, r: (lambda p: np.hypot(p[:, 1] - q[0], p[:, 2] - q[1]) < r)
def skin(ks, b, gap=1.0): T = cKDTree(np.concatenate([tris((P[k] ^ W.box(*b)).refine_to_length(1.0))[0] for k in ks])); return lambda p: T.query(p)[0] < gap
loc = lambda p: ((p - V.LO) @ V.LU, (p - V.LO) @ V.LV, (p - V.LO) @ V.LW); u, v, w = V.LU, V.LV, V.LW; zone = ((60, 135), (-30, 60), (-90, 0))
print('Small parts at a costume-size load, solid PLA.  PLA gives way at about 45 MPa along the layers, 20 across them.  Says nothing about protection.', flush=True)
if 'stud' in what:
    fix = skin(('Tray_Left',), zone, .6); face = lambda p: (lambda a, b, c: (c > 1.2) & (c < 4.4) & (a < 2))(*loc(p))          # rear side of the wedge
    run('stud plate: back piece pulled back, 100 N on the two studs', P['Stud_Base_Left'], .7, fix, [(face, (0, -50, 0))], LAY['Stud_Base_Left'])
if 'tray' in what:
    fix = skin(('Side_Left', 'Jaw'), ((60, 135), (-60, 85), (-118, 70)), .8); seat = skin(('Stud_Base_Left',), zone, .8)
    for n, f in (('pulled back, 100 N on the two studs', (0, -50, 0)), ('pulled outwards, 100 N on the two studs', tuple(50 * w))): run('recess: ' + n, P['Tray_Left'], 1.2, fix, [(seat, f)], LAY['Tray_Left'])
if 'bands' in what:
    for n, k, a, b, r in (('middle band', 'Band_Left', A1, B1, L['MID_EYE']), ('side band', 'Side_Band_Left', A2, B2, L['EYE'])): run(n + ' pushed sideways, 10 N at its end', P[k], .7, near(a, r - 1), [(near(b, 2.6), (10, 0, 0))], LAY[k], lambda c, a=a, b=b, r=r: near(a, r)(c) | near(b, 3.2)(c))
if 'brackets' in what:
    U1, U2 = [(b - a) / np.hypot(*(b - a)) for a, b in ((A1, B1), (A2, B2))]; F = 50; xa, xb = L['MID']; off = lambda q: (lambda c: near(q, 2.8)(c))
    run('bracket in the crown, 50 N along each middle band', P['Crown_Bracket'], .9, skin(('Crown_Left', 'Crown_Right'), ((-46, 46), (-66, -26), (130, 190)), .8), [(near(A1, 2.5), (0, *(U1 * 2 * F)))], LAY['Crown_Bracket'], off(A1))
    run('bracket in the back piece, 50 N along each middle band', P['Back_Bracket'], .9, skin(('Rear_Shell',), ((-60, 60), (-140, -50), (60, 190)), .8), [(near(B1, 2.5), (0, *(-U1 * 2 * F)))], LAY['Back_Bracket'], off(B1))
    run('bracket at the side, 50 N along the side band', P['Side_Bracket_Left'], .9, skin(('Side_Left',), ((60, 140), (-64, -8), (58, 114)), .8), [(near(A2, 2.5), (0, *(U2 * F)))], LAY['Side_Bracket_Left'], off(A2))
if 'lock' in what:
    hook = lambda p: (lambda a, b, c: (abs(a) < 5.2) & (b < V.LOCK['HOOK'] + 2.2) & (c > 6.6))(*loc(p)); ends = lambda p: (lambda a, b, c: abs(a) > 7.6)(*loc(p)); run('red slide: strip pulled out, 50 N on its hook', P['Lock_Slide_Left'], .5, ends, [(hook, tuple(50 * w))], LAY['Lock_Slide_Left'])
    run('lock cover, 50 N pushed onto it by the slide', P['Lock_Cover_Left'], .8, skin(('Lock_Body_Left',), zone, .6), [(lambda p: (lambda a, b, c: (c > 3.9) & (abs(a) < 8.7) & (b > 2))(*loc(p)), tuple(-50 * w))], LAY['Lock_Cover_Left'])
if 'knee' in what:
    ax = lambda p: (lambda q: np.linalg.norm(q - np.outer(q @ V.KA, V.KA), axis=1) < 1.95)(p - V.HA); z = ((60, 135), (-120, 5), (-70, 70))
    run('hinge, strip side, 50 N on its axle', P['Knee_Strip_Left'], .7, skin(('Strip_Left',), z, .7), [(ax, tuple(-50 * V.KS))], LAY['Knee_Strip_Left']); run('hinge, back side, 50 N on its axle', P['Knee_Rear_Left'], .9, skin(('Rear_Shell',), z, .8), [(ax, tuple(50 * V.KS))], LAY['Knee_Rear_Left'])
    run('hinge, back side, 50 N along the side band', P['Knee_Rear_Left'], .9, skin(('Rear_Shell',), z, .8), [(near(B2, 2.5), (0, *(-(B2 - A2) / np.hypot(*(B2 - A2)) * 50)))], LAY['Knee_Rear_Left'], near(B2, 2.8))
    # strip pulled out too far: 10 N at the red tab; the flange of the hinge leans against the edge of the back piece from inside, the axle holds against it
    stop = 17.5; arm_ = float((V.LO + V.LV * 25 - V.HA) @ V.KS); T_ = P['Rear_Shell'] ^ V.knee_box((-40, 14), (-62, 62), (-30, 15)); edge = V.flared(T_ ^ V.knee_box((4, 12), (-25, 28), (-6, 9)), -stop); q = cKDTree(tris(edge.refine_to_length(.6))[0]); touch = lambda p: q.query(p)[0] < .45; F_ = 10 * arm_ / 7.6
    run('hinge, strip side: 10 N too far outwards at the red tab', P['Knee_Strip_Left'], .6, skin(('Strip_Left',), z, .6), [(touch, tuple(-F_ * V.KN)), (ax, tuple((F_ - 10) * V.KN))], LAY['Knee_Strip_Left'])
    sah = lambda p: ((p - V.HA) @ V.KS, (p - V.HA) @ V.KA, (p - V.HA) @ V.KN); lip = lambda p: (lambda a, b, c: (a > V.LN + 1.6) & (abs(b - 1.5) < 26) & (c < (V.KNEE['DEEP'] - 1.6)))(*sah(p)); far = lambda p: (lambda a, b, c: (a < -34) | (abs(b) > 56))(*sah(p)); ax_ = lambda p: ax(p) & (np.abs(sah(p)[1]) < 24)
    run('edge of the back piece: the same pull', T_ + (P['Knee_Rear_Left'] ^ V.knee_box((-40, 14), (-62, 62), (-30, 15))), .8, far, [(lip, tuple(F_ * V.KN)), (ax_, tuple(-(F_ - 10) * V.KN))], LAY['Rear_Shell'])
if 'click' in what:
    M = load(soft=True, metal=True); D = {k: m for k, m in M.items() if V.group(k) in ('rear', 'strip')}; rho = lambda k: 7.85e-6 if k.startswith('Metal') else .06e-6 if k.startswith(('Soft_Rear_Pad', 'Soft_Nape', 'Soft_Strip_Pad')) else 1.2e-6 if k.startswith('Soft') else 1.24e-6
    def cg(m): v_, t = tris(m); a = v_[t]; q = np.einsum('ij,ij->i', a[:, 0], np.cross(a[:, 1], a[:, 2])) / 6; return (a.sum(1) / 4 * q[:, None]).sum(0) / q.sum()
    kg = {k: m.volume() * rho(k) for k, m in D.items()}; W_ = sum(kg.values()); c = (sum(kg[k] * cg(m) for k, m in D.items()) / W_)[1:]
    h = lambda a: (lambda p, q, d: q[1] - np.sin(np.radians(d)) * (c[0] - p[0]) + np.cos(np.radians(d)) * (c[1] - p[1]))(*V.motion(a)['rear']); arm = lambda a: V.motion(a)['side'][2]
    T = {a: W_ * 9.81 * (h(a + .3) - h(a - .3)) / np.radians(arm(a + .3) - arm(a - .3)) for a in (1, 5, 10, 15, 20, 25, 30, 32.7)}
    print('back piece with strips, screws and foam: %.0f g if printed solid; its weight against the side bands on the way up, both sides together (N mm; minus: it falls open by itself):' % (W_ * 1000), {a: round(float(x)) for a, x in T.items()})
    C2 = V.bands2(); x0, x1 = L['SIDE']; n0 = C2['v']; uu = np.array([np.cos(np.radians(L['PSI'])), np.sin(np.radians(L['PSI']))]); nose_ = A2 + uu * (L['DISC'] + 1.5 - L['NOTCH']); root = lambda p: ((p[:, 1:] - C2['root']) @ n0 > -.5); nose = near(nose_, 1.3)
    m = P['Side_Bracket_Left'] ^ V.Q.slab(C2['finger'].offset(.2, V.RND, 2, 16) + C2['foot'], x0 + .2, x1 - .25); v_, o = fem.voxels(m, .4); p, x, s, cc, it, ne = fem.solve(v_, o, .4, root, [(nose, (0, *uu))]); k = 1 / np.abs(x[nose(p)][:, 1:] @ uu).mean(); vm = np.percentile(fem.mises(s)[~root(cc)], 99.5); n = L['NOTCH']
    F = k * n; hold = 2 * F * L['DISC'] * (1 + .25) / (1 - .25); print('click finger: %.1f N per mm; pushed out %.2f mm it presses with %.1f N, stress %.0f MPa' % (k, n, F, vm * F)); print('  up: it holds about %.0f N mm on both sides together (notch flank 45 degrees, friction 0.25); needed %.0f' % (hold, T[32.7])); lever = np.hypot(*(B2 - A2)); print('  pushing it past the click takes about %.0f N at the back piece' % ((hold + T[32.7]) / lever))
