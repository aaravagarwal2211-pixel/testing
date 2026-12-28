#!/usr/bin/env python3
"""Shell and face without any opening mechanism, for the version that opens at the back of the head: one front shell with the whole crown, a small rear
shell (Door_*) and two side strips.  Reads the approved outer shape, writes base_parts.npz.  Only needed if the outer shape or the cut lines change (12 minutes)."""
import os, sys, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'ronin_rear_open'))
import numpy as np, manifold3d as mf, pickle, rear_open as W
from concurrent.futures import ThreadPoolExecutor
R, Q, S = W.R, W.Q, W.S; W.DOOR['BUTTON'] = (-12.5, -0.49); S['REAR_CUT'] = -51.0; W.FC = FC = -51.0; W.FD = FD = -51.5; NF = -36.0          # NF: the rear shell reaches this far forward below the back panel
Q.PINS['crown'] = [(90, 9), (92, 31), (43, 95), (80, -36), (48, -62), (24, -88)]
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
    DN = np.array([0, 87.0, 59.0]) / np.hypot(87, 59); dd = float(DN @ [0, -51, 72]); g1_, g2_ = 0.25, 0.25          # the slanted edge
    todo = dict(Crown=(shell, (X, 0), [(Z, zc), (Y, FC)], 1, 1, deep, room), Side=(shell, (-Z, -zc), [(Y, FC), (X, 0), (DN, dd + .25)], -3, 1, deep, room),
                Strip_A=(shell, (-DN, -dd + .25), [(Y, FC), (X, 0), (Z, zn)], -3, 1, deep, room), Strip_B=(shell, (-DN, -dd + .25), [(Y, NF), (X, 0), (-Z, -zn - 1.0)], -3, 1, deep, room),
                Door_Top=(shell, (-Y, -FD), [(Z, zc)], -2, 2, deep, room), Door_Back=(shell, (Z, zn), [(-Y, -FD), (-Z, -zc)], 3, 2, deep, room), Door_Nape=(shell, (-Z, -zn), [(-Y, -(NF - .5))], -3, 2, deep, room),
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

t0 = time.time(); say = lambda *q: print('%5.0fs' % (time.time() - t0), *q, flush=True); c = os.path.join(os.environ.get('RONIN_CACHE', '/nowhere'), 'cut.pkl')
if os.path.exists(c): M, P = pickle.load(open(c, 'rb')); M = {k: [mf.Manifold(mf.Mesh(v.astype(np.float32), t.astype(np.uint32))), b, m] for k, (v, t, b, m) in M.items()}
else: g, F, D = R.build(S, 0.8); say('shape'); M, P = cut_parts(g, F, D, say); os.environ.get('RONIN_CACHE') and pickle.dump(({k: (*R.arrays(m), b, r) for k, (m, b, r) in M.items()}, P), open(c, 'wb'), 4)
A, B = M.pop('Strip_A'), M.pop('Strip_B'); strip = W.add([A[0], B[0]]); strip = max(strip.decompose(), key=lambda q: q.volume()); print('strip', len((A[0] + B[0]).decompose()))
O = W.finish(M, P); n, d = A[1]; strip = Q.edge_chamfer(strip, n, d, S['BED_CHAMFER']).simplify(0.01); O['Strip_Left'] = [strip, np.array(n, float), 1]; O['Strip_Right'] = [Q.mirrored(strip), np.array(n, float) * [-1, 1, 1], 1]; out = {}; c, al, w, n = R.rail_frame(S); rail = R.rail_solid(S, 1).trim_by_plane(n, float(n @ c) + 0.08)
for k in ('Pod', 'Tab'): O[k + '_Left'][0] = Q.eased(O[k + '_Left'][0], [rail], 0.06); O[k + '_Right'][0] = Q.mirrored(O[k + '_Left'][0])          # seat of the rail
for k, (m, up, n) in O.items():
    m = Q.clean(m).simplify(0.02); v, t = R.arrays(m); lo = v.min(0); out[k + '|v'] = np.round((v - lo) / 0.004).astype(np.uint16); out[k + '|t'] = np.stack([t[:, 0], t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]], 1).astype(np.int32); out[k + '|m'] = np.array([*lo, *up, n]); say(k, len(t))
np.savez_compressed(os.path.join(HERE, 'base_parts.npz'), **out)
# small parts that do not change, from the first rear-opening version
import json; D = os.path.join(HERE, '..', '..', 'ronin_rear_open', 'print_parts'); ix = json.load(open(os.path.join(D, 'parts_index.json')))['parts']
def stl(p): b = open(p, 'rb').read(); n = int(np.frombuffer(b[80:84], '<u4')[0]); v = np.frombuffer(b[84:], np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), n)['v'].reshape(-1, 3); u, i = np.unique(v, axis=0, return_inverse=True); return mf.Manifold(mf.Mesh(u, i.reshape(-1, 3).astype(np.uint32)))
for k in ('Glasses_Guide', 'Fan_Seat_Left', 'Fan_Seat_Right', 'Rail', 'Pin', 'Cable_Clip'):
    e = ix[k]; Fm = Q.frame(np.array(e['up'])); m = stl(os.path.join(D, e['file'])).translate([-q for q in e['shift']]).transform(np.column_stack([Fm.T, np.zeros(3)])); v, t = R.arrays(m); lo = v.min(0)
    out[k + '|v'] = np.round((v - lo) / 0.004).astype(np.uint16); out[k + '|t'] = np.stack([t[:, 0], t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]], 1).astype(np.int32); out[k + '|m'] = np.array([*lo, *e['up'], e['count']]); say(k, np.round(m.bounding_box(), 1))
np.savez_compressed(os.path.join(HERE, 'base_parts.npz'), **out)
