#!/usr/bin/env python3
"""Reverse-opening, strap-free Ronin helmet.   python3 reverse_open.py     (about 2 minutes, writes print_parts/)

The face is fixed.  Everything behind the ears is a door on a HIDDEN four-bar linkage under the crown: it moves back first, then up.
Each side has one lock lever with two teeth.  Its button does nothing until it is turned a quarter turn.
Shell and face come from base/base_parts.npz (approved outer shape, no opening mechanism in it).  Chin cradle, nape shelf and face mounting come
from ../ronin_rear_open/rear_open.py.  All sizes of the mechanism are in LINK and LOCK.
Axes: x = wearer's left, F = forward from the ear canal, z = up.  Millimetres.
PROTOTYPE OF A MECHANISM.  NOT protective headgear.  Outer surface: "Devtac Ronin Respirator Helmet" by Just/SDA, CC-BY-4.0, changed."""
import json, math, os, pickle, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'ronin_rear_open'))
import numpy as np, manifold3d as mf, shapely
from shapely.geometry import Polygon, LineString, Point, box as rect
from shapely.affinity import affine_transform
import rear_open as W
R, Q, S = W.R, W.Q, W.S; Xp = W.Xp; add, box, both, side = W.add, W.box, W.both, W.side; FC, FD = W.FC, W.FD

LINK = dict(
    A1=(-29.4, 167.0), B1=(-69.8, 146.1),       # rear link: joint under the crown, joint in the door (F, z), door shut
    A2=(-12.0, 166.9), B2=(-42.7, 137.9),       # front link
    OPEN=84.0,                                  # how far the door turns
    PATH1=[(-29.4, 167), (-27.4, 161.5), (-27.6, 157.5), (-31, 154.2), (-37, 152.6), (-52, 152), (-63, 151), (-69.8, 146.1)],         # middle lines of the bent links
    PATH2=[(-12, 166.9), (-12, 158), (-15, 152.8), (-21, 146.3), (-26, 142.6), (-33, 141.8), (-39, 141), (-42.7, 137.9)],
    HALF=6.5, HUB=5.2, FREE=0.7,                # half width of a link, radius round a joint, room to everything it passes
    X1=3.5, PL=(3.9, 7.9), X2=(8.3, 14.3),      # layers across: rear link in the middle, plates, front link as a pair outside
    LEAF=17.5, LEAF_T=5.0, BORE=1.6)            # glue leaves under the skin; joint holes for M3
LOCK = dict(Z=59.0, TEETH=(46.0, 72.0), LEVER_H=40.0, TONGUE=(37.5, 80.5), BUTTON=(-12.5, 5.6), OUT=1.4, PRONG=4.2, EMERGENCY=(-13.0, 73.5))
DOOR_PARTS = ('Door_Back', 'Door_Nape', 'Door_Top', 'Hinge_Door', 'Striker', 'Nape_Shelf'); LINKS = ('Link_Rear', 'Link_Front')

# ============================================================================================ how it moves
A1, A2, B1, B2 = [np.array(LINK[k], float) for k in ('A1', 'A2', 'B1', 'B2')]
def pose(deg):
    """where the two door joints are when the door has turned by deg"""
    l1, l2 = np.hypot(*(B1 - A1)), np.hypot(*(B2 - A2)); d = B2 - B1; L = np.hypot(*d); a = math.atan2(d[1], d[0]) - math.radians(deg); v = L * np.array([math.cos(a), math.sin(a)]); e = A2 - v - A1; D = np.hypot(*e)
    q = (D * D + l1 * l1 - l2 * l2) / (2 * D); h = math.sqrt(max(l1 * l1 - q * q, 0)); m = A1 + e * q / D; w = np.array([-e[1], e[0]]) / D * h; b = [m + w, m - w][SIDE]; return b, b + v
