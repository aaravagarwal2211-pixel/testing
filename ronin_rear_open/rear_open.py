#!/usr/bin/env python3
"""Rear-opening, strap-free version of the Ronin helmet.   python3 rear_open.py          (writes print_parts/, about 3 minutes)

The face no longer moves.  Face, sides and front crown are one rigid front shell; everything behind the ears is a door that swings
back and up on a hinge at the top.  Two side catches click shut and are released by pressing a button on each side.  Under the chin sits an
adjustable cradle, under the bump at the back of the skull a shelf on the door: with the door shut the head cannot slip out, so there is no strap.

The outside shape is read from ../ronin_helmet_project/rebuild (which stays untouched).  All sizes of the new parts are in DOOR below.
Axes: x = wearer's left, F = forward from the ear canal, z = up.  Millimetres.
Costume and display use only.  NOT protective headgear.  Outer surface: "Devtac Ronin Respirator Helmet" by Just/SDA, CC-BY-4.0, changed."""
import json, math, os, pickle, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'ronin_helmet_project', 'rebuild'))
import numpy as np; np.seterr(all='ignore')
import manifold3d as mf
import ronin_helmet as R, ronin_parts as Q
RND, MIT = mf.JoinType.Round, mf.JoinType.Miter; Xp = np.array([1.0, 0, 0]); ADD, SUB = mf.OpType.Add, mf.OpType.Subtract

DOOR = dict(
    GAP=0.5,                                    # between door and front shell, along the seam at F = REAR_CUT
    AXIS_Z=172.5, OPEN=115.0,                   # hinge axis (it lies in the seam, F = REAR_CUT); how far the door swings
    KNUCKLE_R=8.0, HINGE_W=22.0, KNUCKLE_W=8.0, HINGE_GAP=0.3,      # hinge: radius, half width, half width of the door's middle knuckle, side gap
    DOG_R=6.2, DOG_H=4.0,                       # the end stops hidden inside the hinge
    BOLT_R=2.15, HEAD_R=3.75, HEAD_DEEP=5.2, NUT_AF=7.3, NUT_DEEP=5.0,       # M4 x 40 socket screw with spring washer, M4 lock nut
    LEAF_T=5.2, LEAF_W=19.0, LEAF_LONG=30.0,    # hinge leaves under the crown
    LIP=6.0, LIP_T=2.0, LIP_GAP=0.45,           # lip on the door that reaches into the front shell: hides the seam and keeps the door in line
    LATCH_Z=55.0, TONGUE_X=104.0, TONGUE_T=3.6, TONGUE_H=16.0, TONGUE_TIP=-19.5, WINDOW=(-34.2, -26.2), WINDOW_H=9.4,
    PIVOT=(0.3, 111.0), BUTTON=(-12.5, 5.6), BUTTON_OUT=1.8, LEVER_H=13.0, LEVER_T=5.0, TOOTH_H=8.2, CHEEK=3.4,      # catch lever: pivot (F, x); button (F, radius) and how far it stands out
    CHIN_F=(63.0, 91.0), CHIN_Z=-92.0, CHIN_T=7.0, CHIN_TRAVEL=10.0,                                 # chin cradle: from, to; top of its middle; thickness; adjustment up and down
    NAPE=((-38.0, 76.0), (-24.0, 88.0), (-10.0, 100.0)), NAPE_C=-2.0, NAPE_T=4.0, NAPE_X=44.0, NAPE_TOP=20.0,                         # shelf at the back: (height, radius) of its hollow, centre of that curve, thickness, half width; the glue sheet behind it reaches up to NAPE_TOP and ties Door_Back and Door_Nape together
)
S = R.SIZES; S['BUTTON_D'] = 0.0          # no servo button at the back any more
Q.PINS.update(crown=[(90, 9), (92, 31), (43, 95), (55, -53), (24, -88)], centre=[(41, 174), (84, 162)], rear=[], nape_side=[], nape=[])
FC = S['REAR_CUT']; FD = FC - DOOR['GAP']; AX = np.array([FC, DOOR['AXIS_Z']])
DOOR_PARTS = ('Door_Back', 'Door_Nape', 'Door_Top', 'Hinge_Door', 'Striker', 'Nape_Shelf')          # everything that swings
side = lambda q, x: np.array([x, *q]); both = Q.mirrored
def add(m): return mf.Manifold.batch_boolean(list(m), ADD)
def poly(p, r=0.0, ri=0.0):
    c = mf.CrossSection([[tuple(map(float, q)) for q in p]], mf.FillRule.NonZero)
    if r: c = c.offset(-r, RND, 2, 48).offset(r, RND, 2, 48)
    return c.offset(ri, RND, 2, 48).offset(-ri, RND, 2, 48) if ri else c
def box(x, f, z): return mf.Manifold.cube([x[1] - x[0], f[1] - f[0], z[1] - z[0]]).translate([x[0], f[0], z[0]])
def flat(cs, z0, z1, c=0.4):
    """outline in (x, F), from z0 to z1, with chamfered edges"""
    return add([cs.extrude(z1 - z0 - 2 * c).translate([0, 0, z0 + c])] + [cs.offset(-c + k * c / 4, RND, 2, 32).extrude(c / 4 + .004).translate([0, 0, q]) for k in range(4) for q in (z0 + k * c / 4, z1 - (k + 1) * c / 4 - .004)])
