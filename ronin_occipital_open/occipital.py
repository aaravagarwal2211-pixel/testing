#!/usr/bin/env python3
"""Ronin helmet that opens at the back of the head.   python3 occipital.py     (about a minute, writes print_parts/)

Works like the ROOF Djagger: the front shell with the whole crown never moves.  Only a small rear shell and two side strips do.  Pull the two red tabs,
the strips come off their studs and swing out on their knee hinges, and the whole back piece goes back, up and over the crown on four short arms.
Pull it down and press the strips in to close.  No servos, no strap.
Shell and face come from base/base_parts.npz.  Chin cradle, nape shelf and face spacer come from ../ronin_rear_open/rear_open.py.
Axes: x = wearer's left, F = forward from the ear canal, z = up.  Millimetres.
PROTOTYPE OF A MECHANISM.  NOT protective headgear.  Outer surface: "Devtac Ronin Respirator Helmet" by Just/SDA, CC-BY-4.0, changed."""
import json, math, os, pickle, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'ronin_rear_open'))
import numpy as np, manifold3d as mf
import rear_open as W
R, Q, S = W.R, W.Q, W.S; Xp = W.Xp; add, box, both, side = W.add, W.box, W.both, W.side
FC, FD = -51.0, -51.5; W.FC, W.FD = FC, FD; S['REAR_CUT'] = FC          # seam between crown and rear shell
CORNER = np.array([-51.0, 72.0]); SLOPE = np.array([87.0, 59.0]) / math.hypot(87, 59)          # slanted seam above the strips: passes CORNER, SLOPE points to the front shell

ARM = dict(
    A1=(-35.1, 71.1), B1=(-64.5, 19.6),         # upper arm: joint in the front shell, joint in the rear shell (F, z), shut
    A2=(-30.9, 55.9), B2=(-58.1, -2.4),         # lower arm
    OPEN=32.0,                                  # how far the rear shell tips forward when it is up
    HALF=5.0, X=(84.0, 90.0), PAD=90.4, BORE=1.65, NUT=93.2,          # arms: half width, layer; where the posts begin; M3 screw; where its nut sits
    DISC=9.0, NOTCH=0.55, PSI=76.0, FINGER=(13.0, 2.4))          # click stop: radius of the upper arm's tail, depth of the notch, where the finger touches, its length and thickness
KNEE = dict(P0=(99.6, -51.25, 0.0), P1=(102.3, -51.25, 60.0), RAD=3.9, REAR=((0.0, 10.0), (44.0, 54.0)), STRIP=(10.4, 43.6), FLARE=20.0)          # upright hinge between rear shell and strip
LOCK = dict(P=(97.8, -11.0, -30.5), TILT=13.0,   # foot of the stud; the stud points out and a little back, along the strip's path
    NECK=4.0, HEAD=6.2, HOLE=6.7, SLOT=4.25, TRAVEL=4.6)          # mushroom stud; keyhole in the red slide
REAR = ('Door_', 'Knee_Rear', 'Nape_Shelf'); STRIP = ('Strip', 'Knee_Strip', 'Lock_'); ARMS = ('Arm_Upper', 'Arm_Lower')

# ============================================================================================ how it moves
A1, A2, B1, B2 = [np.array(ARM[k], float) for k in ('A1', 'A2', 'B1', 'B2')]
def joints(deg, sg):
    l1, l2 = np.hypot(*(B1 - A1)), np.hypot(*(B2 - A2)); d = B2 - B1; t = math.radians(deg); c, s = math.cos(t), math.sin(t); v = np.array([c * d[0] + s * d[1], c * d[1] - s * d[0]]); e = A2 - v - A1; D = np.hypot(*e); q = (D * D + l1 * l1 - l2 * l2) / (2 * D)
    b = A1 + e * q / D + np.array([-e[1], e[0]]) / D * math.sqrt(max(l1 * l1 - q * q, 0)) * sg; return b, b + v