SIDE = 0
if np.hypot(*(pose(0)[0] - B1)) > 0.5: SIDE = 1
def turn(a, b): return math.atan2(b[1], b[0]) - math.atan2(a[1], a[0])
def motion(deg):
    """(pivot, moved to, clockwise angle in degrees) of the door, the rear and the front link"""
    b1, b2 = pose(deg); w = lambda t: (math.degrees(t) + 180) % 360 - 180
    return dict(door=(B1, b1, deg), rear=(A1, A1, w(-turn(B1 - A1, b1 - A1))), front=(A2, A2, w(-turn(B2 - A2, b2 - A2))))
def move3(m, k, deg):
    p, q, a = motion(deg)[k]; return m.translate([0, -p[0], -p[1]]).rotate([-a, 0, 0]).translate([0, q[0], q[1]])
def move2(g, k, deg, back=False):
    p, q, a = motion(deg)[k]; t = math.radians(a); c, s = math.cos(t), math.sin(t)
    if back: p, q, s = q, p, -s
    return affine_transform(g, [c, s, -s, c, q[0] - c * p[0] - s * p[1], q[1] + s * p[0] - c * p[1]])
def group(k): return 'door' if k.startswith(DOOR_PARTS) else 'rear' if k.startswith('Link_Rear') else 'front' if k.startswith('Link_Front') else None
def placed(k, m, deg): return m if not deg or not group(k) else move3(m, group(k), deg)

# ============================================================================================ parts without a mechanism
def base():
    f = np.load(os.path.join(HERE, 'base', 'base_parts.npz')); out = {}
    for k in sorted({q.split('|')[0] for q in f.files}):
        t = f[k + '|t'].astype(np.int64); i = f[k + '|m']; v = f[k + '|v'].astype(np.float64) * 0.004 + i[:3]; t = np.stack([t[:, 0], t[:, 0] + t[:, 1], t[:, 0] + t[:, 2]], 1); out[k] = [mf.Manifold(mf.Mesh(v.astype(np.float32), t.astype(np.uint32))), i[3:6], int(i[6])]
    return out
def biggest(m): return max(m.decompose(), key=lambda q: q.volume())

# ============================================================================================ hidden hinge
def to2(m, x):
    """section at x as a shape in (F, z)"""
    c = m.transform(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]], float)).slice(x); return shapely.union_all([Polygon(q).buffer(0) for q in c.to_polygons() if len(q) > 3])
def cs(g):
    g = g.buffer(0); gs = getattr(g, 'geoms', [g]); return mf.CrossSection([np.array(r.coords)[:-1] for p in gs if p.geom_type == 'Polygon' and p.area > 0.5 for r in (p.exterior, *p.interiors)], mf.FillRule.EvenOdd)
def slabs(g, *xs): return add([Q.slab(cs(g), a, b) for a, b in xs])
def main(g, p):
    """the piece of a shape that holds the point p"""
    return next(q for q in getattr(g, 'geoms', [g]) if q.buffer(.01).contains(Point(p)))
