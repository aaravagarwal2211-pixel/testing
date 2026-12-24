#!/usr/bin/env python3
"""Cuts the helmet of ronin_helmet.py into printable parts, adds pins, screw points and small hardware, and writes one STL per part.

Run:  python3 ronin_parts.py            (about 3 minutes; all sizes are in SIZES at the top of ronin_helmet.py)
One-off change:  python3 ronin_parts.py --set PIN_D=5 JOINT_CLEARANCE=0.25        Other folder for the files:  --out my_folder
"""
import math, os, pickle, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import manifold3d as mf
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
import ronin_helmet as R, ronin_extras

RND, MIT = mf.JoinType.Round, mf.JoinType.Miter
# loose pins: joint, and a point (x, F, z) near which the pin sits; the script moves it to the right depth under the outside
PINS = dict(crown=[(90, 9), (92, 31), (43, 95), (55, -53)], centre=[(-50, 167), (41, 174), (84, 162)], brow=[(119, 124), (143, 71)],       # crown: (x, F).  centre and brow: (F, z)
            rear=[(104, 8), (109, 60), (92, 111)], nape_side=[(86, -45), (96, -19)], nape=[],                                                 # rear and nape_side: (x, z).  nape: (x, F)
            face=[(0, 145), (95, 101)])                                                                                                   # (x, F)
POD_SCREWS = [(22.8, 40.6), (30.5, 60.0)]           # (F, z) of the two screws that hold each pod, driven from inside the helmet
RAIL_SCREWS = [-25.0, 15.0]                         # along the rail from its middle: screws from inside the pod
TRAY_PINS = [-15.0, 35.2]                           # along the servo from its shaft
GUIDE = (27.0, 42.0, 31.0, 51.0)                    # glasses guide: F from, to, z from, to

# =====================================================================================================  helpers
def at(g, f, p): p = np.atleast_2d(p); return map_coordinates(f, ((np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]]) - g.o) / g.h).T, order=1, mode='nearest')
def unit(v): v = np.array(v, float); return v / np.linalg.norm(v)
def frame(n):
    """rotation that turns direction n upwards"""
    n = unit(n); a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0]); r = unit(np.cross(n, a)); return np.stack([np.cross(r, n), r, n])
def turned(m, Q, t=(0, 0, 0)): return m.transform(np.column_stack([Q, np.array(t, float)]))
def cylinder(p, n, a, b, r, r2=None, seg=64):
    """round bar along n through p, from a to b"""
    return mf.Manifold.cylinder(b - a, r, r if r2 is None else r2, seg).translate([0, 0, a]).transform(np.column_stack([frame(n).T, np.array(p, float)]))
def slab(cs, x0, x1): return cs.extrude(x1 - x0).transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float))          # outline in (F, z), from x0 to x1
def circle(p, r, seg=96): return mf.CrossSection.circle(r, seg).translate(p)
def mirrored(m): return m.mirror([1, 0, 0])
def countersunk(p, n, head=3.15, hole=1.65, depth=12): return cylinder(p, n, -depth, 1, hole) + cylinder(p, n, -(head - hole), 0.01, hole, head) + cylinder(p, n, 0, 1, head)          # screw hole; p on the surface, n outwards
def nut(p, n, deep, af=5.8): return mf.Manifold.cylinder(deep + 1, af / math.sqrt(3), af / math.sqrt(3), 6).translate([0, 0, -deep]).transform(np.column_stack([frame(n).T, np.array(p, float)]))
def cut(m, *planes):
    for n, d in planes: m = m.trim_by_plane([float(q) for q in n], float(d))
    return m
def edge_chamfer(m, n, d, c, steps=8):
    """45 degree chamfer round everything that lies on the cut plane n.p = d (part on the side n points to)"""
    if c <= 0: return m
    Q = frame(n); q = turned(m, Q, (0, 0, -d)); h = c / steps; keep = q.trim_by_plane([0, 0, 1], c)
    out = [q.slice((k + 0.5) * h).offset(-(c - (k + 0.5) * h), RND, 2, 16).extrude(h + 0.004).translate([0, 0, k * h]) for k in range(steps)]
    return turned(mf.Manifold.batch_boolean([keep] + out, mf.OpType.Add), Q.T, np.array(Q.T) @ [0, 0, d])

def eased(m, others, gap=0.12):
    """m with a small glue gap to whatever it is seated against"""
    b = m.bounding_box(); box = mf.Manifold.cube([b[k + 3] - b[k] + 2 for k in range(3)]).translate([b[k] - 1 for k in range(3)]); near = mf.Manifold.batch_boolean([q ^ box for q in others], mf.OpType.Add)
    return max((m - mf.Manifold.batch_boolean([near.translate([gap * a for a in d]) for d in ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))], mf.OpType.Add)).decompose(), key=lambda q: q.volume())
def field_box(g, f, pad=3):
    """smallest part of the grid that holds a solid"""
    m = f < 0; r = [np.flatnonzero(m.any(tuple(k for k in range(3) if k != a))) for a in range(3)]; return tuple(slice(max(0, q[0] - pad), q[-1] + pad + 1) for q in r)
def solid_of(g, f, sides=1):
    """field to solid; sides 2 = the full width, 1 = the half with x > 0"""
    if sides == 2: w, o = R.whole(g, f)
    else: w, o = f, g.o
    b = field_box(g, w); w = np.pad(w[b], 1, constant_values=4.0); o = o + (np.array([q.start for q in b]) - 1) * g.h; return R.solid(*R.mesh_field(w, o, g.h), tol=0.02, keep=200.0)

# =====================================================================================================  space that must stay free
def head(g, B, L, H):
    """smooth head shape: breadth, length, height above the ear canal"""
    out = None
    for r, c in (((B / 2, L / 2, H - 35), (0, 0, 35)), ((65 * B / 156, 75 * L / 200, 65), (0, 20, -30))):
        q = [(a - k) / np.float32(s) for a, k, s in zip((g.X, g.F, g.Z), c, r)]; k = np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2); e = (k - 1) * np.sqrt((q[0] * r[0]) ** 2 + (q[1] * r[1]) ** 2 + (q[2] * r[2]) ** 2) / np.maximum(k, 1e-6); out = e if out is None else np.minimum(out, e)
    return out.astype(np.float32)
HEADS = {54: (147, 192, 129), 56: (153, 200, 131), 58: (159, 208, 133), 60: (164, 215, 135)}
def servo_axes():
    t = math.radians(R.SERVO_DEG); return np.array(R.PIVOTS['A']), np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
def on_servo(u, v): A, U, W = servo_axes(); return A + u * U + v * W
def tray_size(S): e = (S['SERVO_HOLES_L'] - S['SERVO_L']) / 2 + 4.4; return -S['SERVO_SHAFT'] - e - 0.4, S['SERVO_L'] - S['SERVO_SHAFT'] + e + 0.4, S['SERVO_W'] / 2 + 3.6
def fan_axes(S): ax = unit([S['FAN_X'], S['FAN_F'], 133.0]); u = unit([ax[2], 0, -ax[0]]); return ax, u, np.cross(ax, u)
def free_room(g, S, shell=True):
    """distance to everything inside the helmet that nothing may be added in"""
    X = np.abs(g.X); A, U, W = servo_axes(); a = (g.F - A[0]) * np.float32(U[0]) + (g.Z - A[1]) * np.float32(U[1]); b = (g.F - A[0]) * np.float32(W[0]) + (g.Z - A[1]) * np.float32(W[1]); u0, u1, v = tray_size(S); wall = S['RECESS_X'] - S['WALL']
    servo = np.maximum(np.maximum(np.maximum(u0 - a, a - u1), np.abs(b) - v), np.maximum(wall - S['SERVO_H'] - 4 - X, X - wall))
    arms = np.maximum(np.maximum(68 - X, X - 81), np.maximum(np.maximum(-4 - g.F, g.F - 102), np.maximum(33 - g.Z, g.Z - 49)))
    guide = np.maximum(np.maximum(np.maximum(GUIDE[0] - g.F, g.F - GUIDE[1]), np.maximum(GUIDE[2] - g.Z, g.Z - GUIDE[3])), np.maximum(S['GUIDE_X'] - X, X - wall))
    ax, p, q = fan_axes(S); P, Q, H = [X * np.float32(k[0]) + g.F * np.float32(k[1]) + (g.Z - 30) * np.float32(k[2]) for k in (p, q, ax)]; s = S['FAN_SIZE'] / 2 + 3; fan = np.maximum(np.maximum(np.abs(P), np.abs(Q)) - s, 100 - H)
    out = np.minimum(np.minimum(head(g, *HEADS[58]) - 2.0, R.glasses(g, S) - 0.5), np.minimum(np.minimum(servo - 1.0, arms - 1.5), np.minimum(guide - 1.0, fan - 1.0)))
    if shell: out = np.minimum(out, np.minimum(g.move - S['MOVE_GAP'], g.link - S['LINK_IN']))
    return out.astype(np.float32)