PSI = math.radians(ARM['PSI']); FU = np.array([math.cos(PSI), math.sin(PSI)]); FV = np.array([FU[1], -FU[0]]); NOSE = A1 + FU * (ARM['DISC'] + 1.5 - ARM['NOTCH'])          # tip of the springy finger, at rest
SG = min((1, -1), key=lambda g: np.hypot(*(joints(0, g)[0] - B1)))
def motion(deg):
    """(pivot, where it is now, angle turned towards the front) of rear shell and arms, when the rear shell has tipped by deg"""
    b1, b2 = joints(deg, SG); w = lambda a, b: (math.degrees(math.atan2(a[1], a[0]) - math.atan2(b[1], b[0])) + 180) % 360 - 180
    return dict(rear=(B1, b1, deg), upper=(A1, A1, w(B1 - A1, b1 - A1)), lower=(A2, A2, w(B2 - A2, b2 - A2)))
def turn(m, p, q, a): return m.translate([0, -float(p[0]), -float(p[1])]).rotate([-float(a), 0, 0]).translate([0, float(q[0]), float(q[1])])
def move(m, k, deg): return turn(m, *motion(deg)[k])
def flared(m, deg, right=False):
    """strip swung out about its knee hinge"""
    if right: return both(flared(both(m), deg))
    p, q = np.array(KNEE['P0']), np.array(KNEE['P1']); G = Q.frame(Q.unit(q - p)); return Q.turned(Q.turned(m.translate((-p).tolist()), G).rotate([0, 0, -float(deg)]), G.T).translate(p.tolist())
def group(k): return 'rear' if k.startswith(REAR) else 'strip' if k.startswith(STRIP) else 'upper' if k.startswith('Arm_Upper') else 'lower' if k.startswith('Arm_Lower') else None
def placed(k, m, deg=0.0, flare=0.0, pull=0.0):
    """part k with the red tabs pulled, the strips swung out and the back piece tipped by deg"""
    g = group(k); r = k.endswith('_Right')
    if g is None: return m
    if g == 'strip':
        if pull and 'Slide' in k: m = m.translate([0, 0, -pull])
        if flare: m = flared(m, flare, r)
        g = 'rear'
    return move(m, g, deg) if deg else m

# ============================================================================================ building
def base():
    f = np.load(os.path.join(HERE, 'base', 'base_parts.npz')); out = {}
    for k in sorted({q.split('|')[0] for q in f.files}):
        t = f[k + '|t'].astype(np.int64); i = f[k + '|m']; v = f[k + '|v'].astype(np.float64) * 0.004 + i[:3]; t = np.stack([t[:, 0], t[:, 0] + t[:, 1], t[:, 0] + t[:, 2]], 1); out[k] = [mf.Manifold(mf.Mesh(v.astype(np.float32), t.astype(np.uint32))), i[3:6], int(i[6])]
    return out
biggest = lambda m: max(m.decompose(), key=lambda q: q.volume())
circ = lambda p, r, n=64: Q.circle(tuple(map(float, p)), r, n)
rod = lambda p, r, a, b, n=48: Q.slab(circ(p, r, n), a, b)          # round bar along x at (F, z)
hexa = lambda p, a, b, af=5.8: Q.slab(mf.CrossSection.circle(af / math.sqrt(3), 6).translate(tuple(map(float, p))), a, b)
above = lambda g: lambda m: m.trim_by_plane([0, *SLOPE.tolist()], float(SLOPE @ CORNER) + g); below = lambda g: lambda m: m.trim_by_plane([0, *(-SLOPE).tolist()], -float(SLOPE @ CORNER) + g)
def outside(skin, a=0.12, far=30.0): return add([skin.translate([float(q), 0, 0]) for q in (-a, 0, *np.arange(1.5, far, 1.5))] + [skin.translate(t) for t in ((0, a, 0), (0, -a, 0), (0, 0, a), (0, 0, -a))])          # the skin and everything beyond it
def under(m, skin, t): return m ^ add([skin.translate([-float(q), 0, 0]) for q in np.arange(0, t, 1.4)])          # only what lies behind the skin
def leaf(zone, skin, t): return zone ^ add([skin.translate([-float(q), 0, 0]) for q in np.linspace(0.12, t, 5)])
def hit(skin, f, z, x0=60.0):
    """outside surface of the skin at (F, z), and its normal"""
    X = lambda a, b: (skin ^ box((x0, 140), (a - .05, a + .05), (b - .05, b + .05))).bounding_box()[3]; return np.array([X(f, z), f, z]), Q.unit([1.0, -(X(f + 2, z) - X(f - 2, z)) / 4, -(X(f, z + 2) - X(f, z - 2)) / 4])