def round2(g, r): return g.buffer(-r).buffer(2 * r).buffer(-r)
def hinge(O):
    d = LINK; end = d['OPEN']; steps = np.concatenate([np.linspace(0, 8, 17), np.linspace(9.5, end, 50)]); two = lambda ks: shapely.union_all([to2(O[k][0], x) for k in ks for x in (1.0, 6.0, 13.0)]).intersection(rect(-100, 100, 45, 190))
    crown, top = two(('Crown_Left',)), two(('Door_Top', 'Door_Back')).intersection(rect(-140, 100, -30, 190)); un = shapely.union_all; hub = lambda p: Point(p).buffer(d['HUB'], 48)
    seen = lambda g, k, by=None: un([move2(move2(g, by, a) if by else g, k, a, True) for a in (*steps, *((end + 1, end + 2, end + 3) if by is None else ()))])          # what a part meets in its own frame
    skull = affine_transform(Point(0, 0).buffer(1, 64), [107, 0, 0, 101, 0, 40])          # a 58 cm head sitting 5 mm up, and 3 mm of foam
    def link(path, k, a, b):
        blocked = un([seen(crown, k), seen(top, k, 'door')]).buffer(d['FREE']).union(un([move2(skull, k, a, True) for a in steps])); g = LineString(path).buffer(d['HALF'], 32).union(hub(a)).union(hub(b)); return round2(main(g.difference(blocked), a), 0.8).union(Point(a).buffer(4.2)).union(Point(b).buffer(4.2))
    l1, l2 = link(d['PATH1'], 'rear', A1, B1), link(d['PATH2'], 'front', A2, B2)
    # plates that carry the joints: whatever the door never touches, and the other way round
    swept = lambda g, k, more=(): un([move2(g, k, a) for a in (*steps, *more)])
    front = un([hub(A1), hub(A2), Polygon([(-33.5, 163), (-12, 161), (6, 164), (28, 168), (28, 180), (-34.6, 180)])]).difference(swept(top, 'door').buffer(d['FREE']))
    front = main(front, A1); body = un([hub(B1), hub(B2), Polygon([(-75, 142), (-44, 133), (-38.5, 138), (-40, 170), (-79, 170), (-79, 143)])]); plate_d = main(body.difference(seen(front.union(crown), 'door').buffer(d['FREE'])), B1).union(Point(B2).buffer(4.2)); plate_d = main(round2(plate_d, .5), B1)
    # middle layer: webs between the plates, cut free by the rear link's own sweep; they are its end stops
    web_f = front.difference(swept(l1, 'rear', (-1.0, end + 1.0)).buffer(0.4)).difference(swept(top.union(plate_d), 'door').buffer(d['FREE']))
    web_f = un([q for q in getattr(web_f, 'geoms', [web_f]) if q.area > 25])
    in_d = un([move2(move2(l1, 'rear', a), 'door', a, True) for a in (-1.0, *steps, end + 1.2)]); web_d = plate_d.difference(in_d.buffer(0.35)).difference(seen(front.union(crown), 'door').buffer(d['FREE'])); web_d = un([q for q in getattr(web_d, 'geoms', [web_d]) if q.area > 25])
    # outside layer: only where the front pair of links never comes
    out_f = Polygon([(-34, 160), (30, 160), (30, 180), (-34, 180)]).difference(swept(l2, 'front', (-1.5, end + 0.7)).buffer(0.35)).difference(swept(top.union(plate_d), 'door').buffer(1.0)); out_f = un([q for q in getattr(out_f, 'geoms', [out_f]) if q.bounds[2] > 20])
    in_d = un([move2(move2(l2, 'front', a), 'door', a, True) for a in (-1.5, *steps, end + 1.5)]); out_d = Polygon([(-79, 143), (-70, 136), (-40, 134), (-40, 172), (-79, 172)]).difference(in_d.buffer(0.6)).difference(seen(front.union(crown).union(out_f), 'door').buffer(1.0)); out_d = un([q for q in getattr(out_d, 'geoms', [out_d]) if q.bounds[0] < -75])
    p0, p1 = d['PL']; a, b = d['X2']; lf = d['LEAF']; near = lambda ks, f: add([O[k][0] ^ box((-40, 40), f, (125, 190)) for k in ks]); sf, sd = near(('Crown_Left', 'Crown_Right'), (-60, 60)), near(('Door_Top', 'Door_Back'), (-125, 0))
    def fitted(core, leaf, skin, way):
        """core pieces and leaf cut to the inside of the skin, 0.12 mm glue gap"""
        way = np.array(way, float); under = add([skin.translate((-way * q).tolist()) for q in (*np.arange(0.12, d['LEAF_T'], 0.9), d['LEAF_T'])]); off = add([skin.translate((way * q).tolist()) for q in (-0.12, 0, 1.6, 3.2, 4.8, 6.4, 8, 10, 12, 14, 17, 20, 24)] + [skin.translate(t) for t in ((.12, 0, 0), (-.12, 0, 0), (0, .12, 0), (0, -.12, 0))]); return biggest((core + (leaf ^ under)) - off)
    P2 = ((-p1, -p0), (p0, p1)); Wd = ((-p0 - .1, p0 + .1),)
    hf = fitted(slabs(front, *P2) + slabs(web_f, *Wd), slabs(out_f, (-lf, -p1 + .1), (p1 - .1, lf)) + slabs(front.intersection(rect(-2, 100, 60, 200)).difference(swept(l1, 'rear').buffer(.35)), *Wd), sf, (0, 0, 1)); u = 1 / math.sqrt(2)
    hd = fitted(slabs(plate_d, *P2) + slabs(web_d, *Wd), slabs(out_d, (-lf - 4, -p1 + .1), (p1 - .1, lf + 4)), sd, (0, -u, u))
    bore = lambda p, r=d['BORE'], x0=-40, x1=40, n=48: Q.slab(Q.circle(tuple(p), r, n), x0, x1); csk = lambda p, x: Q.cylinder((x, *p), (1, 0, 0), -1.65, .01, 1.6, 3.25) + Q.cylinder((x, *p), (1, 0, 0), 0, 5, 3.25); hx = lambda p, x, deep: Q.nut((-x, *p), (-1, 0, 0), deep, 5.8)
    hf = hf - bore(A1) - bore(A2) - csk(A1, p1) - hx(A1, p1, 2.5); hd = hd - bore(B1) - bore(B2) - csk(B1, p1) - hx(B1, p1, 2.5)
    def screws(skin, pts, n, deep):
        """M3 x 8 countersunk from outside, square to the skin, nut in the leaf"""
        t = []; n = np.array(n, float)
        for x, f in pts:
            hit = lambda a, b: next(z for z in np.arange(186, 125, -0.1) if not (skin ^ box((a - .05, a + .05), (b - .05, b + .05), (z - .1, z))).is_empty()); z = hit(x, f); nn = Q.unit([-(hit(x + 2, f) - hit(x - 2, f)) / 4, -(hit(x, f + 2) - hit(x, f - 2)) / 4, 1.0]); p = np.array([x, f, z])
            t += [Q.countersunk(p, nn, depth=16), mf.Manifold.cylinder(9, 5.8 / math.sqrt(3), 5.8 / math.sqrt(3), 6).transform(np.column_stack([Q.frame(-nn).T, p - nn * deep]))]
        return add(t)
    tf = screws(sf, [(s * 12.5, f) for s in (1, -1) for f in (6, 22)], (0, 0, 1), 6.0); td = screws(sd, [(s * 16.5, f) for s in (1, -1) for f in (-56, -70)], (0, 0, 1), 6.0)
    O['Hinge_Front'] = [biggest(hf - tf), Xp, 1]; O['Hinge_Door'] = [biggest(hd - td), Xp, 1]
    for k in ('Crown_Left', 'Crown_Right'): O[k][0] = O[k][0] - tf
    O['Door_Top'][0] = O['Door_Top'][0] - td
    O['Link_Rear'] = [slabs(l1, (-d['X1'], d['X1'])) - bore(A1) - bore(B1), Xp, 1]
    for n, s in (('Left', 1), ('Right', -1)):
        m = slabs(l2, (a, b) if s > 0 else (-b, -a)) - bore(A2) - bore(B2); m = m - (csk(A2, b) + csk(B2, b) if s > 0 else hx(A2, b, 1.8) + hx(B2, b, 1.8)); O['Link_Front_' + n] = [m, -Xp * s, 1]

