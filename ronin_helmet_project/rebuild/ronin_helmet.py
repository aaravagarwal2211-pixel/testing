#!/usr/bin/env python3
"""Ronin HUD helmet for FDM printing, rebuilt on the outer surface of the original design.  All sizes are millimetres.

Edit the numbers in SIZES (and the outlines below them) and run:   python3 ronin_helmet.py
Quick draft:  python3 ronin_helmet.py --grid 1.6        One-off change:  python3 ronin_helmet.py --set WALL=2.4
Needs: numpy, scipy, manifold3d (pip3 install numpy scipy manifold3d) and ronin_surface.npz next to this file.

How it works: the outside of the original pieces is read from ronin_surface.npz, joined into two closed forms (fixed shell, moving
face), its edges are rounded, and a new wall of even thickness is made under it.  None of the old print files are used.

Axes: x = sideways (0 = centre line), F = forward from the ear canal, z = up from the ear canal.  The helmet is symmetric.
Outer surface: "Devtac Ronin Respirator Helmet" by Just/SDA (sketchfab.com/j87872776), CC-BY-4.0, changed: scaled, re-walled, edges
rounded, cut into a fixed shell and a moving face, mechanism, vents and rails added.  Keep this credit wherever you share it.
Costume and display use only. This is not protective headgear.
"""
import argparse, math, os, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, uniform_filter, binary_erosion, affine_transform, distance_transform_edt, maximum_filter, label
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree, ConvexHull
import manifold3d as mf

# =====================================================================================================  SIZES
SIZES = dict(
    SCALE_WIDTH=0.975, SCALE_LENGTH=0.96, SCALE_HEIGHT=0.96,     # size of the original surface (0.975 / 0.96 / 0.96 = 264 x 300 x 316 mm)
    BACK_ROOM=0.0,          # extra length added behind the ears for the head
    CHANNEL_FILL=6.0,       # the channel at the back is this much shallower than the original's, so the head fits
    GLASS_WIDTH=151.6, GLASS_F=125.0, GLASS_DEEP=23.0, GLASS_LOW=12.0, GLASS_HIGH=54.0, GLASS_GAP=2.5,      # space kept free for the glasses
    WALL=2.65,              # shell thickness everywhere (2.4 to 3)
    ROUND_OUT=1.0,          # radius on outside edges
    ROUND_IN=2.0,           # radius in inside corners
    MOVE_GAP=1.6,           # gap between the moving face and everything fixed, over the whole opening
    # where the helmet is cut into printable parts (used by ronin_parts.py)
    CROWN_CUT=136.0,        # z of the cut under the crown, just below the shoulder crease, where the wall is steep and the edge stays thick
    REAR_CUT=-36.0,         # F of the cut behind the ears, in the step of the band
    NAPE_CUT=-8.3,          # z of the cut at the back, on the ledge above the nape
    FACE_CUT_F=38.0, FACE_CUT_Z=24.05, FACE_CUT_TILT=4.5,       # the face's cut goes through this point, tilted like the rail that hides it
    POD_FOOT=0.7,           # taken off the pod's lower edge (under the rail) to make it flat
    JOINT_CLEARANCE=0.2,    # per side, for pins and keys
    BED_CHAMFER=0.4,        # 45 degree chamfer on every cut edge, bed side included
    PIN_D=4.0, PIN_DEEP=5.0, BOSS_WALL=2.5,         # loose pins: diameter, depth in each part, wall round the hole
    # bought parts.  ASSUMED sizes: measure yours and change these before printing the trays, links and fan seats
    SERVO_L=40.8, SERVO_W=20.0, SERVO_H=26.0, SERVO_SHAFT=10.4, SERVO_HOLES_L=49.5, SERVO_HOLES_W=10.0, SERVO_DROP=8.0,    # body; shaft to near end; flange holes; top of body to flange
    HORN_D=20.0, HORN_CIRCLE=14.0, HORN_SCREW=3.3, HORN_HEAD=6.3,                                                          # round servo horn and its screws
    FAN_SIZE=30.0, FAN_HOLES=24.0, BUTTON_D=12.2, BUTTON_F=-58.0, BUTTON_Z=48.0,                                           # fans; push button on the wearer's right, behind the ear (0 = no hole)
    GUIDE_X=79.0,           # how far in the glasses guides reach
    # drive for full-size servos (MG995, MG996R).  From the maker's drawing: bottom to underside of the ears, to the body's top, to the horn's outer face
    BIG_EARS=28.0, BIG_TOP=38.0, BIG_HORN=47.2, BIG_EAR_T=2.5, BIG_L=40.8, BIG_W=20.2, BIG_SHAFT=10.4,
    BIG_F=54.0, BIG_Z=119.5, BIG_DEG=326.0,        # where the shaft sits inside the helmet, and which way the body points
    ARM_R=11.0, ARM_FROM=34.0,                     # crank: radius, and its angle from the line crank centre - servo shaft when the face is shut
    SERVO_SWING=125.0, SERVO_TURN=1,               # how far the servo turns for the whole opening, and which way.  The servo arm's radius and the rod's length follow from this (drive_solve):
                                                   # near both ends the arm and the rod are almost in line, so the face can hardly push the servo back (54 % of its torque arrives when shut, 72 % when open).  More swing holds better, but pushes harder on the links if the face jams just before it is shut
    DRIVE_GAP=0.45, DRIVE_PLATE=3.2, ROD_PLATE=3.1, ROD_RIB=3.6,          # push rod drive: gap between moving plates; thickness of crank and servo arm; of the rod (rod + gap + plate must be over 6, the length of the screws)
    MAGNET_D=0.0, MAGNET_AT=57.5,                  # 6 x 3 mm magnets are no longer needed to hold the face shut (MAGNET_D=6.2 brings their holes back)
    # side stack, from the centre line outwards
    RECESS_X=106.0,         # flat wall under the pod that carries the servo
    LINK_IN=0.8, LINK_THICK=3.0,        # links: gap to that wall, thickness
    LINK_PLATE=2.8,                     # how thick the links really are; LINK_THICK stays the room kept for them
    LINK_STEP=3.4, LINK_STEP_FROM=14.5, LINK_STEP_TO=52.5,      # the servo link steps out over the guide link: how far, and between which distances from pivot A
    LINK_COVER=0.8,         # gap between the links and the pod over them
    EAR_IN=4.2, EAR_THICK=2.7,          # the face's two joint ears: gap to that wall, thickness
    POD_OUT=0.0,            # pods moved out from the original by this much (where links and joints pass underneath they rise on their own)
    MOUNT_SEAT=3.3,         # how deep the forehead mount sits in the shell
    # rails: seated on the pods where the original has its clamps
    RAIL_LENGTH=58.0, RAIL_F=57.0, RAIL_Z=34.0, RAIL_SLOTS=5, RAIL_PITCH=10.008, RAIL_SLOT=5.23, RAIL_X=122.2, RAIL_YAW=1.5, RAIL_TILT=4.5,
    FAN_X=40.0, FAN_F=-14.0, FAN_BORE=28.0, FAN_RING=2.2, VENT_SLOT=4.8, VENT_RIB=2.8,
)
# which original pieces make up each part, and the point each form is hollowed towards
SHELL_PIECES, SHELL_CENTRE = ['Mid_Band', 'Rear', 'Forehead', 'Forehead_Tabs', 'Crown_Tabs'], (0.0, 5.0, 40.0)
FACE_PIECES, FACE_CENTRE = ['Face_Center', 'Jaw', 'Jaw_Tabs', 'Lens_Rims', 'Nose_Bolts'], (0.0, 45.0, 0.0)
POD_PIECES, POD_CENTRE = ['Ear', 'Rail_Posts'], (40.0, 62.0, 25.0)
CHANNEL_RIM = -117.0        # F of the channel's edges
SERVO_PAD = [(10, 20), (10, -10), (18, -17), (50, -16), (62, -10), (78, -2), (83, 10), (83, 46), (82, 53), (79, 57), (74, 60.5), (68, 67.5), (62.5, 76), (55, 86), (52, 98), (40, 104), (22, 96), (10, 70)]     # flat wall under the pod (F, z)
JOINT_EAR = [(9, -21), (5, 3), (7, 11), (13, 15.5), (20, 15), (36, 16.5), (43, 16), (48, 10), (47, 3), (43, -20)]              # the face's ear with both joints (F, z)
EAR_WEB = [(10, -23), (10, -15), (42, -15), (42, -23)]                                                              # ties that ear to the inside of the jaw
MOVES = [(80, -34), (80, 30), (83, 46), (85, 61), (122, 62), (134, 62), (134, -34)]                                          # seen from the side: the front lip of the pod and the strip of band behind it move with the face
POD_MOVES = [(20, 22.9), (81, 27.7), (81, 49), (78.6, 54.8), (74.5, 59.2), (68.2, 65.2), (73.5, 71.4), (90, 86), (134, 90), (134, -45), (20, -45)]                                       # seen from the side: the part of the pod that moves with the face; its upper edge lies under the rail
# face linkage (F, z), and crank travel in degrees.  A = servo shaft, B = second pivot, C and D = the face's two joints.
SERVO_DEG = 120.0
POD_SMOOTH = 1.0          # mm, how softly the moving front of the ear pod is smoothed
PIVOTS = dict(A=(51.6, 66.8), B=(72.7, 53.1), C=(14.3, 6.6), D=(39.8, 8.1))
PUSH_DEG, OPEN_DEG = 33.0, 101.0
# the original's bolt holes, as clean round ones: centre (x, F, z), direction outwards, radius
CHIN_HOLE = ((55.4, 140.8, -124.0), (0.655, 0.731, -0.190), 4.0)
BROW_HOLE = ((67.6, 121.4, 80.8), (0.444, 0.869, 0.219), 3.0)

