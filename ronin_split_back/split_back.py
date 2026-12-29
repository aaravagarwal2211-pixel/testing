#!/usr/bin/env python3
"""Ronin helmet that opens at the back like the ROOF Djagger.   python3 split_back.py     (writes print_parts/, about 6 minutes)

The face and the front shell with the crown never move.  Behind the ears sits a back piece with a strip hinged to each side of it.  Pull the two red tabs:
the strips let go of their steel studs and swing out, and the whole back piece goes back, up and over the crown on two bands in the middle and one at each side.
Pull it down and press the strips in to close: a wedge at each stud pulls the back piece tight against the front shell, and the lock clicks.  No servos, no strap.
Outer surface and split lines: shape.py.  Front shell and face: base/base_parts.npz (from base/make_base.py).
Axes: x = left as you look at the face, F = forward from the ear canal, z = up.  Millimetres.  In this program parts with x > 0 end in _Left.  That is the wearer's RIGHT side, so the files get the other name (named).
PROTOTYPE OF A MECHANISM.  NOT protective headgear.  Outer surface: "Devtac Ronin Respirator Helmet" by Just/SDA, CC-BY-4.0, changed."""
import json, math, os, pickle, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), 'ronin_rear_open')]
import numpy as np, manifold3d as mf
import rear_open as W, shape as Y
R, Q, S = W.R, W.Q, W.S; Xp = W.Xp; add, box, both = W.add, W.box, W.both; RND = mf.JoinType.Round; unit = Y.unit

WALL = 2.65; FRONT_GAP, BACK_GAP = 0.15, 0.25          # both sides of the seams: together 0.4 mm
LINK = dict(A1=(-55.5, 154.0), B1=(-86.3, 108.6),      # middle bands: joint in the crown, joint in the back piece (F, z), shut
            A2=(-35.0, 79.0), B2=(-68.2, 18.3),        # side bands: joint in the front shell (under the round cap), joint in the back piece
            OPEN=33.0,                                 # how far the back piece tips forward when it is up
            MID=(9.0, 23.0), MID_T=2.8, MID_EYE=4.8, SIDE=(76.5, 82.5), SIDE_H=4.7, EYE=5.5, BORE=1.7,
            DISC=9.0, NOTCH=0.55, PSI=62.0, FINGER=(13.0, 2.4))          # click stop: round tail of the side band, depth of its notch, where the springy finger touches, its length and thickness
KNEE = dict(DEEP=5.4, LINE=4.8, R=2.9, REAR=((-21.6, -12.6), (14.2, 23.2)), STRIP=(-12.2, 13.8), FLARE=15.0,          # hinge axis under the flat, distance of the hinge line in front of it, knuckles, how far the strips swing out
            GAP=0.4, LAND=0.3,                         # width of the hinge line; upright part of its edges, below that they lean at 45 degrees
            HEAD=(3.0, 3.25), NUT=(4.8, 2.85),         # room for the head (with spring washer; length, radius) and for the lock nut (length, half its width; a flat side looks out) of the M3 x 50 axle
            SCREWS=(-17.0, 24.0), OFF=(11.0, 9.5))     # silver screws: along the hinge line; distance from it on the back piece and on the strip
LOCK = dict(F=14.0, Z=-45.0, TILT=16.0, T=12.0,        # place of the stud on the strip; its lean; from the foot of the wedge to the outside
            BOSS=5.1, LONG=4.2, TOP=4.5, STEEP=1.2, NECK=2.5, HEAD=4.75, HEAD_H=2.75, UNDER=7.9,          # wedge (radius and length on top, height, steep foot), M5 button head screw
            SLIDE=(4.75, 7.7), HOOK=2.75, TRAVEL=3.2, W=8.7, POST=(18.2, 20.5), END=0.4,          # red slide: levels, edge under the stud's head, travel, half width, post of its spring, how far it reaches past the rim
            U=(-18.5, 21.0), V=(-11.0, 20.3), SCREWS=((-14.6, 2.0), (17.2, 2.0), (-14.6, 16.2), (17.2, 16.2)))          # box of the lock in the strip
BAY = dict(DEEP=9.0, F=(-27.0, -11.0, 9.0, 31.0))      # bay in the lower edge of the strip, where the red tab shows
TRAY = dict(FLOOR=14.4, T=2.4, WALL=2.2, REACH=6.5, END=-40.0, BACK=13.0, PAD=-2.5)          # recess in the front shell: depth of its floor, thicknesses, glue strip, rear end, level of the stud's seat
LIP, LIP_T, TAPE = 8.0, 2.2, 0.8                       # rim of the front shell under the back piece: how far it reaches, thickness, room for the foam tape on it
GUIDE = dict(S=27.0, A=3.0, R=2.9, TIP=12.9)           # locating pin of the strip (from the hinge line, and along it) and the keyhole guide it drops into
CAP = dict(R=10.0, T=2.2, IN=1.4)                      # round cap over the joint of the side band

# ============================================================================================ how it moves
A1, B1, A2, B2 = [np.array(LINK[k], float) for k in ('A1', 'B1', 'A2', 'B2')]
def joints(deg, sg):
    l1, l2 = np.hypot(*(B1 - A1)), np.hypot(*(B2 - A2)); d = B2 - B1; t = math.radians(deg); c, s = math.cos(t), math.sin(t); v = np.array([c * d[0] + s * d[1], c * d[1] - s * d[0]]); e = A2 - v - A1; D = np.hypot(*e); q = (D * D + l1 * l1 - l2 * l2) / (2 * D)
    b = A1 + e * q / D + np.array([-e[1], e[0]]) / D * math.sqrt(max(l1 * l1 - q * q, 0)) * sg; return b, b + v
SG = min((1, -1), key=lambda g: np.hypot(*(joints(0, g)[0] - B1)))
def motion(deg):
    """(pivot, where it is now, angle turned towards the front) of the back piece and the bands, when the back piece has tipped by deg"""
    b1, b2 = joints(deg, SG); w = lambda a, b: (math.degrees(math.atan2(a[1], a[0]) - math.atan2(b[1], b[0])) + 180) % 360 - 180
    return dict(rear=(B1, b1, deg), mid=(A1, A1, w(B1 - A1, b1 - A1)), side=(A2, A2, w(B2 - A2, b2 - A2)))
def turn(m, p, q, a): return m.translate([0, -float(p[0]), -float(p[1])]).rotate([-float(a), 0, 0]).translate([0, float(q[0]), float(q[1])])
def move(m, k, deg): return turn(m, *motion(deg)[k])
LN = KNEE['LINE']; KA, KN, KS = Y.KA, Y.KN, Y.KS; HA = Y.KP - KN * KNEE['DEEP'] - KS * LN          # hinge of the strip: a point on the axis; along it (up), outwards, from back piece to strip.  The axis lies under the back piece, a little behind the line
KM = np.stack([KS, KA, KN]) if np.linalg.det(np.stack([KS, KA, KN])) > 0 else np.stack([KS, -KA, KN]); KSIGN = 1.0 if np.allclose(KM[1], KA) else -1.0
def knee_frame(m): return m.transform(np.column_stack([KM.T, HA]))          # from (s, a, h) to the helmet
def flared(m, deg, right=False):
    """strip swung out about its hinge"""
    if right: return both(flared(both(m), deg))
    t = math.radians(deg); u = np.cross(KS, KN); K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); M = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K; return m.transform(np.column_stack([M, HA - M @ HA]))
REAR = ('Rear_', 'Knee_Rear', 'Back_Bracket', 'Vent', 'Nape'); STRIP = ('Strip', 'Knee_Strip', 'Lock_', 'Button'); MID = ('Band',); SIDE = ('Side_Band',)
def group(k): k = k.replace('Metal_', '').replace('Soft_', ''); return 'rear' if k.startswith(REAR) else 'strip' if k.startswith(STRIP) else 'mid' if k.startswith(MID) else 'side' if k.startswith(SIDE) else None
def placed(k, m, deg=0.0, flare=0.0, pull=0.0):
    """part k with the red tabs pulled, the strips swung out and the back piece tipped by deg"""
    g = group(k); r = k.endswith('_Right')
    if g is None: return m
    if g == 'strip':
        if pull and 'Slide' in k: m = m.translate((LV * [-1 if r else 1, 1, 1] * pull).tolist())
        if flare: m = flared(m, flare, r)
        g = 'rear'
    return move(m, g, deg) if deg else m

# ============================================================================================ frames and helpers
def xsurf(F, z, depth=0.0): return Y.bisect(np.asarray(F, float), np.asarray(z, float), lambda n: Y.radius(n) - depth)
def slope(p, e=.8):
    """outward direction of the outside at the point p"""
    p = np.asarray(p, float); q = p + np.concatenate([np.eye(3), -np.eye(3)]) * e - Y.C0; d = np.linalg.norm(q, axis=1); f = d - Y.radius(q / d[:, None]); return unit(f[:3] - f[3:])
def normal(F, z): g = xsurf(np.array([F + 1, F - 1, F, F]), np.array([z, z, z + 1, z - 1])); return unit([1, -(g[0] - g[1]) / 2, -(g[2] - g[3]) / 2])
def lock_frame():
    """origin at the foot of the wedge, under the stud's place on the outside; u forward along the strip, v down across it, w outwards along the stud"""
    F, z = LOCK['F'], LOCK['Z']; p = np.array([float(xsurf(F, z)), F, z]); n = normal(F, z); u = np.array([0, .838, -.545]); u = unit(u - n * (u @ n)); v = np.cross(n, u); v = v if v[2] < 0 else -v; t = math.radians(LOCK['TILT']); return p - (n * math.cos(t) + v * math.sin(t)) * LOCK['T'], u, v * math.cos(t) - n * math.sin(t), n * math.cos(t) + v * math.sin(t)
LO, LU, LV, LW = lock_frame(); LM = np.column_stack([LU, LV, LW]); LFLIP = np.linalg.det(LM) < 0
def lock(m): return m.transform(np.column_stack([LM, LO]))          # from (u, v, height over the foot of the wedge) to the helmet
biggest = lambda m: max(m.decompose(), key=lambda q: q.volume())
circ = lambda p, r, n=64: Q.circle(tuple(map(float, p)), r, n)
rod = lambda p, r, a, b, n=48: Q.slab(circ(p, r, n), a, b)          # round bar along x at (F, z)
hexa = lambda p, a, b, af=5.8: Q.slab(mf.CrossSection.circle(af / math.sqrt(3), 6).translate(tuple(map(float, p))), a, b)
prism = Y.prism; left = box((0, 200), (-250, 250), (-250, 300))
def slot(p, q, r, a, b): return Q.slab(Q.bar(p, q, r), a, b)
def pair(O, k, m, up, n=1): O[k + '_Left'] = [m, np.array(up, float), n]; O[k + '_Right'] = [both(m), np.array(up, float) * [-1, 1, 1], n]
def kcyl(a, b, r, r2=None): return Q.cylinder(HA, KA, a, b, r, r2)          # bar on the hinge axis
def khex(a, b, h):
    """hexagon on the hinge axis with a flat side looking out, h from its middle"""
    c = mf.CrossSection([[(h / math.cos(math.pi / 6) * math.sin(math.radians(q)), h / math.cos(math.pi / 6) * math.cos(math.radians(q))) for q in range(30, 390, 60)]], mf.FillRule.NonZero); return knee_frame(c.extrude(b - a).rotate([90, 0, 0]).translate([0, b if KSIGN > 0 else -a, 0]))
def along(p, d, depth=0.0, lo=-40.0, hi=40.0):
    """where the line p + t d comes out through the surface that lies `depth` under the outside"""
    p, d = np.asarray(p, float), unit(d); lo, hi = np.full(p.shape[:-1], lo), np.full(p.shape[:-1], hi)
    for _ in range(26): m = (lo + hi) / 2; v = p + d * m[..., None] - Y.C0; n = np.linalg.norm(v, axis=-1); k = n < Y.radius(v / n[..., None]) - depth; lo, hi = np.where(k, m, lo), np.where(k, hi, m)
    return p + d * ((lo + hi) / 2)[..., None]
def knee_point(a, s, depth=0.0): return along(HA + KA * a + KS * s, KN, depth)          # on the outside, at a along the hinge line and s from it
def knee_box(s, a, h): return knee_frame(mf.Manifold.cube([s[1] - s[0], a[1] - a[0], h[1] - h[0]]).translate([s[0], a[0] if KSIGN > 0 else -a[1], h[0]]))
def knee_prism(pts, a):
    """outline (s, height) in the hinge's frame, pulled along the axis from a[0] to a[1]"""
    return knee_frame(mf.CrossSection([[tuple(map(float, p)) for p in pts]], mf.FillRule.NonZero).extrude(a[1] - a[0]).translate([0, 0, a[0] if KSIGN < 0 else -a[1]]).transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0]], float)))
def line_point(a, s): return knee_point(a, LN + s)          # on the outside, at a along the hinge line and s from it
def joint(sign, gap=None):
    """everything on one side of the hinge line (1: strip, -1: back piece).  The cut leans: the edge of the strip lies over the edge of the back piece like a scale.
    Because the axis sits behind the line, every point of the strip moves outwards when it swings: the edges never press on each other, so the line can be as fine as the other seams"""
    k = KNEE; gap = k['GAP'] / 2 if gap is None else gap; a = np.arange(-78, 74.1, .5); h = keep(('line',), lambda: (line_point(a[:, None] * 1.0, 0.0) - HA) @ KN) - k['LAND']; far = 30.0
    over = mf.CrossSection([[(float(p), float(q)) for p, q in zip(np.r_[-300, a, 300], np.r_[h[0], h, h[-1]])] + [(300, 120), (-300, 120)]], mf.FillRule.NonZero).extrude(far).transform(np.array([[0, 0, 1, LN + sign * gap], [KSIGN, 0, 0, 0], [0, 1, -1, 0]], float))
    if sign > 0: return knee_frame(over) + knee_box((LN + gap + far - .01, 300), (-300, 300), (-300, 300))
    return knee_box((-300, LN - gap + far - .02), (-300, 300), (-300, 119)) - knee_frame(over)