# =====================================================================================================  material added on the inside
def boss(g, p, n, o, s, S):
    """boss for a pin, across the cut, with 45 degree ends; it reaches s mm along o to join the wall"""
    r = S['PIN_D'] / 2 + S['JOINT_CLEARANCE'] + S['BOSS_WALL']; L = S['PIN_DEEP'] + 1.5; q = [g.X - np.float32(p[0]), g.F - np.float32(p[1]), g.Z - np.float32(p[2])]; dot = lambda e: sum(q[k] * np.float32(e[k]) for k in range(3)); h = dot(n); t = dot(o); a = np.sqrt(np.maximum(sum(k * k for k in q) - h * h - t * t, 0) + (t - np.clip(t, 0, np.float32(s))) ** 2)
    return np.maximum(a - r, (a + np.abs(h) - L - r) / np.float32(math.sqrt(2)))
def pin_place(g, deep, o, n, S):
    """slides a pin inwards from the outside surface until the whole hole is well covered; returns its centre, the way to the wall and how far that is"""
    n = unit(n); a = unit(np.cross(n, [1, 0, 0]) if abs(n[0]) < 0.9 else np.cross(n, [0, 1, 0])); c = np.cross(n, a); o = np.array(o, float); cover = S['PIN_D'] / 2 + S['JOINT_CLEARANCE'] + 1.9; s = np.arange(-14, 14.1, 0.5); U, V = np.meshgrid(s, s, indexing='ij'); P = o + U.reshape(-1, 1) * a + V.reshape(-1, 1) * c
    v = at(g, deep, P); k = np.flatnonzero((v > 0.2) & (v < 1.6)); q = P[k[np.argmin(np.linalg.norm(P[k] - o, axis=1))]]          # nearest point just under the outside
    G = np.array([(at(g, deep, q + 1.5 * e)[0] - at(g, deep, q - 1.5 * e)[0]) for e in (a, c)]); w = G[0] * a + G[1] * c
    if abs(o[0]) < 1e-6: q[0] = 0.0; w[0] = 0.0
    w = unit(w); t = np.linspace(-S['PIN_DEEP'] - 0.3, S['PIN_DEEP'] + 0.3, 13)
    for d in np.arange(2.0, 16, 0.25):
        C = q + d * w
        if at(g, deep, C + t[:, None] * n).min() >= cover: return C, -w, d
    raise RuntimeError('no room for the pin near %s' % (o,))
def inside_depth(g, d, c): F = R.filled(g, d < 0, c); return (distance_transform_edt(F) * g.h).astype(np.float32), F          # how deep under the outside, for the solid and everything in it
def thicker(g, f, deep, room, want):
    """fills walls up to the wanted thickness from the inside, wherever something had cut into them"""
    b = field_box(g, f); w = np.pad(f[b], 1, constant_values=4.0); o = g.o + (np.array([q.start for q in b]) - 1) * g.h; V, T = R.mesh_field(w, o, g.h); N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); M = np.zeros_like(V)
    for k in range(3): M += np.stack([np.bincount(T[:, k], N[:, q], len(V)) for q in range(3)], 1)
    M /= np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-12); ts = np.arange(0.5, want + 0.3, 0.1); Y = np.stack([at(g, f, V - t * M) for t in ts], 1); out = Y > 0; t = np.where(out.any(1), ts[np.argmax(out, 1)], 9.0)
    thin = (t < want) & (at(g, deep, V + 1.2 * M) < 0.5) & (at(g, deep, V - 1.6 * M) > 0.5); r = want / 2 + 0.03; C = V[thin] - r * M[thin]
    if not len(C): return f, 0
    D, _ = cKDTree(C).query(np.argwhere(np.abs(f) < 4) * g.h + g.o, distance_upper_bound=r + 3, workers=-1); e = np.full(g.shape, np.float32(4)); e[np.abs(f) < 4] = np.minimum(D, r + 3) - r
    return R.rmin(f, np.maximum(np.maximum(R.soften(e), -room), 1.25 - deep), 0.4).astype(np.float32), int(thin.sum())          # stays well under the outside, which must not change
def behind(g, solid, c):
    """the solid and everything hidden behind it, seen from the point c"""
    out = solid.copy(); a = 1 / (1 + 0.6 * g.h / 150); ax = (np.abs(g.x), g.f, g.z); i = lambda k, a: np.clip(np.rint(((ax[k] - c[k]) * a + c[k] - g.o[k]) / g.h), 0, g.shape[k] - 1).astype(int)
    while a > 1 / 60: out |= out[np.ix_(i(0, a), i(1, a), i(2, a))]; a = a * a
    return out
def gussets(g, f, up, deep, room, c, beyond=None, pocket=None, slope=0.84):
    """45 degree fill under every overhang on the inside, for a print standing along axis `up` (+-1, 2, 3 = x, F, z); the fill leans on the wall behind it"""
    ax = abs(up) - 1; b = field_box(g, f, 1); view = lambda a: np.moveaxis(a[b], ax, 0)[::-1 if up > 0 else 1]; hid = behind(g, f < 0, c); block = np.maximum(np.maximum(-view(room), 1.3 - view(deep)), np.where(view(hid if pocket is None else pocket) & (view(f) > 0), 1, -9)).astype(np.float32); B = view(f < 0)          # nothing is added in closed pockets behind a wall
    A = view(hid if beyond is None else hid | beyond)          # the cut faces stand upright, so the fill may run right up to them
    def flat(m): return ((distance_transform_edt(~m) - distance_transform_edt(m)) * g.h).astype(np.float32) - np.where(m, -0.5, 0.5).astype(np.float32) * g.h if m.any() else np.full(m.shape, np.float32(99))
    with ThreadPoolExecutor(6) as pool: E, M = list(pool.map(flat, A)), list(pool.map(flat, B))
    out = np.empty(A.shape, np.float32); a, m = E[0], M[0]; out[0] = m          # a: distance to open space; m: the material itself
    for k in range(1, len(E)): q = np.maximum(np.maximum(np.where(m > 0, m, -99), a + np.float32(slope * g.h)), np.where(block[k] > 0, block[k], -99)); a, m = np.minimum(E[k], q), np.minimum(M[k], q); out[k] = m
    out = np.maximum(gaussian_filter(np.clip(out, -4, 4), 0.8), block); full = np.full(f.shape, np.float32(4)); np.moveaxis(full[b], ax, 0)[::-1 if up > 0 else 1][...] = out; return full

# =====================================================================================================  the helmet, cut into parts
def face_plane(S): t = math.radians(S['FACE_CUT_TILT']); n = np.array([0, -math.sin(t), math.cos(t)]); return n, n @ [0, S['FACE_CUT_F'], S['FACE_CUT_Z']]
def pod_foot(S): t = math.radians(S['FACE_CUT_TILT']); n = np.array([0, -math.sin(t), math.cos(t)]); return n, max(n @ [0, *R.POD_MOVES[0]], n @ [0, *R.POD_MOVES[1]]) + S['MOVE_GAP'] + S['POD_FOOT']
TAB_PIN = (118.4, 24.6)          # x, F of the little pin (a cut piece of filament) between pod and tab
def tab_pin(S):
    n, e = pod_foot(S); return np.array([TAB_PIN[0], TAB_PIN[1], (e - n[1] * TAB_PIN[1]) / n[2]]), n
def pins(g, deep, S):
    """every pin: joint, centre, direction, way to the wall, distance to it; deep = depth fields of shell and face"""
    zc, fc, zn = S['CROWN_CUT'], S['REAR_CUT'], S['NAPE_CUT']; n, d = face_plane(S); out = []
    todo = [('crown', (x, f, zc), (0, 0, 1)) for x, f in PINS['crown']] + [(k, (0, f, z), (1, 0, 0)) for k in ('centre', 'brow') for f, z in PINS[k]] + [(k, (x, fc, z), (0, 1, 0)) for k in ('rear', 'nape_side') for x, z in PINS[k]]
    todo += [('nape', (x, f, zn), (0, 0, 1)) for x, f in PINS['nape']] + [('face', (x, f, (d - n[1] * f) / n[2]), n) for x, f in PINS['face']]
    for k, o, e in todo: C, w, d = pin_place(g, deep[k == 'face'], o, e, S); out.append((k, C, unit(e), w, d))
    return out
