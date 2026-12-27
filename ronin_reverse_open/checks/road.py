"""How far is this shell from a real motorcycle helmet?  Room for an impact liner, wall thickness, and what the closure can carry.   Arithmetic, not a test."""
from look import *
import head_test as T
P = load(); shell = [m for k, m in P.items() if k.startswith(('Crown', 'Side', 'Door_', 'Brow', 'Jaw'))]; pts = T.skin(shell); up = 5.0; g = 9.81
print('room between a head and the hard inside of the shell (mm), head sitting %.0f mm up, foam and mechanism left out:' % up); zone = dict(top=lambda p: p[:, 2] > 150, back=lambda p: (p[:, 1] < -75) & (p[:, 2] > 20) & (p[:, 2] < 110), side=lambda p: (abs(p[:, 1]) < 40) & (p[:, 2] > 40) & (p[:, 2] < 110), forehead=lambda p: (p[:, 1] > 80) & (p[:, 2] > 60) & (p[:, 2] < 130))
need = {}
for v, a in ((7.5, 275), (8.2, 275)): ideal = v * v / (2 * a * g) * 1000; need[v] = ideal / .5 / .7; print('  to stop a head from %.1f m/s below %d g: %.0f mm at the very best, about %.0f mm of liner with a real foam (mean force half the peak, 70 %% of the foam usable)' % (v, a, ideal, need[v]))
least = {}
for cm in (54, 56, 58, 60):
    D = T.head(cm); q = pts - [0, 0, up]; i = np.rint((q - T.lo) / T.H).astype(int); ok = ((i >= 0) & (i < T.N)).all(1); d = np.full(len(q), 99.); d[ok] = D[tuple(i[ok].T)]; r = {n: d[f(pts) & (d < 98) & (d > -5)] for n, f in zone.items()}; least[cm] = {n: np.percentile(x, 5) for n, x in r.items()}; print('  head %d cm: ' % cm + ', '.join('%s %.0f (median %.0f)' % (n, np.percentile(x, 5), np.median(x)) for n, x in r.items()))
L, B = T.W.Q.HEADS[58][1], T.W.Q.HEADS[58][0]; n = need[8.2] + 6; sc = lambda have, size: (size + 2 * n) / (size + 2 * have); print('  for %.0f mm of liner plus 6 mm of comfort foam round a 58 cm head the whole shell would have to grow about %.0f %% in length and %.0f %% in width' % (need[8.2], 100 * (sc(least[58]['back'], L) - 1), 100 * (sc(least[58]['side'], B) - 1)))
E = 10 * g * .75; print('retention: a 10 kg mass falling 0.75 m carries %.0f J; stopped within 35 mm that is %.0f N on average, against the 100 N these parts were checked for: about %.0f times more, before any peak' % (E, E / .035 + 10 * g, (E / .035 + 98) / 100))