def screw_m3(p, n, head=4.7, deep=20, nut=None, recess=0.5):
    """from outside: a shallow seat for an M3 screw with a cup washer; nut: depth of its trap from the inside"""
    t = [Q.cylinder(p, n, -recess, 6, head), Q.cylinder(p, n, -deep, 0, 1.7)]
    if nut is not None: t.append(mf.Manifold.cylinder(20, 5.8 / math.sqrt(3), 5.8 / math.sqrt(3), 6).transform(np.column_stack([Q.frame(-np.asarray(n)).T, np.asarray(p) - np.asarray(n) * nut])))
    return add(t)

# ============================================================================================ building
def base():
    f = np.load(os.path.join(HERE, 'base', 'base_parts.npz')); out = {}
    for k in sorted({q.split('|')[0] for q in f.files}):
        t = f[k + '|t'].astype(np.int64); i = f[k + '|m']; v = f[k + '|v'].astype(np.float64) * 0.001 + i[:3]; t = np.stack([t[:, 0], t[:, 0] + t[:, 1], t[:, 0] + t[:, 2]], 1); out[k] = [mf.Manifold(mf.Mesh(v.astype(np.float32), t.astype(np.uint32))), i[3:6], int(i[6])]
    return out
def mend(O):
    """makes two rough places of the front shell clean, where the old edges had been moved to the new seam: the corner where side, jaw and strip meet gets a straight joint, and the lower corner of the jaw lies flush with the strip"""
    p, q = np.array([22.8, -17.2]), np.array([31.4, -9.0]); d = unit(q - p); n = np.array([d[1], -d[0]]); L = np.hypot(*(q - p)); at = lambda a, b: tuple(p + d * a + n * b)          # joint line in (F, z); n points to the jaw
    side = lambda X: .42 * Y.step(5.0, L - .4, X); jaw = lambda X: .3 + .28 * Y.step(2.0, L - 1, X); r = lambda X: .35 + 1.0 * Y.step(3.0, L - .4, X)          # edge of the side, edge of the jaw, radius of the jaw's edge: they run into the old shape
    def patch(a, b, sink, deep_=lambda X: 3.0):
        """thin piece of the outer wall beside the joint line; sink: how far its outside lies under the finished surface; deep_: its thickness"""
        X, B_ = np.meshgrid(a, b, indexing='ij'); f = p + d * X[..., None] + n * B_[..., None]; top = xsurf(f[..., 0], f[..., 1]) - sink(X, B_); return between(a, b, top - deep_(X), top).transform(np.array([[0, 0, 1, 0], [d[0], n[0], 0, p[0]], [d[1], n[1], 0, p[1]]], float)) - seam(FRONT_GAP)
    beyond = lambda e, a: Q.slab(CS([[at(x, e(x)) for x in a] + [at(a[-1], 20), at(a[0], 20)]], mf.FillRule.NonZero), 85, 140); a = np.arange(-6, L + .3, .3); round_ = lambda X, B_: (lambda t: r(X) - np.sqrt(np.maximum(r(X) ** 2 - t * t, 0)))(np.clip(r(X) - (B_ - jaw(X)), 0, r(X)))
    more = patch(a, np.arange(.1, 4.3, .15), lambda X, B_: round_(X, B_) + .25 * Y.step(2.4, 4.0, B_) + .12 * Y.step(3, L, X)) ^ beyond(jaw, a); fill = patch(a[a < 8.2], np.arange(-4.4, .01, .2), lambda X, B_: .5 * Y.step(3.5, 6.0, X) + .3 * Y.step(-2.6, -4.2, B_) + .2 * np.clip(1 + B_ / .3, 0, 1), lambda X: .1 + 2.9 * Y.step(8.0, 3.0, X))
    away = beyond(side, a[a < L]) ^ lay(-4, 4.0, 'lock'); proud = box((60, 140), (48, 67), (-97, -74)) - deep(0, 'half'); O['Jaw'][0] = biggest(O['Jaw'][0] + more + both(more) - proud - both(proud))
    for k, w in (('Side_Left', lambda m: m), ('Side_Right', both)): O[k][0] = biggest(O[k][0] - w(away) + w(fill))
    for k in ('Left', 'Right'): O['Fan_Seat_' + k][0] = biggest(O['Fan_Seat_' + k][0] - O['Crown_' + k][0])          # sits flat on the crown
SK, _MADE = None, {}
ZONES = dict(half=((-1, 200), (-250, 85), (-150, 250)), knee=((35, 135), (-130, 12), (-72, 72)), lock=((50, 145), (-50, 78), (-115, 66)), lip=((-1, 140), (-78, -28), (18, 190)), top=((-1, 95), (-130, -48), (46, 190)), nape=((-1, 100), (-135, -45), (-46, 44)), rim=((-1, 135), (-131, 68), (-96, 14)))
def skin(h=None):
    """the outside surface and the layers under it, on a grid of h degrees"""
    global SK
    if SK is None or (h and abs(SK.h - h) > 1e-9): SK = Y.Skin(h or .4); SK.h = h or .4; _MADE.clear()
    return SK
def keep(key, f):
    if key not in _MADE: _MADE[key] = f()
    return _MADE[key]
def deep(t, zone='half'): return keep((t, zone), lambda: skin().solid(t) ^ box(*ZONES[zone]))          # everything that lies deeper than t under the outside, in one zone of the left half
def lay(t0, t1, zone='half'): return deep(t0, zone) - deep(t1, zone)
def seam(q): return keep(('seam', q), lambda: prism(Y.BEHIND.offset(q, RND, 2, 64)))          # everything behind and below the crown seam, moved by q (negative: further behind)
def above(q): return keep(('above', q), lambda: prism(Y.ABOVE.offset(q, RND, 2, 64)))          # everything above the lower edge, moved by q
def nape_above(q): return keep(('nape', q), lambda: Y.from_behind(Y.ABOVE_NAPE.offset(q, RND, 2, 64), -200, 0))          # the same for the back piece, whose edge is an arch
def plan(pts, h0=-30, h1=12): return knee_frame(mf.CrossSection([[(p[0], KSIGN * p[1]) for p in pts]], mf.FillRule.NonZero).extrude(h1 - h0).translate([0, 0, h0]))          # outline in (s, a) of the hinge's frame
def spot(m, F, z, x0=60.0):
    """outside of the part m at (F, z), and its normal"""
    X = lambda a, b: (m ^ box((x0, 145), (a - .05, a + .05), (b - .05, b + .05))).bounding_box()[3]; return np.array([X(F, z), F, z]), unit([1.0, -(X(F + 3, z) - X(F - 3, z)) / 6, -(X(F, z + 3) - X(F, z - 3)) / 6])

# ---------------------------------------------------------------------------------------------- back piece and strips
def bay_line():
    """outline (F, z) of what is taken out of the strip's lower edge for the red tab"""
    f = np.arange(-40, 45, .75); a, b, c, d = BAY['F']; return Y.outline([(q, Y.rim_z(q) + BAY['DEEP'] * float(Y.step(a, b, q) * Y.step(d, c, q))) for q in f] + [(44, -150), (-40, -150)])
def knee_seats(sign): return [line_point(a, sign * KNEE['OFF'][sign > 0]) for a in KNEE['SCREWS']]          # places of the silver screws
def knee_screws(sign, nut): return add([screw_m3(p, KN, nut=nut) for p in knee_seats(sign)])
def shells(O):
    """back piece (left half) and strip, cut from the outer wall, with room for the knuckles between them"""
    wall = lay(0, WALL) ^ seam(-BACK_GAP); k = KNEE; a0, a1 = k['REAR'][0][0], k['REAR'][1][1]; (hl, hr), (nl, nr) = k['HEAD'], k['NUT']
    room = kcyl(a0 - .4, a1 + .4, k['R'] + .2) + kcyl(a0 - hl, a0, hr + .1) + khex(a1, a1 + nl, nr + .1); rear, strip = [biggest(biggest(wall ^ joint(q) ^ e) - room - knee_screws(q, None)) for q, e in ((-1, nape_above(0)), (1, above(0)))]; return rear, biggest(strip - prism(bay_line()))

# ---------------------------------------------------------------------------------------------- hinge between back piece and strip
def nut_boss(sign, r=5.2, deep_=8.4): return add([Q.cylinder(p, KN, -deep_, -WALL - .1, r) for p in knee_seats(sign)])
def knee(O):
    """two black leaves with interleaved knuckles on one M3 x 50 screw.  Put together on the bench, then held by the silver screws"""
    k = KNEE; r = k['R']; (a0, a1), (a2, a3) = k['REAR']; b0, b1 = k['STRIP']; (hl, hr), (nl, nw) = k['HEAD'], k['NUT']; nr = nw / math.cos(math.pi / 6) + .06; t0 = WALL + .1; top, leaves = deep(t0, 'knee'), lay(t0, 5.4, 'knee'); web = (-r, 1.4); g = 1.3
    holes = kcyl(-60, a3 + nl, 1.7) + kcyl(-60, a0 + .01, hr) + khex(a3 - .01, a3 + nl, nw); cup = (kcyl(-60, a0, hr + g) ^ above(-6.5) ^ nape_above(-6.5)) + kcyl(a3, a3 + nl + 1.2, nr + g); cup = (cup ^ knee_box((-8, 0), (-70, 70), (-12, 1.4))) + (cup ^ knee_box((-.1, 8), (-70, 70), (-12, -1.9)))          # closes the joint from the inside behind the screw's head and nut; the lower one is a half pipe, through which the long screw slides in
    # back piece: leaf, knuckles, post for the side band, and black wings that reach under the strip along the rest of the line
    p = LINK['SIDE'][1] + .4; b = B2; lo, hi = a0 - hl, a3 + nl; post = (rod(b, 6.3, p, 130) + slot(b, b + [9, -7], 3.2, p + 2, 130) + slot(b, b + [-7, -10], 3.2, p + 2, 130) + slot(b, b + [2, 11], 3.2, p + 2, 130)) ^ top; leaf = leaves ^ plan([(-3.4, lo - 1), (-3.4, hi + 1), (LN - 17, hi + 1), (LN - 35.5, 23), (LN - 35.5, 2), (LN - 21, lo - 1)])
    wing = lay(WALL + .5, WALL + 2.1, 'knee') ^ (plan([(-9, lo - 1.1), (LN + 7, lo - 1.1), (LN + 13.5, -66), (-9, -66)]) + plan([(-9, hi + 1.1), (LN + 6.5, hi + 1.1), (LN + 6.5, 62), (-9, 62)])) ^ seam(-LIP - .5) ^ above(-6.5); tie = leaves ^ (plan([(-9, lo - 4), (-3.4, lo - 4), (-3.4, lo), (-9, lo)]) + plan([(-9, hi), (-3.4, hi), (-3.4, hi + 4), (-9, hi + 4)]))
    m = (add([knee_box((-6.5, 0), (a0, a1), web), knee_box((-6.5, 0), (a2, a3), web), leaf, post, wing, tie, cup, nut_boss(-1)]) ^ top) + kcyl(a0, a1, r) + kcyl(a2, a3, r)
    m = m - holes - kcyl(b0 - .4, b1 + .4, r + .45) - knee_box((-3.35, 60), (b0 - .4, b1 + .4), (-30, 12)) - knee_screws(-1, 5.7) - rod(b, LINK['BORE'], 60, 130) - hexa(b, p + 3.6, 130); pair(O, 'Knee_Rear', biggest(m), -KN)
    # strip: leaf, long knuckle, a flange that reaches under the edge of the back piece (it stops the strip when it is out far enough), and the locating pin that drops into the keyhole guide
    q = line_point(GUIDE['A'], GUIDE['S']); pin = Q.cylinder(q, KN, -GUIDE['TIP'] + 1.99, -t0 - .5, GUIDE['R']) + Q.cylinder(q, KN, -GUIDE['TIP'], -GUIDE['TIP'] + 2, GUIDE['R'] - 1.3, GUIDE['R']) + Q.cylinder(q, KN, -7.4, -t0 - .5, GUIDE['R'] + .01, GUIDE['R'] + 2.0)
    leaf = leaves ^ plan([(LN + 3.0, lo - .6), (LN + 17, lo - .6), (LN + 32, -10.2), (LN + 32, 14.1), (LN + 17.5, hi + .6), (LN + 3.0, hi + .6)]); flange = lay(t0, 7.3, 'knee') ^ plan([(5.1, lo - .6), (LN + 7, lo - .6), (LN + 7, hi + .6), (5.1, hi + .6)]); belly = knee_prism([(2.2, -1), (2.2, -r), (5.6, -5), (10.5, -5), (15.7, .2), (15.7, 1)], (b0, b1)) + knee_prism([(LN + 6.9, -2.4), (LN + 9.5, .2), (LN + 9.5, 1), (LN + 6.9, 1)], (lo - .6, hi + .6)); m = (add([knee_box((0, LN + 8), (b0, b1), (-r, 2.6)), flange, leaf, nut_boss(1), pin, belly]) ^ top) + kcyl(b0, b1, r)
    m = m - holes - add([kcyl(e - .4, f + .4, r + .45) for e, f in k['REAR']]) - kcyl(-60, a0 + .4, hr + g + .5) - kcyl(a3 - .4, hi + 1.7, nr + g + .5) - knee_screws(1, 5.7)
    edge = around((O['Rear_Left'][0] ^ knee_box((-9, 12), (-40, 44), (-12, 14))).simplify(.02), .25); m = m - add([flared(edge, -q) for q in np.linspace(0, k['FLARE'] + .5, 24)]); pair(O, 'Knee_Strip', biggest(m), -KS)          # room under the edge of the back piece, through the whole swing; printed standing on the far end of its leaf

# ---------------------------------------------------------------------------------------------- lock in the strip, stud on the front shell
CS = mf.CrossSection
def uv(c, a, b): return lock(c.extrude(b - a).translate([0, 0, a]))          # outline in (u, v) of the lock's frame, between two levels
def rect(u, v): return CS([[(u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1])]], mf.FillRule.EvenOdd)
def stadium(r, a=0.0, b=0.0, n=64): return CS.batch_hull([CS.circle(r, n).translate((a, 0)), CS.circle(r, n).translate((b, 0))])
def wedge(g=0.0):
    """the wedge on the front shell; it pulls the back piece tight when the strip is pressed on"""
    d = LOCK; L, r = d['LONG'], d['BOSS'] + g; thin = lambda c, h: c.extrude(.01).translate([0, 0, h]); return lock(mf.Manifold.batch_hull([thin(stadium(r, 0, L), d['TOP'] - .01), thin(stadium(r + d['TOP'] - d['STEEP'], 0, L), d['STEEP'])]) + mf.Manifold.batch_hull([thin(stadium(r + d['TOP'] - d['STEEP'], 0, L), d['STEEP']), thin(stadium(r + d['TOP'] - d['STEEP'] + .44, 0, L), 0)]))