# ============================================================================================ locks
def lip(O):
    """the rim that hides the seam and keeps door and front shell in line; shaved so that it leaves the front shell without rubbing"""
    m = W.lip(O); near = add([O['Side_Left'][0], O['Crown_Left'][0]]) ^ box((55, 135), (FC - 2, FC + 14), (-20, 165)); near = near.simplify(0.05); t = []
    for a in np.arange(0, 8.1, 0.4):
        p, q, w = motion(a)['door']; b = near.translate([0, -q[0], -q[1]]).rotate([w, 0, 0]).translate([0, p[0], p[1]]); t += [b.translate([-.35, 0, 0]), both(b).translate([.35, 0, 0])]
    return biggest_of(m - add(t), 40)
def biggest_of(m, least): return mf.Manifold.compose([q for q in m.decompose() if q.volume() > least])
def locks(O):
    d = dict(W.DOOR, **LOCK); z0 = d['Z']; tx, tt = d['TONGUE_X'], d['TONGUE_T']; w0, w1 = d['WINDOW']; tip = d['TONGUE_TIP']; t0, t1 = d['TONGUE']; H = d['LEVER_H']; pf, px = d['PIVOT']; bf, br = d['BUTTON']; c = d['CHEEK']
    xy = lambda pts, *a: W.poly([(x, f) for f, x in pts], *a); plan = lambda o, a, b, ch=0.4: W.flat(o, a, b, ch); up = np.array([0, 0, 1.0]); door = O['Door_Back'][0]; near = door ^ box((60, 135), (-80, FC + 8), (z0 - 45, z0 + 45)); wall = O['Side_Left'][0]
    # striker on the door: one tall tongue, two windows
    m = plan(xy([(-62, tx), (tip - 3, tx), (tip, tx + 2.2), (tip, tx + tt), (-62, tx + tt)]), t0, t1); inner = near.translate([-3.0, 0, 0]); root = box((88, 135), (-64, FC - 3), (t0 - 3, t1 + 3)) ^ inner; back = near.translate([12, 0, 0])
    ribs = add([box((tx, 135), (-60, FC - 2.5), (z - 1.8, z + 1.8)) for z in (t0 + 1.8, z0 - 6, z0 + 6, t1 - 1.8)]) - back; m = add([m ^ box((90, 135), (-54, 0), (0, 120)), root, ribs]); m = m - add([box((90, 120), (w0, w1), (z - d['WINDOW_H'] / 2, z + d['WINDOW_H'] / 2)) for z in d['TEETH']])
    m = Q.eased(biggest(m - add([near.translate([q, 0, 0]) for q in (0, 2.5, 5, 7.5, 10, 12.5, 15)])), [near]); sw = (wall ^ box((95, 135), (FC - 1, 8), (t0 - 10, t1 + 20))).simplify(.05); back = lambda a: (lambda p, q, w: sw.translate([-.4, -q[0], -q[1]]).rotate([w, 0, 0]).translate([0, p[0], p[1]]))(*motion(a)['door']); m = biggest(m - add([back(a) for a in np.arange(0, 11, .5)])); O['Striker_Left'] = [m, up, 1]; O['Striker_Right'] = [both(m), up, 1]
    # lever: turns about an upright axis; two screws, one from each end, are the axle
    x1 = tx - 0.6; x0 = x1 - d['LEVER_T']; fc = w1 - 0.6; a, b = z0 - H / 2, z0 + H / 2
    body = plan(xy([(w0 - 1.5, x0), (-8, x0), (pf + 1, px - 4.4), (pf + 4.4, px), (pf + 1, px + 4.4), (pf - 3.4, px + 2.0), (-6.4, x1), (w0 - 1.5, x1)], 0, 1.5) + mf.CrossSection.circle(4.4, 64).translate((px, pf)), a, b)
    tooth = add([plan(xy([(fc, x1 - 1), (fc, tx + tt - 0.3), (fc - 1.6, tx + tt - 0.3), (w0 + 0.4, x1), (w0 + 0.4, x1 - 1)]), z - d['TOOTH_H'] / 2, z + d['TOOTH_H'] / 2, 0.3) for z in d['TEETH']])
    at = lambda f, z, x=0: side((f, z), x); hole = lambda f, z, r, x, y, n=64: Q.cylinder(at(f, z), Xp, x, y, r, seg=n)
    dead = add([mf.Manifold.batch_hull([hole(bf + s * d['PRONG'] + q, z0, 2.4, x0 - 3, x1 + 1) for q in (-.5, .5)]) for s in (1, -1)])          # holes the prongs drop into when the button is turned to "safe"
    axle = lambda r, a, b: Q.cylinder((px, pf, 0), up, a, b, r, seg=48); lever = add([body, tooth]) - dead - axle(1.25, a - 1, a + 14) - axle(1.25, b - 14, b + 1) - hole(-21.0, z0, 2.9, x0 - 1, x0 + 1.8); O['Latch_Lever'] = [lever, up, 2]
    # button: a round key; prongs upright = live, prongs level = safe
    xs = np.arange(100, 135, 0.05); probe = [not (wall ^ box((q, q + .05), (bf + br + 1.5, bf + br + 1.6), (z0, z0 + .1))).is_empty() for q in xs]; xw = xs[np.flatnonzero(probe)[-1]]; xt = xw + d['OUT']; ring = wall ^ (hole(bf, z0, 8.2, 100, 135) - hole(bf, z0, br + 0.6, 90, 140)); xi = ring.bounding_box()[0] - 0.35
    cyl = lambda a, b, r, r2=None: Q.cylinder(at(bf, z0), Xp, a, b, r, r2, seg=96); xb1 = x1 + 3.2; button = add([cyl(xb1, xt - 0.8, br), cyl(xt - 0.81, xt, br, br - 0.8), cyl(xi - 1.8, xi, 7.8)] + [hole(bf, z0 + s * d['PRONG'] * .82, 1.9, x1 + 0.15, xb1 + 1) for s in (1, -1)]) - box((xt - 0.9, xt + 1), (bf - .7, bf + .7), (z0 - 4, z0 + 4)); O['Latch_Button'] = [button, -Xp, 2]
    cutb = hole(bf, z0, br + 0.45, 95, 140, 96) + Q.cylinder(at(*d['EMERGENCY']), Xp, 105, 140, 1.6, seg=48)
    # frame: glued to the inside of the side wall as one unit with lever, spring and axle screws in it
    xb = x0 - 7.5; hc = H / 2 + 0.35; zlo, zhi = z0 - hc - c, z0 + hc + c; prof = [(-30.5, xb), (pf - 6, xb), (pf + 6.5, px - 7), (pf + 6.5, 135), (-30.5, 135)]; nw = wall ^ box((60, 135), (-60, 40), (zlo - 10, zhi + 10))
    fr = plan(xy(prof, 1.5), zlo, zhi, 0.5) - box((xb + 2.8, 140), (-60, 40), (z0 - hc, z0 + hc)); stop = box((xb + 1, x0 - 4.3), (-30.5, -27.5), (z0 - hc - 1, z0 + hc + 1)); seat = hole(-21.0, z0, 4.4, xb + 1, x0 - 4.0) - hole(-21.0, z0, 2.9, xb + 1.4, x0)
    fr = add([fr, stop, seat]) - axle(1.7, zlo - 1, zhi + 1) - Q.cylinder((px, pf, zlo), up, -1, 1.4, 3.2) - Q.cylinder((px, pf, zhi), up, -1.4, 1, 3.2)
    tong = plan(xy([(FC - 14, tx - .7), (tip + .8, tx - .7), (tip + .8, tx + tt + .7), (FC - 14, tx + tt + .7)]), t0 - .7, t1 + .7, .1); sw = [move3(tong, 'door', q) for q in np.arange(0, 11.1, .5)]; way = add([mf.Manifold.batch_hull([p, q]) for p, q in zip(sw, sw[1:])]); dw = [move3(near.simplify(.05), 'door', q) for q in np.arange(0, 6.1, 1.0)]
    fr = fr - way - add(dw) - add([nw.translate([float(q), 0, 0]) for q in np.arange(0, 32, 2.5)]); fr = Q.eased(biggest(fr), [nw, O['Pod_Left'][0], O['Jaw'][0], *[dw[0].translate([x, f, 0]) for x in (0, -0.4, 0.4) for f in (0, 0.5)]]); O['Latch_Frame_Left'] = [fr, Xp, 1]; O['Latch_Frame_Right'] = [both(fr), -Xp, 1]
    O['Side_Left'][0] = wall - cutb; O['Side_Right'][0] = O['Side_Right'][0] - both(cutb)