def screws(skin, pts, deep=5.2):
    """M3 countersunk from outside, square to the skin, nut on the inside"""
    t = []
    for f, z in pts: p, n = hit(skin, f, z); t += [Q.countersunk(p, n, depth=20), mf.Manifold.cylinder(12, 5.8 / math.sqrt(3), 5.8 / math.sqrt(3), 6).transform(np.column_stack([Q.frame(-n).T, p - n * deep]))]
    return add(t)
def pair(O, k, m, up, up_r=None): O[k + '_Left'] = [m, np.array(up, float), 1]; O[k + '_Right'] = [both(m), np.array(up, float) * [-1, 1, 1], 1]

def arms(O):
    d = ARM; h = d['HALF']; x0, x1 = d['X']; pad = d['PAD']; rear, front = [add([O[k][0] for k in ks]) for ks in (('Door_Back_L', 'Door_Nape_L'), ('Side_Left',))]
    screw = lambda p: rod(p, d['BORE'], 60, 97.2) + hexa(p, d['NUT'], 130)
    # arms, with a round tail on the upper one: a springy finger drops into its notch when the back piece is up
    end = motion(d['OPEN']); steps = np.linspace(0, d['OPEN'], 25); csk = lambda p: rod(p, d['BORE'] + .05, 60, 97) + Q.cylinder((x0, *p), -Xp, -1.7, .01, 1.7, 3.3)
    two = lambda g, k, a: (lambda p, q, w: g.translate((-p).tolist()).rotate(-w).translate(q.tolist()))(*motion(a)[k]); back = lambda g, k, a: (lambda p, q, w: g.translate((-q).tolist()).rotate(w).translate(p.tolist()))(*motion(a)[k])
    U, L = Q.bar(A1, B1, h), Q.bar(A2, B2, h); disc = circ(A1, d['DISC'], 128)
    tail = disc - mf.CrossSection.batch_boolean([back(two(L.offset(.8, W.RND, 2, 32), 'lower', a), 'upper', a) for a in steps], mf.OpType.Add)
    tail = max((tail + circ(A1, h)).decompose(), key=lambda q: q.area()); turnd = end['upper'][2]
    # the finger's nose rests in the notch; on the way it is pushed out by the round tail.  Shut, it rests in a second, deeper hollow, so that it never stays bent
    u, v, nose = FU, FV, NOSE; fl, ft = d['FINGER']; notch = back(circ(nose, 1.7), 'upper', d['OPEN']) + circ(nose, 1.9)
    O['Arm_Upper_Left'] = [Q.slab(U + tail - notch, x0, x1) - csk(A1) - csk(B1), Xp, 1]; O['Arm_Lower_Left'] = [Q.slab(L, x0, x1) - csk(A2) - csk(B2), Xp, 1]
    for k in ('Arm_Upper', 'Arm_Lower'): O[k + '_Right'] = [both(O[k + '_Left'][0]), -Xp, 1]
    sweep = lambda k: Q.slab(mf.CrossSection.batch_boolean([(back(two(g, a, t), k, t) if k else two(g, a, t)).offset(.6, W.RND, 2, 24) for g, a in ((U + tail, 'upper'), (L, 'lower')) for t in steps], mf.OpType.Add), x0 - 3, pad - .05)          # where the arms go, seen from the front or the rear shell
    finger = circ(nose, 1.5) + mf.CrossSection([[tuple(nose + u * a + v * b) for a, b in ((0, -1.5), (0, 0), (1.0, 2.5), (1.0, fl), (1.0 + ft, fl), (1.0 + ft, -.5), (1.4, -1.5))]], mf.FillRule.NonZero)
    root = nose + u * (1.0 + ft / 2) + v * (fl + 2.4); foot = Q.bar(root, root + v * 4, 3.4); out = outside(front)
    zone = above(3.0)(box((60, 135), (-47, -8), (44, 96))); body = add([rod(A1, 6.4, pad, 130), rod(A2, 6.4, pad, 130), Q.slab(Q.bar(A1, A2, 5.0), pad + 1.0, 130), Q.slab(foot, x0 + .3, 130), leaf(zone, front, 4.0), Q.slab(Q.bar(A1, root + v * 2, 3.0), 96, 130)]) + Q.slab(finger, x0 + .3, x1 - .3)
    m = biggest(above(2.0)(body) - out - screw(A1) - screw(A2) - (sweep(None) - Q.slab(finger, 60, 100))); pair(O, 'Arm_Base', m, -Xp)
    rear0, strip0 = rear, O['Strip_Left'][0]; swing = lambda m, g=.4, x=8, top=KNEE['FLARE']: add([flared(outside(m, g, x), -q) for q in (0.5, 1, 2, 3, 4.5, 6, 8, 10, 13, 16, top)]); P0, P1 = np.array(KNEE['P0']), np.array(KNEE['P1']); ax = Q.unit(P1 - P0); zoneL = box((60, 140), (-80, 30), (-75, 75)); r = KNEE['RAD']
    pocket = lambda a, b: Q.cylinder(P0, ax, max(a, -.5), min(b, KNEE['REAR'][1][1] + .5), r + .45) + Q.cylinder(P0, ax, a, b, 3.4); O['Strip_Left'][0] = biggest(O['Strip_Left'][0] - swing(rear ^ zoneL, .4, 4) - swing(O['Jaw'][0] ^ zoneL, .4, 4) - pocket(-1, KNEE['REAR'][1][1] + 6)); O['Strip_Right'][0] = both(O['Strip_Left'][0])
    room = pocket(-20, 90); pk = pocket(-7, KNEE['REAR'][1][1] + 6); rear = rear - pk; O['Door_Back'][0] = O['Door_Back'][0] - pk - both(pk)
    # rear bracket: posts of the arms and two knuckles of the knee hinge, screwed through the rear shell
    at = lambda z: P0 + ax * (z / ax[2]); kn = lambda a, b, rr=r: Q.cylinder(P0, ax, a, b, rr); strip = O['Strip_Left'][0]
    web = lambda a, b, f0, f1: add([mf.Manifold.batch_hull([kn(a, b, 3.0), box((at(z)[0] - 2, at(z)[0] + 2.5), (f0, f1), (a, b))]) for z in ((a + b) / 2,)])
    zone = box((60, 130), (-79, FD - 1.5), (-7.6, 66)); body = add([rod(B1, 6.2, pad, 130), rod(B2, 6.2, pad, 130), Q.slab(Q.bar(B1, B2, 4.6), pad + 1.5, 130), leaf(zone, rear, 5.0)] + [kn(a, b) + web(a, b, -60, -54.5) for a, b in KNEE['REAR']])
    pts = [(-70.5, 40), (-58.5, 58)]; tr = screws(rear, pts); free = kn(*[q + e for q, e in zip(KNEE['STRIP'], (-.4, .4))], r + .5); a, b = KNEE['REAR'][0][0], KNEE['REAR'][1][1]; pin = kn(-20, 80, 1.65); heads = kn(-20, a, 3.3) + kn(b, 80, 3.3)
    m = biggest(body - (outside(rear0) - room) - outside(rear) - screw(B1) - screw(B2) - tr - free - pin - kn(a - 6, a, 3.4) - kn(b, b + 6, 3.4) - outside(strip, .5, 8) - sweep('rear')); pair(O, 'Knee_Rear', m, [0, 0, 1])
    for s, f in ((1, lambda q: q), (-1, both)): O['Door_Back'][0] = O['Door_Back'][0] - f(tr)
    # strip's half of the knee
    a, b = KNEE['STRIP']; zone = below(3.0)(box((60, 130), (-49, -30), (a, b))); body = add([kn(a, b), web(a, b, -48.5, -44), leaf(zone, strip, 5.0)]); ts = screws(strip, [(-39.5, 17), (-39.5, 36)]); clear = add([kn(p - .4, q + .4, r + .5) for p, q in KNEE['REAR']])
    m = body - (outside(strip0) - room) - outside(strip) - ts - clear - kn(a - 1, b + 1, 1.25); m = biggest(m - add([flared(outside(rear, .5, 8), -q) for q in (0, 4, 8, 12, 16, KNEE['FLARE'])])); pair(O, 'Knee_Strip', m, [0, 0, 1])
    for k, f in (('Strip_Left', lambda q: q), ('Strip_Right', both)): O[k][0] = O[k][0] - f(ts)