def along_f(cs, f0, f1): return cs.mirror([1, 0]).extrude(f1 - f0).transform(np.array([[-1, 0, 0, 0], [0, 0, 1, f0], [0, 1, 0, 0]], float))          # outline in (x, z)
def swung(m, deg):
    """the door's parts at an opening angle"""
    return m.translate([0, -AX[0], -AX[1]]).rotate([-deg, 0, 0]).translate([0, AX[0], AX[1]])
def seated(m, others, gap=0.12): return Q.eased(m, others, gap)

# ============================================================================================ shell and face, cut into parts
def cut_parts(g, F, D, say):
    """as in ronin_parts.cut_parts, but with the crown split at the door's seam and the door's top in one piece"""
    X, Y, Z = np.eye(3); zc, zn = S['CROWN_CUT'], S['NAPE_CUT']; n, d = Q.face_plane(S); m, e = Q.pod_foot(S); want = max(2.45, S['WALL'] - 0.15); far = 1.5
    room = Q.free_room(g, S); deep, _ = Q.inside_depth(g, D['shell'], R.SHELL_CENTRE); shell, _ = Q.thicker(g, F['shell'], deep, room, want)
    room_f = np.minimum(np.minimum(Q.free_room(g, S, False), np.minimum(F['shell'], F['pod']) - 3.0), g.link - 1.0); deep_f, _ = Q.inside_depth(g, D['face'], R.FACE_CENTRE); face, _ = Q.thicker(g, F['face'], deep_f, room_f + 1.4, want)
    P = Q.pins(g, (deep, deep_f), S)
    for j, c, a, o, r in P:
        if j == 'face': face = R.rmin(face, np.maximum(np.maximum(Q.boss(g, c, a, o, r, S), 2.1 - deep_f), -room_f - 1.0), 1.0)
        else: shell = R.rmin(shell, np.maximum(np.maximum(Q.boss(g, c, a, o, r, S), 2.1 - deep), -room), 1.0)
    form = D['pod']; pod = F['pod']; deep_p, _ = Q.inside_depth(g, form, R.POD_CENTRE); room_p = np.minimum(np.minimum(g.move - S['MOVE_GAP'], g.link - S['LINK_IN']), np.minimum(D['shell'], F['shell']) - 0.2); pod, _ = Q.thicker(g, pod, deep_p, room_p, want)
    for f0, z0 in Q.POD_SCREWS: r = np.sqrt((g.F - f0) ** 2 + (g.Z - z0) ** 2); pod = R.rmin(pod, np.maximum(np.maximum(R.full(g, r - 4.6), S['RECESS_X'] + 1 - np.abs(g.X)), np.maximum(np.where(form > -1.8, 1.8 + np.minimum(form, 0), -9), -room_p)).astype(np.float32), 1.0)
    c, a = Q.tab_pin(S); q = [g.X - c[0], g.F - c[1], g.Z - c[2]]; h = sum(q[k] * a[k] for k in range(3)); r = np.sqrt(np.maximum(sum(k * k for k in q) - h * h, 0)); pod = R.rmin(pod, np.maximum(np.maximum(r - 2.9, np.abs(h) - 6.5), np.maximum(np.where(form > -1.4, 1.4 + np.minimum(form, 0), -9), -room_p)).astype(np.float32), 0.8)
    room_n = D['shell'] - 0.2; deep_n, _ = Q.inside_depth(g, D['nvg'], (0.0, 20.0, 60.0)); nvg, _ = Q.thicker(g, F['nvg'], deep_n, room_n, want); say('walls and pins')
    pockets = {id(a): Q.behind(g, b < 0, c) for a, b, c in ((shell, F['shell'], R.SHELL_CENTRE), (face, F['face'], R.FACE_CENTRE), (pod, F['pod'], R.POD_CENTRE), (nvg, F['nvg'], (0.0, 20.0, 60.0)))}
    centre = {id(deep): R.SHELL_CENTRE, id(deep_f): R.FACE_CENTRE, id(deep_p): R.POD_CENTRE, id(deep_n): (0.0, 20.0, 60.0)}
    todo = dict(Crown=(shell, (X, 0), [(Z, zc), (Y, FC)], 1, 1, deep, room), Side=(shell, (-Z, -zc), [(Y, FC), (X, 0)], -3, 1, deep, room),
                Door_Top=(shell, (-Y, -FD), [(Z, zc)], -2, 2, deep, room), Door_Back=(shell, (Z, zn), [(-Y, -FD), (-Z, -zc)], 3, 2, deep, room), Door_Nape=(shell, (-Z, -zn), [(-Y, -FD)], -3, 2, deep, room),
                Jaw=(face, (-n, -d), [], -3, 2, deep_f, room_f), Brow=(face, (n, d), [], 3, 2, deep_f, room_f), Pod=(pod, (m, e), [(X, 60)], 3, 1, deep_p, room_p), Tab=(pod, (-m, -e), [(X, 60), (-Y, -38.3)], -3, 1, deep_p, room_p), Mount=(nvg, (X, 0), [], 1, 1, deep_n, room_n))
    def one(kv):
        k, (f, bed, more, up, sides, dp, rm) = kv; hp = lambda b, o: Q.half_planes(g, [(bed, b)] + [(q, o) for q in more]); p = np.maximum(f, hp(0.0, far))
        g1 = Q.gussets(g, p, up, dp, rm, centre[id(dp)], Q.half_planes(g, [(q, far) for q in more]) > 0 if more else None, pockets[id(f)]); return k, Q.cut(Q.solid_of(g, np.maximum(R.rmin(f, g1, 0.4), hp(3.0, 3.0)), sides), bed, *more)
    out = {}; allowed = {}
    with ThreadPoolExecutor(3) as pool:
        for k, s in pool.map(one, todo.items()):
            f, bed, more, _, sides, dp, rm = todo[k]; key = id(dp); s = max(s.decompose(), key=lambda q: q.volume())
            if k not in ('Jaw', 'Brow', 'Mount'):
                if key not in allowed: allowed[key] = Q.solid_of(g, (1.3 - dp).astype(np.float32), 2) - Q.solid_of(g, rm.astype(np.float32), 2)
                s, _ = Q.feet(s, bed[0], Q.cut(allowed[key], bed, *more))
            out[k] = [s, bed, more]; say('%-10s %6.1f cm3' % (k, s.volume() / 1000))
    return out, P