def test_pieces(O):
    """small pieces of the real walls, to try one lock and the hinge before printing the big parts"""
    z = LOCK['Z']; T = dict(Test_Side=(O['Side_Left'][0], box((96, 140), (FC - 1, 9), (z - 32, z + 32)), (0, 0, -1.)), Test_Door=(O['Door_Back'][0], box((84, 140), (-68, FC + 10), (z - 32, z + 32)), (0, 0, 1.)))
    crown = add([O[k][0] for k in ('Crown_Left', 'Crown_Right')]); T.update(Test_Crown=(crown, box((-24, 24), (-37, 32), (150, 190)), (0, 0, -1.)), Test_Top=(O['Door_Top'][0], box((-26, 26), (-90, -30), (137, 190)), (0, 0, -1.))); return {k: [biggest(m ^ b), np.array(u, float), 1] for k, (m, b, u) in T.items()}
def make(say=lambda *q: None):
    O = base(); say('base'); extra = {k: O.pop(k) for k in ('Glasses_Guide', 'Fan_Seat_Left', 'Fan_Seat_Right', 'Rail', 'Pin', 'Cable_Clip')}
    hinge(O); say('hinge'); O['Door_Back'][0] = O['Door_Back'][0] + lip(O); say('lip'); locks(O); say('locks'); W.supports(O); W.chin(O); T = {k: list(v) for k, v in O.items()}; T['Door_Nape'][0] = add([T['Door_Nape'][0].translate([0, 0, q]) for q in (0, .04)]); W.nape(T); O['Nape_Shelf'] = T['Nape_Shelf']; say('face, chin and nape supports'); O.update(extra); return O