def locks(O):
    d = LOCK; t = math.radians(d['TILT']); c, s = math.cos(t), math.sin(t); T = np.column_stack([[s, c, 0], [0, 0, 1.0], [c, -s, 0], d['P']]); W3 = lambda m: m.transform(T); up = np.array([c, -s, 0])
    cyl = lambda u, v, r, a, b, r2=None: mf.Manifold.cylinder(b - a, r, r if r2 is None else r2, 64).translate([u, v, a]); bx = lambda u, v, w: mf.Manifold.cube([u[1] - u[0], v[1] - v[0], w[1] - w[0]]).translate([u[0], v[0], w[0]])
    strip = O['Strip_Left'][0]; front = add([O['Side_Left'][0], O['Jaw'][0]]) ^ box((40, 140), (-60, 60), (-80, 30)); n, h, tr = d['NECK'], d['HEAD'], d['TRAVEL']
    # stud on an arm that is glued behind the jaw and the side wall, and ties the two together
    stud = add([cyl(0, 0, 8.5, -1, 4.4, 6.35), cyl(0, 0, n, 0, 8.6), cyl(0, 0, h, 8.05, 9.2), cyl(0, 0, h, 9.19, 13.2, 2.3)]); plate = W3(bx((-11, 20), (-13, 12.5), (-4.3, 0)))
    jog = box((93.8, 113), (8.2, 13.5), (-43, -17)); wing = leaf(box((60, 130), (8.2, 40), (-46, -8)), front, 4.5); rib = mf.Manifold.batch_hull([box((93.4, 95), (2, 6), (-43, -40)), box((93.4, 95), (8.2, 13), (-43, -40)), box((108, 112), (28, 30), (-43, -40))])
    ribs = add([rib, rib.translate([0, 0, 11.5]), rib.translate([0, 0, 23])]); m = add([W3(stud), plate, jog, wing, ribs]) - outside(front) - outside(strip, .7, 8); pair(O, 'Stud_Arm', biggest(m), [0, 0, 1])
    # housing in the strip: body, red slide with a keyhole, spring from a ball pen, cover plate
    U, V0, V1 = 15.5, -29.5, 15.0; hole = lambda r, a, b: add([cyl(0, tr, r, a, b)]); wall = outside(strip); sc = [(-12.7, V1 - 3.6), (12.7, V1 - 3.6), (-12.7, -21.0), (12.7, -12.5)]; rimcut = lambda m: m.trim_by_plane([0, -.676, .737], float(np.array([-.676, .737]) @ [-15, -66]) + 3.0)          # nothing below the strip's lower rim
    body = bx((-U, U), (V0, V1), (4.7, 40)) - bx((-9.9, 9.9), (-17.2, 14.6), (0, 8.1)) - bx((-6.9, 6.9), (V0 - 1, 0), (0, 8.1)) - cyl(0, 0, h + .6, 5, 14.2) - cyl(-.8, 0, h + .6, 5, 14.2) - bx((-2.5, 2.5), (-25.5, -8.0), (5, 9.0)) + bx((-2.2, 2.2), (-28.6, -25.6), (4.9, 9)) - add([cyl(q, v, 1.25, 0, 15) for q, v in sc])
    clear = outside(front, .8, 6) ; m = biggest(rimcut(under(W3(body), strip, 40)) - wall - clear - outside(O['Knee_Strip_Left'][0], .5, 3) - box((60, 140), (-60, 40), (-90, -59.8))); pair(O, 'Lock_Body', m, -up)
    cover = bx((-U, U), (V0, V1), (0.5, 4.5)) - cyl(0, 0, 9.0 + .05, 0.4, 4.6, 6.9) - bx((-2.5, 2.5), (-25.5, -8.0), (3.7, 5)) - add([cyl(q, v, 1.65, 0, 9) + cyl(q, v, 3.2, .4, 2.1, 1.65) for q, v in sc]); pair(O, 'Lock_Cover', rimcut(W3(cover)), up)
    key = mf.CrossSection.circle(d['HOLE'], 64).translate((0, tr)) + mf.CrossSection.batch_hull([mf.CrossSection.circle(d['SLOT'], 64), mf.CrossSection.circle(d['SLOT'], 64).translate((0, tr))]); rim = -37.0
    out = W.poly([(-9.6, 14.2 - .2), (9.6, 14.0), (9.6, -9.6), (6.5, -12), (6.5, rim), (9.5, rim - 2.5), (9.5, rim - 9), (-9.5, rim - 9), (-9.5, rim - 2.5), (-6.5, rim), (-6.5, -12), (-9.6, -9.6)], 1.2) - key - mf.CrossSection.square([5.4, 20.0]).translate((-2.7, -28.8))
    slide = W.flat(out, 4.8, 7.8, .3) + add([bx((-8.3, 8.3), (rim - 8.2 + q, rim - 7.2 + q), (7.5, 8.6)) for q in (0, 2.2, 4.4)]); pair(O, 'Lock_Slide', W3(slide), up)
    q = W3(add([slide.translate([0, -tr * k, 0]) for k in (0, .5, 1)])); SW = add([flared(outside(O['Strip_Left'][0], .5, 4), a) for a in (2, 4, 6, 8, 11, 14, 17)]); O['Stud_Arm_Left'][0] = biggest(O['Stud_Arm_Left'][0] - SW); O['Stud_Arm_Right'][0] = both(O['Stud_Arm_Left'][0]); cut = add([q.translate(e) for e in ((0, 0, 0), (.5, 0, 0), (-.5, 0, 0), (0, .5, 0), (0, -.5, 0))])
    O['Strip_Left'][0] = biggest(strip - cut); O['Strip_Right'][0] = both(O['Strip_Left'][0])