FACE_SCREWS = [R.PIVOTS['C'], R.PIVOTS['D']]          # the face's ears are screwed to the side wall at their two old joints
def finish(M, P):
    r, L = S['PIN_D'] / 2 + S['JOINT_CLEARANCE'], S['PIN_DEEP'] + 0.3; wall, T = S['RECESS_X'], S['WALL']; out = {}
    pin = lambda c, a: [Q.cylinder(c, a, -L, L, r)] + ([Q.cylinder(c * [-1, 1, 1], a * [-1, 1, 1], -L, L, r)] if abs(c[0]) > 1e-6 else [])
    holes = [Q.cylinder(side(q, wall), Xp, -T - 2, 1, 1.7) for q in FACE_SCREWS] + [Q.cylinder(side(((Q.GUIDE[0] + Q.GUIDE[1]) / 2, z), wall), Xp, -T - 2, 0.6, r) for z in (Q.GUIDE[2] + 4.5, Q.GUIDE[3] - 4.5)]
    for q in Q.POD_SCREWS: holes += [Q.cylinder(side(q, wall), Xp, -T - 2, 1.4, 3.3), Q.cylinder(side(q, wall), Xp, 1, 6, 1.75)]
    ear = wall + S['EAR_IN'] + S['EAR_THICK']; ears = [Q.countersunk(side(q, ear), Xp, depth=5) for q in FACE_SCREWS]; ears += [both(q) for q in ears]
    rc, al, w, nn = R.rail_frame(S); screws = [Q.cylinder(side(q, wall + 3), Xp, -1, 10.5, 1.25) for q in Q.POD_SCREWS] + [Q.cylinder(rc + al * s, nn, -8, 1, 1.75) for s in Q.RAIL_SCREWS]
    joints = dict(Crown=('crown', 'centre'), Side=('crown', 'brow'), Door_Top=('crown',), Door_Back=('crown',), Jaw=('face',), Brow=('face',))
    for k, (m, bed, more) in M.items():
        if k == 'Door_Back': m = Q.no_flakes(m, *bed)
        t = [q for j, p, a, _, _ in P if j in joints.get(k, ()) for q in pin(p, a)]
        if k in ('Pod', 'Tab'): c, a = Q.tab_pin(S); t.append(Q.cylinder(c, a, -4.3, 4.3, 1.05))
        if k == 'Side': t += holes + [R.drill(R.BROW_HOLE, 1), Q.cylinder(side((DOOR['BUTTON'][0], DOOR['LATCH_Z']), 100), Xp, 0, 30, DOOR['BUTTON'][1] + 0.5, seg=96)]
        if k == 'Pod': t += screws
        if k == 'Jaw': t += ears + [R.drill(R.CHIN_HOLE, 1), R.drill(R.CHIN_HOLE, -1)]
        if k == 'Brow': t += [mf.Manifold.cube([40, 90, 12], True).translate([x, 37, 24]) for x in (120, -120)]
        m = mf.Manifold.batch_boolean([m] + t, SUB) if t else m; m = max(m.decompose(), key=lambda q: q.volume())
        for n, d in [bed] + [q for q in more if k not in ('Pod', 'Tab')]: m = Q.edge_chamfer(m, n, d, S['BED_CHAMFER'])
        m = m.simplify(0.01); up = np.array(bed[0], float)
        if k in ('Crown', 'Side', 'Pod', 'Tab', 'Mount'): out[k + '_Left'] = [m, up, 1]; out[k + '_Right'] = [both(m), up * [-1, 1, 1], 1]
        else: out[k] = [m, up, 1]
    out['Mount_Left'][0] = seated(out['Mount_Left'][0], [out['Crown_Left'][0], out['Side_Left'][0]]); out['Mount_Right'][0] = both(out['Mount_Left'][0]); return out