if __name__ == '__main__':
    t0 = time.time(); say = lambda *q: print('%5.0fs' % (time.time() - t0), *q, flush=True); O = make(say); out = os.path.join(HERE, 'print_parts'); os.makedirs(out, exist_ok=True)
    for f in os.listdir(out): os.remove(os.path.join(out, f))
    ix = {}; O.update(test_pieces(O))
    for k, (m, up, n) in O.items():
        m = O[k][0] = Q.clean(m); q = Q.laid(m, up); b = q.bounding_box(); f = k + ('_x%d' % n if n > 1 else '') + '.stl'; Q.write_stl(os.path.join(out, f), q)
        ix[k] = dict(file=f, count=n, size=[round(b[3] - b[0], 1), round(b[4] - b[1], 1), round(b[5], 1)], cm3=round(q.volume() / 1000, 2)); print('%-20s x%-2d %6.1f x %6.1f x %6.1f  %7.1f cm3  pieces %d %s' % (k, n, *ix[k]['size'], q.volume() / 1000, len(q.decompose()), '' if max(ix[k]['size']) <= 250 else 'TOO LARGE'))
    json.dump(dict(link=LINK, lock=LOCK, door=W.DOOR, parts=ix), open(os.path.join(out, 'parts_index.json'), 'w'), indent=1)
    pickle.dump({k: (*R.arrays(m), up, n) for k, (m, up, n) in O.items()}, open(os.path.join(HERE, 'checks', 'parts.pkl'), 'wb'), 4); say('written')