def halves(O):
    for k in ('Door_Back', 'Door_Nape'): O[k + '_L'] = [O[k][0] ^ box((60, 140), (-130, 0), (-70, 137)), None, 0]
def lip(O):
    """rim on the rear shell that reaches under the crown's sides, above the strips"""
    z, S['NAPE_CUT'] = S['NAPE_CUT'], 75.5; m = W.lip(O) ^ box((-140, 140), (-90, 0), (77, 137)); S['NAPE_CUT'] = z; near = add([O['Side_Left'][0], O['Crown_Left'][0]]) ^ box((55, 135), (FC - 2, FC + 14), (60, 165)); near = near.simplify(.05); t = []
    for a in np.arange(0, 6.1, .12): p, q, w = motion(a)['rear']; b = turn(near, q, p, -w); t += [b.translate([-.35, 0, 0]), both(b).translate([.35, 0, 0])]
    return mf.Manifold.compose([q for q in (m - add(t)).decompose() if q.volume() > 40])
def make(say=lambda *q: None):
    O = base(); say('base'); extra = {k: O.pop(k) for k in ('Glasses_Guide', 'Fan_Seat_Left', 'Fan_Seat_Right', 'Rail', 'Pin', 'Cable_Clip') if k in O}; l = lip(O); say('lip'); halves(O); arms(O); say('arms and knee'); locks(O); say('locks')
    O['Door_Back'][0] = O['Door_Back'][0] + l; W.supports(O); [O.pop(k) for k in ('Face_Splice_Left', 'Face_Splice_Right', 'Door_Back_L', 'Door_Nape_L')]; W.chin(O); W.nape(O); say('face, chin and nape supports'); O.update(extra); return O