# ============================================================================================ hinge
def sector(a0, a1, r, x0, x1):
    """slice of a round bar about the hinge axis, between two angles seen in the (F, z) plane"""
    a = np.radians(np.linspace(a0, a1, 60)); p = [tuple(AX)] + [(AX[0] + 40 * math.cos(q), AX[1] + 40 * math.sin(q)) for q in a]; return Q.slab(poly(p) ^ Q.circle(tuple(AX), r, 128), x0, x1)
def hinge(O):
    d = DOOR; rk, w, k, gp = d['KNUCKLE_R'], d['HINGE_W'], d['KNUCKLE_W'], d['HINGE_GAP']; rod = lambda r, a, b, n=128: Q.slab(Q.circle(tuple(AX), r, n), a, b)
    notch = rod(rk + 0.5, -w - 0.5, w + 0.5); fronts = ('Crown_Left', 'Crown_Right')
    for n in fronts + ('Door_Top',): O[n][0] = max((O[n][0] - notch).decompose(), key=lambda q: q.volume())
    # leaves: a slab under the crown, trimmed to follow its inside
    zt = AX[1] + 6; low = lambda f: np.interp(f, [-75, FC - 8, FC + 40], [153.5, 163.0, 166.5])
    def leaf(f0, f1, near):
        x = np.linspace(-d['LEAF_W'], d['LEAF_W'], 9); m = Q.slab(poly([(f0, low(f0)), (f1, low(f1)), (f1, zt), (f0, zt)]), -d['LEAF_W'], d['LEAF_W']); skin = add([q ^ box((-40, 40), (-90, 20), (140, 190)) for q in near])
        roof = add([skin.translate([0, 0, float(-q)]) for q in np.arange(0.12, d['LEAF_T'] + 0.01, 1.0)] + [skin.translate([0, 0, -d['LEAF_T']])]); m = (m ^ roof) - add([skin, skin.translate([0, 0, -0.12]), skin.translate([0, 0.12, 0]), skin.translate([0, -0.12, 0])] + [skin.translate([0, 0, float(q)]) for q in (2.0, 4.0, 6.0, 8.0)])
        return max(m.decompose(), key=lambda q: q.volume())
    lf = leaf(FC + rk - 1.5, FC + d['LEAF_LONG'], [O[n][0] for n in fronts]); ld = leaf(FD - d['LEAF_LONG'], FC - rk + 1.5, [O['Door_Top'][0]])
    arm = lambda s, x0, x1: mf.Manifold.batch_hull([rod(5.2, x0, x1).translate([0, 0, -1.4]), Q.slab(poly([(AX[0] + s * (rk + 4), AX[1] - 9.6), (AX[0] + s * (rk + 4), AX[1] - 4.6), (AX[0] + s * (rk + 5), AX[1] - 4.6), (AX[0] + s * (rk + 5), AX[1] - 9.8)]), x0, x1)])
    skins = {1: add([O[n][0] ^ box((-40, 40), (-90, 20), (140, 190)) for n in fronts]), -1: O['Door_Top'][0] ^ box((-40, 40), (-90, 20), (140, 190))}; ease = lambda s: add([skins[s].translate([0, 0, float(-q)]) for q in (0, 0.12)] + [skins[s].translate([0, s * -0.15, 0])])
    front = add([lf - rod(rk + 0.6, -k - gp - 0.3, k + gp + 0.3)] + [rod(rk, a, b) for a, b in ((-w, -k - gp), (k + gp, w))] + [(arm(1, a, b) - ease(1)) for a, b in ((-d['LEAF_W'], -k - gp), (k + gp, d['LEAF_W']))])
    door = add([ld - add([rod(rk + 0.6, -w - 1, -k), rod(rk + 0.6, k, w + 1)]), rod(rk, -k, k), arm(-1, -k, k) - ease(-1)])
    # hidden end stops: half-moon dogs, reaching from the middle knuckle into the outer ones.  5 degrees of play when shut
    free = d['OPEN'] + 5; half = (360 - free) / 2; h = d['DOG_H']; b0 = half + d['OPEN']          # front dog: 0 .. half, door dog: b0 .. b0 + half
    for s in (1, -1):
        a, b = sorted((s * k, s * (k + gp + h))); front = front - (rod(d['DOG_R'] + 0.35, *sorted((s * (k + gp - .01), s * (k + gp + h + 0.3)))) - sector(0, half, 20, *sorted((s * k, s * (k + gp + h + 1))))); door = door + sector(b0 + 0.0, b0 + half, d['DOG_R'], *sorted((s * (k - 1), s * (k + gp + h))))
    bore = rod(d['BOLT_R'], -40, 40, 48); front = front - bore - rod(d['HEAD_R'], w - d['HEAD_DEEP'], 40, 64) - Q.nut(side(AX, -w), -Xp, d['NUT_DEEP'], d['NUT_AF']); door = door - bore
    # M3 countersunk screws from outside, nuts in the underside of the leaves
    def screws(m, near, pts):
        t = []
        for x, f in pts:
            z = np.arange(185, 140, -0.1); sk = add(near); hit = next(q for q in z if not (sk ^ box((x - .05, x + .05), (f - .05, f + .05), (q - .1, q))).is_empty()); n = []
            for dx, df in ((2, 0), (0, 2)):
                zz = [next(q for q in z if not (sk ^ box((x + s * dx - .05, x + s * dx + .05), (f + s * df - .05, f + s * df + .05), (q - .1, q))).is_empty()) for s in (1, -1)]; n.append(-(zz[0] - zz[1]) / 4)
            nn = Q.unit([n[0], n[1], 1.0]); p = np.array([x, f, hit]); t.append(Q.countersunk(p, nn, depth=16)); t.append(mf.Manifold.cylinder(9, 5.8 / math.sqrt(3), 5.8 / math.sqrt(3), 6).transform(np.column_stack([Q.frame(-nn).T, p - nn * 5.6])))
        return add(t)
    tf = screws(front, [O[n][0] for n in fronts], [(-13, FC + 15), (13, FC + 15), (-13, FC + 25), (13, FC + 25)]); td = screws(door, [O['Door_Top'][0]], [(-13, FD - 14), (13, FD - 14), (-13, FD - 25), (13, FD - 25)])
    O['Hinge_Front'] = [front - tf, Xp, 1]; O['Hinge_Door'] = [door - td, Xp, 1]
    for n in fronts: O[n][0] = O[n][0] - tf
    O['Door_Top'][0] = O['Door_Top'][0] - td