def half_planes(g, planes, extra=0.0): return np.maximum.reduce([R.full(g, (d - n[0] * g.X - n[1] * g.F - n[2] * g.Z).astype(np.float32) - e) for (n, d), e in planes])
def cut_parts(g, F, D, S, say):
    X, Y, Z = np.eye(3); zc, fc, zn = S['CROWN_CUT'], S['REAR_CUT'], S['NAPE_CUT']; n, d = face_plane(S); m, e = pod_foot(S); want = max(2.45, S['WALL'] - 0.15); far = 1.5
    room = free_room(g, S); deep, _ = inside_depth(g, D['shell'], R.SHELL_CENTRE); shell, k = thicker(g, F['shell'], deep, room, want); say('shell: %d thin points filled' % k)
    room_f = np.minimum(np.minimum(free_room(g, S, False), np.minimum(F['shell'], F['pod']) - 3.0), g.link - 1.0); deep_f, _ = inside_depth(g, D['face'], R.FACE_CENTRE); face, k = thicker(g, F['face'], deep_f, room_f + 1.4, want); say('face: %d thin points filled' % k)
    P = pins(g, (deep, deep_f), S)
    for j, c, a, o, r in P:
        if j == 'face': face = R.rmin(face, np.maximum(np.maximum(boss(g, c, a, o, r, S), 2.1 - deep_f), -room_f - 1.0), 1.0)
        else: shell = R.rmin(shell, np.maximum(np.maximum(boss(g, c, a, o, r, S), 2.1 - deep), -room), 1.0)
    say('pin bosses')
    # pods: bosses for the two screws from inside, standing on the shell
    form = D['pod']; pod = F['pod']; deep_p, _ = inside_depth(g, form, R.POD_CENTRE); room_p = np.minimum(np.minimum(g.move - S['MOVE_GAP'], g.link - S['LINK_IN']), np.minimum(D['shell'], F['shell']) - 0.2)
    pod, k = thicker(g, pod, deep_p, room_p, want); say('pods: %d thin points filled' % k)
    for f0, z0 in POD_SCREWS: r = np.sqrt((g.F - f0) ** 2 + (g.Z - z0) ** 2); pod = R.rmin(pod, np.maximum(np.maximum(R.full(g, r - 4.6), S['RECESS_X'] + 1 - np.abs(g.X)), np.maximum(np.where(form > -1.8, 1.8 + np.minimum(form, 0), -9), -room_p)).astype(np.float32), 1.0)
    c, a = tab_pin(S); q = [g.X - c[0], g.F - c[1], g.Z - c[2]]; h = sum(q[k] * a[k] for k in range(3)); r = np.sqrt(np.maximum(sum(k * k for k in q) - h * h, 0)); pod = R.rmin(pod, np.maximum(np.maximum(r - 2.9, np.abs(h) - 6.5), np.maximum(np.where(form > -1.4, 1.4 + np.minimum(form, 0), -9), -room_p)).astype(np.float32), 0.8)
    room_n = D['shell'] - 0.2; deep_n, _ = inside_depth(g, D['nvg'], (0.0, 20.0, 60.0)); nvg, k = thicker(g, F['nvg'], deep_n, room_n, want); say('mount: %d thin points filled' % k)
    pockets = {id(a): behind(g, b < 0, c) for a, b, c in ((shell, F['shell'], R.SHELL_CENTRE), (face, F['face'], R.FACE_CENTRE), (pod, F['pod'], R.POD_CENTRE), (nvg, F['nvg'], (0.0, 20.0, 60.0)))}          # as they are without the pin bosses
    # name: field, bed plane, other planes, print direction, sides in the field, depth under the outside, free room
    todo = dict(Crown=(shell, (X, 0), [(Z, zc)], 1, 1, deep, room), Side=(shell, (-Z, -zc), [(Y, fc), (X, 0)], -3, 1, deep, room), Rear=(shell, (Z, zn), [(-Y, -fc), (-Z, -zc)], 3, 2, deep, room), Nape=(shell, (-Z, -zn), [(-Y, -fc)], -3, 2, deep, room),
                Jaw=(face, (-n, -d), [], -3, 2, deep_f, room_f), Brow=(face, (n, d), [], 3, 2, deep_f, room_f), Pod=(pod, (m, e), [(X, 60)], 3, 1, deep_p, room_p), Tab=(pod, (-m, -e), [(X, 60), (-Y, -38.3)], -3, 1, deep_p, room_p), Mount=(nvg, (X, 0), [], 1, 1, deep_n, room_n))
    def one(kv):
        k, (f, bed, more, up, sides, dp, rm) = kv; p = np.maximum(f, half_planes(g, [(bed, 0.0)] + [(q, far) for q in more])); g1 = gussets(g, p, up, dp, rm, {id(deep): R.SHELL_CENTRE, id(deep_f): R.FACE_CENTRE, id(deep_p): R.POD_CENTRE, id(deep_n): (0.0, 20.0, 60.0)}[id(dp)], half_planes(g, [(q, far) for q in more]) > 0 if more else None, pockets[id(f)]); added = float(((g1 < 0) & (f > 0) & (half_planes(g, [(bed, 0.0)] + [(q, 0.0) for q in more]) < 0)).sum()) * g.h ** 3 / 1000 * sides
        s = solid_of(g, np.maximum(R.rmin(f, g1, 0.4), half_planes(g, [(bed, 3.0)] + [(q, 3.0) for q in more])), sides); s = cut(s, bed, *more); return k, s, added
    out = {}; allowed = {}
    with ThreadPoolExecutor(3) as pool:
        for k, s, a in pool.map(one, todo.items()):
            f, bed, more, _, sides, dp, rm = todo[k]; key = id(dp)
            s = max(s.decompose(), key=lambda q: q.volume()); c = 0          # loose scraps go first, or the ribs would tie them to the part
            if k not in ('Jaw', 'Brow', 'Mount'):          # ribs would show through the eyes and in the open mount
                if key not in allowed: allowed[key] = solid_of(g, (1.3 - dp).astype(np.float32), 2) - solid_of(g, rm.astype(np.float32), 2)          # inside the outside skin, minus the space that must stay free
                s, c = feet(s, bed[0], cut(allowed[key], bed, *more))
            out[k] = [s, bed, more]; say('%-6s %6.1f cm3, of that %.1f cm3 of 45 degree fill inside, %d ribs' % (k, s.volume() / 1000, a, c))
    return out, P

def link_outline(k, deg=0.0, grow=0.0):
    """outline (F, z) of a link at a crank angle: 0 = servo link, 1 = guide link"""
    _, C, E = R.pose(deg); p, q, a = (R.PIVOTS['A'], C, 10.5) if k == 0 else (R.PIVOTS['B'], E, 6.5); p, q = [tuple(float(t) for t in v) for v in (p, q)]
    return (mf.CrossSection.batch_hull([circle(p, 5.5), circle(q, 5.5)]) + circle(p, a)).offset(5.0, RND, 2, 64).offset(-5.0 + grow, RND, 2, 64)
def link_channel(S, gap=0.6):
    """everything the links pass through, with a gap all round"""
    x0 = S['RECESS_X'] + S['LINK_IN']; return slab(mf.CrossSection.batch_boolean([link_outline(k, float(d), gap) for d in np.linspace(0, R.OPEN_DEG, 60) for k in (0, 1)], mf.OpType.Add), S['RECESS_X'], x0 + S['LINK_THICK'] + gap)+ slab(mf.CrossSection.batch_boolean([step_outline(S, float(d), gap, a=4.5, b=2.5) for d in np.linspace(0, R.OPEN_DEG, 60)], mf.OpType.Add), x0, x0 + S['LINK_STEP'] + S['LINK_THICK'] + gap + 0.1)
def step_outline(S, deg=0.0, grow=0.0, a=0.0, b=0.0, hw=5.5):
    """the part of the servo link that is stepped out over the guide link; a, b lengthen it towards A and C"""
    A = np.array(R.PIVOTS['A']); C = R.pose(deg)[1]; u = unit(C - A); v = np.array([-u[1], u[0]]); return mf.CrossSection([[tuple(A + u * p + v * q) for p, q in ((S['LINK_STEP_FROM'] - a, -hw), (S['LINK_STEP_TO'] + b, -hw), (S['LINK_STEP_TO'] + b, hw), (S['LINK_STEP_FROM'] - a, hw))]], mf.FillRule.EvenOdd).offset(grow, RND, 2, 32)