def rim_v(u, w=6.2):
    """where the lower edge of the strip crosses the plane of the slide"""
    v = np.linspace(5, 45, 801); p = LO + LU * u + LV * v[:, None] + LW * w; return float(v[np.argmax(p[:, 2] < Y.rim_z(p[:, 1]))])
def slide_outline(g=0.0):
    d = LOCK; W, e = d['W'] + g, d['END'] + g; c = CS([[(-W, d['HOOK'] - g), (W, d['HOOK'] - g), (W, rim_v(W) + e), (-W, rim_v(-W) + e)]], mf.FillRule.NonZero); soft_ = lambda r: c.offset(-r, RND, 2, 48).offset(r, RND, 2, 48); return (soft_(1.2) ^ rect((-20, 20), (-9, 15))) + (soft_(2.8 + g) ^ rect((-20, 20), (14.9, 60)))          # rounder at the end that shows
def between(u, v, lo, hi):
    """solid between two heights given on a grid"""
    a, b = lo.shape; U, V_ = np.meshgrid(u, v, indexing='ij'); P = np.concatenate([np.stack([U, V_, lo], -1).reshape(-1, 3), np.stack([U, V_, hi], -1).reshape(-1, 3)]); i = np.arange(a - 1)[:, None] * b; j = np.arange(b - 1)[None]; p = (i + j).ravel(); N = a * b; tri = lambda x, y, z: np.stack([x, y, z], 1); T = [tri(p, p + 1, p + b), tri(p + b, p + 1, p + b + 1), tri(p + N, p + b + N, p + 1 + N), tri(p + b + N, p + b + 1 + N, p + 1 + N)]
    for q in (np.arange(b), np.arange(b)[::-1] + (a - 1) * b, np.arange(a)[::-1] * b, np.arange(a) * b + b - 1): x, y = q[:-1], q[1:]; T += [tri(x, x + N, y), tri(y, x + N, y + N)]
    m = mf.Manifold(mf.Mesh(P.astype(np.float32), np.concatenate(T).astype(np.uint32))); return m if m.volume() > 0 else mf.Manifold(mf.Mesh(P.astype(np.float32), np.concatenate(T)[:, ::-1].astype(np.uint32)))
def red_tab():
    """the end of the red slide that shows: round corners and edges, a shallow dish for the finger outside, fine grooves on the inside; in the lock's frame"""
    d = LOCK; W, (T0, T1), z0 = d['W'], d['SLIDE'], 16.0; a, b = [rim_v(q) + d['END'] for q in (-W, W)]; c = slide_outline(); n = unit([a - b, 2 * W]); u, v = np.arange(-W - .3, W + .31, .15), np.arange(z0, a + .4, .15); U, V_ = np.meshgrid(u, v, indexing='ij'); e = -Y.sd(c, U, V_); s = (a - V_) * n[1] - (U + W) * n[0]          # e: distance from the edge, s: from the line of its end
    start = Y.step(z0, z0 + 1.8, V_); r = .95 * start + 1e-6; q = np.clip(r - e, 0, r); top = T1 + Y.smin(2.4 * np.maximum((7.6 - s) / 5.8, 0) ** 2, np.full(s.shape, 2.4), 1.2) - (r - np.sqrt(r * r - q * q)); low = T0 + np.clip(.5 - e, 0, .5) * start
    line = lambda x, k: tuple(np.array([-W, a]) - n * k + np.array([n[1], -n[0]]) * x); grooves = CS.batch_boolean([CS([[line(-9, k), line(40, k), line(40, k + 1.0), line(-9, k + 1.0)]], mf.FillRule.NonZero) for k in np.arange(2.2, 12, 2.0)], mf.OpType.Add) ^ c.offset(-1.7, RND, 2, 32) ^ rect((-20, 20), (d['V'][1] + 1.4, 60))
    return ((between(u, v, low, top) ^ (c ^ rect((-20, 20), (z0, 60))).extrude(30)) - grooves.extrude(9).translate([0, 0, T0 + .6 - 9])).simplify(.004)
def tiny_screw():
    """small silver screw beside the button: it holds the lock in the strip"""
    p = along(LO + LU * 15.0 + LV * 9.5, LW, 0.0, -10, 30); return p, normal(p[1], p[2])
def stud_plate(): return CS.batch_hull([CS.circle(5.2, 48).translate((-14.0, 0)), CS.circle(9.6, 64), CS.circle(9.6, 64).translate((LOCK['LONG'], 0)), CS.circle(5.2, 48).translate((18.4, 0))])
SEAT = (9.4, 1.3)          # flat round seat of the button in the strip: radius, depth
def button_seat(): q = along(LO, LW, 0.0, 0, 30); return q, normal(q[1], q[2])
def button_shape():
    """outline (radius, height over the outside) of the silver button"""
    r = np.linspace(0, 1.5, 10); s = np.linspace(1.5, 5.7, 15)[1:]; t = np.linspace(0, math.pi / 2, 17); return [(0, -SEAT[1] + .04)] + [(a, .95 + .65 * float(Y.step(.45, 1.45, a))) for a in r] + [(a, 1.6 + .85 * ((a - 1.5) / 4.2) ** 1.7) for a in s] + [(6.1 + 2.4 * math.sin(a), .4 + 2.1 * math.cos(a)) for a in t] + [(8.5, -SEAT[1] + .04)]
def lathe(p, n, pts, seg=128):
    """turned part: outline (radius, height) round the direction n through p"""
    return CS([[tuple(map(float, q)) for q in pts]], mf.FillRule.EvenOdd).revolve(seg).transform(np.column_stack([Q.frame(n).T, np.asarray(p, float)]))
def locks(O):
    d = LOCK; T0, T1 = d['SLIDE']; u, v = d['U'], d['V']; p0, p1 = d['POST']; inside = deep(WALL + .1, 'lock') ^ seam(-10.9); strip = O['Strip_Left'][0]; bolt = lambda r, a, b: add([uv(CS.circle(r, 32).translate(q), a, b) for q in d['SCREWS']])
    # red slide: a flat bolt with a straight edge that hooks under the stud's head, and the tab that shows in the bay
    W = d['W']; lid = p0 + .2; m = (uv(slide_outline() ^ rect((-20, 20), (-9, 16.01)), T0, T1) + lock(red_tab())) - uv(rect((-2.5, 2.5), (9.5, lid)), T0 - 1, T1 + 1) - uv(rect((-2.5, 2.5), (lid - .1, p1 + .2)), T0 - 1, T1 - .8)          # a thin lid hides the post of the spring
    edge = d['HOOK']; m = m - lock(mf.CrossSection([[(edge - 1, T0 - .2), (edge + 2.4, T0 - .2), (edge - 1, T0 + 3.2)]], mf.FillRule.EvenOdd).extrude(40).transform(np.array([[0, 0, 1, -20], [1, 0, 0, 0], [0, 1, 0, 0]], float))); pair(O, 'Lock_Slide', m, LW)
    sweep = lambda g, hi: uv(CS.batch_hull([slide_outline(g), slide_outline(g).translate((0, d['TRAVEL'] + .6))]), T0 - .1, hi)
    # body, glued and screwed into the strip; cover, screwed on from the inside
    head = uv(stadium(d['HEAD'] + 1.2, 0, 3.2), 0, 30); spring = rect((-2.6, 2.6), (9.3, p0 + .1)); box_ = rect(u, v).offset(-2, RND, 2, 32).offset(2, RND, 2, 32); m = uv(box_, d['TOP'] + .1, 40) ^ inside ^ rim(-.3); m = m ^ uv((m ^ uv(box_.offset(3), d['TOP'] + .9, 60)).transform(np.column_stack([LM.T, -LM.T @ LO])).project(), 0, 60)          # nothing thinner than 0.8 mm at its corners
    m = m - uv(rect((-W - .25, W + .25), (d['HOOK'] - .6, 60)), T0 - 1, T1 + .4) - uv(rect((-W + 1.2, W - 1.2), (d['HOOK'] - .6, 60)), T1 + .3, T1 + .7) - head - uv(spring, T1, T1 + .9) - bolt(1.25, 4, 9.2)
    tiny_p, tiny_n = tiny_screw(); m = m - Q.cylinder(tiny_p, tiny_n, -9.1, 1, 1.25); pair(O, 'Lock_Body', biggest(m), LW)          # lies on its flat inner side; the roof of the slide's channel is a bridge: its middle is 0.3 mm higher, so it has room to sag
    m = (uv(box_, d['END'], d['TOP'] + .05) ^ inside) + uv(rect((-2.1, 2.1), (p0, p1)), d['TOP'] - .5, T1 - 1.0) - wedge(.15) - uv(stadium(d['BOSS'] + .15, 0, d['LONG']), d['TOP'] - .1, 6) - uv(spring, T0 - .85, T0 + 1) - bolt(1.7, 0, 6) - bolt(3.0, 0, d['END'] + 1.9) - Q.cylinder(tiny_p, -tiny_n, 5, 9.2, 1.7); pair(O, 'Lock_Cover', biggest(m), LW)
    # silver button over the stud: a dished cap with a small dimple, in a flat round seat of the strip
    q, n = button_seat(); room = uv(stadium(6.0, 0, 1.0), 3, 30); pair(O, 'Button', lathe(q, n, button_shape()) - (room ^ Q.cylinder(q, n, -9, .15, 20)), n)
    O['Strip_Left'][0] = biggest(strip - room - Q.cylinder(q, n, -SEAT[1], 9, SEAT[0], seg=128) - sweep(.4, T1 + .2) - Q.cylinder(tiny_p, tiny_n, -.6, 6, 3.2) - Q.cylinder(tiny_p, tiny_n, -7.5, 1, 1.6) - bolt(1.6, 4, 8.6)); O['Strip_Right'][0] = both(O['Strip_Left'][0])
def stud(O):
    """oval plate with the wedge, on the floor of the recess; the stud is an M5 button head screw"""
    d = LOCK; f = TRAY['PAD']
    foot = uv(stadium(d['BOSS'] + d['TOP'] - d['STEEP'] + .44, 0, d['LONG']), -.5, .01)          # the wedge goes down into the plate: solids that only touch leave a hairline slit
    m = uv(stud_plate(), f, 0) + foot + wedge() - uv(CS.circle(d['NECK'] + .15, 48), f - 1, 9) - uv(CS.circle(8.2 / math.sqrt(3), 6), f - 1, 1.9) - add([lock(mf.Manifold.cylinder(6, 1.7, 1.7, 32).translate([q, 0, f - 1]) + mf.Manifold.cylinder(1.6, 1.7, 3.2, 32).translate([q, 0, -1.55]) + mf.Manifold.cylinder(3, 3.2, 3.2, 32).translate([q, 0, .02])) for q in (-14.0, 18.4)]); pair(O, 'Stud_Base', biggest(m), LW)

# ---------------------------------------------------------------------------------------------- front shell: rim under the back piece, recesses for the strips
def scarf(side, g):
    """half space on one side of the slanted joint between the two rims of the front shell"""
    n = np.array([-.62, .785, 0]); c = float(n @ [float(xsurf(TRAY['END'], 47.0, 4.0)), TRAY['END'], 0]); h = box((-400, 400), (-400, 400), (-400, 400)).trim_by_plane((n * side).tolist(), c * side + g / 2); return h if side > 0 else h + box((-400, 400), (-400, 400), (64.3, 400))          # only down at the corner: higher up the crown's rim runs on
def band_gap():
    """opening in the crown's rim for the middle band; its outer corner is cut at 45 degrees, so that the rim beside it does not start in the air in the printer"""
    a, b = LINK['MID'][0] - 1.2, LINK['MID'][1] + 1.2; return box((a, b), (-80, -52.0), (140, 200)) + CS([[(b - .01, -52.0), (b - .01, -80), (b + 28, -80)]], mf.FillRule.NonZero).extrude(60).translate([0, 0, 140])
def lips(O):
    """a rim on crown and sides that reaches under the back piece, with openings for the middle bands"""
    t0, t1 = WALL + TAPE, WALL + TAPE + LIP_T; z = 'lip'; m = (lay(t0, t1, z) ^ (seam(.6) - seam(-LIP))) + (lay(WALL - .5, t1, z) ^ (seam(6.0) - seam(FRONT_GAP - .001))) + (lay(WALL - .5, t1 - .8, z) ^ (seam(9.0) - seam(5.9))); m = m ^ left ^ box((-1, 200), (-90, 0), (30, 200)) ^ scarf(-1, .3); zc = S['CROWN_CUT']
    m = m - band_gap()
    for k, q in (('Crown', m.trim_by_plane([0, 0, 1], zc + .06)), ('Side', m.trim_by_plane([0, 0, -1], -zc + .06))): O[k + '_Left'][0] = O[k + '_Left'][0] + q; O[k + '_Right'][0] = O[k + '_Right'][0] + both(q)
def around(m, g, n=14):
    """m grown by about g on all sides"""
    i = np.arange(n) + .5; f = np.arccos(1 - 2 * i / n); t = math.pi * (1 + 5 ** .5) * i; return add([m] + [m.translate((g * np.array([math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b)])).tolist()) for a, b in zip(t, f)])