# ============================================================================================ lip, catches
def lip(O):
    """a rim on the door that reaches straight forward into the front shell"""
    d = DOOR; zb, zt = S['NAPE_CUT'] + 1.5, S['CROWN_CUT'] - 1.0; wall = O['Side_Left'][0]; zs = np.arange(zb - 6, zt + 6.1, 1.0); xs = []
    c = wall.transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0]], float)).slice(-(FC + 1.2))          # the wall just in front of the seam, as (x, z)
    for z in zs:
        q = c ^ mf.CrossSection.square([80, 0.1]).translate([55, float(np.clip(z, zb, zt))]); xs.append(q.bounds()[0])
    room = poly([(x, z) for x, z in zip(xs, zs)] + [(-x, z) for x, z in zip(xs[::-1], zs[::-1])]); ring = (room.offset(-d['LIP_GAP'], MIT) - room.offset(-d['LIP_GAP'] - d['LIP_T'], MIT)) ^ mf.CrossSection.square([300, zt - zb]).translate([-150, zb])
    ring = ring - mf.CrossSection.square([2 * 50, 300]).translate([-50, -100]); m = along_f(ring, FD - 7, FC + d['LIP']); front = wall ^ box((60, 130), (FC - 1, FC + 12), (-60, 137))
    door = O['Door_Back'][0] ^ box((50, 130), (FD - 9, FC), (zb - 5, zt + 5)); beyond = add([door.translate([float(q), 0, 0]) for q in np.arange(0.4, 16, 1.6)])          # nothing may show outside the door's wall
    return m - add([front.translate([-q, 0, 0]) for q in (0, .2, .4)] + [both(front).translate([q, 0, 0]) for q in (0, .2, .4)] + [beyond, both(beyond)])