def clean(m, least=1.0):
    """rounds the corners' coordinates as the STL will, and drops crumbs under `least` mm3"""
    for _ in range(3):
        V, T = R.arrays(m); u, i = np.unique(V.astype(np.float32), axis=0, return_inverse=True); T = i.reshape(-1)[T]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; q = mf.Manifold(mf.Mesh(u, T.astype(np.uint32))); k = q.decompose() if q.status() == mf.Error.NoError else m.decompose()
        big = [a for a in k if a.volume() > least]; m = big[0] if len(big) == 1 else mf.Manifold.compose(big)
        if len(big) == len(k) and q.status() == mf.Error.NoError: break
        m = m.simplify(0.02)
    return m
def feet(m, up, ok, h=0.5, reach=26.0):
    """small 45 degree ribs, on the inside, from the wall up to every spot whose first layer would hang in the air; ok = where they may stand.  Spots no such foot can reach are left to the slicer"""
    Q = frame(up); q = turned(m, Q); b = q.bounding_box(); z0, z1 = b[2], b[5]; zs = np.arange(z0 + 0.1, z1, h); lay = [q.slice(float(z)) for z in zs]; add = []
    for i in range(1, len(zs)):
        far = lay[i] - lay[i - 1].offset(0.05, RND, 2, 12)
        if far.area() < 0.15: continue
        for s in far.decompose():
            pts = np.concatenate([np.asarray(a) for a in s.to_polygons()]) if s.area() > 0.04 else None
            if pts is None or (s.offset(0.12, RND, 2, 12) ^ lay[i - 1]).area() > 1e-6: continue
            c = (pts.min(0) + pts.max(0)) / 2; rad = float(np.linalg.norm(pts - c, axis=1).max())
            for k in range(i - 2, max(-1, i - int(reach / h)), -1):
                core = lay[k].offset(-1.0, RND, 2, 12); w = [np.asarray(a) for a in core.to_polygons()]
                if not w: continue
                w = np.concatenate([np.concatenate([a + (np.roll(a, -1, 0) - a) * t for t in (0, .25, .5, .75)]) for a in w]); d = np.linalg.norm(w - c, axis=1); j = int(np.argmin(d)); dz = zs[i] - zs[k]
                if d[j] + rad > 0.95 * dz + 1.0: continue
                r = min(max(rad, 1.0), 2.2); foot = mf.Manifold.cylinder(0.8, 1.0, 1.0, 16).translate([float(w[j][0]), float(w[j][1]), float(zs[k] - 0.8)]); top = mf.CrossSection.hull(s).offset(0.3, RND, 2, 16).extrude(0.6).translate([0, 0, float(zs[i] - 0.1)]); back = (lay[i] - s.offset(0.2, RND, 2, 12)).offset(-1.0, RND, 2, 12); e = [np.asarray(a) for a in back.to_polygons()]
                if not e: continue
                e = np.concatenate([np.concatenate([a + (np.roll(a, -1, 0) - a) * t for t in (0, .25, .5, .75)]) for a in e]); e = e[int(np.argmin(np.linalg.norm(e - w[j], axis=1) + np.linalg.norm(e - c, axis=1)))]
                foot = mf.Manifold.batch_hull([foot, top, mf.Manifold.cylinder(0.8, 1.0, 1.0, 16).translate([float(e[0]), float(e[1]), float(zs[i] - 0.4)])])          # a rib, filled up to the wall behind it
                if all((foot.slice(float(zs[j2])).offset(0.4, RND, 2, 12) ^ lay[j2]).area() > 0.2 for j2 in range(k, i)): add.append(foot); break          # it must lie against the wall all the way, never stand free
    if not add: return m, 0
    return max((m + (turned(mf.Manifold.batch_boolean(add, mf.OpType.Add), Q.T) ^ ok)).decompose(), key=lambda a: a.volume()), len(add)
def no_flakes(m, n, d, h=1.3, grow=1.6):
    """takes away thin flakes that lie on a cut plane and do not rise h above it"""
    Q = frame(n); q = turned(m, Q, (0, 0, -d)); up = q.translate([0, 0, -h]).slice(0.0).offset(grow, RND, 2, 32); b = q.bounding_box()
    slab_ = mf.Manifold.cube([b[3] - b[0] + 4, b[4] - b[1] + 4, h + 1]).translate([b[0] - 2, b[1] - 2, -1]); return turned(q - (slab_ - up.extrude(h + 3).translate([0, 0, -1.5])), Q.T).translate([float(t) for t in np.array(n, float) * d])
def finish(M, P, S, g, D):
    """holes, screw points and chamfered cut edges; then the left and right copies.  Returns name: [solid in helmet position, print direction, how many]"""
    r, L = S['PIN_D'] / 2 + S['JOINT_CLEARANCE'], S['PIN_DEEP'] + 0.3; both = lambda c, a: [cylinder(c, a, -L, L, r)] + ([cylinder(c * [-1, 1, 1], a * [-1, 1, 1], -L, L, r)] if abs(c[0]) > 1e-6 else []); wall = S['RECESS_X']; T = S['WALL']; Xp = np.array([1.0, 0, 0]); A = R.PIVOTS
    side = lambda q, x: np.array([x, *q]); hinge = [mf.Manifold.batch_hull([cylinder(side(np.array(A['A']) + [0, q], wall), Xp, -T - 2, 0.6, S['HORN_D'] / 2 + 1.1, seg=128) for q in (0.0, -0.25)]), cylinder(side(A['B'], wall), Xp, -T - 2, 1, 1.65), cylinder(side(A['D'], wall), Xp, -T - 2, 1, 3.8)]
    hinge += [cylinder(side(on_servo(u, 0), wall), Xp, -T - 2, 0.6, r) for u in TRAY_PINS] + [cylinder(side(((GUIDE[0] + GUIDE[1]) / 2, z), wall), Xp, -T - 2, 0.6, r) for z in (GUIDE[2] + 4.5, GUIDE[3] - 4.5)]
    if S['MAGNET_D'] > 0: hinge.append(cylinder(side(np.array(A['A']) + S['MAGNET_AT'] * unit(np.array(A['C']) - np.array(A['A'])), wall), Xp, -T - 2, 1, S['MAGNET_D'] / 2))
    for q in POD_SCREWS: hinge += [cylinder(side(q, wall), Xp, -T - 2, 1.4, 3.3), cylinder(side(q, wall), Xp, 1, 6, 1.75)]
    ear = wall + S['EAR_IN'] + S['EAR_THICK']; pivots = [countersunk(side(A['C'], ear), Xp, depth=5), cylinder(side(A['D'], ear), Xp, -5, 1, 1.65), nut(side(A['D'], ear), Xp, 1.4)]
    rc, al, w, nn = R.rail_frame(S); screws = [cylinder(side(q, wall + 3), Xp, -1, 10.5, 1.25) for q in POD_SCREWS] + [cylinder(rc + al * s, nn, -8, 1, 1.75) for s in RAIL_SCREWS]
    joints = dict(Crown=('crown', 'centre'), Side=('crown', 'rear', 'nape_side', 'brow'), Rear=('crown', 'rear', 'nape'), Nape=('nape', 'nape_side'), Jaw=('face',), Brow=('face',), Pod=(), Tab=(), Mount=()); out = {}
    for k, (m, bed, more) in M.items():
        if k == 'Rear': m = no_flakes(m, *bed)
        tools = [q for j, p, a, _, _ in P if j in joints[k] for q in both(p, a)]
        if k in ('Side', 'Pod', 'Tab'): tools.append(link_channel(S))
        if k in ('Pod', 'Tab'): c, a = tab_pin(S); tools.append(cylinder(c, a, -4.3, 4.3, 1.05))
        if k == 'Side': tools += hinge + [R.drill(R.BROW_HOLE, 1), cylinder(side(A['A'], wall), Xp, -T - 5.5, -T, 15.0, seg=128)]          # the last one gives the crank room to turn
        if k in ('Side', 'Pod'): tools.append(cylinder(side(A['A'], wall), Xp, -0.2, 1.4, 13.2, seg=128))
        if k == 'Pod': tools += screws
        if k == 'Jaw': tools += pivots + [mirrored(q) for q in pivots] + [R.drill(R.CHIN_HOLE, 1), R.drill(R.CHIN_HOLE, -1)]
        if k == 'Brow': n, d = face_plane(S); tools += [mf.Manifold.cube([40, 90, 12], True).translate([x, 37, 24]) ^ mf.Manifold.cube([400, 400, 400], True) for x in (120, -120)]          # the lip under the rail belongs to the jaw
        if k == 'Rear' and S['BUTTON_D'] > 0:
            p = np.array([[x, S['BUTTON_F'], S['BUTTON_Z']] for x in np.arange(60, 130, 0.25)]); v = at(g, D['shell'], p); q = p[np.flatnonzero(v < 0)[-1]]; b = np.array([at(g, D['shell'], q + e)[0] - at(g, D['shell'], q - e)[0] for e in 2.0 * np.eye(3)]); tools.append(mirrored(cylinder(q, unit(b), -9, 9, S['BUTTON_D'] / 2, seg=96)))
        m = mf.Manifold.batch_boolean([m] + tools, mf.OpType.Subtract) if tools else m; m = max(m.decompose(), key=lambda q: q.volume())
        for n, d in [bed] + [q for q in more if k not in ('Pod', 'Tab')]: m = edge_chamfer(m, n, d, S['BED_CHAMFER'])
        m = m.simplify(0.01); up = np.array(bed[0], float)
        if k in ('Crown', 'Side', 'Pod', 'Tab', 'Mount'): out[k + '_Left'] = [m, up, 1]; out[k + '_Right'] = [mirrored(m), up * [-1, 1, 1], 1]
        else: out[k] = [m, up, 1]
    out['Mount_Left'][0] = eased(out['Mount_Left'][0], [out['Crown_Left'][0], out['Side_Left'][0]]); out['Mount_Right'][0] = mirrored(out['Mount_Left'][0]); return out