def keyhole(g=0.0): a, q = GUIDE['A'], LN + GUIDE['S']; f = lambda e, r: CS.circle(r, 48).translate((q + e, KSIGN * a)); return CS.batch_hull([f(0, GUIDE['R'] + .5 + g), f(3.0, GUIDE['R'] - .3 + g)])
def tray(O):
    """recess for the strip: a ledge glued behind the edge of the front shell, a step down, and a floor that carries the stud.  It ties side and jaw together"""
    d = TRAY; t0, t1 = WALL + TAPE, WALL + TAPE + LIP_T; f = d['FLOOR']; w = d['WALL']; z = 'lock'; rim = above(-1.2); zone = box((20, 200), (d['END'], 90), (-140, 64)); inner = seam(-LIP); T, pad = d['T'], d['PAD']
    glue = lay(WALL + .1, t1, z) ^ (seam(d['REACH']) - seam(FRONT_GAP)); ledge = lay(t0, t1, z) ^ (seam(.9) - seam(-LIP - w)); step_ = lay(t0, f + T, z) ^ (inner - seam(-LIP - w)); floor = lay(f, f + T, z) ^ inner ^ knee_box((LN + d['BACK'], 300), (-300, 300), (-300, 300))
    back_end = Q.slab(CS([[(-37.8, -140), (90, -140), (90, 64), (-9, 64), (-37.8, -20)]], mf.FillRule.EvenOdd), 20, 200)          # the rear end leans forward: room for the ear on the way in
    q = np.arange(-40, 45, .75); finger = prism(Y.outline([(e, Y.rim_z(e) + 7.5 * float(Y.step(-20, -8, e) * Y.step(20, 7, e))) for e in q] + [(44, -150), (-40, -150)])); m = (((glue + ledge) ^ box((20, 200), (d['END'] - 8, 90), (-140, 64)) ^ scarf(1, .3) ^ rim) + ((step_ + floor) ^ zone ^ rim ^ back_end)) - finger          # room for a finger behind the red tab
    seat = stud_plate(); m = m + ((uv(seat.offset(2.8, RND, 2, 32), pad - 3.2, pad) + (uv(seat.offset(2.8, RND, 2, 32), pad - 12, pad) - deep(f + T - .1, z))) ^ inner ^ rim); m = m - uv(seat.offset(.3, RND, 2, 32), pad, 12); slotted = lambda r, x: uv(stadium(r, x - 1.6, x + 1.6, 32), pad - 20, pad + 1); flat = lambda r, x: uv(stadium(r, x - 1.6, x + 1.6, 48), pad - 20, pad - 3.2); m = m - slotted(2.75, 0) - slotted(1.75, -14.0) - slotted(1.75, 18.4) - flat(6.3, 0) - flat(4.2, -14.0) - flat(4.2, 18.4)          # flat seats for the washers and nuts
    m = biggest(m); near = add([O['Side_Left'][0], O['Jaw'][0]]) ^ box((40, 140), (-62, 85), (-118, 70)); m = Q.eased(m, [near], .12); w = unit(np.array([.74, .63, .26])); m = m - add([near.translate((w * q).tolist()) for q in np.arange(.5, 16, .5)])          # so that it slides straight into the finished front shell from the inside
    grown = around(O['Knee_Rear_Left'][0], .9); M = Q.frame(unit(np.array([.92, -.38, -.10]))); hit = (lay(t1 - .8, t1 + .05, z) ^ grown).transform(np.column_stack([M, np.zeros(3)])); b = hit.bounding_box()          # where the hinge would leave less than 0.8 mm of the rim, the opening goes right through: no paper-thin skin
    m = biggest(m - grown - (hit.project().offset(2.2, RND, 2, 32).offset(-2.2, RND, 2, 32).extrude(b[5] - b[2] + 12).translate([0, 0, b[2] - 6]).transform(np.column_stack([M.T, np.zeros(3)])) ^ lay(0, t1 + .05, z))); up = unit([0, -.72, .69]); M = Q.frame(up); b = Q.turned(m, M).bounding_box(); below = lambda x, y, z, n, p: box(x, y, z).trim_by_plane(unit(n).tolist(), float(unit(n) @ p)); w = below((4, 14), (6, 16.05), (32, 39), [.62, 0, -1], [5.0, 0, 33.95]) + below((17, 30), (27.95, 42), (64, 80), [0, 1, -1], [0, 27.95, 74.0]); m = biggest(m - Q.turned(w.translate([(b[0] + b[3]) / 2, (b[1] + b[4]) / 2, b[2]]), M.T) - box((100, 125), (-42, -24), (24.9, 37.5)).trim_by_plane(unit([0, -.719, -.695]).tolist(), 3.37)); pair(O, 'Tray', m, up)          # as it lies in the printer: the seat for the stud and a piece of the ledge grow out of the wall as ramps;  the last cut takes off a lip of 0.2 mm that no nozzle can print
    # black guide with a keyhole for the strip's locating pin
    g = keyhole(); h = lambda c, a, b: knee_frame(c.extrude(b - a).translate([0, 0, a])); m = ((h(g.offset(3.4, RND, 2, 32), -30, 5) ^ lay(f - 3.0, f - .05, z)) - h(g, -30, 5)) - (h(g.offset(1.0, RND, 2, 32), -30, 5) ^ lay(f - 4, f - 2.2, z)); m = biggest(m); top = m.transform(np.column_stack([KM, -KM @ HA])).bounding_box()[5]; pair(O, 'Guide', m ^ knee_box((-90, 90), (-90, 90), (-60, top - .55)), -KN)          # flat top: it stands on it in the printer

# ---------------------------------------------------------------------------------------------- bands and what they are fixed to
STEPS = np.linspace(0, LINK['OPEN'], 34)
def two(c, k, a): p, q, w = motion(a)[k]; return c.translate((-np.asarray(p)).tolist()).rotate(-w).translate(np.asarray(q).tolist())          # an outline (F, z) carried along with the back piece or a band
def back(c, k, a): p, q, w = motion(a)[k]; return c.translate((-np.asarray(q)).tolist()).rotate(w).translate(np.asarray(p).tolist())          # what stands still, seen from the moving part
union = lambda c: CS.batch_boolean(list(c), mf.OpType.Add)
def bands2():
    """outlines of the middle band (its bar is level with the eyes on the head's side: it lies flat in the printer) and the side band, shut; and of the side band's springy finger and end stop"""
    d = LINK; e = d['EYE']; t = d['MID_EYE'] - d['MID_T']; w = unit(np.array([-(B1 - A1)[1], (B1 - A1)[0]])) * t; mid = (Q.bar(A1 + w, B1 + w, d['MID_T']) + circ(A1, d['MID_EYE']) + circ(B1, d['MID_EYE'])).offset(3.5, RND, 2, 48).offset(-3.5, RND, 2, 48); u = np.array([math.cos(math.radians(d['PSI'])), math.sin(math.radians(d['PSI']))]); v = np.array([u[1], -u[0]]); nose = A2 + u * (d['DISC'] + 1.5 - d['NOTCH'])
    side = (Q.bar(A2, B2, d['SIDE_H']) + circ(A2, d['DISC'], 128) + circ(B2, e)).offset(4, RND, 2, 48).offset(-4, RND, 2, 48) - (back(circ(nose, 1.7), 'side', d['OPEN']) + circ(nose, 1.9)); fl, ft = d['FINGER']
    finger = circ(nose, 1.5) + CS([[tuple(nose + u * a + v * b) for a, b in ((0, -1.5), (0, 0), (1.0, 2.5), (1.0, fl), (1.0 + ft, fl), (1.0 + ft, -.5), (1.4, -1.5))]], mf.FillRule.NonZero); root = nose + u * (1.0 + ft / 2) + v * (fl + 2.4); foot = Q.bar(root, root + v * 4, 3.4)
    b2 = motion(d['OPEN'])['side']; t = joints(d['OPEN'], SG)[1] - A2; t = t / np.hypot(*t); lead = np.array([t[1], -t[0]]); q = A2 + t * 17.0 + lead * (d['SIDE_H'] + 3.4); stop = circ(q, 3.4) - two(Q.bar(A2, B2, d['SIDE_H']), 'side', d['OPEN']).offset(.12, RND, 2, 24); return dict(mid=mid, side=side, finger=finger, foot=foot, stop=stop, root=root, stop_at=q, v=v)
def shifted(m, v, far, step_=1.5): return add([m.translate((np.asarray(v, float) * q).tolist()) for q in np.arange(0, far + .01, step_)])
SUNK = 1.9          # button heads of the side bands' screws lie this deep in the bands
def nut_x(): return LINK['SIDE'][0] + SUNK + 30 - 4.2          # seat of the lock nut on the M3 x 30 of the front joint, under the round cap
def crown_screws():
    """two countersunk screws through the middle of the crown's rim into the crown bracket: (seat, direction outwards)"""
    p = lambda x, depth: along(np.array([x, -55.5, 140.0]), [0, 0, 1], depth, -20, 50); return [(p(x, WALL + TAPE), slope(p(4.0, 0)) * [np.sign(x), 1, 1]) for x in (-4.0, 4.0)]
def side_screw():
    """one through the rim of the side into the side bracket"""
    q = np.array([along(np.array([97.0, -56.2, 84.0]), [1, -.35, .35], WALL + TAPE, -30, 40)]).reshape(3); return q, normal(q[1], q[2])
def swept(k, g=.7): C2 = bands2(); return union([two(C2[k], k, a).offset(g, RND, 2, 24) for a in STEPS])          # all that a band passes over
def side_pass(): x0, x1 = LINK['SIDE']; return Q.slab(swept('side'), x0 - .9, x1 + .9) ^ box((0, 200), (-90, -52.2), (60, 190))          # opening in the rim for the side band
def arms(O):
    d = LINK; C2 = bands2(); x0, x1 = d['SIDE']; xa, xb = d['MID']; axle = lambda p, a, b: rod(p, d['BORE'], a, b); pad = x1 + .4; sweep = {k: swept(k) for k in ('mid', 'side')}
    # bands, with holes along them like a strap
    at = lambda p, q, n, e: [p + (q - p) * t for t in (np.linspace(e, np.hypot(*(q - p)) - e, n) / np.hypot(*(q - p)))]; nm = np.array([0, *(B1 - A1)[::-1] * [1, -1]]); nm = unit(nm); m = Q.slab(C2['mid'], xa, xb) - axle(A1, 0, 50) - axle(B1, 0, 50) - add([Q.cylinder([x, *q], nm, -9, 9, 1.7, seg=32) for q in at(A1, B1, 4, 12.0) for x in (xa + 4.0, xb - 4.0)]); pair(O, 'Band', m, nm)
    m = Q.slab(C2['side'], x0, x1) - axle(A2, 60, 99) - axle(B2, 60, 99) - add([rod(q, 2.1, 60, 99, 32) for q in at(A2, B2, 5, 17.0)]) - rod(A2, 3.3, 60, x0 + SUNK) - rod(B2, 3.3, 60, x0 + SUNK); pair(O, 'Side_Band', m, [1, 0, 0])
    # side bracket: glued inside the front shell; the axle comes from outside, under the round cap
    s = O['Side_Left'][0]; near = s ^ box((60, 140), (-64, -8), (58, 114)); wall = shifted(near, [-1, 0, 0], 4.2, 1.05); rest = shifted(near, [1, 0, 0], 40, 2.0); zone = box((60, 140), (-59.6, -10), (66, 101)); free = Q.slab(sweep['side'], 60, pad - .05)
    base_ = wall ^ zone ^ Q.slab(union([Q.bar(A2, A2 + q, 11) for q in ([-14, 0], [14, 3], [-4, 12], [0, -8])]), 60, 140); parts = [rod(A2, 7.2, pad, 130), Q.cylinder([x1 + .5, *A2], Xp, 0, 4.4, 11.6, 7.2, seg=96), Q.slab(C2['foot'], x0 + .3, 130), Q.slab(C2['stop'].offset(1.6, RND, 2, 32), x1 + .8, 130), Q.slab(Q.bar(A2, C2['stop_at'], 3.0), 93, 130), Q.slab(Q.bar(A2, C2['root'], 3.0), 93, 130), base_]
    p, n = spot(s, *A2); c = CAP; seat = Q.cylinder(p, n, -c['IN'], 30, c['R'] + .2, seg=128); q, nl = side_screw(); lipscrew = Q.countersunk(q, nl, 3.0, 1.25, 9.0); xs = nut_x()
    m = (add(parts) - free + Q.slab(C2['stop'], x0 + .3, 130)) - rest + Q.slab(C2['finger'], x0 + .3, x1 + .2); m = m - axle(A2, 60, 140) - hexa(A2, xs, 140, 5.75) - lipscrew - seat; m = Q.eased(biggest(m), [near], .12); pair(O, 'Side_Bracket', m, [-1, 0, 0])
    hole = Q.cylinder([xs, *A2], Xp, 0, 40, 3.5) + seat + Q.countersunk(q, nl, 3.0, 1.7, 5.0); O['Side_Left'][0] = biggest(s - hole); O['Side_Right'][0] = both(O['Side_Left'][0])
    r = c['R']; up = unit(np.array([0, 0, 1.0]) - n * n[2]); sd_ = np.cross(up, n); m = Q.cylinder(p, n, -c['IN'] + .1, c['T'] - c['IN'] - .8, r, seg=128) + Q.cylinder(p, n, c['T'] - c['IN'] - .81, c['T'] - c['IN'], r, r - .8, seg=128); m = m - (Q.cylinder(p, n, .1, 9, r - 2.0, seg=128) - Q.cylinder(p, n, 0, 9, r - 2.8, seg=128)); t = unit(up + sd_); w = np.cross(t, n); g = [mf.Manifold.batch_hull([Q.cylinder(p + e * k, n, .1, 9, .45, seg=16) for k in (-r + 3.4, r - 3.4)]) for e in (t, w)]; pair(O, 'Cap', m - add(g), n)
    # crown bracket: under the crown, with ears beside each middle band; its rear end is flat, it stands on it in the printer
    BED = -60.2
    near = add([O['Crown_Left'][0], O['Crown_Right'][0]]) ^ box((-46, 46), (-66, -26), (138, 190)); near = near + add([(near ^ box((-1, 1), (-66, -26), (138, 190))).translate([q, 0, 0]) for q in (-.6, -.3, -.05, .05, .3, .6)])          # closes the hairline and the groove between the two crown halves, or the bracket would be split in the middle
    wall = shifted(near, [0, 0, -1], 4.4, 1.1); rest = shifted(near, [0, 0, 1], 24, 2.0); ears = [(xa - 3.4, xa - .35), (xb + .35, xb + 3.4)]; ear = CS.batch_hull([circ(A1, 5.2), circ((-45.0, 160.0), 4.0), circ((-38.0, 164.0), 3.0), circ((-51, 165), 4.0)]); free = Q.slab(sweep['mid'], xa - .3, xb + .3)
    m = (wall ^ box((-35.5, 35.5), (BED, -33.4), (138, 180))) + (whole(add([Q.slab(ear, *e) for e in ears]) ^ deep(WALL + 1.0, 'top') ^ box((0, 60), (BED, 0), (100, 200)))); scr = crown_screws(); m = m + add([Q.cylinder(q, -k, 2.0, 9.2, 4.2) for q, k in scr]); m = m - rest - free - both(free) - axle(A1, -60, 60) - whole(rod(A1, 3.2, xb + 3.4, 60))          # last: the way in for the screws of the bands
    hole = lambda r: add([Q.countersunk(q, k, 3.0, r, 8.2) for q, k in scr])
    m = Q.eased(biggest(m - hole(1.25) - rod(A1, 3.6, -xa + 3.4, xa - 3.4)), [near], .12); O['Crown_Bracket'] = [m, np.array([0, 1.0, 0]), 1]
    pass_ = side_pass(); O['Side_Left'][0] = biggest(O['Side_Left'][0] - pass_); O['Side_Right'][0] = both(O['Side_Left'][0])          # opening in the rim for the side band
    for k in ('Crown_Left', 'Crown_Right'): O[k][0] = biggest(O[k][0] - hole(1.7) - pass_ - both(pass_))