def catches(O):
    """striker (door), and lever in its frame (front shell), left side"""
    d = DOOR; z0 = d['LATCH_Z']; tx, tt = d['TONGUE_X'], d['TONGUE_T']; plan = lambda cs, h, zc=z0, c=0.4: flat(cs, zc - h / 2, zc + h / 2, c); xy = lambda pts, *a: poly([(x, f) for f, x in pts], *a)
    # striker: a tongue with a window; its root follows the inside of the door's wall
    w0, w1 = d['WINDOW']; tip = d['TONGUE_TIP']; door = O['Door_Back'][0]; near = door ^ box((60, 130), (-80, FC), (z0 - 30, z0 + 30)); tongue = plan(xy([(-62, tx), (tip - 3, tx), (tip, tx + 2.2), (tip, tx + tt), (-62, tx + tt)]), d['TONGUE_H']); wdw = box((90, 120), (w0, w1), (z0 - d['WINDOW_H'] / 2, z0 + d['WINDOW_H'] / 2))
    root = box((88, 125), (-64, FC - 3), (z0 - 14, z0 + 16)) ^ near.translate([-3.0, 0, 0]); web = add([box((94, 125), (-60, FC - 2.5), (z0 + s * (d['TONGUE_H'] / 2 - 1.8) - 1.8, z0 + s * (d['TONGUE_H'] / 2 - 1.8) + 1.8)) for s in (1, -1)]); web = web - near.translate([12, 0, 0]) 
    m = add([tongue ^ box((90, 125), (-54, 0), (0, 100)), root, web ^ box((tx, 125), (-60, FC - 2.5), (0, 100))]) - wdw; m = m - add([near.translate([q, 0, 0]) for q in (0, 0.0, 2.5, 5.0, 7.5, 10.0)]); m = seated(max(m.decompose(), key=lambda q: q.volume()), [near]); O['Striker_Left'] = [m, np.array([0, 0, 1.0]), 1]; O['Striker_Right'] = [both(m), np.array([0, 0, 1.0]), 1]
    # lever: turns about the pivot; the tooth's front face holds the window's bar, its back is a ramp
    pf, px = d['PIVOT']; bf, br = d['BUTTON']; x1 = tx - 0.6; x0 = x1 - d['LEVER_T']; fc = w1 + 0.0 - 0.6; H = d['LEVER_H']
    body = plan(xy([(w0 - 1.5, x0), (-8, x0), (pf + 1, px - 4.4), (pf + 4.4, px), (pf + 1, px + 4.4), (pf - 3.4, px + 2.0), (-7.0, x1), (-14.5, x1), (w0 - 1.5, x1)], 0, 1.5) + mf.CrossSection.circle(4.4, 64).translate((px, pf)), H)
    tooth = plan(xy([(fc, x1 - 1), (fc, tx + tt - 0.3), (fc - 1.6, tx + tt - 0.3), (w0 + 0.4, x1), (w0 + 0.4, x1 - 1)]), d['TOOTH_H'], c=0.3)
    wall = O['Side_Left'][0]; xs = np.arange(100, 135, 0.05); probe = [not (wall ^ box((q, q + .05), (bf + br + 1.5, bf + br + 1.6), (z0, z0 + .1))).is_empty() for q in xs]; xw = xs[np.flatnonzero(probe)[-1]]          # outside of the wall beside the button
    top = xw + d['BUTTON_OUT']; around = wall ^ (Q.cylinder(side((bf, z0), 0), Xp, 100, 135, 7.7) - Q.cylinder(side((bf, z0), 0), Xp, 90, 140, br + 0.6)); xi = around.bounding_box()[0] - 0.35          # inside of the wall round the hole
    cyl = lambda a, b, ra, rb=None: Q.cylinder(side((bf, z0), 0), Xp, a, b, ra, rb, seg=96); button = add([cyl(x1 + 0.15, xi, 7.3) if xi - x1 < 2.4 else cyl(xi - 1.8, xi, 7.3), cyl(x1 + 1.35, xi, br), cyl(x1 + 0.15, x1 + 1.36, br - 1.8, br), cyl(xi - 0.1, top - 0.8, br), cyl(top - 0.81, top, br, br - 0.8)])
    O['Latch_Button'] = [button, Xp, 2]          # slides straight in and out; its rim keeps it from falling out
    lever = add([body, tooth]) - Q.cylinder(side((bf, z0), 0), Xp, x1 + 0.05, 200, br + 0.6) - Q.cylinder((px, pf, z0), (0, 0, 1), -20, 20, 1.7, seg=48) - Q.cylinder(side((-20.5, z0), x0), Xp, -1, 1.8, 2.9)          # pivot; seat of the spring
    O['Latch_Lever'] = [lever, np.array([0, 0, 1.0]), 2]
    # frame: two cheeks and a back, glued to the inside of the side wall as one unit with lever, spring and pivot screw in it
    xb = x0 - 7.5; c = d['CHEEK']; hc = H / 2 + 0.35; zlo, zhi = z0 - hc - c, z0 + hc + c + 1.4; hc2 = max(hc, d['TONGUE_H'] / 2 + 0.6); prof = [(-30.5, xb), (pf - 6, xb), (pf + 6.5, px - 7), (pf + 6.5, 130), (-30.5, 130)]
    near = O['Side_Left'][0] ^ box((60, 130), (-60, 40), (z0 - 40, z0 + 40)); zlo, zhi = z0 - hc2 - c, z0 + hc2 + c
    fr = flat(xy(prof, 1.5), zlo, zhi, 0.5) - box((xb + 2.8, 140), (-60, 40), (z0 - hc2, z0 + hc2)) ; stop = box((xb + 1, x0 - 4.3), (-30.5, -27.5), (z0 - hc2 - 1, z0 + hc2 + 1))
    boss = [Q.cylinder((px, pf, z0), (0, 0, 1), s * hc if s > 0 else -hc2 - 1, hc2 + 1 if s > 0 else -hc, 4.8) for s in (1, -1)]
    fr = add([fr, stop, *boss]) - Q.cylinder((px, pf, z0), (0, 0, 1), -30, 0, 1.7, seg=48) - Q.cylinder((px, pf, z0), (0, 0, 1), 0, hc2 + c - 0.8, 1.25, seg=48) - Q.cylinder((px, pf, zlo), (0, 0, 1), -1, 1.4, 3.2) - Q.cylinder(side((-20.5, z0), xb), Xp, 1.4, 6, 2.9)
    fr = fr - add([near.translate([float(q), 0, 0]) for q in np.arange(0, 28, 2.5)]); fr = seated(max(fr.decompose(), key=lambda q: q.volume()), [near, O['Pod_Left'][0], O['Jaw'][0], *[O['Door_Back'][0].translate([x, f, 0]) for x in (0, -0.4, 0.4) for f in (0, 0.5)]]); O['Latch_Frame_Left'] = [fr, Xp, 1]; O['Latch_Frame_Right'] = [both(fr), -Xp, 1]

