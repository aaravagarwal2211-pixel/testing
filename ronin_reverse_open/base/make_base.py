#!/usr/bin/env python3
"""Shell and face without any opening mechanism, cut from the approved outer shape: writes base_parts.npz.
Only needed if the outer shape itself changes (about 12 minutes; with RONIN_CACHE set, the slow part is kept)."""
import os, sys, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'ronin_rear_open'))
import numpy as np, manifold3d as mf, pickle, rear_open as W
R, Q, S = W.R, W.Q, W.S; W.DOOR['BUTTON'] = (-12.5, -0.49)          # no button hole here: the lock cuts its own
t0 = time.time(); say = lambda *q: print('%5.0fs' % (time.time() - t0), *q, flush=True); c = os.path.join(os.environ.get('RONIN_CACHE', '/nowhere'), 'cut.pkl')
if os.path.exists(c): M, P = pickle.load(open(c, 'rb')); M = {k: [mf.Manifold(mf.Mesh(v.astype(np.float32), t.astype(np.uint32))), b, m] for k, (v, t, b, m) in M.items()}
else: g, F, D = R.build(S, 0.8); M, P = W.cut_parts(g, F, D, say)
O = W.finish(M, P); out = {}; c, al, w, n = R.rail_frame(S); rail = R.rail_solid(S, 1).trim_by_plane(n, float(n @ c) + 0.08)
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