# ---------------------------------------------------------------------------------------------- back piece: two prints, the bracket of the middle bands, vent, shelf under the back of the skull
VENT = dict(Z=97.4, W=18.0, R=4.6, PANEL=(20.5, 60.0), TOP=-66.5)          # exhaust at the top of the panel; silver screws of the panel and on top
def rear_screws():
    """three silver screws that hold the back piece to its bracket: two on the panel, one on top"""
    x, z = VENT['PANEL']; a = along([x, -60.0, z], [0, -1, 0], 0, 0, 90); b = along([0, VENT['TOP'], 120.0], [0, 0, 1], 0, 0, 90); return [(a, slope(a)), (a * [-1, 1, 1], slope(a) * [-1, 1, 1]), (b, slope(b))]
def pill(g=0.0): w = VENT['W']; return CS.batch_hull([CS.circle(VENT['R'] + g, 48).translate((e, VENT['Z'])) for e in (-w, w)])
def slots(g=0.0): c = Y.ARCH.offset(-4.4 + g, RND, 2, 48) ^ rect((57.5 - g, 90), (-20, 16)); return c ^ CS([[(57.5 - g, -9), (90, -9), (90, 20), (75 - g, 20), (57.5 - g, 9 + g)]], mf.FillRule.EvenOdd)
def whole(m): return m + both(m)          # both halves
def rear_parts(O):
    rear = whole(O.pop('Rear_Left')[0]); z = 'top'; scr = rear_screws(); d = LINK; xa, xb = d['MID']; C2 = bands2(); wall_ = whole(deep(WALL + .1, z)); Z0 = VENT['Z']
    seats = add([screw_m3(p, k) for p, k in scr]); hole = Y.from_behind(pill(), -200, -60); sl = whole(Y.from_behind(slots(), -200, -40) ^ lay(-3, 1.3, 'half')); O['Rear_Shell'] = [biggest(rear - seats - hole - sl), unit([0, .275, .96]), 1]
    # bracket: plate behind the panel with ears beside the bands, and a spine up to the screw on top
    free = Q.slab(union([back(two(C2['mid'], 'mid', a), 'rear', a).offset(.7, RND, 2, 24) for a in STEPS]), xa - .3, xb + .3); ears = [(xa - 3.4, xa - .35), (xb + .35, xb + 3.4)]; ear = CS.batch_hull([circ(B1, 5.2), circ((-108, 122), 4.0), circ((-104.2, 87.0), 1.9)]); up = unit([0, .39, .92])          # the ears run down across the vent, behind its insert: in the printer they carry everything above the opening
    plate = lay(WALL + .1, 6.1, z) ^ (box((-1, 32), (-140, -60), (VENT['PANEL'][1] - 7.5, 121)) + box((-1, 8.65), (-140, -61.3), (100, 190))); p, k = scr[2]; q = along([0, -60.0, p[2] - 6.8], [0, -1, 0], 0, 0, 90); tip = mf.Manifold.batch_hull([Q.cylinder(p, k, -8.4, -WALL - .1, 5.2), Q.cylinder(q, slope(q), -6.1, -WALL - .5, 3.0)]); m = whole(plate + (Q.cylinder(*scr[0], -8.4, -WALL - .1, 5.2) + tip) ^ box((-1, 60), (-140, -61.0), (0, 200)) ^ deep(WALL + .1, z)); ears = whole(add([Q.slab(ear, *e) for e in ears]) ^ deep(WALL + .1, z))
    vent = Y.from_behind(pill(2.3), -200, -60) - whole(deep(4.1, z)) + Y.from_behind(pill(.3), -200, -60); over = Y.from_behind(pill(5.3) ^ rect((-20, 20), (99, 120)), -200, -60); low = lambda m, h: m.trim_by_plane((-up).tolist(), -h); vent = vent + low(over - whole(deep(4.1, z)), 59.4) + low(over, 57.5)          # the upper edge of the opening is level in the printer: a clean bridge
    m = m - vent + (ears - (vent - whole(deep(4.1, z)))) - free - both(free) - rod(B1, d['BORE'], -60, 60) - rod(B1, 3.9, -xa + 3.4, xa - 3.4) - whole(add([rod(B1 + [q, 0], 3.2, xb + 3.4, 60) for q in (0, -.8, -1.6)])) - add([screw_m3(p, k, nut=5.9) for p, k in scr]); O['Back_Bracket'] = [biggest(biggest(m).trim_by_plane(up.tolist(), 5.85)), up, 1]          # cut flat at the lower end: it stands on it
    v = lay(.4, 3.9, z) ^ Y.from_behind(pill(-.15), -200, -60); flange = lay(WALL + .1, 3.9, z) ^ Y.from_behind(pill(2.0), -200, -60); slits = [rect((-40, 40), (Z0 + a, Z0 + b)) ^ pill(-1.3) for a, b in ((.75, 9), (-9, -.75))]; m = whole(v + flange) - Y.from_behind(union(slits) - union([rect((e - .6, e + .6), (60, 130)) for e in (-10.8, 0, 10.8)]), -200, -60); O['Vent'] = [biggest(m), np.array([0, 0, 1.0]), 1]
    pair(O, 'Vent_Slot', biggest(lay(.35, 1.2, 'half') ^ Y.from_behind(slots(-.12), -200, -40)), [.55, -.83, 0])
NAPE = dict(X=52.0, Z=(-31.5, -8.0), PROFILE=((-31.5, 78.0), (-20.0, 88.5), (-8.0, 99.0)), C=-5.5, T=3.0, TOP=12.0)          # shelf at the back: half width, from, to, (height, radius) of its hollow, centre of that curve, thickness, top of the glue sheet
def hollow(e, z0, z1):
    """round hollow under the back of the skull, e mm larger"""
    d = NAPE; h, r = zip(*d['PROFILE']); f = np.polyfit(h, r, 2); z = np.linspace(z0, z1, 24); return CS([[(0, z0)] + [(float(np.polyval(f, max(q, h[0] - 7)) + e), float(q)) for q in z] + [(0, z1)]], mf.FillRule.EvenOdd).revolve(256).translate([0, d['C'], 0])
def nape(O):
    d = NAPE; z0, z1 = d['Z']; X = d['X']; block = box((-X, X), (-140, -30), (z0, z1)); w = whole(deep(WALL + .1, 'nape')); shell_ = (hollow(d['T'], z0, z1) - hollow(0, z0, z1)) ^ block
    floor = box((-X, X), (-140, -30), (z0, z0 + 2.4)) - hollow(0, z0, z1); ribs = add([box((x - 1.2, x + 1.2), (-140, -30), (z0, z1)) for x in np.linspace(-X + 1.2, X - 1.2, 8)]) - hollow(0, z0, z1); sheet = (w - whole(deep(5.0, 'nape'))) ^ box((-X, X), (-140, -60), (z0, d['TOP'])) - hollow(0, z0, z1) ^ box((-X, X), (-140, 0), (z0, 60))
    m = add([shell_, floor, ribs]) ^ w ^ above(-1.5); m = biggest(m + (sheet ^ w ^ above(-1.5))); O['Nape_Shelf'] = [m, np.array([0, 0, 1.0]), 1]

PLUGS = dict(Brow=('Side_Left', (66.83, 119.88, 80.42), (.444, .868, .220), 2.99, 4.9), Chin=('Jaw', (53.59, 138.78, -123.47), (.655, .731, -.192), 3.99, 6.0))          # the four open holes of the face: part, centre, axis, radius, radius of the cap
def ribbed_trim(O):
    """decoration on the pods where the old helmet had side rails: a framed panel with slanted ribs.  Its sides slope out to the base, so nothing can be clamped to it"""
    y, t = math.radians(1.5), math.radians(4.5); a = np.array([-math.sin(y) * math.cos(t), math.cos(y) * math.cos(t), math.sin(t)]); n = np.array([math.cos(y), math.sin(y), 0.0]); c = np.array([122.2, 57.0, 34.0]); put = lambda m: m.transform(np.column_stack([a, np.cross(n, a), n, c]))          # (along, up, out) on the flat seat of the pod
    cs = lambda l, w, cut: CS([[(l, w - cut), (l - cut, w), (cut - l, w), (-l, w - cut), (-l, cut - w), (cut - l, -w), (l - cut, -w), (l, cut - w)]], mf.FillRule.NonZero); layer = lambda l, w, cut, z: cs(l, w, cut).extrude(.01).translate([0, 0, z])
    plate = mf.Manifold.batch_hull([layer(37.5, 9.5, 2.5, .08), layer(37.5, 9.5, 2.5, 1.6), layer(36.1, 8.1, 1.9, 2.99)]); body = mf.Manifold.batch_hull([layer(32.2, 8.9, 2.6, 1.5), layer(30.6, 7.4, 2.2, 6.7), layer(29.8, 6.6, 1.9, 7.5)])
    lean = math.tan(math.radians(35)); h, w = 4.9, 2.3; pocket = CS([[(-w + lean * h, -h), (w + lean * h, -h), (w - lean * h, h), (-w - lean * h, h)]], mf.FillRule.NonZero).offset(-.8, RND, 2, 32).offset(.8, RND, 2, 32)
    cut = add([mf.Manifold.batch_hull([pocket.extrude(.01).translate([q, 0, 4.7]), pocket.offset(.25, RND, 2, 32).extrude(.01).translate([q, 0, 7.0]), pocket.offset(.75, RND, 2, 32).extrude(.01).translate([q, 0, 7.52])]) for q in (-20, -10, 0, 10, 20)])
    m = plate + body - cut - add([mf.Manifold.cylinder(7.4, 1.25, 1.25, 32).translate([q, 0, -1]) for q in (-25, 15)]) - add([mf.Manifold.cylinder(3, 1.6, 1.6, 32).translate([q, 0, 1.6]) for q in (-34.4, 34.4)])          # two screws from inside the pod; the dots at the ends are only for looks
    pair(O, 'Ribbed_Trim', put(m), n)
def plugs(O):
    """black caps for the open holes in brow and chin; from outside they look like button head screws"""
    for k, (host, c, a, r, R_) in PLUGS.items():
        a = unit(a); near = O[host][0] ^ Q.cylinder(c, a, -9, 9, R_ + .3); t = [(R.arrays(m)[0] - np.array(c)) @ a for m in (near - Q.cylinder(c, a, -10, 10, R_ - .3), near ^ Q.cylinder(c, a, -10, 10, r + .4))]; top = t[0].max() + .5; end = t[1].min() - .8
        m = Q.cylinder(c, a, end + .6, top, r - .14) + Q.cylinder(c, a, end, end + .61, r - .6, r - .14) + Q.cylinder(c, a, -.2, top, R_) + Q.cylinder(c, a, top - .01, top + 1.1, R_, R_ - 1.2); m = m - around(near, .08) - Q.cylinder(c, a, top - .1, top + 2, 1.85, seg=6); pair(O, 'Plug_' + k, biggest(m), -a)

# ---------------------------------------------------------------------------------------------- foam, rubber and screws: for fit checks and pictures, not printed
def rim(q):
    """everything above the lower edge of the strips, bay included, moved by q"""
    return keep(('rim', q), lambda: prism((Y.ABOVE - bay_line()).offset(q, RND, 2, 48)))
def bead():
    """the outside with a rounded rubber bead along the lower edge of strips and back piece, about 0.9 mm proud; and the outside itself, a hair larger"""
    a, e = Y.grid(.2, 142, -50, 4); n = Y.dirs(*np.meshgrid(a, e, indexing='ij')); r = np.concatenate([Y.radius(q) for q in np.array_split(n, 8)]); P = Y.C0 + n * r[..., None]; P[..., 0] = np.abs(P[..., 0]); d = np.full(r.shape, 9.0); near = (P[..., 2] < 18) & (P[..., 1] < 72); strip = near & ((P - HA) @ KS > LN); rear = near & ~strip
    for q, c, i in ((strip, Y.ABOVE - bay_line(), (1, 2)), (rear, Y.ABOVE_NAPE, (0, 2))):          # distance from the middle of the bead
        line = np.concatenate([np.concatenate([x + (y - x) * np.linspace(0, 1, max(2, int(np.hypot(*(y - x)) / .1)))[:, None] for x, y in zip(w, np.roll(w, -1, 0))]) for w in c.offset(-1.25, RND, 2, 48).to_polygons()]); d[q] = Y.cKDTree(line).query(P[q][:, i], distance_upper_bound=9.0)[0].clip(0, 9)
    h = .92 * (1 - .68 * np.clip((d - 1.35) / 1.0, 0, 1) ** 2); zone = box(*ZONES['rim']); return Y.star(r + h, a, e) ^ zone, Y.star(r + .02, a, e) ^ zone