# =====================================================================================================  field tools
class Grid:
    """Half helmet (x >= 0 plus a small margin) sampled every h mm."""
    def __init__(s, h, xmax=138, f=(-130, 190), z=(-142, 190)):
        s.h = h; s.x = (np.arange(-4, int(xmax / h) + 2)) * h
        s.f = np.arange(f[0], f[1] + h, h) + 0.013; s.z = np.arange(z[0], z[1] + h, h) + 0.017
        s.shape = (len(s.x), len(s.f), len(s.z))
        s.X, s.F, s.Z = s.x[:, None, None].astype(np.float32), s.f[None, :, None].astype(np.float32), s.z[None, None, :].astype(np.float32)
        s.o = np.array([s.x[0], s.f[0], s.z[0]])
    def box(s, x, f, z):
        """part of the grid, on the same points"""
        q = Grid.__new__(Grid); c = [np.clip(np.round((np.array(r) - o) / s.h).astype(int), 0, n) for r, o, n in zip((x, f, z), s.o, s.shape)]; q.cut = tuple(slice(a, b) for a, b in c); q.h = s.h
        q.x, q.f, q.z = s.x[q.cut[0]], s.f[q.cut[1]], s.z[q.cut[2]]; q.shape = (len(q.x), len(q.f), len(q.z)); q.X, q.F, q.Z = s.X[q.cut[0]], s.F[:, q.cut[1]], s.Z[:, :, q.cut[2]]; q.o = np.array([q.x[0], q.f[0], q.z[0]]); return q
    def put(s, q, f, far=4.0): out = np.full(s.shape, np.float32(far)); out[q.cut] = f; return out
def full(g, a): return np.broadcast_to(a, g.shape).astype(np.float32)

def smooth_poly(pts, r_out, r_in, mirror=False):
    """round the corners of an outline: r_out on outward corners, r_in on inward ones"""
    if mirror: pts = list(pts) + [(-x, y) for x, y in reversed(pts) if x > 1e-6]
    c = mf.CrossSection([pts], mf.FillRule.NonZero); J = mf.JoinType.Round
    if r_out: c = c.offset(-r_out, J, 2, 96).offset(r_out, J, 2, 96)
    if r_in: c = c.offset(r_in, J, 2, 96).offset(-r_in, J, 2, 96)
    return c.to_polygons()
def sdf2(polys, A, B):
    """signed distance (negative inside) to a set of closed outlines, on the grid lines A x B"""
    a, b = np.meshgrid(A, B, indexing='ij'); q = np.stack([a.ravel(), b.ravel()], 1); best = np.full(len(q), 1e18); ins = np.zeros(len(q), bool)
    for p in polys:
        p = np.asarray(p, float); n = np.roll(p, -1, 0)
        for (x1, y1), (x2, y2) in zip(p, n):
            dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy
            if L < 1e-18: continue
            t = np.clip(((q[:, 0] - x1) * dx + (q[:, 1] - y1) * dy) / L, 0, 1)
            best = np.minimum(best, (q[:, 0] - x1 - t * dx) ** 2 + (q[:, 1] - y1 - t * dy) ** 2)
            if y1 != y2:
                c = (y1 > q[:, 1]) != (y2 > q[:, 1]); ins ^= c & (q[:, 0] < x1 + (q[:, 1] - y1) * dx / (dy if dy else 1))
    return (np.sqrt(best) * np.where(ins, -1, 1)).reshape(a.shape).astype(np.float32)
def side(g, pts, ro=4, ri=4): return sdf2(smooth_poly(pts, ro, ri), g.f, g.z)[None]
def front(g, pts, ro=4, ri=4, mirror=True): return sdf2(smooth_poly(pts, ro, ri, mirror), g.x, g.z)[:, None, :]
def top(g, pts, ro=4, ri=4): return sdf2(smooth_poly(pts, ro, ri), g.x, g.f)[:, :, None]

def rmax(a, b, r):
    """intersection with a rounded outside edge of radius r"""
    u, v = np.maximum(a + r, 0), np.maximum(b + r, 0)
    return np.minimum(np.maximum(a, b), -r) + np.sqrt(u * u + v * v)