# ============================================================================================ what holds the head, and what holds the face
def supports(O):
    d = DOOR; wall = S['RECESS_X']; a, b = [np.array(q) for q in FACE_SCREWS]
    m = Q.slab(Q.bar(a, b, 5.0), wall + 0.08, wall + S['EAR_IN'] - 0.08) - add([Q.cylinder(side(q, wall), Xp, -1, 9, 1.7) for q in (a, b)]); O['Face_Spacer'] = [max(seated(m, [O['Side_Left'][0], O['Jaw'][0]], 0.1).decompose(), key=lambda q: q.volume()), Xp, 2]
    # splice: a patch behind the seam between jaw and side, glued to both, so that the face carries the chin cradle's load with the sides
    zone = box((90, 128), (-8, 36), (-54, -20)); wide = add([O['Side_Left'][0], O['Jaw'][0]]) ^ box((60, 130), (-14, 42), (-60, -14)); m = zone ^ add([wide.translate([-float(q), 0, 0]) for q in (0.5, 1.5, 2.5, 3.2)]); m = m - add([wide.translate([float(q), 0, 0]) for q in np.arange(0, 24, 2.0)])
    m = seated(max(m.decompose(), key=lambda q: q.volume()), [wide]); O['Face_Splice_Left'] = [m, np.array([0, 0, 1.0]), 1]; O['Face_Splice_Right'] = [max(seated(both(m), [O['Jaw'][0], O['Side_Right'][0]], 0.1).decompose(), key=lambda q: q.volume()), np.array([0, 0, 1.0]), 1]
def chin(O):
    d = DOOR; f0, f1 = d['CHIN_F']; t = d['CHIN_T']; z = d['CHIN_Z']; jaw = O['Jaw'][0]; fm = (f0 + f1) / 2
    xin = lambda f, zz: next(float(q) for q in np.arange(40, 125, 0.1) if not (jaw ^ box((q, q + .1), (f - .05, f + .05), (zz - .05, zz + .05))).is_empty()); zs = z + 22.0          # height of the screws with the cradle in its middle position
    xe = min(xin(f, zz) for f in (fm - 7, fm + 7, fm) for zz in (zs - 16, zs, zs + 16)) - 9.0          # the cradle's ends stand this far out
    up = [(-xe, zs + 8), (-xe, z + 13), (-xe + 9, z + 7), (-34, z + 1.5), (-16, z), (16, z), (34, z + 1.5), (xe - 9, z + 7), (xe, z + 13), (xe, zs + 8)]; line = mf.CrossSection.batch_boolean([mf.CrossSection.batch_hull([mf.CrossSection.circle(t / 2, 32).translate(p), mf.CrossSection.circle(t / 2, 32).translate(q)]) for p, q in zip([(x, y - t / 2) for x, y in up], [(x, y - t / 2) for x, y in up][1:])], ADD); line = line.offset(6, RND, 2, 48).offset(-6, RND, 2, 48)
    m = along_f(line, f0, f1); ends = Q.slab(poly([(fm - 9, zs + 20), (fm + 9, zs + 20), (fm + 9, zs - 2), (f1, zs - 14), (f1, z - 30), (f0, z - 30), (f0, zs - 14), (fm - 9, zs - 2)], 3), -120, 120); m = m ^ ends
    m = m - add([Q.cylinder((s * xe, fm, zs), Xp, -9, 9, 2.2) for s in (1, -1)]); O['Chin_Cradle'] = [m, np.array([0, 1.0, 0]), 1]
    # mounts, glued into the jaw: a slot with a trapped M4 nut, so that the cradle slides up and down
    x0 = xe + t / 2 + 0.3; tr = d['CHIN_TRAVEL']; body = Q.slab(poly([(fm - 12, zs - tr - 9), (fm + 12, zs - tr - 9), (fm + 12, zs + tr + 9), (fm - 12, zs + tr + 9)], 3), x0, x0 + 40)
    near = jaw ^ box((50, 125), (fm - 25, fm + 25), (zs - 40, zs + 40)); body = body - add([near.translate([float(q), 0, 0]) for q in np.arange(0, 42, 2.4)]); body = max(body.decompose(), key=lambda q: q.volume()); slot = lambda r, a, b: mf.Manifold.batch_hull([Q.cylinder((0, fm, zs + s * tr), Xp, a, b, r) for s in (1, -1)])
    hexs = mf.Manifold.batch_hull([box((x0 + 2.6, x0 + 6.2), (fm - 3.65, fm + 3.65), (zs - tr - 4, zs + tr + 4))]); mouth = box((x0 + 2.6, x0 + 6.2), (fm - 3.65, fm + 3.65), (zs - tr - 4, zs + tr + 20))          # the nut drops in from above
    body = body - slot(2.2, x0 - 1, x0 + 9.0) - hexs - mouth; body = seated(max(body.decompose(), key=lambda q: q.volume()), [near]); O['Chin_Mount_Left'] = [body, -Xp, 1]; O['Chin_Mount_Right'] = [both(body), Xp, 1]