PAD = dict(F=(-73.0, -35.0), T=9.0, UP=22.0, DROP=8.0, R=3.5, END=6.0)          # light pad on the inside of each strip: from, to, thickness, how far it reaches above and below the edge, roundness
def strip_pad():
    """a rounded cushion that follows the inside of the strip along its lower edge; it stays clear of the black wing of the hinge, which belongs to the back piece"""
    d = PAD; H, T, r = d['UP'] + d['DROP'], d['T'], d['R']; q = np.linspace(0, math.pi / 2, 9); c = [(x + r * math.cos(t + e), y + r * math.sin(t + e)) for x, y, e in ((T - r, H - r, 0), (r, H - r, math.pi / 2), (r, r, math.pi), (T - r, r, 1.5 * math.pi)) for t in q]; c = np.concatenate([np.linspace(c[i], c[(i + 1) % len(c)], 8 if i % 9 == 8 else 2, endpoint=False) for i in range(len(c))])
    F = np.linspace(*d['F'], 53); mid = sum(d['F']) / 2; half = (d['F'][1] - d['F'][0]) / 2 - d['END']; rings = []; R_ = Y.rim_z(F); G = R_[:, None] + np.linspace(1.0, d['UP'] + 1, 24); XO = xsurf(np.repeat(F, 24), G.ravel(), WALL + .15).reshape(G.shape)
    for f, zr, g, xo in zip(F, R_, G, XO):
        e = math.sqrt(max(1 - (max(abs(f - mid) - half, 0) / d['END']) ** 2, .02)); a, b = (c[:, 0] - T / 2) * e + T / 2, (c[:, 1] - H / 2) * e + H / 2; z = zr - d['DROP'] + b; x = np.where(z > g[0], np.interp(z, g, xo), xo[0] - .35 * (g[0] - z)) - a; rings.append(np.stack([x, np.full_like(x, f), z], 1))
    V = np.array(rings); m, n = V.shape[:2]; i = np.arange(m - 1)[:, None] * n; j = np.arange(n); k = (j + 1) % n; T_ = np.concatenate([np.stack([i + j, i + k, i + n + k], -1).reshape(-1, 3), np.stack([i + j, i + n + k, i + n + j], -1).reshape(-1, 3), np.stack([np.full(n, m * n), k, j], 1), np.stack([np.full(n, m * n + 1), (m - 1) * n + j, (m - 1) * n + k], 1)]); v = np.concatenate([V.reshape(-1, 3), V[0].mean(0)[None], V[-1].mean(0)[None]]).astype(np.float32)
    s = mf.Manifold(mf.Mesh(v, T_.astype(np.uint32))); s = s if s.volume() > 0 else mf.Manifold(mf.Mesh(v, T_[:, ::-1].astype(np.uint32))); lo = KNEE['REAR'][0][0] - KNEE['HEAD'][0]; g = 2.0
    return s - knee_box((-300, LN + 4), (-300, 300), (-300, 300)) - (plan([(-20, lo + 4), (LN + 7 + g, lo + 4), (LN + 13.5 + g, -66 - g), (-20, -66 - g)]) ^ above(-6.5 + g))
CHEEK = dict(T=(6.6, 10.9), R=3.2, LOW=(7.0, 3.0), OLD=[(-33, 0), (-6, -2), (32, -46), (30, -78), (12, -72), (-10, -52), (-33, -42)], ROLL=[(-28, -12), (-45, -25), (-51, -40), (-50, -90), (24, -90), (28, -62), (-8, -40)])          # cheek pad: thickness at its edge and in the middle, roundness, how far it reaches below the edge of the strip (behind the red tab, at the tab), outline of its middle and of the roll that shows
def cheek_pad():
    """the pad behind the recess plate.  It looks out behind and below the plate as a soft roll"""
    d = CHEEK; k = skin(); f = TRAY['FLOOR'] + TRAY['T'] + .1; p = Y.C0 + k.n * k.depth(f + 4)[..., None]; F, z = p[..., 1], p[..., 2]; rect_ = lambda a, b: CS([[(a, -200), (b, -200), (b, 200), (a, 200)]], mf.FillRule.EvenOdd); off = lambda q: Y.ABOVE.offset(q, RND, 2, 48)
    low = (off(d['LOW'][1]) + (off(d['LOW'][0]) ^ rect_(-90, -21))).offset(-5, RND, 2, 48).offset(5, RND, 2, 48); core = W.poly(d['OLD'], 7) ^ off(-6); line = (core + (W.poly(d['ROLL'], 7) ^ low).offset(-8, RND, 2, 48).offset(8, RND, 2, 48)).offset(6, RND, 2, 48).offset(-6, RND, 2, 48)
    near = (p[..., 0] > 30) & (F > -70) & (F < 50) & (z > -110) & (z < 20); s_ = np.full(F.shape, 9.0); s_[near] = Y.sd(line, F[near], z[near]); c_ = np.full(F.shape, 9.0); c_[near] = Y.sd(core, F[near], z[near]); R = d['R']; e = R - np.sqrt(R * R - (R - np.clip(-s_, 0, R)) ** 2); T = d['T'][0] + (d['T'][1] - d['T'][0]) * Y.step(1.0, -9.0, c_)
    return (Y.star(k.depth(np.round(f + e, 3)), k.a, k.e) - Y.star(k.depth(np.round(f + T - e, 3)), k.a, k.e)) ^ Q.slab(line.offset(-.15, RND, 2, 48), 40, 140)
def soft(O):
    """black foam tape on the rims, rubber trim on the lower edge, pads"""
    t0, t1 = WALL + .03, WALL + TAPE - .03; one = lambda k, m: O.__setitem__('Soft_' + k, [m, None, 1]); two_ = lambda k, m: (one(k + '_Left', m), one(k + '_Right', both(m))); band = lambda z: lay(t0, t1, z) ^ (seam(-.7) - seam(-LIP + .3)); part = lambda k: O[k][0].simplify(.05); hard = lambda *k: add([around(part(q + '_Left'), .35, 7) for q in k])
    m = (band('lip') ^ left ^ box((-1, 200), (-90, 0), (30, 200)) ^ scarf(-1, .6)) - band_gap() - side_pass(); one('Seal_Crown', whole(m))
    two_('Seal_Tray', biggest((band('lock') ^ box((20, 200), (-60, 90), (-140, 64)) ^ scarf(1, .6) ^ above(-4.3)) - around(part('Knee_Rear_Left'), 1.0, 7)))
    big, out_ = bead(); foot = big - deep(WALL + .9, 'rim'); skin_ = foot - (out_ - deep(WALL + .02, 'rim')); m = (((skin_ ^ (nape_above(1.1) - nape_above(-3.6))) + (foot ^ (nape_above(1.1) - nape_above(.05)))) ^ seam(-.5) ^ joint(-1, .25)) - hard('Knee_Rear') - around(part('Nape_Shelf'), .3, 7); one('Rear_Trim', whole(m))
    k = LOCK; lock_ = uv(rect((k['U'][0] - .4, k['U'][1] + .4), (-20, 60)), -20, 40) ^ deep(WALL, 'lock'); way = uv(rect((-k['W'] - .6, k['W'] + .6), (0, 60)), -5, k['SLIDE'][1] + .55)          # beside the lock the trim has no inner leg; it stays clear of the red tab
    m = ((((skin_ ^ (rim(1.1) - rim(-3.6))) + (foot ^ (rim(1.1) - rim(.05)))) ^ seam(-BACK_GAP - .05) ^ joint(1, .25)) - lock_ - way) - hard('Lock_Body', 'Lock_Cover', 'Knee_Strip', 'Knee_Rear') - around(part('Tray_Left'), .15, 7); two_('Strip_Trim', add([q for q in m.decompose() if q.volume() > 40]))
    d = NAPE; z0 = d['Z'][0] - 6; m = (hollow(-.12, z0, d['Z'][1]) - hollow(-8.5, z0, d['Z'][1])) ^ W.along_f(W.poly([(-47, -8.4), (47, -8.4), (44, -30), (24, -38), (-24, -38), (-44, -30)], 5), -140, -30)
    k = skin(); r = k.depth(.9); p = Y.C0 + k.n * r[..., None]; q = np.linspace(-51, 51, 69); end = np.sqrt(np.clip(1 - (np.maximum(np.abs(q) - 43, 0) / 8.4) ** 2, 0, 1)); low = lambda x: -37.5 - 9.0 * (np.abs(x) / 50) ** 2          # its lower edge is an arch too
    r = r - 4.5 * np.clip((low(p[..., 0]) + 9 - p[..., 2]) / 9, 0, 1.3) ** 2; top = Y.nape_z(q); mid = (top + low(q)) / 2; roll = CS([[(float(a), float(m_ + (t - m_) * e + 6 * (e > .5))) for a, m_, t, e in zip(q, mid, top, end)] + [(float(a), float(m_ + (b - m_) * e)) for a, m_, b, e in list(zip(q, mid, low(q), end))[::-1]]], mf.FillRule.NonZero)
    roll = (Y.star(r, k.a, k.e) ^ Y.from_behind(roll, -140, -52)) - nape_above(1.35) - hollow(-8.5, -60, 0) - around(part('Knee_Rear_Left'), .5, 7) - around(part('Knee_Rear_Right'), .5, 7)          # neck roll: the pad goes on round the shelf and shows below the arch
    one('Nape', biggest(m + roll - around(part('Nape_Shelf').simplify(.1), .25, 7)))
    fz = lambda p, r, x0, x1: Q.slab(W.poly(p, r), x0, x1)
    m = (lay(WALL + .2, WALL + 6.5, 'half') ^ Y.from_behind(W.poly([(33, 24), (70, 34), (66, 92), (33, 92)], 8), -200, -40)) - hard('Knee_Rear') - around(part('Nape_Shelf'), .4, 7) - around(part('Back_Bracket'), .4, 7); two_('Rear_Pad', biggest(m))
    two_('Strip_Pad', biggest(strip_pad() - around(part('Strip_Left'), .1, 7) - hard('Knee_Strip') - around(part('Knee_Rear_Left'), .6, 7) - around(part('Lock_Body_Left'), .3, 7) - around(part('Tray_Left'), 1.2, 7) - O['Soft_Strip_Trim_Left'][0] - around(O['Soft_Nape'][0], 1.0, 7)))
    m = cheek_pad() - hard('Tray', 'Chin_Mount') - lock(add([mf.Manifold.cylinder(30, r, r, 48).translate([q, 0, -34]) for q, r in ((0, 7.5), (-14.0, 5.0), (18.4, 5.0))])); two_('Pad_Cheek', biggest(m))
    B_, L_, H_ = Q.HEADS[58]; e = lambda q: mf.Manifold.sphere(1, 160).scale([B_ / 2 + q, L_ / 2 + q, H_ - 35 + q]).translate([0, HEAD[0], 35 + HEAD[1]]); m = (e(9) - e(2.5)) ^ add([W.poly([(x - 11, a), (x + 11, a), (x + 11, b), (x - 11, b)], 7).extrude(120).translate([0, HEAD[0], 76]) for x, a, b in ((-52, -32, 24), (-26, -45, 42), (0, -47, 52), (26, -45, 42), (52, -32, 24))]); one('Pad_Crown', m - around(part('Crown_Bracket'), .4, 7))
    d = REST; one('Pad_Forehead', (skull(d['GAP'] - .05) - skull(1.5)) ^ W.along_f(W.poly([(-d['X'] + .5, d['Z'][0] + .5), (d['X'] - .5, d['Z'][0] + .5), (d['X'] - .5, d['Z'][1] - .5), (-d['X'] + .5, d['Z'][1] - .5)], 6), 40, 130))
def screw(p, d, L, nut=None, head='button', r=1.5):
    """a metric screw: seat of its head, direction, length; nut: where the nut starts, and its height"""
    d = unit(d); k = r / 1.5; cap = ((2.85, 0), (2.85, -.45), (2.74, -.8), (2.5, -1.12), (2.05, -1.42), (1.5, -1.65)) if head == 'button' else ((1.5, 1.6), (3.0, 0)); low = cap[-1][1]
    m = Q.cylinder(p, d, -.01, L, r, seg=32) + lathe(p, d, [(a * k, b * k) for a, b in cap] + [(0, low * k), (0, (cap[0][1] + .01) * k)], 48) - Q.cylinder(p, d, (low - .5) * k, (low + 1.0) * k, 1.16 * k, seg=6)
    return m if nut is None else m + Q.cylinder(p, d, nut[0], nut[0] + nut[1] * .7, 3.17 * k, seg=6) + Q.cylinder(p, d, nut[0] + nut[1] * .7 - .01, nut[0] + nut[1], 2.75 * k, seg=48)
def cup(p, n): return Q.cylinder(p, n, -.48, .75, 4.6, 3.5, seg=64) - Q.cylinder(p, n, -.1, 2, 2.2, 3.3, seg=48)          # cup washer
def metal(O):
    M = lambda k, m: O.__setitem__('Metal_' + k, [m, None, 1]); two_ = lambda k, m: (M(k + '_Left', m), M(k + '_Right', both(m))); L = LINK; (x0, x1), (xa, xb) = L['SIDE'], L['MID']; k = KNEE; shown = lambda pts, nut, long=12: add([cup(p, n) + screw(p + n * .45, -n, long, (nut + .46, 2.4)) for p, n in pts])
    two_('Knee_Rear_Screws', shown([(p, KN) for p in knee_seats(-1)], 5.7)); two_('Strip_Screws', shown([(p, KN) for p in knee_seats(1)], 5.7)); M('Rear_Screws', shown(rear_screws(), 5.9, 10))
    a0, a3 = k['REAR'][0][0], k['REAR'][1][1]; two_('Knee_Rear_Axle', screw(HA + KA * (a0 - .8), KA, 50) + khex(a3 + .1, a3 + 2.9, 2.75) + kcyl(a3 + 2.89, a3 + 4.1, 2.75) + Q.cylinder(HA, KA, a0 - .8, a0, 2.9, seg=48) - Q.cylinder(HA, KA, a0 - .7, a0 - .1, 2.0, seg=48) + Q.cylinder(HA, KA, a0 - .8, a0, 1.5, seg=32))
    side_ = lambda p, a, d, *q: screw(np.array([a, *p]), [d, 0, 0], *q); two_('Crown_Axle', side_(A1, xb + 3.4, -1, 25, (20.9, 4.0))); two_('Back_Bracket_Axle', side_(B1, xb + 3.4, -1, 25, (20.9, 4.0))); two_('Front_Axle', side_(A2, x0 + SUNK, 1, 30, (nut_x() - x0 - SUNK, 4.0))); two_('Knee_Rear_Side_Axle', side_(B2, x0 + SUNK, 1, 12, (x1 + .4 + 3.6 - x0 - SUNK, 2.4)))
    p, n = tiny_screw(); two_('Strip_Small', screw(p - n * .6, -n, 8)); d = LOCK; two_('Lock_Screws', add([screw(LO + LU * u + LV * v + LW * (d['END'] + 1.9), LW, 6) for u, v in d['SCREWS']]))
    q = np.linspace(0, 1, 160); r = 1.9; mid = (d['SLIDE'][0] + d['SLIDE'][1]) / 2; c = np.stack([r * np.cos(q * 14 * math.pi), 9.7 + q * 8.3, mid + r * np.sin(q * 14 * math.pi)], 1); two_('Lock_Spring', lock(add([mf.Manifold.batch_hull([mf.Manifold.sphere(.28, 8).translate(a.tolist()), mf.Manifold.sphere(.28, 8).translate(b.tolist())]) for a, b in zip(c, c[1:])])))
    two_('Stud_Screws', add([screw(LO + LU * q, -LW, 10, (6.24, 2.4), 'flat') + Q.cylinder(LO + LU * q, -LW, 5.72, 6.23, 3.4, seg=48) for q in (-14.0, 18.4)])); st = LO + LW * d['UNDER']; two_('Stud', screw(st, -LW, 20, None, 'button', 2.5) + Q.cylinder(st, -LW, d['UNDER'] - 1.88, d['UNDER'] + 2.12, 4.6, seg=6) + Q.cylinder(st, -LW, d['UNDER'] + 6.73, d['UNDER'] + 11.7, 4.6, seg=6) + Q.cylinder(st, -LW, d['UNDER'] + 5.72, d['UNDER'] + 6.74, 5.0, seg=48))
    M('Crown_Rim_Screws', add([screw(q, -k, 8, None, 'flat') for q, k in crown_screws()])); q, n = side_screw(); two_('Side_Rim_Screw', screw(q, -n, 10, None, 'flat'))

