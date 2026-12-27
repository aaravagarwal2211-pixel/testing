"""Forces in the shut door and stress in its small parts (voxel finite elements, solid PLA).   python3 strength.py [forces|hinge|lock]
A costume-size load.  Says nothing about protection."""
from look import *
import fem, time
P = load(); d = dict(W.DOOR, **V.LOCK); A1, B1, A2, B2 = V.A1, V.B1, V.A2, V.B2; u1, u2 = [(b - a) / np.hypot(*(b - a)) for a, b in ((A1, B1), (A2, B2))]; Lk = np.array([d['WINDOW'][1], V.LOCK['Z']])
def forces(at, push):
    """rear link, front link (both + = pull on the door), locks together (+ = teeth hold the door in), for a push on the door in the (F, z) plane"""
    X = lambda p, f: p[0] * f[1] - p[1] * f[0]; M = np.array([[-u1[0], -u2[0], 1], [-u1[1], -u2[1], 0], [X(B1, -u1), X(B2, -u2), X(Lk, (1, 0))]]); return np.linalg.solve(M, -np.array([*push, X(at, push)]))
CASES = {'pulled back at the nape shelf': ((-90, -25), (-100, 0)), 'pushed back in the middle of the door': ((-110, 50), (-100, 0)), 'lifted by the lower edge': ((-85, -35), (0, 100)), 'shelf pressed down by the skull': ((-85, -20), (0, -100))}
FR = {k: forces(np.array(p, float), np.array(f, float)) for k, (p, f) in CASES.items()}; worst = np.abs(np.array(list(FR.values()))).max(0); what = sys.argv[1:] or ['forces', 'hinge', 'lock']; rows = []
if 'forces' in what:
    print('100 N (10 kg) on the shut door:                rear link   front pair   both locks')
    for k, v in FR.items(): print('  %-44s %6.0f N   %6.0f N   %6.0f N' % (k, *v))
    D = [m for k, m in P.items() if V.group(k) == 'door']; vol = sum(m.volume() for m in D)
    def cg(m): v, t = tris(m); a = v[t]; w = np.einsum('ij,ij->i', a[:, 0], np.cross(a[:, 1], a[:, 2])) / 6; return (a.sum(1) / 4 * w[:, None]).sum(0) / w.sum()
    c = (sum(m.volume() * cg(m) for m in D) / vol)[1:]; kg = vol * 1.24e-6; h = lambda a: (lambda m: (-(c[0] - m[0][0]) * -np.sin(np.radians(a)) * 1 + (c[1] - m[0][1]) * np.cos(np.radians(a))) + m[1][1])(V.motion(a)['door']); T = {a: kg * 9.81 * (h(a + .5) - h(a - .5)) / np.radians(1) / 1000 for a in (2, 20, 45, 70, 83)}
    print('door %.0f g if solid.  Its weight pulls it shut with (Nm):' % (kg * 1000), {a: round(float(t), 2) for a, t in T.items()}); print('  so the two adjustable joints must hold about %.2f Nm by friction: nuts done up to about %.0f N (friction 0.2, washer radius 3 mm, 2 screws, 2 faces each)' % (max(T.values()), max(T.values()) / (.2 * .003 * 4)))
def run(n, m, h, fix, loads, layer, away=None):
    t = time.time(); v, o = fem.voxels(m, h); p, x, s, c, it, ne = fem.solve(v, o, h, fix, loads); vm = fem.mises(s); la = fem.across(s, np.array(layer, float)); ok = ~fix(c) if away is None else ~(fix(c) | away(c)); print('  %-46s %5.1f MPa along the layers, %4.1f across them, moves %.2f mm' % (n, np.percentile(vm[ok], 99.9), np.percentile(la[ok], 99.9), np.abs(x).max()), flush=True); return np.percentile(vm[ok], 99.9)
near = lambda q, r: (lambda p: np.hypot(p[:, 1] - q[0], p[:, 2] - q[1]) < r); X = (1, 0, 0); V3 = lambda u, f: np.array([0, *(u * f)])
if 'hinge' in what:
    print('stress at the highest of these loads (PLA gives way at about 45 MPa along, 20 across the layers):'); F1, F2 = worst[0], worst[1]
    run('rear link, %.0f N' % F1, P['Link_Rear'], .6, near(A1, 2.2), [(near(B1, 2.2), V3(u1, F1))], X, lambda c: near(A1, 2.6)(c) | near(B1, 2.6)(c)); run('front link, one of the pair, %.0f N' % (F2 / 2), P['Link_Front_Left'], .5, near(A2, 2.2), [(near(B2, 2.2), V3(u2, F2 / 2))], X, lambda c: near(A2, 2.8)(c) | near(B2, 2.8)(c))
    skin = lambda ks: (lambda t: (lambda p: t.query(p)[0] < 1.0))(__import__('scipy.spatial').spatial.cKDTree(np.concatenate([tris((P[k] ^ W.box((-40, 40), (-125, 60), (125, 190))).refine_to_length(1.0))[0] for k in ks])))
    run('front bracket, screwed to the crown', P['Hinge_Front'], .9, skin(('Crown_Left', 'Crown_Right')), [(near(A1, 2.4), V3(u1, -F1)), (near(A2, 2.4), V3(u2, -F2))], X, lambda c: near(A1, 2.8)(c) | near(A2, 2.8)(c)); run('door bracket, glued to the door', P['Hinge_Door'], .9, skin(('Door_Top', 'Door_Back')), [(near(B1, 2.4), V3(u1, F1)), (near(B2, 2.4), V3(u2, F2))], X, lambda c: near(B1, 2.8)(c) | near(B2, 2.8)(c))
if 'lock' in what:
    F = worst[2] / 2; print('one lock carries %.0f N; worst case one tooth takes all of it:' % F); z = d['TEETH'][0]; pf, px = d['PIVOT']; w0, w1 = d['WINDOW']; tx = d['TONGUE_X']; ax = lambda p: np.hypot(p[:, 1] - pf, p[:, 0] - px) < 2.2; Z = (0, 0, 1); one = lambda p: abs(p[:, 2] - z) < 4.3
    face = lambda p: one(p) & (p[:, 0] > tx) & (p[:, 1] > w1 - 1.3); wall = lambda p: (p[:, 0] < tx - 5.2) & (p[:, 1] < w0 + 2)
    run('lever and tooth', P['Latch_Lever'], .7, ax, [(face, (0, -F, 0))], Z, lambda c: np.hypot(c[:, 1] - pf, c[:, 0] - px) < 3); bar = lambda p: one(p) & (p[:, 1] > w1 - .1) & (p[:, 1] < w1 + .8)
    run('striker tongue', P['Striker_Left'], .7, lambda p: p[:, 1] < -42, [(bar, (0, F, 0))], Z)
    run('frame, glued to the side wall', P['Latch_Frame_Left'], .9, (lambda t: (lambda p: t.query(p)[0] < 1.0))(__import__('scipy.spatial').spatial.cKDTree(tris((P['Side_Left'] ^ W.box((90, 135), (-40, 12), (20, 100))).refine_to_length(1.0))[0])), [(ax, (0, -F, 0))], X, lambda c: np.hypot(c[:, 1] - pf, c[:, 0] - px) < 3)