# =====================================================================================================  small hardware
def glasses_guide(S, gx):
    """channel for a temple arm; gx = how far in it reaches"""
    side = lambda q, x: np.array([x, *q]); r, xi, Xp = S['PIN_D'] / 2 + S['JOINT_CLEARANCE'], S['RECESS_X'] - S['WALL'], np.array([1.0, 0, 0])
    f0, f1, z0, z1 = GUIDE; t = 2.6; pr = [(xi, z0), (xi, z1), (xi - t, z1), (xi - t, z1 - 6.5), (gx + 5 + t, z1 - 1.0), (gx, z1 + 0.6), (gx, z1 - 2.0), (gx + 5, z1 - 3.6), (gx + 5, z0 + 3.6), (gx, z0 + 2.0), (gx, z0 - 0.6), (gx + 5 + t, z0 + 1.0), (xi - t, z0 + 6.5), (xi - t, z0)]
    cs = mf.CrossSection([pr], mf.FillRule.NonZero); cs = cs.offset(1.0, RND, 2, 32).offset(-1.8, RND, 2, 32).offset(0.8, RND, 2, 32); m = cs.extrude(f1 - f0).transform(np.array([[1, 0, 0, 0], [0, 0, 1, f0], [0, 1, 0, 0]], float)); m = m.mirror([0, 1, 0]).mirror([0, 1, 0])
    m = m - mf.Manifold.batch_boolean([cylinder(side(((f0 + f1) / 2, z), xi), Xp, -9, 1, r) for z in (z0 + 4.5, z1 - 4.5)], mf.OpType.Add); return m.translate([-0.1, 0, 0])
def hardware(S, g, F, parts):
    """name: [solid at its place on the left side, print direction, how many to print]"""
    A = {k: np.array(v) for k, v in R.PIVOTS.items()}; wall, T = S['RECESS_X'], S['WALL']; x0 = wall + S['LINK_IN']; x1 = x0 + S['LINK_PLATE']; Xp = np.array([1.0, 0, 0]); side = lambda q, x: np.array([x, *q]); r, out = S['PIN_D'] / 2 + S['JOINT_CLEARANCE'], {}
    def plate(cs, a, b, c=0.4): return slab(cs, a + c, b - c) + mf.Manifold.batch_boolean([slab(cs.offset(-c + k * c / 4, RND, 2, 32), q, q + c / 4 + 0.004) for k in range(4) for q in (a + k * c / 4, b - (k + 1) * c / 4 - 0.004)], mf.OpType.Add)          # flat plate with chamfered edges
    st, flat = S['LINK_STEP'], link_outline(0); hole = step_outline(S, hw=9.0); m = plate(flat - hole, x0, x1, 0.4)          # both ends lie flat on the wall side, the middle is stepped out, with 45 degree ramps
    m = m + plate(step_outline(S), x0 + st, x1 + st) + mf.Manifold.batch_boolean([mf.Manifold.batch_hull([slab(step_outline(S, a=p0, b=p1) - step_outline(S, a=q0, b=q1, hw=9.0), x, x + 0.4) for x, p0, p1, q0, q1 in ((x0 + 0.0, *e0), (x1 - 0.4, *e0), (x0 + st, *e1), (x1 + st - 0.4, *e1))]) for e0, e1 in (((st + 1.5, -30, st - 1.0, -29), (0.5, -30, -2.0, -29)), ((-30, st + 1.5, -29, st - 1.0), (-30, 0.5, -29, -2.0)))], mf.OpType.Add)
    u = unit(A['C'] - A['A']); v = np.array([-u[1], u[0]]); h = S['HORN_CIRCLE'] / 2 / math.sqrt(2)
    if S['MAGNET_D'] > 0: m = m - cylinder(side(A['A'] + S['MAGNET_AT'] * u, x0), Xp, -1, 5, S['MAGNET_D'] / 2)
    m = m - cylinder(side(A['A'], x1), Xp, -9, 1, 3.2) - mf.Manifold.batch_boolean([countersunk(side(A['A'] + a * h * u + b * h * v, x1), Xp, S['HORN_HEAD'] / 2, S['HORN_SCREW'] / 2) for a in (-1, 1) for b in (-1, 1)], mf.OpType.Add) - cylinder(side(A['C'], x0), Xp, -1, 9, 1.65) - nut(side(A['C'], x0), -Xp, 2.1)
    out['Link_Servo'] = [m, -Xp, 2]
    m = plate(link_outline(1), x0, x1) - countersunk(side(A['B'], x1), Xp) - countersunk(side(A['D'], x0), -Xp); out['Link_Guide_Left'] = [m, Xp, 1]; out['Link_Guide_Right'] = [mirrored(m), -Xp, 1]
    # servo tray: a frame the servo's flange screws onto, glued to the inside of the flat wall
    _, U, W = servo_axes(); xi = wall - T; u0, u1, vv = tray_size(S); box = lambda a, b, c, rr: mf.CrossSection([[tuple(on_servo(p, q)) for p, q in ((a + rr, -c + rr), (b - rr, -c + rr), (b - rr, c - rr), (a + rr, c - rr))]], mf.FillRule.EvenOdd).offset(rr, RND, 2, 48)
    f = 1 if on_servo(0, 1)[0] > on_servo(0, 0)[0] else -1; gap = mf.CrossSection([[tuple(on_servo(p, q * f)) for p, q in ((-S['SERVO_SHAFT'] - 0.4, 0), (S['SERVO_L'] - S['SERVO_SHAFT'] + 0.4, 0), (S['SERVO_L'] - S['SERVO_SHAFT'] + 0.4, vv + 5), (-S['SERVO_SHAFT'] - 0.4, vv + 5))]], mf.FillRule.EvenOdd)          # open at the front, where the wall of the recess is in the way
    m = plate((box(u0, u1, vv, 3.0) - box(-S['SERVO_SHAFT'] - 0.4, S['SERVO_L'] - S['SERVO_SHAFT'] + 0.4, S['SERVO_W'] / 2 + 0.3, 0.6) - gap).offset(-1.0, RND, 2, 48).offset(1.0, RND, 2, 48), xi - S['SERVO_DROP'], xi); mid = S['SERVO_L'] / 2 - S['SERVO_SHAFT']
    m = m - mf.Manifold.batch_boolean([cylinder(side(on_servo(mid + a * S['SERVO_HOLES_L'] / 2, b * S['SERVO_HOLES_W'] / 2), xi), Xp, -S['SERVO_DROP'] - 1, 1, 1.25) for a in (-1, 1) for b in (-1, 1)] + [cylinder(side(on_servo(p, 0), xi), Xp, -min(S['SERVO_DROP'] - 1.0, 2 * S['PIN_DEEP'] - 3.0), 1, r) for p in TRAY_PINS], mf.OpType.Add)
    m = eased(m, [parts['Side_Left'][0]], 0.08); out['Servo_Tray_Left'] = [m, Xp, 1]; out['Servo_Tray_Right'] = [mirrored(m), -Xp, 1]
    # glasses guide: a shallow channel the temple arm slides into, printed on its end
    out['Glasses_Guide'] = [glasses_guide(S, S['GUIDE_X']), np.array([0, 1.0, 0]), 2]
    # fan seat: square collar whose top follows the inside of the crown
    ax, p, q = fan_axes(S); s = S['FAN_SIZE'] / 2 + 3; Q = np.stack([p, q, ax]); up = np.array([0, 0, 30.0]); ring = mf.CrossSection.square([2 * s, 2 * s], True).offset(-3).offset(3, RND, 2, 48) - circle((0, 0), min(S['FAN_BORE'] / 2 + 1.2, S['FAN_HOLES'] / math.sqrt(2) - 1.25 - 1.6), 128); h = S['FAN_HOLES'] / 2
    a = np.arange(-s - 2, s + 2.1, 0.8); t = np.arange(95, 165, 0.25); U0, V0, H0 = np.meshgrid(a, a, t, indexing='ij'); v = at(g, F['shell'], np.stack([U0, V0, H0], -1).reshape(-1, 3) @ Q + up).reshape(U0.shape) < 0; roof = t[np.argmax(v, 2)]; ok = v.any(2) & (np.hypot(U0, V0)[:, :, 0] > S['FAN_BORE'] / 2 + 0.6)          # height of the crown's inside over the collar
    roof = gaussian_filter(roof[tuple(distance_transform_edt(~ok, return_distances=False, return_indices=True))], 0.8); base = roof[ok].min() - 5.0
    def lift(P): P = np.array(P); P[:, 2] = base + P[:, 2] * (map_coordinates(roof, ((P[:, :2] - a[0]) / 0.8).T, order=1, mode='nearest') - 0.1 - base); return P
    m = ring.extrude(1.0).refine_to_length(1.5).warp_batch(lift)
    m = m - mf.Manifold.batch_boolean([mf.Manifold.batch_hull([mf.Manifold.cylinder(6.0, 1.2, 1.2, 32).translate([a * k, b * k, base - 1]) for k in (h, h + 0.5)]) for a in (-1, 1) for b in (-1, 1)], mf.OpType.Add); m = edge_chamfer(m, (0, 0, 1), base, S['BED_CHAMFER'])
    out['Fan_Seat_Left'] = [eased(turned(m, Q.T, up), [parts['Crown_Left'][0]]), ax, 1]; out['Fan_Seat_Right'] = [mirrored(out['Fan_Seat_Left'][0]), ax * [-1, 1, 1], 1]
    c, al, w, n = R.rail_frame(S); rail = R.rail_solid(S, 1).trim_by_plane(n, float(n @ c) + 0.08); 
    for k in ('Pod', 'Tab'): parts[k + '_Left'][0] = eased(parts[k + '_Left'][0], [rail], 0.06); parts[k + '_Right'][0] = mirrored(parts[k + '_Left'][0])
    out['Rail'] = [rail - mf.Manifold.batch_boolean([cylinder(c + al * a, n, -1, 6.4, 1.25) for a in RAIL_SCREWS], mf.OpType.Add), n, 2]
    # loose pin, printed lying on its flat; cable clip
    def pin(L): R0 = S['PIN_D'] / 2; m = mf.Manifold.cylinder(L - 1, R0, R0, 48).translate([0, 0, 0.5]) + mf.Manifold.cylinder(0.5, R0 - 0.5, R0, 48) + mf.Manifold.cylinder(0.5, R0, R0 - 0.5, 48).translate([0, 0, L - 0.5]); return m.rotate([90, 0, 0]).trim_by_plane([0, 0, 1], -R0 * 0.72)
    out['Pin'] = [pin(2 * S['PIN_DEEP'] - 0.6), np.array([0, 0, 1.0]), sum(2 if q[0] and k not in ('centre', 'brow') else 1 for k, v in PINS.items() for q in v) + 8]
    cs = (mf.CrossSection.square([11, 2.4], True).translate([0, 1.2]) + circle((0, 4.6), 4.6)) - circle((0, 4.6), 2.3) - mf.CrossSection.square([3.4, 6], True).translate([0, 8.6]); cs = cs.offset(-0.5, RND, 2, 32).offset(0.5, RND, 2, 32); out['Cable_Clip'] = [cs.extrude(8.0), np.array([0, 0, 1.0]), 10]
    return out

