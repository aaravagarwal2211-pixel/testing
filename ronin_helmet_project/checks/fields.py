"""Distance fields of the shell, the moving face's swept space and the heads, for don.py and holder.py.   python3 fields.py   (about 2 minutes, kept in cache/)"""
from common import *
import time
def key(): return hashlib.sha256((sha(R.__file__) + sha(Q.__file__) + json.dumps(R.SIZES, sort_keys=True)).encode()).hexdigest()[:16]
def load():
    p = os.path.join(CACHE, 'free_%s.npz' % key())
    if not os.path.exists(p): make(p)
    return np.load(p)
def make(p):
    t = time.time(); S = R.SIZES; g, F, D = R.build(S, 0.8); X = np.abs(g.X)
    arms = np.maximum(np.maximum(68 - X, X - 81), np.maximum(np.maximum(-4 - g.F, g.F - 102), np.maximum(33 - g.Z, g.Z - 49)))          # the glasses' arms
    fixed = np.minimum(np.minimum(g.move - S['MOVE_GAP'], R.glasses(g, S) - .5), arms - 1.0).astype(np.float16); os.makedirs(CACHE, exist_ok=True); q = p[:-4] + '.%d.npz' % os.getpid()
    np.savez(q, x=g.x, f=g.f, z=g.z, h=g.h, o=g.o, shell=F['shell'].astype(np.float16), fixed=fixed, **{'h%d' % h: Q.head(g, *Q.HEADS[h]).astype(np.float16) for h in (56, 58, 60)}); os.replace(q, p); print('fields ready, %.0f s' % (time.time() - t))
if __name__ == '__main__': load()