if __name__ == '__main__':
    t0 = time.time(); say = lambda *q: print('%5.0fs' % (time.time() - t0), *q, flush=True); O = make(say); out = os.path.join(HERE, 'print_parts'); os.makedirs(out, exist_ok=True)
    for f in os.listdir(out): os.remove(os.path.join(out, f))
    ix = {}
    for k, (m, up, n) in O.items():
        m = O[k][0] = Q.clean(m); q = Q.laid(m, up); b = q.bounding_box(); f = k + ('_x%d' % n if n > 1 else '') + '.stl'; Q.write_stl(os.path.join(out, f), q)
        ix[k] = dict(file=f, count=n, size=[round(b[3] - b[0], 1), round(b[4] - b[1], 1), round(b[5], 1)], cm3=round(q.volume() / 1000, 2)); print('%-20s x%-2d %6.1f x %6.1f x %6.1f  %7.1f cm3  pieces %d %s' % (k, n, *ix[k]['size'], q.volume() / 1000, len(q.decompose()), '' if max(ix[k]['size']) <= 250 else 'TOO LARGE'))
    json.dump(dict(arm=ARM, knee=KNEE, lock=LOCK, parts=ix), open(os.path.join(out, 'parts_index.json'), 'w'), indent=1)
    pickle.dump({k: (*R.arrays(m), up, n) for k, (m, up, n) in O.items()}, open(os.path.join(HERE, 'checks', 'parts.pkl'), 'wb'), 4); say('written')