# =====================================================================================================  drive for full-size servos
def drive_frame(S):
    """the servo's shaft, its two directions (F, z), and the direction and side of the push rod"""
    P, A, t = np.array([S['BIG_F'], S['BIG_Z']]), np.array(R.PIVOTS['A']), math.radians(S['BIG_DEG']); U = np.array([math.cos(t), math.sin(t)]); return P, A, U, np.array([-U[1], U[0]]), math.atan2(*(P - A)[::-1])
def drive_levels(S):
    """x of: crank arm, rod, servo arm (inner and outer face of each), then the servo's bottom"""
    q, t = S['DRIVE_GAP'], S['DRIVE_PLATE']; c1 = S['RECESS_X'] - S['WALL'] - q; c0 = c1 - t; r1 = c0 - q; r0 = r1 - S['ROD_PLATE']; a1 = r0 - q; a0 = a1 - t; return c0, c1, r0, r1, a0, a1, a0 - S['BIG_HORN']
def drive_tip(S, deg):
    """the rod's joint on the crank, seen from the crank's centre, at a crank angle"""
    P, A, U, W, w = drive_frame(S); q = w + math.radians(S['ARM_FROM'] + deg); return S['ARM_R'] * np.array([math.cos(q), math.sin(q)])
_SOLVED = {}
def drive_solve(S):
    """servo arm radius, rod length and the arm's direction when shut, so that SERVO_SWING degrees at the servo give the crank's whole travel and
    the arm stops equally far from its dead point (arm and rod in line) at both ends.  Also a table: servo degrees -> crank degrees."""
    from scipy.optimize import fsolve
    key = tuple(S[k] for k in ('ARM_R', 'ARM_FROM', 'SERVO_SWING', 'SERVO_TURN', 'BIG_F', 'BIG_Z', 'BIG_DEG')) + (R.OPEN_DEG,)
    if key in _SOLVED: return _SOLVED[key]
    P, A, _, _, w = drive_frame(S); shut, wide = [A + drive_tip(S, d) for d in (0.0, R.OPEN_DEG)]; swing, turn = math.radians(S['SERVO_SWING']), S['SERVO_TURN']
    ray = lambda a: np.array([math.cos(a), math.sin(a)]); angle = lambda v: math.atan2(v[1], v[0]); wrap = lambda a: (a + math.pi) % (2 * math.pi) - math.pi
    dead0, dead1 = angle(shut - P) + math.pi, angle(wide - P); margins = lambda a: (turn * wrap(a - dead0), -turn * wrap(a + turn * swing - dead1))
    def miss(q): a, r, L = q; m = margins(a); return [np.linalg.norm(shut - P - r * ray(a)) - L, np.linalg.norm(wide - P - r * ray(a + turn * swing)) - L, 10 * (m[0] - m[1])]
    q, _, ok, why = fsolve(miss, [dead0 + turn * 0.17, 11.5, np.linalg.norm(P - A)], full_output=True)
    if ok != 1 or min(margins(q[0])) < math.radians(3): raise ValueError('no push rod drive for these sizes: ' + why)
    a0, r, L = q; table = []; servo = np.arange(-14.0, S['SERVO_SWING'] + 14.01, 0.5)
    def crank(d, k):
        s = P + r * ray(a0 + turn * math.radians(d)) - A; n = np.linalg.norm(s); return math.degrees(wrap(angle(s) + k * math.acos(np.clip((n * n + S['ARM_R'] ** 2 - L * L) / (2 * n * S['ARM_R']), -1, 1)) - w) ) - S['ARM_FROM']
    k = min((1, -1), key=lambda k: abs(crank(0, k)) + abs(crank(S['SERVO_SWING'], k) - R.OPEN_DEG)); table = np.array([crank(d, k) for d in servo])
    _SOLVED[key] = dict(arm=float(r), rod=float(L), start=float(a0), margin=math.degrees(margins(a0)[0]), servo=servo, crank=table); return _SOLVED[key]
def servo_angle(S, deg):
    """servo angle (0 = shut) for a crank angle"""
    d = drive_solve(S); m = (d['servo'] >= 0) & (d['servo'] <= S['SERVO_SWING']); return float(np.interp(deg, d['crank'][m], d['servo'][m]))
def arm_tip(S, servo):
    """the rod's joint on the servo arm, seen from the servo's shaft, at a servo angle"""
    d = drive_solve(S); q = d['start'] + S['SERVO_TURN'] * math.radians(servo); return d['arm'] * np.array([math.cos(q), math.sin(q)])
def bar(p, q, r): return mf.CrossSection.batch_hull([circle(tuple(float(t) for t in p), r), circle(tuple(float(t) for t in q), r)])
def drive_shapes(S, servo=0.0):
    """outlines (F, z) of the crank, rod and servo arm at a servo angle"""
    P, A, *_ = drive_frame(S); d = drive_solve(S); t = drive_tip(S, float(np.interp(servo, d['servo'], d['crank']))); k = arm_tip(S, servo); f = lambda c: circle(tuple(float(v) for v in c), 14.0)
    return mf.CrossSection.batch_hull([f(A), circle(tuple(float(v) for v in A + t), 5.6)]), bar(A + t, P + k, 5.0), mf.CrossSection.batch_hull([circle(tuple(float(v) for v in P), 13.2), circle(tuple(float(v) for v in P + k), 5.6)])