def rmin(a, b, r): return -rmax(-a, -b, r)
def plane(g, a, b, c, d): n = math.sqrt(a * a + b * b + c * c); return (a * g.X + b * g.F + c * g.Z - d) / np.float32(n)

def crossings(g, f):
    """points where f = 0, with outward directions"""
    P, N = [], []; G = np.gradient(f, g.h)
    for ax in range(3):
        lo = tuple(slice(0, -1) if k == ax else slice(None) for k in range(3)); hi = tuple(slice(1, None) if k == ax else slice(None) for k in range(3))
        i = np.argwhere((f[lo] < 0) != (f[hi] < 0)); j = i.copy(); j[:, ax] += 1
        a, b = f[tuple(i.T)], f[tuple(j.T)]; t = a / (a - b); p = i.astype(float); p[:, ax] += t
        n = np.stack([(1 - t) * q[tuple(i.T)] + t * q[tuple(j.T)] for q in G], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        P.append(p * g.h + g.o); N.append(n)
    return np.concatenate(P), np.concatenate(N)
def distances(g, P, N, inside, near, band, o):
    """real distances to the surface points P (outward directions N), from -band inside to +o outside"""
    out = np.where(inside, -np.float32(band), np.float32(o)); near = np.argwhere(near); q = near * g.h + g.o
    D, k = cKDTree(P).query(q, workers=-1, distance_upper_bound=max(band, o) + g.h); ok = np.isfinite(D); near, q, D, k = near[ok], q[ok], D[ok], k[ok]
    dot = np.abs(((q - P[k]) * N[k]).sum(1)); off = np.sqrt(np.maximum(D * D - dot * dot, 0)); t = np.clip((off / g.h - 1.0) / 0.6, 0, 1); d = dot * (1 - t) + D * t
    ix = tuple(near.T); out[ix] = np.where(inside[ix], -np.minimum(d, band), np.minimum(d, o)); return out
def true_distance(g, f, band, out_band=None):
    """turn any field with the right zero surface into real distances, from -band inside to +out_band outside"""
    o = out_band or band; P, N = crossings(g, f); return distances(g, P, N, f < 0, (f > -band * 1.25) & (f < o * 1.25), band, o)
def around(g, mask, r):
    """cells within about r of the marked ones"""
    return uniform_filter(mask.astype(np.float32), 2 * int(math.ceil(r / g.h)) + 1) > 1e-6
def soften(f): return gaussian_filter(f, 0.75, truncate=2.5)          # takes the grid's grain off
def round_solid(g, f, r_out, r_in, soft=True):
    """radius r_out on every outside edge and r_in in every inside corner of a solid; returns true distances"""
    if r_out > 0.6 * g.h: f = true_distance(g, true_distance(g, f, r_out + 2 * g.h, 2 * g.h) + r_out, 2 * g.h, r_out + 2 * g.h) - r_out
    if r_in > 0.6 * g.h: f = true_distance(g, true_distance(g, f, 2 * g.h, r_in + 2 * g.h) - r_in, r_in + 2 * g.h, 2 * g.h) + r_in
    return soften(f) if soft else f

# =====================================================================================================  the original surface
def pieces(S):
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ronin_surface.npz')); out = {}
    for k in d.files:
        if k.endswith('_V'):
            V = d[k].astype(float) * [S['SCALE_WIDTH'], S['SCALE_LENGTH'], S['SCALE_HEIGHT']]; b = np.clip(-V[:, 1] / 60, 0, 1); V[:, 1] -= S['BACK_ROOM'] * b * b * (3 - 2 * b)
            if k[:-2] == 'Rear': t = np.clip((21 - np.abs(V[:, 0])) / 5, 0, 1) * np.clip((-88 - V[:, 1]) / 6, 0, 1) * np.clip((100 - V[:, 2]) / 20, 0, 1) * np.clip((V[:, 2] + 25) / 20, 0, 1); V[:, 1] = np.where(V[:, 1] > CHANNEL_RIM, np.maximum(V[:, 1] - S['CHANNEL_FILL'] * t, np.minimum(V[:, 1], CHANNEL_RIM)), V[:, 1])
            out[k[:-2]] = curved(V, d[k[:-2] + '_T'].astype(np.int64))
    return out
def curved(V, T, crease=38.0, step=2.6):
    """the artwork's flat triangles as smooth curved patches (PN triangles); folds sharper than the crease angle stay folds"""
    P = V[T]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fn = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); m = len(T); c = T.ravel(); o = np.argsort(c, kind='stable'); cnt = np.bincount(c, minlength=len(V)); st = np.cumsum(cnt) - cnt
    r = cnt[c[o]]; i = np.repeat(o, r); j = o[np.repeat(st[c[o]], r) + np.arange(r.sum()) - np.repeat(np.cumsum(r) - r, r)]; ok = (fn[i // 3] * fn[j // 3]).sum(1) > math.cos(math.radians(crease)); i, j = i[ok], j[ok]
    N = np.stack([np.bincount(i, n[j // 3, k], 3 * m) for k in range(3)], 1); N = (N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)).reshape(m, 3, 3)
    a, b = np.array([0, 1, 2, 1, 2, 0]), np.array([1, 2, 0, 0, 1, 2]); e = P[:, b] - P[:, a]; L = np.linalg.norm(e, axis=2, keepdims=True); h = np.clip((e * N[:, a]).sum(2, keepdims=True), -0.35 * L, 0.35 * L); q = P[:, a] + (e - h * N[:, a]) / 3          # edge control points, shared by both neighbours
    u, k = np.unique((T[:, a] * np.int64(len(V)) + T[:, b]).ravel(), return_inverse=True); k = k.ravel(); w = np.bincount(k); q = np.stack([np.bincount(k, q[..., x].ravel()) / w for x in range(3)], 1)[k].reshape(m, 6, 3); E = q.mean(1); mid = E + (E - P.mean(1)) / 2
    lv = int(np.clip(np.ceil(np.percentile(L, 90) / step), 1, 4)); B = np.array([(x, y, lv - x - y) for x in range(lv + 1) for y in range(lv + 1 - x)]) / lv; id_ = {tuple(np.rint(p * lv).astype(int)): t for t, p in enumerate(B)}; x, y, z = B.T
    W = [x ** 3, y ** 3, z ** 3, 3 * x * x * y, 3 * y * y * z, 3 * z * z * x, 3 * y * y * x, 3 * z * z * y, 3 * x * x * z, 6 * x * y * z]; C = [P[:, 0], P[:, 1], P[:, 2]] + [q[:, t] for t in range(6)] + [mid]; Q = sum(w[None, :, None] * p[:, None] for w, p in zip(W, C)); tri = []
    for x in range(lv):
        for y in range(lv - x):
            z = lv - x - y; tri.append((id_[x + 1, y, z - 1], id_[x, y + 1, z - 1], id_[x, y, z]))
            if z > 1: tri.append((id_[x + 1, y, z - 1], id_[x + 1, y + 1, z - 2], id_[x, y + 1, z - 1]))
    return Q.reshape(-1, 3), (np.array(tri)[None] + len(B) * np.arange(m)[:, None, None]).reshape(-1, 3)
def cast(g, V, T, ax):
    """where the grid lines along one axis pass through a surface: grid indices, exact position and direction"""
    u, v = [k for k in range(3) if k != ax]; n = g.shape; G = (V - g.o) / g.h; t = G[T]; lo = np.maximum(np.ceil(t.min(1)[:, [u, v]]), 0).astype(int); hi = np.minimum(np.floor(t.max(1)[:, [u, v]]), [n[u] - 1, n[v] - 1]).astype(int)
    c = np.maximum(hi - lo + 1, 0); m = c[:, 0] * c[:, 1]; k = np.repeat(np.arange(len(T)), m)
    if not len(k): return np.zeros((0, 3), int), np.zeros(0), np.zeros((0, 3))
    j = np.arange(len(k)) - np.repeat(np.cumsum(m) - m, m); iu, iv = lo[k, 0] + j // c[k, 1], lo[k, 1] + j % c[k, 1]; p, q, r = t[k, 0], t[k, 1], t[k, 2]
    A = (q[:, u] - p[:, u]) * (r[:, v] - p[:, v]) - (r[:, u] - p[:, u]) * (q[:, v] - p[:, v]); A = np.where(np.abs(A) < 1e-12, np.nan, A)
    b = ((iu - p[:, u]) * (r[:, v] - p[:, v]) - (r[:, u] - p[:, u]) * (iv - p[:, v])) / A; d = ((q[:, u] - p[:, u]) * (iv - p[:, v]) - (iu - p[:, u]) * (q[:, v] - p[:, v])) / A
    ok = (b >= 0) & (d >= 0) & (b + d <= 1); k, iu, iv, b, d = k[ok], iu[ok], iv[ok], b[ok], d[ok]; w = t[k, 0, ax] * (1 - b - d) + t[k, 1, ax] * b + t[k, 2, ax] * d
    N = np.cross(V[T[k, 1]] - V[T[k, 0]], V[T[k, 2]] - V[T[k, 0]]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); I = np.zeros((len(k), 3), int); I[:, u], I[:, v] = iu, iv; return I, w, N
def joined(g, parts, band=6.0, out_band=4.0):
    """several closed pieces joined into one solid, as real distances"""
    inside = np.zeros(g.shape, bool); C = [[], [], []]; n = np.array(g.shape)
    for V, T in parts:
        T = T[V[T][:, :, 0].max(1) > -6 * g.h]
        for ax in range(3): C[ax].append(cast(g, V, T, ax))
        I, w, N = C[0][-1]; m = np.clip(np.ceil(w).astype(int), 0, n[0]); D = np.zeros((n[0] + 1, n[1], n[2]), np.float32); np.add.at(D, (m, I[:, 1], I[:, 2]), np.sign(N[:, 0])); inside |= np.cumsum(D[::-1], 0)[::-1][1:] > 0.5
    P, Q = [], []; hit = np.zeros(g.shape, bool)
    for ax in range(3):
        I, w, N = [np.concatenate(q) for q in zip(*C[ax])]; lo = np.floor(w).astype(int); ok = (lo >= 0) & (lo < n[ax] - 1); I, w, N, lo = I[ok], w[ok], N[ok], lo[ok]
        a = I.copy(); a[:, ax] = lo; b = I.copy(); b[:, ax] = lo + 1; A, B = inside[tuple(a.T)], inside[tuple(b.T)]; ok = (A != B) & ((N[:, ax] > 0) == A)
        p = I[ok].astype(float); p[:, ax] = w[ok]; P.append(p * g.h + g.o); Q.append(N[ok]); hit[tuple(a[ok].T)] = True
    return distances(g, np.concatenate(P), np.concatenate(Q), inside, around(g, hit, max(band, out_band)), band, out_band)
def filled(g, inside, c):
    """everything between a solid and the point c"""
    F = inside.copy(); a = 1 + 0.6 * g.h / 150; i = lambda k, a: np.clip(np.rint(((ax[k] - c[k]) * a + c[k] - g.o[k]) / g.h), 0, g.shape[k] - 1).astype(int); ax = (np.abs(g.x), g.f, g.z)
    while a < 60: F |= F[np.ix_(i(0, a), i(1, a), i(2, a))]; a = a * a
    return F
def deepened(g, d, c, steps=(1.03, 1.06, 1.09, 1.12)):
    """the solid made thicker towards the point c, so that trimming its outside never cuts through"""
    k = (np.array(c) - g.o) / g.h; one = lambda a: affine_transform(d, [a] * 3, k * (1 - a), order=1, mode='nearest', prefilter=False)
    with ThreadPoolExecutor(4) as pool: m = np.minimum.reduce([d] + list(pool.map(one, steps)))
    return np.where(filled(g, d < 0, c), m, d)          # only ever added on the inside
def walled(g, d, c, S):
    """an even wall under the outside of the solid d; the inside and the edges of openings stay open"""
    F = filled(g, d < 0, c); P, N = crossings(g, d); look = lambda p: F[tuple(np.clip(np.rint((p * [1, 1, 1] - g.o) / g.h), 0, np.array(g.shape) - 1).astype(int).T)]
    R = P - np.array(c); r = np.linalg.norm(R, axis=1, keepdims=True); face = (N * R / r).sum(1); shown = ~look(P + 2.0 * g.h * N); q = P + 3 * g.h * N; behind = look(np.array(c) + 0.45 * (q - np.array(c)))
    ok = shown & ((face > 0.5) | ((face > -0.3) & behind)); W = S['WALL']; near = (d < 2 * g.h) & (d > -W - 3 * g.h)
    D = distances(g, P[ok], N[ok], np.zeros(g.shape, bool), near, W, W + 3 * g.h); return np.maximum(d, gaussian_filter(np.where(d < 0, np.abs(D), -d) - W, 1.3)), F          # only the inside is softened, the outside stays exact

def no_slivers(g, s, S):
    """removes whatever is too thin to print; everything thicker keeps its exact surface"""
    r = min(0.9, S['WALL'] / 2 - 0.55 * g.h); core = true_distance(g, s, r + 2 * g.h, g.h) < -r
    return np.maximum(s, soften((distance_transform_edt(~core) * g.h - r - 0.4 - 0.6 * g.h).astype(np.float32)))

# =====================================================================================================  motion
def pose(deg):
    """where the face is at a crank angle: turn, joint C, joint D"""
    A, B, C0, D0 = [np.array(PIVOTS[k]) for k in 'ABCD']; p1 = p2 = D0; rb, rc = np.linalg.norm(D0 - B), np.linalg.norm(D0 - C0)
    for a in np.radians(np.linspace(0, deg, max(2, int(deg) + 2))):
        c, s = math.cos(a), math.sin(a); C = A + np.array([c * (C0 - A)[0] - s * (C0 - A)[1], s * (C0 - A)[0] + c * (C0 - A)[1]]); d = B - C; L = np.linalg.norm(d)
        k = (rc ** 2 - rb ** 2 + L * L) / (2 * L); h = math.sqrt(max(0, rc ** 2 - k * k)); m = C + d * k / L; n = np.array([-d[1], d[0]]) / L; D = min((m + h * n, m - h * n), key=lambda q: np.linalg.norm(q - 2 * p1 + p2)); p2, p1 = p1, D
    return math.atan2(*(D - C)[::-1]) - math.atan2(*(D0 - C0)[::-1]), C, D
POSES = list(np.arange(0, 37, 1.5)) + list(np.arange(39, OPEN_DEG, 6)) + [OPEN_DEG]
def swept(g, f, far=4.0):
    """the closest the moving face ever comes to each point of space"""
    F, Z = np.meshgrid(g.f.ravel(), g.z.ravel(), indexing='ij'); C0 = PIVOTS['C']; Q = []; use = np.flatnonzero((f < far).any((1, 2)))
    for deg in POSES:
        a, C, D = pose(deg); c, s = math.cos(a), math.sin(a); u, v = F - C[0], Z - C[1]; Q.append(np.array([(c * u + s * v + C0[0] - g.o[1]) / g.h, (c * v - s * u + C0[1] - g.o[2]) / g.h], np.float32))
    def one(i):
        m = f[i].copy()
        for q in Q[1:]: np.minimum(m, map_coordinates(f[i], q, order=1, cval=far), out=m)
        return m
    out = np.full(f.shape, np.float32(far))
    with ThreadPoolExecutor(6) as pool:
        for i, m in zip(use, pool.map(one, use)): out[i] = m
    return out
def links(g, S, near=0.0, seen=False):
    """space the four links pass through; near = less side gap than MOVE_GAP by this much; seen = as the moving face sees them"""
    F, Z = g.F[0], g.Z[0]; out = None
    def seg(p, q, r): d = np.array(q) - p; t = np.clip(((F - p[0]) * d[0] + (Z - p[1]) * d[1]) / (d @ d), 0, 1); return np.hypot(F - p[0] - t * d[0], Z - p[1] - t * d[1]) - r
    A0, B0, C0, D0 = [np.array(PIVOTS[k]) for k in 'ABCD']; spin = 0 if seen else S['MOVE_GAP'] - S['LINK_COVER']          # the round ends at A and B only turn on the spot, so they need less room
    for deg in POSES:
        a, C, D = pose(deg); A, B = A0, B0
        if seen: c, q = math.cos(a), math.sin(a); A, B = [np.array([[c, q], [-q, c]]) @ (p - C) + C0 for p in (A0, B0)]; C, D = C0, D0
        m = np.minimum(np.minimum(seg(A, C, 5.5), seg(B, D, 5.5)), np.minimum(np.hypot(F - A[0], Z - A[1]) - 10.5 + spin, np.hypot(F - B[0], Z - B[1]) - 6.5 + spin)); out = m if out is None else np.minimum(out, m)
    x0 = S['RECESS_X'] + S['LINK_IN']; return np.maximum(out[None], np.abs(np.abs(g.X) - x0 - S['LINK_THICK'] / 2) - S['LINK_THICK'] / 2 + near).astype(np.float32)

# =====================================================================================================  parts
def hole(g, spec):
    """closes the original's rough hole, so that a clean round one can be cut"""
    c, n, r = spec; n = np.array(n) / np.linalg.norm(n); q = [np.abs(g.X) - c[0], g.F - c[1], g.Z - c[2]]; h = sum(q[k] * np.float32(n[k]) for k in range(3)); a = np.sqrt(np.maximum(sum(k * k for k in q) - h * h, 0)); return np.maximum(a - r - 2.5, np.maximum(h + 0.15, -9 - h))
def eye(g, s):
    """distance to the eye opening seen from the front, without its small teeth (below 0 inside the opening)"""
    m = (s[:, g.f.ravel() > 60] < 0).any(1); lab, _ = label(~m); i, j = [int(np.argmin(np.abs(a - v))) for a, v in ((g.x, 51), (g.z, 28))]; e = lab == lab[i, j]; r = 4.0 / g.h; e = distance_transform_edt(~e) < r; e = distance_transform_edt(e) > r + 0.5
    return gaussian_filter(((distance_transform_edt(~e) - distance_transform_edt(e)) * g.h).astype(np.float32), 0.8 / g.h)[:, None]
def eye_cut(g, s):
    """what to cut at the eyes: the opening itself, and whatever sticks out more than 5.5 mm behind its rim"""
    e = eye(g, s); f = g.f.ravel(); m = (s < 0) & (f > 96)[None, :, None]; has = m.any(1); top = np.where(has, f[len(f) - 1 - np.argmax(m[:, ::-1], 1)], 0); top = gaussian_filter(top[tuple(distance_transform_edt(~has, return_distances=False, return_indices=True))].astype(np.float32), 2 / g.h)
    return np.minimum(np.maximum(e, 60 - g.F), np.maximum(np.maximum(e - 8, g.F - top[:, None] + 5.5), 96 - g.F))
def moving(g): return np.where(np.abs(g.X) > 60, side(g, MOVES, 3, 3), 20).astype(np.float32)          # below 0 in the strip that moves with the face
def pod_moving(g): return side(g, POD_MOVES, 1.5, 5)          # below 0 where the pod moves with the face
def joint_ear(g, S): x = np.abs(g.X) - S['RECESS_X'] - S['EAR_IN']; t = S['EAR_THICK']; return rmax(side(g, JOINT_EAR, 5, 3), np.abs(x - t / 2) - t / 2, 0.6)
def face_part(g, S, d, pod):
    """d = the face's solid form"""
    e = g.box((8, 92), (96, 160), (-4, 72)); q = d[e.cut]; w = np.clip((9 - eye(e, q)) / 5, 0, 1) * np.clip((e.F - 98) / 6, 0, 1); full_rim = true_distance(e, true_distance(e, q, 1.0, 4.5) - 2.2, 4.5, 1.0) + 2.2; d = d.copy(); d[e.cut] = q + w * (np.minimum(full_rim, q) - q)          # no grooves round the eye openings
    d = round_solid(g, d, S['ROUND_OUT'], S['ROUND_IN']); s, F = walled(g, d, FACE_CENTRE, S); s = rmax(rmax(s, -glasses(g, S), 0.8), -eye_cut(g, s), 0.8); x = np.abs(g.X) - S['RECESS_X'] - S['EAR_IN']
    s = np.maximum(s, np.where(pod < 1.0, np.maximum(np.minimum(S['RECESS_X'] + S['MOVE_GAP'] + 0.1 - np.abs(g.X), S['MOVE_GAP'] + 0.2 - side(g, SERVO_PAD, 6, 0)), S['MOVE_GAP'] - links(g, S, S['MOVE_GAP'] - S['LINK_COVER'], True)), -20))      # room for the servo wall and the links
    web = np.maximum(np.maximum(side(g, EAR_WEB, 2, 0), -x), np.where(binary_erosion(F, border_value=1), -3, 3).astype(np.float32))      # ties each ear to the jaw
    return no_slivers(g, rmin(s, np.minimum(joint_ear(g, S), soften(web)), 0.8), S), d
def glasses(g, S):
    """the space the glasses need"""
    a = S['GLASS_WIDTH'] / 2; f = S['GLASS_F'] - 13 * (g.X / a) ** 2 - g.F; h = S['GLASS_GAP']; return np.maximum(np.maximum(np.abs(g.X) - a - h, np.maximum(-f, f - S['GLASS_DEEP']) - h), np.maximum(S['GLASS_LOW'] - g.Z, g.Z - S['GLASS_HIGH']) - h)
def shell_part(g, S, O, move, link):
    d = np.minimum(np.minimum(joined(g, [O[k] for k in SHELL_PIECES if k != 'Mid_Band']), np.maximum(joined(g, [O['Mid_Band']]), -moving(g))), hole(g, BROW_HOLE)); W, T, gap = S['RECESS_X'], S['WALL'], S['MOVE_GAP']
    ax = np.array([S['FAN_X'], S['FAN_F'], 133.0]); ax /= np.linalg.norm(ax); u = np.array([ax[2], 0, -ax[0]]); u /= np.linalg.norm(u); v = np.cross(ax, u)
    q = [np.abs(g.X), g.F, g.Z - 30]; U, V, H = [sum(q[k] * np.float32(w[k]) for k in range(3)) for w in (u, v, ax)]
    oct8 = np.maximum(np.maximum(np.abs(U), np.abs(V)), (np.abs(U) + np.abs(V)) / np.float32(math.sqrt(2))) - S['FAN_BORE'] / 2 - 2.5           # raised eight-sided frame round each fan vent, as before
    d = np.minimum(d, rmax(d - S['FAN_RING'], np.abs(oct8) - 2.4 + 0.5 * np.maximum(d, 0) + np.where(H > 80, 0, 20), 0.8))
    d = deepened(g, d, SHELL_CENTRE); gn = g.box((-9, 70), (76, 158), (68, 182)); m = np.maximum(np.maximum(joined(gn, [O['NVG']]), -d[gn.cut] - S['MOUNT_SEAT']), gap - move[gn.cut]); m = round_solid(gn, m, 0.8, 0.8); d[gn.cut] = np.maximum(d[gn.cut], 0.2 - m)      # the mount sits in a shallow pocket
    d = rmax(d, gap - move, 0.8); d = rmax(d, gap - link, 0.8); d = round_solid(g, d, S['ROUND_OUT'], S['ROUND_IN']); s, F = walled(g, d, SHELL_CENTRE, S)
    # servo wall under the pod, with a skirt that ties it to the shell where the shell covers it
    X = np.abs(g.X); pad = side(g, SERVO_PAD, 6, 0); n = g.shape[0]; solid = s < 0; roof = np.where(solid.any(0), g.x.ravel()[n - 1 - np.argmax(solid[::-1], 0)], 0.0); sm = lambda a: gaussian_filter(a.astype(np.float32), 1.5 / g.h)[None]
    top, low = sm(np.where(roof > W + 1, roof - 1.2, W)), sm(np.where((roof > 0) & (roof < W - T + 1), roof - 1.2, W - T)); floor = np.maximum(pad, np.abs(X - W + T / 2) - T / 2); skirt = np.maximum(np.maximum(np.maximum(pad, -pad - T), low - X), X - top)
    s = rmin(s, np.maximum(np.minimum(floor, skirt), np.maximum(gap - move, S['LINK_IN'] - 0.4 - link)), 0.8); s = np.maximum(s, -np.maximum(np.maximum(pad + 4, X - W + T), 85 - X))          # the servo's side of that wall is flat
    s = rmax(s, -glasses(g, S), 1.2); pitch = S['VENT_SLOT'] + S['VENT_RIB']; k = np.clip(np.round(V / pitch - 0.5), -2, 1) + 0.5; vc = k * pitch; half = np.sqrt(np.maximum((S['FAN_BORE'] / 2) ** 2 - vc ** 2, 0)) - S['VENT_SLOT'] / 2
    slot = np.sqrt(np.maximum(np.abs(U) - half, 0) ** 2 + (V - vc) ** 2) - S['VENT_SLOT'] / 2; return no_slivers(g, rmax(s, np.where(H > 80, -slot, -20), 0.8), S), d, m
def pod_form(g, S, O, move, link):
    # the original pod as an outline and an outside surface; that surface is lifted just enough for the joint ears, links and jaw to pass under it
    e = joined(g, [O['Ear']], 8, 8); n = g.shape[0]; gap, T = S['MOVE_GAP'], S['WALL']; i = lambda m: n - 1 - np.argmax(m[::-1], 0); has = (e < 0).any(0); k = np.minimum(i(e < 0), n - 2); a, b = np.take_along_axis(e, k[None], 0)[0], np.take_along_axis(e, k[None] + 1, 0)[0]
    top = g.x[k] + g.h * a / np.minimum(a - b, -1e-3) + S['POD_OUT']; near = distance_transform_edt(~has, return_distances=False, return_indices=True); top = top[tuple(near)]
    fixed = pod_moving(g)[0] > -1; low = np.where(side(g, SERVO_PAD)[0] < 1.5, S['RECESS_X'] + T + 0.4, 0); under = lambda hit: np.where(hit.any(0), g.x[i(hit)] + g.h / 2 + T + 0.2, 0); need = np.maximum(under(move < gap), under(link < gap)); r = 2 * int(np.ceil(1.2 / g.h)) + 1; need = np.where((e.min(0) < 3) & fixed, maximum_filter(need, r), 0)
    q = 2 * int(np.ceil(2.5 / g.h)) + 1; need = np.where((e.min(0) < 3) & fixed, np.maximum(need, low), 100); need = np.maximum(need, gaussian_filter(maximum_filter(need, q), 1.5 / g.h)); r = 2.0; lift = np.maximum(need - top, 0) + np.maximum(r - np.abs(need - top), 0) ** 2 / (4 * r)
    def body(top): gf, gz = np.gradient(gaussian_filter(top, 0.7), g.h); d = rmax(np.broadcast_to(e.min(0)[None], g.shape), (np.abs(g.X) - top[None]) / np.sqrt(1 + gf ** 2 + gz ** 2)[None].astype(np.float32), 2.0); return np.maximum(d, top[None] - 17 - np.abs(g.X))
    if os.environ.get('POD_SHOW'): print('pod lifted by more than 0.3 mm over %.1f cm2, at most %.1f mm' % ((lift[has] > 0.3).sum() * g.h ** 2 / 100, lift[has].max()))
    return body((top + lift).astype(np.float32)), body(top.astype(np.float32))
def pod_part(g, S, O, form, move, link, shell_d):
    gap = S['MOVE_GAP']; d = np.minimum(np.maximum(form, gap - pod_moving(g)), joined(g, [O['Rail_Posts']], 8, 8))
    c, al, w, n = rail_frame(S); q = [np.abs(g.X) - c[0], g.F - c[1], g.Z - c[2]]; A, B, N = [sum(q[k] * np.float32(e[k]) for k in range(3)) for e in (al, w, n)]
    foot = np.maximum(np.abs(A) - S['RAIL_LENGTH'] / 2 - 8.5, np.abs(B) - 9.5); d = rmin(d, np.maximum(np.maximum(np.maximum(N, -8 - N), foot + 0.2 * N), gap - pod_moving(g)), 1.5); d = np.maximum(d, np.minimum(N, -foot))      # flat seat for the rail
    d = np.maximum(np.maximum(d, gap - move), np.maximum(gap - link, 0.2 - shell_d))
    d = round_solid(g, d, S['ROUND_OUT'], 1.0); s, F = walled(g, d, POD_CENTRE, S); return no_slivers(g, s, S), d
def nvg_part(g, S, d): s, F = walled(g, d, (0.0, 20.0, 60.0), dict(S, WALL=S['WALL'] + 0.5)); return no_slivers(g, s, S), d
def drill(spec, sign):
    """round hole with a small 45 degree chamfer on its outside edge"""
    c, n, r = [np.array(v, float) for v in spec]; n = n / np.linalg.norm(n); u = np.cross(n, [0, 0, 1]); u /= np.linalg.norm(u); q = mf.Manifold.cylinder(14, r, r, 96).translate([0, 0, -10]) + mf.Manifold.cylinder(2, r - 0.3, r + 1.7, 96).translate([0, 0, -0.9])
    q = q.transform(np.column_stack([u, np.cross(n, u), n, c])); return q if sign > 0 else q.mirror([1, 0, 0])
def rail_frame(S):
    """centre of the rail seat, and its directions: along the rail, across it, outwards"""
    y, t = math.radians(S['RAIL_YAW']), math.radians(S['RAIL_TILT']); al = np.array([-math.sin(y) * math.cos(t), math.cos(y) * math.cos(t), math.sin(t)]); n = np.array([math.cos(y), math.sin(y), 0.0]); return np.array([S['RAIL_X'], S['RAIL_F'], S['RAIL_Z']]), al, np.cross(n, al), n
def rail_solid(S, sign=1):
    """Picatinny-style rail (21.2 wide), 45 degree chamfers, seated on the flat of the pod"""
    pr = [(-10.6, -0.2), (-7.8, -0.2), (7.8, -0.2), (7.8, 3.0), (10.6, 5.8), (10.6, 6.6), (9.5, 7.7), (-9.5, 7.7), (-10.6, 6.6), (-10.6, 5.8), (-7.8, 3.0), (-7.8, -0.2)][1:]
    L = S['RAIL_LENGTH']; m = mf.CrossSection([pr], mf.FillRule.NonZero).extrude(L)
    a0 = (L - (S['RAIL_SLOTS'] - 1) * S['RAIL_PITCH']) / 2
    w = S['RAIL_SLOT'] / 2; slot = mf.CrossSection([[(w, 4.7), (w, 7.1), (w + 1.2, 8.3), (w + 1.2, 12), (-w - 1.2, 12), (-w - 1.2, 8.3), (-w, 7.1), (-w, 4.7)]], mf.FillRule.EvenOdd).extrude(30).transform(np.array([[0, 0, 1, -15], [0, 1, 0, 0], [-1, 0, 0, 0]], float))          # slots with 0.6 mm chamfered edges
    for i in range(S['RAIL_SLOTS']): m = m - slot.translate([0, 0, a0 + i * S['RAIL_PITCH']])
    t = mf.CrossSection([[(-12, 0), (12, 0), (12, L), (-12, L)]], mf.FillRule.NonZero).offset(-2.5, mf.JoinType.Round, 2, 48).offset(2.5, mf.JoinType.Round, 2, 48)
    m = m ^ t.extrude(12).transform(np.array([[1, 0, 0, 0], [0, 0, 1, -1], [0, 1, 0, 0]], float))
    lug = mf.CrossSection([[(-7, -8.5), (7, -8.5), (9.5, -6), (9.5, L + 6), (7, L + 8.5), (-7, L + 8.5), (-9.5, L + 6), (-9.5, -6)]], mf.FillRule.NonZero)
    lug = mf.Manifold.hull(lug.extrude(1.6) + lug.offset(-1.4, mf.JoinType.Miter).extrude(3.0)); hole = mf.Manifold.cylinder(20, 1.7, 1.7, 40, True)
    for z in (-4.0, L + 4.0): lug = lug - hole.translate([0, z, 0])
    m = m + lug.transform(np.array([[1, 0, 0, 0], [0, 0, 1, -0.2], [0, 1, 0, 0]], float))
    c, al, w, n = rail_frame(S); M = np.column_stack([w, n, al, c - al * L / 2]); m = m.transform(M) if np.linalg.det(M[:, :3]) > 0 else m.mirror([1, 0, 0]).transform(np.column_stack([-w, n, al, c - al * L / 2]))
    return m if sign > 0 else m.mirror([1, 0, 0])

# =====================================================================================================  meshing
CORN = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]])
TETS = np.array([[0, 1, 3, 7], [0, 3, 2, 7], [0, 2, 6, 7], [0, 6, 4, 7], [0, 4, 5, 7], [0, 5, 1, 7]])
def mesh_field(f, o, h):
    """watertight surface of f = 0 (marching tetrahedra)"""
    f = np.where(np.abs(f) < 1e-4 * h, np.float32(1e-4 * h), f); n = np.array(f.shape); st = np.array([n[1] * n[2], n[2], 1])
    lo = f[:-1, :-1, :-1]; mn = lo.copy(); mx = lo.copy()
    for c in CORN[1:]: v = f[c[0]:n[0] - 1 + c[0], c[1]:n[1] - 1 + c[1], c[2]:n[2] - 1 + c[2]]; np.minimum(mn, v, out=mn); np.maximum(mx, v, out=mx)
    cell = np.argwhere((mn < 0) & (mx > 0)); base = cell @ st; ids = base[:, None] + (CORN @ st)[None]; val = f.ravel(); tri = []
    pos = lambda i: np.stack([i // st[0], i % st[0] // st[1], i % st[1]], 1)
    for t in TETS:
        q = ids[:, t]; s = val[q] < 0; k = s.sum(1)
        for cnt in (1, 2, 3):
            m = k == cnt; Q, Sg = q[m], s[m]
            if not len(Q): continue
            order = np.argsort(~Sg, axis=1, kind='stable'); Q = np.take_along_axis(Q, order, 1); a, b, c, d = Q.T
            if cnt == 1: E = [((a, b), (a, c), (a, d))]
            elif cnt == 3: E = [((a, d), (b, d), (c, d))]
            else: E = [((a, c), (a, d), (b, d)), ((a, c), (b, d), (b, c))]
            inn = (pos(Q[:, :cnt].ravel()).reshape(-1, cnt, 3)).mean(1); out = (pos(Q[:, cnt:].ravel()).reshape(-1, 4 - cnt, 3)).mean(1)
            for e in E: tri.append((np.stack([np.stack([np.minimum(p, r), np.maximum(p, r)], 1) for p, r in e], 1), out - inn))
    K = np.concatenate([t[0] for t in tri]); D = np.concatenate([t[1] for t in tri]); N = int(n.prod())
    key = K[..., 0] * np.int64(N) + K[..., 1]; u, inv = np.unique(key.ravel(), return_inverse=True); T = inv.reshape(-1, 3)
    i, j = u // N, u % N; a, b = val[i].astype(float), val[j].astype(float); w = (a / (a - b))[:, None]; V = pos(i) * (1 - w) + pos(j) * w
    nr = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); fl = (nr * D).sum(1) < 0; T[fl] = T[fl][:, ::-1]
    return relax(V, T) * h + o, T
def relax(V, T, rounds=20):
    """even out the sliver triangles (Taubin smoothing: shape and size stay the same)"""
    n = len(V); i = T[:, [0, 1, 2]].ravel(); j = T[:, [1, 2, 0]].ravel(); W = csr_matrix((np.ones(len(i)), (i, j)), (n, n)); k = 1 / np.asarray(W.sum(1)).ravel()[:, None]
    for _ in range(rounds):
        for a in (0.5, -0.53): V = V + a * ((W @ V) * k - V)
    return V
def whole(g, f):
    """mirror the half field to the full helmet"""
    i0 = int(np.argmin(np.abs(g.x))); return np.concatenate([f[:i0:-1], f[i0:]], 0), np.array([-g.x[-1], g.f[0], g.z[0]])
def solid(V, T, tol=0.0, keep=1000.0):          # loose crumbs under 1 cm3 are dropped
    m = mf.Manifold(mf.Mesh(np.asarray(V, np.float32), np.asarray(T, np.uint32)))
    if m.status() != mf.Error.NoError: raise RuntimeError('not a valid solid: %s' % m.status())
    if tol: m = m.simplify(tol)
    p = [q for q in m.decompose() if q.volume() > keep]; return mf.Manifold.compose(p) if len(p) > 1 else p[0]
def arrays(m): q = m.to_mesh(); return np.asarray(q.vert_properties)[:, :3].astype(float), np.asarray(q.tri_verts).astype(np.int64)

def build(S, grid):
    g = Grid(grid); t = time.time(); say = lambda *a: print('%6.1fs' % (time.time() - t), *a, flush=True); O = pieces(S)
    gf, gp, gn = g.box((-9, 138), (-4, 186), (-141, 86)), g.box((94, 138), (10, 118), (-34, 94)), g.box((-9, 70), (76, 158), (68, 182)); gs = g.box((94, 138), (-200, 200), (-200, 200)); link = links(g, S)
    ps = g.box((70, 138), (10, 118), (-34, 94)); linkp = links(g, S, S['MOVE_GAP'] - S['LINK_COVER']); df = np.minimum(joined(gf, [O[k] for k in FACE_PIECES]), hole(gf, CHIN_HOLE)); band = np.maximum(joined(gf, [O['Mid_Band']]), moving(gf))
    under = swept(gs, g.put(gf, np.minimum(np.minimum(df, band), joint_ear(gf, S)))[gs.cut]); form, plain = pod_form(ps, S, O, g.put(gs, under)[ps.cut], linkp[ps.cut])          # what passes under the pod
    c, al, w, n = rail_frame(S); q = [np.abs(gf.X) - c[0], gf.F - c[1], gf.Z - c[2]]; A, B, N = [sum(q[k] * np.float32(e[k]) for k in range(3)) for e in (al, w, n)]
    rail = np.maximum(np.maximum(np.abs(A) - S['RAIL_LENGTH'] / 2 - 10, np.abs(B) - 11), -1.4 - N); lip = np.maximum(np.maximum(g.put(ps, plain)[gf.cut], pod_moving(gf)), -rail)
    df = np.minimum(np.minimum(df, lip), band); near = np.minimum(np.minimum(np.minimum(np.abs(gf.X) - 82, gf.F - 54), 130 - gf.F), np.minimum(gf.Z + 30, 80 - gf.Z)); near = np.clip(near / 6, 0, 1)
    df = (df + near * (gaussian_filter(df, POD_SMOOTH / gf.h) - df)).astype(np.float32)          # takes the grid steps out of the steep front of the pod
    face, df = face_part(gf, S, df, np.maximum(g.put(ps, plain)[gf.cut].min(0)[None], pod_moving(gf))); face, df = g.put(gf, face), g.put(gf, df); say('face'); move = swept(g, face); say('opening motion')
    shell, ds, mount = shell_part(g, S, O, move, link); say('shell')
    with ThreadPoolExecutor(2) as pool: (pod, dp), (nvg, dn) = [q.result() for q in (pool.submit(pod_part, gp, S, O, g.put(ps, form)[gp.cut], move[gp.cut], linkp[gp.cut], np.minimum(ds, shell)[gp.cut]), pool.submit(nvg_part, gn, S, mount))]
    pod, dp, nvg, dn = g.put(gp, pod), g.put(gp, dp), g.put(gn, nvg), g.put(gn, dn); g.move, g.link = move, link; say('all parts')
    return g, dict(shell=shell, face=face, pod=pod, nvg=nvg), dict(shell=ds, face=df, pod=dp, nvg=dn)
def solids(g, F, S, tol=0.02):
    def one(f): w, o = whole(g, f); return solid(*mesh_field(w, o, g.h), tol=tol)
    with ThreadPoolExecutor(4) as pool: M = dict(zip(F, pool.map(one, F.values())))
    for k, h in (('face', CHIN_HOLE), ('shell', BROW_HOLE)): M[k] = M[k] - drill(h, 1) - drill(h, -1)
    M['rail'] = rail_solid(S, 1) + rail_solid(S, -1); return M
def args():
    a = argparse.ArgumentParser(); a.add_argument('--grid', type=float, default=0.8); a.add_argument('--set', nargs='*', default=[]); a = a.parse_args()
    for kv in a.set:
        k, v = kv.split('=')
        if k not in SIZES: sys.exit('unknown size ' + k)
        SIZES[k] = float(v)
    SIZES['RAIL_SLOTS'] = int(SIZES['RAIL_SLOTS']); return a
if __name__ == '__main__':
    a = args(); g, F, D = build(SIZES, a.grid); M = solids(g, F, SIZES)
    for n, m in M.items(): b = m.bounding_box(); print('%-6s pieces %d  volume %.0f cm3  x %.0f..%.0f  F %.0f..%.0f  z %.0f..%.0f' % (n, len(m.decompose()), m.volume() / 1000, b[0], b[3], b[1], b[4], b[2], b[5]))