def nape(O):
    d = DOOR; z0, z1 = d['NAPE'][0][0], d['NAPE'][-1][0]; X = d['NAPE_X']; door = add([O[k][0] for k in ('Door_Back', 'Door_Nape')]) ^ box((-75, 75), (-125, -45), (z0 - 25, d['NAPE_TOP'] + 25)); c, t = d['NAPE_C'], d['NAPE_T']
    disc = lambda o: mf.CrossSection([[(0, z0)] + [(q + o, z) for z, q in d['NAPE']] + [(0, z1)]], mf.FillRule.EvenOdd).revolve(256).translate([0, c, 0]); plan = poly([(-X, -130), (X, -130), (X, -30), (-X, -30)]).extrude(z1 - z0).translate([0, 0, z0]); space = plan - disc(0)          # between the hollow and the wall
    behind = add([door.translate([0, float(-q), 0]) for q in np.arange(0, 32, 2.0)]); plate = (disc(t) - disc(0)) ^ plan; ribs = add([box((x - 1.5, x + 1.5), (-130, -40), (z0, z1)) for x in np.linspace(-X + 1.5, X - 1.5, 6)]) ^ space; sheet = door.translate([0, 2.8, 0]) ^ box((-X, X), (-125, -66), (z0, d['NAPE_TOP'])) - (disc(0) ^ box((-X, X), (-125, 0), (z0, z1)))
    m = add([plate, ribs, sheet]) - behind; m = max(m.decompose(), key=lambda q: q.volume()); O['Nape_Shelf'] = [seated(m, [door]), np.array([0, 0, 1.0]), 1]

def test_pieces(O):
    """two small pieces of the real walls, to try one catch before printing the big parts"""
    big = lambda m: max(m.decompose(), key=lambda q: q.volume()); z = DOOR['LATCH_Z']
    return dict(Test_Side=[big(O['Side_Left'][0] ^ box((96, 135), (FC - 1, 9), (z - 19, z + 19))), np.array([0, 0, -1.0]), 1], Test_Door=[big(O['Door_Back'][0] ^ box((84, 135), (-68, FC + 10), (z - 19, z + 19))), np.array([0, 0, 1.0]), 1])
def make(say):
    c = os.environ.get('RONIN_CACHE'); p = c and os.path.join(c, 'fields.pkl')
    if p and os.path.exists(p): g, F, D = pickle.load(open(p, 'rb'))
    else: g, F, D = R.build(S, 0.8)
    say('shape'); q = c and os.path.join(c, 'cut.pkl')
    if q and os.path.exists(q): M, P = pickle.load(open(q, 'rb')); M = {k: [mf.Manifold(mf.Mesh(v.astype(np.float32), t.astype(np.uint32))), b, m] for k, (v, t, b, m) in M.items()}
    else:
        M, P = cut_parts(g, F, D, say)
        if q: pickle.dump(({k: (*R.arrays(m), b, r) for k, (m, b, r) in M.items()}, P), open(q, 'wb'), 4)
    O = finish(M, P); say('front shell and door cut'); H = Q.hardware(S, g, F, {**O, 'Tray': None}); [O.__setitem__(k, H[k]) for k in ('Glasses_Guide', 'Fan_Seat_Left', 'Fan_Seat_Right', 'Rail', 'Pin', 'Cable_Clip')]
    O['Pin'][2] = 2 * (len(Q.PINS['crown'])) + len(Q.PINS['centre']) + 2 * len(Q.PINS['brow']) + 2 * len(Q.PINS['face']) + 6
    hinge(O); say('hinge'); O['Door_Back'][0] = O['Door_Back'][0] + lip(O); say('lip'); catches(O); say('catches'); supports(O); chin(O); nape(O); say('supports'); return g, F, D, P, O
if __name__ == '__main__':
    t0 = time.time(); say = lambda *q: print('%5.0fs' % (time.time() - t0), *q, flush=True); g, F, D, P, O = make(say); out = os.path.join(HERE, 'print_parts'); os.makedirs(out, exist_ok=True)
    for f in os.listdir(out): os.remove(os.path.join(out, f))
    ix = {}; O.update(test_pieces(O))
    for k, (m, up, n) in O.items():
        m = O[k][0] = Q.clean(m); q = Q.laid(m, up); b = q.bounding_box(); f = k + ('_x%d' % n if n > 1 else '') + '.stl'; Q.write_stl(os.path.join(out, f), q); V = Q.turned(m, Q.frame(up)).bounding_box()
        ix[k] = dict(file=f, count=n, up=[float(v) for v in up], shift=[-(V[0] + V[3]) / 2, -(V[1] + V[4]) / 2, -V[2]], size=[round(b[3] - b[0], 1), round(b[4] - b[1], 1), round(b[5], 1)], cm3=round(q.volume() / 1000, 2)); print('%-20s x%-2d %6.1f x %6.1f x %6.1f  %7.1f cm3  pieces %d %s' % (k, n, *ix[k]['size'], q.volume() / 1000, len(q.decompose()), '' if max(ix[k]['size']) <= 250 else 'TOO LARGE'))
    json.dump(dict(sizes=S, door=DOOR, parts=ix), open(os.path.join(out, 'parts_index.json'), 'w'), indent=1); say('written')
    pickle.dump({k: (*R.arrays(m), up, n) for k, (m, up, n) in O.items()}, open(os.path.join(os.environ.get('RONIN_CACHE', out), 'parts.pkl'), 'wb'), 4)