def insert_pose(S):
    """how the arm and the rod point while the servo, with both screwed on, is pushed into the frame: joint and rod end in the servo's own directions"""
    d = drive_solve(S); q = unit([0.3, -1.0]); return q * d['arm'], q * d['arm'] + unit([0.17, -1.0]) * d['rod']
def insert_outline(S, gap=0.8):
    P, A, U, W, _ = drive_frame(S); t, e = [P + q[0] * U + q[1] * W for q in insert_pose(S)]; f = lambda q, r: circle(tuple(float(v) for v in q), r + gap)
    return mf.CrossSection.batch_hull([f(P, 13.2), f(t, 5.6)]) + mf.CrossSection.batch_hull([f(t, 5.0), f(e, 5.0)])
def big_servo(S):
    """a full-size servo with its horn, for checks"""
    P, A, U, W, _ = drive_frame(S); x = drive_levels(S)[-1]; box = lambda a, b, c: mf.CrossSection([[tuple(P + u * U + v * W) for u, v in ((a, -c), (b, -c), (b, c), (a, c))]], mf.FillRule.EvenOdd); s, l, w = S['BIG_SHAFT'], S['BIG_L'], S['BIG_W'] / 2; m = (54.0 - l) / 2
    return slab(box(-s, l - s, w), x, x + S['BIG_TOP']) + slab(box(-s - m, l - s + m, w - 1), x + S['BIG_EARS'], x + S['BIG_EARS'] + S['BIG_EAR_T']) + slab(circle(tuple(P), 5.0), x + S['BIG_TOP'], x + S['BIG_HORN'] - 2) + slab(circle(tuple(P), 13.0), x + S['BIG_HORN'] - 2, x + S['BIG_HORN'])
def no_slivers(m, thin=1.2, h=0.25):
    """takes away everything thinner than `thin`, looked at layer by layer along x (the way the part is printed)"""
    b = m.bounding_box(); cut = []; turn = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float); back = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]], float); q = m.transform(back)
    for x in np.arange(b[0] + h / 2, b[3], h):
        c = q.slice(float(x)); d = c - c.offset(-thin / 2, RND, 2, 24).offset(thin / 2 + 0.02, RND, 2, 24); d = mf.CrossSection.batch_boolean([k for k in d.decompose() if k.area() > 0.4] or [mf.CrossSection()], mf.OpType.Add)
        if not d.is_empty(): cut.append(slab(d.offset(0.05, RND, 2, 12), x - h / 2 - 0.01, x + h / 2 + 0.01))
    r = m - mf.Manifold.batch_boolean(cut, mf.OpType.Add) if cut else m; return max(r.decompose(), key=lambda k: k.volume())
def drive(S, parts):
    """crank, push rod, servo arm, servo plate and the frame glued into the shell.  name: [solid on the left side, print direction, how many]"""
    P, A, U, W, _ = drive_frame(S); c0, c1, r0, r1, a0, a1, xb = drive_levels(S); Xp = np.array([1.0, 0, 0]); wall, xi = S['RECESS_X'], S['RECESS_X'] - S['WALL']; side = lambda q, x: np.array([x, *q]); t = drive_tip(S, 0.0); ta = arm_tip(S, 0.0); at2 = lambda u, v: P + u * U + v * W; out = {}
    def plate(cs, a, b, c=0.4): return slab(cs, a + c, b - c) + mf.Manifold.batch_boolean([slab(cs.offset(-c + k * c / 4, RND, 2, 32), q, q + c / 4 + 0.004) for k in range(4) for q in (a + k * c / 4, b - (k + 1) * c / 4 - 0.004)], mf.OpType.Add)
    cs_c, cs_r, cs_a = drive_shapes(S); both = lambda m, up, k: out.update({k + '_Left': [m, up, 1], k + '_Right': [mirrored(m), up * [-1, 1, 1], 1]}); C = np.array(R.PIVOTS['C']); u = unit(C - A); v = np.array([-u[1], u[0]]); h = S['HORN_CIRCLE'] / 2 / math.sqrt(2)
    # crank: turns in the round hole of the side wall; the servo link is screwed on from outside
    hub = S['HORN_D'] / 2 + 0.7; top = wall + 0.2; m = plate(cs_c, c0, c1) + cylinder(side(A, top), Xp, c1 - top - 0.5, -0.4, hub, seg=128) + cylinder(side(A, top), Xp, -0.4, 0, hub, hub - 0.4, seg=128)
    m = m - mf.Manifold.batch_boolean([cylinder(side(A + a * h * u + b * h * v, wall), Xp, -20, 3, 1.25) for a in (-1, 1) for b in (-1, 1)] + [cylinder(side(A + t, c0), Xp, -1, 9, 1.65), nut(side(A + t, c1), Xp, 2.45)], mf.OpType.Add); both(m, Xp, 'Crank')
    ring = circle(tuple(A), 12.6, 128) - circle(tuple(A), 4.0, 64) - mf.CrossSection.batch_boolean([circle(tuple(A + a * h * u + b * h * v), 1.8, 32) for a in (-1, 1) for b in (-1, 1)], mf.OpType.Add); out['Crank_Cap'] = [slab(ring, top, wall + S['LINK_IN']), Xp, 2]          # thin disc between crank and servo link: keeps the crank from slipping inwards
    # push rod: countersunk from inside at the crank, from outside at the servo arm
    rod = bar(A + t, P + ta, 5.0); k = 1.2; m = plate(rod, r0, r1) ^ (slab(rod, r0, r1 - k) + mf.Manifold.batch_boolean([slab(rod.offset(-(q + 0.5) * k / 8, RND, 2, 32), r1 - k + q * k / 8, r1 - k + (q + 1) * k / 8 + 0.004) for q in range(8)], mf.OpType.Add))          # the outer edge is cut back: it passes close to the shell
    e = unit(P + ta - A - t); c = lambda u, r, o=0.0: circle(tuple(float(v) for v in A + t + u * e), r - o); j = S['ROD_RIB']
    if j: m = m + mf.Manifold.batch_hull([slab(mf.CrossSection.batch_hull([c(9.5, 4.2, o), c(25.0, 4.2, o)]), x, r0 + 0.3) for x, o in ((r0 - j + 0.5, 0.0), (r0 - j, 0.5))])          # stiffening rib on the inner side, where the servo arm never passes: against buckling
    m = m - countersunk(side(A + t, r0), -Xp) - countersunk(side(P + ta, r1), Xp); out['Push_Rod'] = [m, -Xp if j else Xp, 2]
    # servo arm: sits on whatever horn came with the servo; long countersunk slots take screw circles from 13 to 18 mm
    m = plate(cs_a, a0, a1); w = unit(ta); k = np.array([-w[1], w[0]])
    slots = [mf.Manifold.batch_hull([cylinder(side(P + r * e, a1), Xp, -9, 0.02, 1.65) for r in (6.5, 9.0)]) + mf.Manifold.batch_hull([cylinder(side(P + r * e, a1), Xp, -1.5, 0.01, 1.65, 3.15) for r in (6.5, 9.0)]) for e in ((w + k) / math.sqrt(2), (w - k) / math.sqrt(2), (-w + k) / math.sqrt(2), (-w - k) / math.sqrt(2))]
    m = m - mf.Manifold.batch_boolean(slots + [cylinder(side(P, a1), Xp, -9, 1, 3.25), cylinder(side(P + ta, a0), Xp, -1, 9, 1.65), nut(side(P + ta, a0), -Xp, 2.4)], mf.OpType.Add); both(m, Xp, 'Servo_Arm')
    # servo plate (screwed to the frame, can be taken out) and the frame (glued to the shell)
    x0 = xb + S['BIG_EARS'] + S['BIG_EAR_T']; x1 = x0 + 4.0; s, l, wd = S['BIG_SHAFT'], S['BIG_L'], S['BIG_W'] / 2; box = lambda a, b, c, d, rr: mf.CrossSection([[tuple(at2(p, q)) for p, q in ((a + rr, c + rr), (b - rr, c + rr), (b - rr, d - rr), (a + rr, d - rr))]], mf.FillRule.EvenOdd).offset(rr, RND, 2, 48)
    low = mf.CrossSection([[(0, 60), (140, 60), (140, S['CROWN_CUT'] + 7.0), (0, S['CROWN_CUT'] + 7.0)]], mf.FillRule.EvenOdd); outer = box(-s - 11, l - s + 11, -18.5, 18.5, 5.0) ^ low; holes = [(-12.0, -14.8), (l - s - 3, -14.8), (9.0, 14.8), (l - s - 3, 14.8)]; mid = l / 2 - s; ears = [at2(mid + a * S['SERVO_HOLES_L'] / 2, b * S['SERVO_HOLES_W'] / 2) for a in (-1, 1) for b in (-1, 1)]
    m = plate(outer.offset(-0.2, RND, 2, 32) - box(-s - 0.35, l - s + 0.35, -wd - 0.3, wd + 0.3, 0.6), x0, x1) + mf.Manifold.batch_boolean([slab(circle(tuple(q), 3.7, 48), x1 - 0.5, x1 + 4.0) for q in ears], mf.OpType.Add)
    m = m - mf.Manifold.batch_boolean([cylinder(side(q, x0), Xp, -1, 12, 1.25) for q in ears] + [countersunk(side(at2(*q), x0), -Xp, depth=9) for q in holes], mf.OpType.Add); m = max(m.decompose(), key=lambda q: q.volume()); both(m, Xp, 'Servo_Plate')
    pin = on_servo(TRAY_PINS[1], 0); leg = mf.CrossSection([[(24.5, 91), (33, 91), (33, 124), (24.5, 124)]], mf.FillRule.EvenOdd).offset(-1.5, RND, 2, 32).offset(1.5, RND, 2, 32); inner = outer.offset(-3.0, RND, 2, 32)
    body = slab((outer + leg) - (inner.offset(-3.0, RND, 2, 32) - leg.offset(1.0, RND, 2, 32)), x1, x1 + 3.0) + slab((outer - inner) + leg, x1, 125.0) + slab(circle(tuple(pin), 4.6, 64), c1 - 3.0, 125.0) + mf.Manifold.batch_boolean([slab(circle(tuple(at2(*q)), 4.2, 48) ^ outer, x1, x1 + 10.5) for q in holes], mf.OpType.Add)
    sweep = mf.CrossSection.batch_boolean([c.offset(1.3, RND, 2, 32) for d in np.linspace(-12, S['SERVO_SWING'] + 12, 40) for c in drive_shapes(S, float(d))[1:]], mf.OpType.Add); turn = mf.CrossSection.batch_boolean([drive_shapes(S, float(d))[0].offset(1.0, RND, 2, 32) for d in np.linspace(-12, S['SERVO_SWING'] + 12, 40)], mf.OpType.Add)
    clear = slab(sweep, a0 - 3.0, r1 + 1.2) + slab(turn, r0 - 3.0, 125.0) + slab(circle(tuple(P), 15.5), x1 + 3.4, a1 + 1.0) + mf.Manifold.batch_boolean([slab(circle(tuple(q), 4.3, 48), x1 - 1, x1 + 5.0) for q in ears] + [cylinder(side(at2(*q), x1), Xp, -1, 9.5, 1.25) for q in holes] + [cylinder(side(pin, xi), Xp, -min(5.0, xi - c1 + 2.4), 3, S['PIN_D'] / 2 + S['JOINT_CLEARANCE'])], mf.OpType.Add)
    clear = clear + slab(box(-s - 0.8, l - s + 0.8, -wd - 0.7, wd + 0.7, 0.6), x1 - 1, x1 + 4.5)          # the servo's body
    clear = clear + slab(insert_outline(S), x1 - 1, 125.0)          # the servo goes in with its arm and rod already on: their way through the frame
    body = body - clear; shell = parts['Side_Left'][0]; b = body.bounding_box(); near = shell ^ mf.Manifold.cube([b[3] - b[0] + 4, b[4] - b[1] + 4, b[5] - b[2] + 4]).translate([b[0] - 2, b[1] - 2, b[2] - 2]); body = body - mf.Manifold.batch_boolean([near.translate([0.12 * q for q in d]) for d in ((0, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))], mf.OpType.Add)
    crown = parts['Crown_Left'][0] ^ mf.Manifold.cube([b[3] - b[0] + 4, b[4] - b[1] + 4, 30]).translate([b[0] - 2, b[1] - 2, S['CROWN_CUT'] - 6]); body = body - mf.Manifold.batch_boolean([crown.translate([0.6 * q for q in d]) for d in ((0, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, -1))], mf.OpType.Add)          # the crown comes down over it later
    m = max((q for q in body.decompose() if q.bounding_box()[0] < x1 + 0.5), key=lambda q: q.volume()); m = no_slivers(m); m = edge_chamfer(m, (1, 0, 0), x1, S['BED_CHAMFER']); both(m, Xp, 'Servo_Frame'); return out