HEAD = (-3.5, 1.0)          # the head sits this much further back and higher than in the first version: room for the glasses in front of the eyes
def skull(q=0.0): B_, L_, H_ = Q.HEADS[58]; return mf.Manifold.sphere(1, 160).scale([B_ / 2 + q, L_ / 2 + q, H_ - 35 + q]).translate([0, HEAD[0], 35 + HEAD[1]])          # a 58 cm head in its place, q mm larger
def dots(*p, r=.4): return mf.Manifold.batch_hull([mf.Manifold.sphere(r, 12).translate([float(c) for c in q]) for q in p])          # rounded solid between points
def seen(m, x): return m.transform(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]], float)).slice(float(x))          # cut at x, as an outline in (F, z)
FACE = ((21.5, 10.8), (33.2, 10.0))          # screws that hold the face to the sides (F, z), where a straight key reaches them from outside
def face_joint(O):
    """the face's ears are screwed to the sides here.  The old holes sat behind the side's own edge, where no key gets in: they are filled"""
    x, T = W.S['RECESS_X'], W.S['WALL']; e0 = x + W.S['EAR_IN']; e1 = e0 + W.S['EAR_THICK']; X = np.array([1.0, 0, 0]); at = lambda q, a: np.array([a, *q]); bolts = add([Q.cylinder(at(q, x), X, -T - 2, 9, 1.7) for q in FACE])
    s, j = O['Side_Left'][0], O['Jaw'][0]; s = biggest(s + add([Q.cylinder(at(q, x), X, -T, 0, 1.8) for q in W.FACE_SCREWS]) - bolts); f = add([Q.cylinder(at(q, e0), X, .02, e1 - e0 - .02, 3.3) for q in W.FACE_SCREWS]); h = add([Q.countersunk(at(q, e1), X, depth=5) for q in FACE]); j = biggest(j + f + both(f) - h - both(h)); O['Side_Left'][0], O['Side_Right'][0], O['Jaw'][0] = s, both(s), j
    m = Q.slab(CS.batch_hull([circ((20.6, 9.7), 5.2), circ((38.0, 9.2), 5.2)]) ^ seen(s, x - T / 2).offset(-.8, RND, 2, 32) ^ seen(j, (e0 + e1) / 2).offset(-.8, RND, 2, 32), x + .08, e0 - .08) - bolts; m = biggest(W.seated(m, [s, j], .1)); b = m.bounding_box(); O['Face_Spacer'] = [biggest(m ^ m.mirror([1, 0, 0]).translate([b[0] + b[3], 0, 0])), X, 2]          # both faces alike, so one file serves left and right
TEMPLE = dict(F=(27.0, 42.0), TOP=((91.7, 47.7), (81.7, 50.7)), LOW=((91.7, 17.0), (86.8, 8.5)), T=1.2, FLARE=3.5)          # guide for the glasses: from, to; upper lip and lower ramp from the floor to their ends (x, z); half the thickness; how much wider at both ends
def glasses_guide(O):
    """open channel at each side in which the temple of the glasses lies free.  The ramp below lifts the helmet onto the temple when it is put on; nothing holds the glasses, so they stay on the face.  Both ends are alike, so one file serves left and right"""
    d = TEMPLE; f0, f1 = d['F']; T = d['T']; up, low = d['TOP'], d['LOW']; a = up[0][0]; st = [(f0, .5, 1.0), (f0 + .6, 1.0, .92), (f0 + 6.5, 1.0, 0.0), (f1 - 6.5, 1.0, 0.0), (f1 - .6, 1.0, .92), (f1, .5, 1.0)]
    def wall(p, q): c = [W.along_f(CS.batch_hull([CS.circle(T * t, 24).translate((u[0], u[1] + u[2] * w * d['FLARE'])) for u in (p, q)]), f - .005, f + .005) for f, t, w in st]; return add([mf.Manifold.batch_hull([u, v]) for u, v in zip(c, c[1:])])
    m = wall((*up[0], 1), (*up[1], 1)) + wall((*low[0], -1), (*low[1], -1)) + wall((*low[0], -1), (*up[0], 1)) + W.along_f(W.poly([(a, 23.0), (98.0, 30.5), (104.0, 30.5), (104.0, 51.5), (a, 51.5)], 1.0), f0, f1)
    s = O['Side_Left'][0]; x = W.S['RECESS_X'] - W.S['WALL']; r_, L = W.S['PIN_D'] / 2 + W.S['JOINT_CLEARANCE'], W.S['PIN_DEEP'] + .3; m = m - add([Q.cylinder([x, (f0 + f1) / 2, z], [1.0, 0, 0], -L, 2, r_) for z in (Q.GUIDE[2] + 4.5, Q.GUIDE[3] - 4.5)]) - shifted((s ^ box((95, 125), (f0 - 2, f1 + 2), (14, 60))).simplify(.03), [1, 0, 0], 8, 2.0); O['Glasses_Guide'] = [biggest(Q.eased(biggest(m), [s.simplify(.02)], .1)), np.array([0, 1.0, 0]), 2]
def brow_cord(r, x=300): c = np.load(os.path.join(HERE, 'base', 'brow_cord.npz'))['way'].astype(float)[::4]; c = c[np.abs(c[:, 0]) < x]; return add([dots(a, b, r=r) for a, b in zip(c, c[1:])])          # the round cord in the forehead seam
REST = dict(Z=(66.5, 89.0), X=41.0, GAP=8.5, T=2.0, FOOT=18.0, ARM=27.0, RIB=1.1, TOP=82.0, PLAN=[(9.0, 143), (9.0, 137.2), (17.6, 129.0), (19.6, 118.0), (22.2, 118.0), (24.6, 128.0), (24.6, 143)])          # rest for the forehead: from, to; half its width; room for the foam; its thickness; where its two feet and its two arms stand (x); half the arms' thickness and how high they go
def forehead_rest(O):
    """light bridge behind the brow for the foam at the forehead.  It holds the head back, so that the glasses do not touch the front.  Glued to the inside of both sides; it also ties them together"""
    d = REST; z0, z1 = d['Z']; X = d['X']; near = (add([O['Side_Left'][0], O['Side_Right'][0]]) ^ box((-46, 46), (100, 155), (60, 96))).simplify(.03); wall = shifted(near, [0, -1, 0], 2.4, .8); rest = shifted(near, [0, 1, 0], 26, 2.0); plan_ = lambda c, a, b: c.extrude(b - a).translate([0, 0, a])          # outline in (x, F)
    plate = (skull(d['GAP'] + d['T']) - skull(d['GAP'])) ^ W.along_f(CS([[(-X, z0), (X, z0), (X, z1 - 6), (X - 6, z1), (6 - X, z1), (-X, z1 - 6)]], mf.FillRule.NonZero), 40, 130); arm = plan_(Q.bar((d['ARM'], 82.0), (d['FOOT'], 142.0), d['RIB']), z0, d['TOP']); foot = plan_(CS([d['PLAN']], mf.FillRule.NonZero).offset(-1.2, RND, 2, 32).offset(1.2, RND, 2, 32), z0, 80.0); cord = brow_cord(CORD['R'] + .7, 48) + add([dots(a, b, r=q + .5) for a, b, q in CORD['PLUGS'][:2]])
    m = plate + (whole(arm) - skull(d['GAP'] + .5)) + whole(foot - cord) - rest; O['Forehead_Rest'] = [biggest(Q.eased(biggest(m), [near], .12)), np.array([0, 0, 1.0]), 1]
def easier(O):
    """small changes inside the old front, so that its parts print without supports: wedges under edges that would start in the air, and a few tips cut flat"""
    w = dots((116, 13, 12.6), (122, 13, 12.6), (115.6, 20.3, 5.2), (118, 20.3, 5.0), (122, 20.3, 3.6), (116, 13, 5), (122, 13, 4)) + dots((51.5, 123.0, 67.0), (58.0, 122.0, 67.0), (52.0, 127.0, 71.5), (58.5, 125.5, 71.5), (52.0, 127.5, 66.0), (58.5, 126.0, 66.0)); s = biggest(O['Side_Left'][0] + w); O['Side_Left'][0], O['Side_Right'][0] = s, both(s)
    t = box((26, 33), (133, 139), (18.8, 21)); j, u = O['Jaw'][0], unit(np.asarray(O['Jaw'][1], float)); e = add([box((110.35, 112.75), q, (9, 40)) for q in ((15.7, 18.3), (24.6, 27.4), (36.4, 39.2))]).trim_by_plane(u.tolist(), float((R.arrays(j)[0] @ u).min())); O['Jaw'][0] = biggest(j - t - both(t) + e + both(e));          # three short posts on each ear, hidden behind the pods: the ears stand on the bed with them
    t = box((82, 86), (105, 108.3), (53, 54.45)); g = add([dots((x, 123.6, 68.0), (x, 128.8, 68.0), (x, 128.8, 62.8)) for x in (37.4, 38.0, 38.6)]); O['Brow'][0] = biggest(O['Brow'][0] - t - both(t) + g + both(g))
    t = box((90, 95.55), (34.5, 39), (135.9, 141)); c = biggest(O['Crown_Left'][0] - t); O['Crown_Left'][0], O['Crown_Right'][0] = c, both(c)
def chin_ends(O):
    """the ends of the chin cradle go down to its lower side, so that they lie on the bed too"""
    m = O['Chin_Cradle'][0]; f0 = W.DOOR['CHIN_F'][0]; c = m.transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0]], float)).slice(-(f0 + 9.0)) ^ rect((-120, 120), (-86, -40)); top = c.bounds()[3]; O['Chin_Mount_Left'][1] = O['Chin_Mount_Right'][1] = np.array([0, 0, -1.0]); O['Chin_Cradle'][0] = biggest(m + W.along_f(c, f0, f0 + 9.1).trim_by_plane(unit([0, 1, -1]).tolist(), float(unit([0, 1, -1]) @ [0, f0 + 5.0, top])))
def flat_feet(O):
    """parts with a curved underside are cut flat there, so that they stand well in the printer.  What they are glued or screwed to gets the missing layer instead: they still touch all over"""
    def cut(k, d, to=None, gap=.1):
        """cuts the part k flat, d above its lowest point; returns the layer by which `to`, the part it lies against, has to rise there"""
        m, up, _ = O[k]; u = unit(np.asarray(up, float)); h = float((R.arrays(m)[0] @ u).min() + d); keep, off = m.split_by_plane(u.tolist(), h); O[k][0] = biggest(keep)
        if k.endswith('_Left'): O[k[:-4] + 'Right'][0] = both(O[k][0])
        if to is None: return
        M = Q.frame(u); c = Q.turned(off, M).project(); b = c.bounds(); near = Q.turned(to, M) ^ box((b[0] - 1, b[2] + 1), (b[1] - 1, b[3] + 1), (h - d - 5, h + 1)); return Q.turned(add([near.translate([0, 0, float(q)]) for q in np.arange(.15, d + .5, .15)]) ^ c.extrude(d + 5).translate([0, 0, h - gap - d - 5]), M.T)          # its own thick wall, lifted in small steps: no loose films where the layer is thin
    s = biggest(O['Side_Left'][0] + cut('Side_Bracket_Left', 2.0, O['Side_Left'][0])); O['Side_Left'][0], O['Side_Right'][0] = s, both(s)
    p = cut('Knee_Rear_Left', .45, O['Rear_Shell'][0]); O['Rear_Shell'][0] = biggest(O['Rear_Shell'][0] + p + both(p)); cut('Crown_Bracket', .25); cut('Vent_Slot_Left', .6)
