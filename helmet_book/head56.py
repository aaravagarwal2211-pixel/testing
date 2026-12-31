"""The head of the drawings: 56 cm round the forehead, with the stand-in of the XREAL One in its place.  Writes cache/wearer.npz

The head and the glasses are those of ronin_split_back/checks (glasses.py finds the seat: a 56 cm head sits 2 mm further back and 1 mm higher than the zero point)."""
import os, sys
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'ronin_split_back', 'checks'))
from scene import tris, np, corner_normals; import wearer as WEARER
CM, SEAT = 56, -2

if __name__ == '__main__':
    WEARER.CM = CM; G = WEARER.G; s = G.spread(CM); shift = [0, SEAT, G.LIFT]; a, b = G.frame(CM); X = {'Xreal_' + k: m.transform(np.column_stack([a, b])) for k, m in G.X.glasses(s, side=-1).items()}; parts = {'Head': WEARER.dummy(X.values()), **{k: tris(m) for k, m in X.items()}}; D = {}
    for k, (v, t) in parts.items(): v = np.asarray(v, float) + shift; D[k + '|v'], D[k + '|t'], D[k + '|n'] = v.astype(np.float32), np.asarray(t).astype(np.int32), corner_normals(v, t).astype(np.float32)
    np.savez(os.path.join(HERE, 'cache', 'wearer.npz'), **D); h = D['Head|v']; print('temples pushed out %.1f degrees; head' % s, h.min(0).round(1), h.max(0).round(1))