# =====================================================================================================  files
def laid(m, up):
    """turned to its print direction, standing on z = 0, centred"""
    q = turned(m, frame(up)); b = q.bounding_box(); return q.translate([-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]])
def test_piece(O, P):
    """a real corner of the joint under the crown, both sides of it, and a pin"""
    c = next(p for j, p, *_ in P if j == 'crown' and p[1] > 80); box = mf.Manifold.cube([30, 34, 26], True).translate([float(t) for t in c]); a, b = [max((O[k][0] ^ box).decompose(), key=lambda q: q.volume()) for k in ('Side_Left', 'Crown_Left')]
    return mf.Manifold.compose([laid(a, (0, 0, -1)), laid(b, (1, 0, 0)).translate([42, 0, 0]), laid(O['Pin'][0], (0, 0, 1)).translate([-24, 0, 0])])
def write_stl(path, m):
    V, T = R.arrays(m); t = V[T].astype(np.float32); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20); d = np.zeros(len(t), np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])); d['n'], d['v'] = n, t
    with open(path, 'wb') as f: f.write(b'Ronin helmet part, mm, CC-BY Just/SDA'.ljust(80)); f.write(np.uint32(len(t)).tobytes()); f.write(d.tobytes())
def shape(S, grid):
    """R.build, kept in a file when RONIN_CACHE names a folder, so that a change to the small parts does not wait for the big shapes again"""
    folder = os.environ.get('RONIN_CACHE')
    if not folder: return R.build(S, grid)
    import hashlib, json, inspect
    used = {k: v for k, v in S.items() if ("S['%s']" % k) in inspect.getsource(R)}          # only sizes the big shapes depend on
    code = open(R.__file__).read(); a, b = code.index('SIZES = dict('), code.index('# which original pieces make up'); key = hashlib.sha256((code[:a] + code[b:] + json.dumps(used, sort_keys=True) + str(grid)).encode()).hexdigest()[:16]
    p = os.path.join(folder, 'shape_%s.pkl' % key)
    if not os.path.exists(p): os.makedirs(folder, exist_ok=True); out = R.build(S, grid); pickle.dump(out, open(p + '.tmp', 'wb'), 4); os.replace(p + '.tmp', p); return out
    return pickle.load(open(p, 'rb'))
def make(S, grid, say):
    g, F, D = shape(S, grid); say('shape done'); M, P = cut_parts(g, F, D, S, say); O = finish(M, P, S, g, D); O.update(hardware(S, g, F, O)); O.update(drive(S, O)); O.update(ronin_extras.extras(sys.modules[__name__], R, S, g, F, O)); say('parts done'); return g, F, D, P, O
if __name__ == '__main__':
    out = 'print_parts'
    if '--out' in sys.argv: i = sys.argv.index('--out'); out = sys.argv[i + 1]; del sys.argv[i:i + 2]
    keep = None
    if '--save' in sys.argv: i = sys.argv.index('--save'); keep = sys.argv[i + 1]; del sys.argv[i:i + 2]          # the parts in helmet position, for checks
    a = R.args(); t0 = time.time(); say = lambda *q: print('%5.0fs' % (time.time() - t0), *q, flush=True); g, F, D, P, O = make(R.SIZES, a.grid, say); os.makedirs(out, exist_ok=True)
    for v in O.values(): v[0] = clean(v[0])
    write_stl(os.path.join(out, '00_JOINT_TEST_print_first.stl'), test_piece(O, P)); print('%-20s %5s  %-19s %8s' % ('part', 'print', 'size on the bed, mm', 'cm3 each'))
    for k, (m, up, n) in O.items():
        q = laid(m, up); b = q.bounding_box(); write_stl(os.path.join(out, k + ('_x%d' % n if n > 1 else '') + '.stl'), q); print('%-20s %5d  %5.1f x %5.1f x %5.1f %8.1f%s' % (k, n, b[3] - b[0], b[4] - b[1], b[5], q.volume() / 1000, '' if max(b[3] - b[0], b[4] - b[1], b[5]) <= 250 else '   LARGER THAN 250 mm'))
    if keep: import pickle; pickle.dump(({k: (*R.arrays(m), up, n) for k, (m, up, n) in O.items()}, P), open(keep, 'wb'), 4)
    say('files written to', out)