# ---------------------------------------------------------------------------------------------- thin feet for the printer: only in the STL files, they snap off after printing
FEET = dict(T=.86, GAP=.2, BITE=.3, TOOTH=.9, EVERY=4.5, PLATE=2.2, HIGH=.4, WINDOW=6.5)          # thickness of the walls; one layer of air under the part; how deep the teeth reach into it, their length and distance; base plate: how far it sticks out, its height; width of the openings that save plastic
def feet(m, up, paths, tall=34.0, base=None, every=None):
    """thin walls from the bed up to the underside of a part, along lines (points in the helmet, or x and y in the printer).  They end one layer below the part and hold it with small teeth only"""
    d = FEET; M = Q.frame(up); L = Q.turned(m, M); z0 = L.bounding_box()[2]; out = []; H = tall
    for p in paths:
        p = np.asarray(p, float); p = (p @ M.T)[:, :2] if p.shape[1] == 3 else p; lo, hi = p.min(0) - 5, p.max(0) + 5; near = (L ^ box((lo[0], hi[0]), (lo[1], hi[1]), (z0 - 1, z0 + tall + 1))).simplify(.01); up_ = lambda c, h: c.extrude(h).translate([0, 0, z0]) if c.area() > 0 else mf.Manifold(); under = near + near.translate([0, 0, -d['GAP']])
        lower = lambda w: add([q for q in w.decompose() if q.bounding_box()[2] < z0 + .05] or [mf.Manifold()]); line = union([Q.bar(a, b, d['T'] / 2) for a, b in zip(p, p[1:])]); t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; on = lambda s: np.array([np.interp(s, t, p[:, i]) for i in (0, 1)]); way = lambda s: unit(on(min(s + .4, t[-1])) - on(max(s - .4, 0)))
        turn = lambda s: np.array([[*way(s)], [-way(s)[1], way(s)[0]]]); across = lambda s, c, w: c.extrude(w).translate([0, 0, -w / 2]).transform(np.column_stack([np.array([[way(s)[0], 0, -way(s)[1]], [way(s)[1], 0, way(s)[0]], [0, 1.0, 0]]), [*on(s), z0]]))          # outline (along the line, up) made solid across the line
        def room(s): h = near.ray_cast([*on(s), z0 - .5], [*on(s), z0 + tall]); return min([q.position[2] for q in h] or [z0 + tall]) - z0
        r_ = np.array([q if q < tall - .01 else 0.0 for q in map(room, np.linspace(0, t[-1], 60))]); H = min(tall, (r_.max() or tall) + 1.0); top = mf.Manifold()
        if len(p) == 2: e = np.linspace(-t[-1] / 2, t[-1] / 2, 60); top = across(t[-1] / 2, CS([[(-t[-1] / 2 - 2, H + 1), (-t[-1] / 2 - 2, r_[0] + .2), *zip(e, np.where(r_ > 0, r_ + .2, 0)), (t[-1] / 2 + 2, r_[-1] + .2), (t[-1] / 2 + 2, H + 1)]], mf.FillRule.NonZero), 4)          # nothing above the underside, nor beside the part
        n = max(1, int(round((t[-1] - 1.0) / (every or d['EVERY'])))); teeth = [Q.bar(on(s) - way(s) * d['TOOTH'] / 2, on(s) + way(s) * d['TOOTH'] / 2, d['T'] / 2 - .01) for s in np.linspace(.5, t[-1] - .5, n + 1)]; w = d['WINDOW']; holes = []
        for s in np.arange((t[-1] % (w + 3.5)) / 2 + (w + 3.5) / 2, t[-1] - w / 2 - 1.0, w + 3.5):
            h = min(room(max(s + q, 0)) for q in (-w / 2, 0, w / 2)) - 1.6
            if h - w / 2 > 1.2: holes.append(across(s, CS([[(-w / 2, d['HIGH']), (w / 2, d['HIGH']), (w / 2, h - w / 2), (0, h), (-w / 2, h - w / 2)]]), 6))
        plate = up_(line.offset(base or d['PLATE'], RND, 2, 32), d['HIGH']) - under - up_(near.slice(z0 + .1).offset(.25, RND, 2, 24), 1); out.append(lower(up_(line, H) - under - top) - add(holes or [mf.Manifold()]) + lower(up_(union(teeth), H) - near.translate([0, 0, d['BITE']]) - top.translate([0, 0, d['BITE'] + .2])) + plate)
    m = Q.turned(add(out), M.T); assert m.volume() > 0; return m
def ribs(m, up, step=6.0, flat=38.0, low=.55, high=16.0):
    """lines (x and y in the printer) under every place of the underside that is flatter than this and close above the bed"""
    L = Q.turned(m, Q.frame(up)); b = L.bounding_box(); z0 = b[2]; mid = np.array([(b[0] + b[3]) / 2, (b[1] + b[4]) / 2]); r = np.hypot(b[3] - b[0], b[4] - b[1]) / 2; t = np.arange(-r, r, .4); out = []
    for a in np.arange(-r, r, step):
        ok = []
        for q in t: h = L.ray_cast([mid[0] + q, mid[1] + a, z0 - 1.0], [mid[0] + q, mid[1] + a, z0 + high]); h = min(h, key=lambda e: e.position[2]) if h else None; ok.append(h is not None and low < h.position[2] - z0 < high and -h.normal[2] > math.cos(math.radians(flat)))
        i = np.where(ok)[0]; out += [[(mid[0] + t[g[0]], mid[1] + a), (mid[0] + t[g[-1]], mid[1] + a)] for g in np.split(i, np.where(np.diff(i) > 5)[0] + 1) if len(g) > 6]
    return out
def break_off(O):
    """the feet of the parts that would otherwise stand on a small tip or start in the air"""
    P = {}; m, up, _ = O['Rear_Shell']; M = Q.frame(up); L = Q.turned(m, M); b = L.bounding_box(); L = (L ^ box((b[0], b[3]), (b[1], b[4]), (b[2] - 1, b[2] + 16))).simplify(.02); rim = []
    for x in np.linspace(-62, 62, 32): v = R.arrays(L ^ box((x - .15, x + .15), (-300, 300), (-300, 300)))[0]; i = int(np.argmin(v[:, 2])); rim.append((x, v[i, 1] + .4))          # the lowest line of the arched rim
    v = VENT; P['Rear_Shell'] = feet(m, up, [rim]) + whole(add([box((x - .43, x + .43), (-140, -60), (v['Z'] - v['R'] - .4, v['Z'] + v['R'] + .4)) for x in (0, 9)]) ^ lay(.25, 2.4, 'half'))          # and three thin posts in the opening of the grille
    P['Tray_Left'] = feet(*O['Tray_Left'][:2], [[(89.3, -22.9), (100.9, -22.9), (100.9, -15.7), (101.4, -8.0), (102.3, 3.4)]]); t = feet(*O['Jaw'][:2], [[(26.3, 136.4, 18.8), (31.9, 135.7, 18.8)]]); P['Jaw'] = t + both(t); P['Mount_Left'] = feet(*O['Mount_Left'][:2], [[(0, 126.3, 111.3), (0, 135.9, 114.9)]])
    for k in ('Side_Bracket', 'Knee_Rear'): m, up, _ = O[k + '_Left']; P[k + '_Left'] = feet(m, up, ribs(m, up), base=.5, every=9.0)          # their glue faces lie just above the bed: thin ribs carry them
    for k in ('Tray', 'Mount', 'Side_Bracket', 'Knee_Rear'): P[k + '_Right'] = both(P[k + '_Left'])
    return P
def front_screws(O):
    """screws of the front that were there before: face to sides (from outside, under the pods) and pods (from inside)"""
    S = W.S; x = S['RECESS_X']; e = x + S['EAR_IN'] + S['EAR_THICK']; X = np.array([1.0, 0, 0]); m = add([screw(np.array([e, *q]), -X, 12, (e - x + 3.2, 2.4), 'flat') for q in FACE] + [screw(np.array([x + 1.4, *q]), X, 10) for q in Q.POD_SCREWS]); O['Metal_Face_Screws_Left'] = [m, None, 1]; O['Metal_Face_Screws_Right'] = [both(m), None, 1]

CORD = dict(R=2.7, PLUGS=(((38.6, 121.0, 72.6), (38.6, 121.0, 72.6), 3.6), ((26.6, 123.6, 65.0), (27.4, 122.8, 69.5), 2.8), ((77.3, 108.4, 62.6), (81.5, 104.6, 62.8), 4.2), ((86.9, 88.7, 74.2), (91.8, 83.6, 75.0), 3.4), ((109.6, 8.4, 14.6), (109.6, 8.4, 14.6), 3.6)))          # radius; short ends of the cord that fill five small holes on each side: from, to, radius
def brow_seal(O):
    """soft round cord in the seam between brow and sides, pressed in from the inside (its way: base/make_cord.py), and short ends of it in small holes; drawn as it lies when it is pressed in"""
    c = np.load(os.path.join(HERE, 'base', 'brow_cord.npz'))['way'].astype(float)[::4]; bar_ = lambda a, b, r, n=20: mf.Manifold.batch_hull([mf.Manifold.sphere(r, n).translate(list(map(float, q))) for q in (a, b)]); ends = [bar_(*q, 32) for q in CORD['PLUGS']]; out = []
    for m in [add([bar_(a, b, CORD['R']) for a, b in zip(c, c[1:])])] + ends + [both(q) for q in ends]:
        b = np.array(m.bounding_box())
        for p, *_ in O.values():
            a = np.array(p.bounding_box())
            if (a[:3] < b[3:]).all() and (b[:3] < a[3:]).all(): m = m - p.simplify(.02)
        out.append(biggest(m))
    O['Soft_Seal_Brow'] = [add(out), None, 1]

SOLID = ('Band', 'Side_Band', 'Side_Bracket', 'Crown_Bracket', 'Back_Bracket', 'Knee', 'Lock', 'Stud', 'Tray', 'Guide', 'Chin')          # parts that carry load: 6 walls and full infill
ORDER = 'Crown Side Jaw Brow Face_Spacer Pin Mount Pod Tab Ribbed_Trim Plug_Brow Plug_Chin Forehead_Rest Glasses_Guide Chin_Cradle Chin_Mount Fan_Seat Cable_Clip Crown_Bracket Side_Bracket Cap Band Side_Band Rear_Shell Back_Bracket Nape_Shelf Vent Vent_Slot Knee_Rear Strip Knee_Strip Lock_Body Lock_Slide Lock_Cover Button Tray Stud_Base Guide'.split()          # numbers of the parts: in front of the file names and in the exploded view
def number(k): return ORDER.index(k.removesuffix('_Left').removesuffix('_Right')) + 1
def folder(k): return 'solid_6_walls' if k.startswith(SOLID) else 'shell_3_walls'
def named(k): return k[:-4] + 'Right' if k.endswith('Left') else k[:-5] + 'Left' if k.endswith('Right') else k          # name of the file: left and right are the wearer's
def make(say=lambda *a: None):
    O = base(); mend(O); easier(O); face_joint(O); say('front'); r, s = shells(O); O['Rear_Left'] = [r, None, 1]; pair(O, 'Strip', s, [0, -.719, -.695]); say('shells'); knee(O); locks(O); stud(O); say('hinges and locks'); lips(O); tray(O); say('recess'); arms(O); say('bands'); rear_parts(O); nape(O); flat_feet(O); say('back piece'); W.chin(O); chin_ends(O); glasses_guide(O); forehead_rest(O); plugs(O); ribbed_trim(O); soft(O); metal(O); front_screws(O); brow_seal(O); say('soft parts and screws'); return {k: v for k, v in O.items() if not k.startswith('_')}
FRONT = ('Jaw', 'Side_L', 'Side_R', 'Crown_L', 'Crown_R', 'Brow', 'Mount', 'Pod', 'Tab')          # old shapes with many small triangles: a file 0.02 mm coarser is half as big
def as_written(q):
    """the part as its file will hold it.  Rounding the corners can fold tiny triangles or leave flat slivers on an edge: they are taken out until every edge has exactly two sides"""
    for e in (0, .004, .008, .012, .016, .02, .03):
        V, T = R.arrays(q.simplify(e) if e else q); u, i = np.unique(V.astype(np.float32), axis=0, return_inverse=True); T = i.reshape(-1)[T]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; k = mf.Manifold(mf.Mesh(u, T.astype(np.uint32)))
        if k.status() != mf.Error.NoError: continue
        k = biggest(k); V, T = R.arrays(k); u, i = np.unique(V.astype(np.float32), axis=0, return_inverse=True); T = i.reshape(-1)[T].astype(np.int64); a, b = [np.concatenate([T[:, x] * len(u) + T[:, y] for x, y in o]) for o in (((0, 1), (1, 2), (2, 0)), ((1, 0), (2, 1), (0, 2)))]
        if len(np.unique(a)) == len(a) and np.array_equal(np.sort(a), np.sort(b)) and abs(k.volume() / q.volume() - 1) < .01: return k
    raise ValueError('this file would not be closed')
if __name__ == '__main__':
    t0 = time.time(); say = lambda *q: print('%5.0fs' % (time.time() - t0), *q, flush=True); O = make(say); out = os.path.join(HERE, 'print_parts'); os.makedirs(out, exist_ok=True); os.makedirs(os.path.join(HERE, 'checks'), exist_ok=True)
    for d, _, fs in os.walk(out): [os.remove(os.path.join(d, f)) for f in fs]
    for f in ('shell_3_walls', 'solid_6_walls'): os.makedirs(os.path.join(out, f), exist_ok=True)
    ix = {}; extra = break_off(O)
    for k, (m, up, n) in O.items():
        if k.startswith(('Soft_', 'Metal_')): continue
        m = O[k][0] = Q.clean(m); assert m.volume() > 0, k + ' is empty'; q = Q.laid(m, up); j = named(k); f = '%s/%02d_%s' % (folder(k), number(k), j) + ('_x%d' % n if n > 1 else '') + '.stl'; w = Q.laid(Q.clean(m + extra[k]), up) if k in extra else q; Q.write_stl(os.path.join(out, f), as_written(w.simplify(.02 if k.startswith(FRONT) else .006))); b = w.bounding_box()
        ix[j] = dict(file=f, count=n, size=[round(b[3] - b[0], 1), round(b[4] - b[1], 1), round(b[5], 1)], cm3=round(q.volume() / 1000, 2), **(dict(feet_cm3=round(extra[k].volume() / 1000, 2)) if k in extra else {})); print('%-20s x%-2d %6.1f x %6.1f x %6.1f  %7.1f cm3  pieces %d %s' % (j, n, *ix[j]['size'], q.volume() / 1000, len(q.decompose()), '' if max(ix[j]['size']) <= 250 else 'TOO LARGE'))
    json.dump(dict(link=LINK, knee=KNEE, lock=LOCK, parts={k: ix[k] for k in sorted(ix, key=lambda k: (number(k), k))}), open(os.path.join(out, 'parts_index.json'), 'w'), indent=1)
    pickle.dump({k: (*R.arrays(m), up, n) for k, (m, up, n) in O.items()}, open(os.path.join(HERE, 'checks', 'parts.pkl'), 'wb'), 4); pickle.dump({k: R.arrays(m) for k, m in extra.items()}, open(os.path.join(HERE, 'checks', 'feet.pkl'), 'wb'), 4); say('written')
