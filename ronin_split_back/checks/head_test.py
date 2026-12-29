"""Can the head get in with the back piece up, and can it slip out with it shut?  Finds the best way out for a head with chin, nose, ears and neck
through the real parts, and says how far the head would have to be squeezed at the tightest point.  Skin gives, a skull does not, so read it as a comparison."""
from look import *
import heapq, math
from scipy.ndimage import distance_transform_edt as edt, map_coordinates
from concurrent.futures import ProcessPoolExecutor
H = 2.0; lo = np.array([-104., -170, -240]); N = np.array([105, 160, 200]); SETS = {}
def head(cm):
    """distance to the skin on a grid, negative inside"""
    B, L, Hh = W.Q.HEADS[cm]; k = L / 208; X, F, Z = np.meshgrid(*[lo[i] + H * np.arange(N[i]) for i in range(3)], indexing='ij'); e = lambda a, b, c, f, z, x=0: ((X - x) / a) ** 2 + ((F - f) / b) ** 2 + ((Z - z) / c) ** 2 < 1
    skull = e(B / 2, L / 2, Hh - 35, 0, 35) & (Z > 0); zz = [-240, -120, -80, -45, -20, 0]; back = np.interp(Z, zz, [-90 * k, -80 * k, -67 * k, -64 * k, -86 * k, -L / 2 * .965]); wide = np.interp(Z, zz, [62 * k, 58 * k, 56 * k, 58 * k, 68 * k, B / 2 * .965]); front = np.interp(Z, zz, [30 * k, 34 * k, 40 * k, 46 * k, 60 * k, 70 * k])
    low = (Z <= 0) & ((X / wide) ** 2 + ((F - (front + back) / 2) / ((front - back) / 2)) ** 2 < 1); face = e(58 * k, 52 * k, 62 * k, 44 * k, -22 * k); jaw = e(46 * k, 34 * k, 24 * k, 58 * k, -68 * k); nose = e(11, 14, 16, .53 * L, 2); ears = e(6, 16, 30, -12, 5, B / 2 + 4) | e(6, 16, 30, -12, 5, -B / 2 - 4)
    m = skull | low | face | jaw | nose | ears; return ((edt(~m) - edt(m)) * H).astype(np.float32)
def skin(ms):
    """points on the inside faces and edges of the parts, about 3 mm apart"""
    out = []
    for m in ms:
        V, T = tris(m.refine_to_length(3.0)); out.append(V[:, [0, 1, 2]])
    p = np.concatenate(out); p = p[np.unique(np.floor(p / 3).astype(int), axis=0, return_index=True)[1]]; return p
def search(S, O, step, low, back):
    """best way out, as a list of (F, z, tilt) from in place to off; room in place; room at the tightest; where that is"""
    Zs, Fs, As = np.arange(low, 41, step), np.arange(back - step, 31, step), np.arange(-30, 31, step * 2); G = {}; piv = np.array([0, 0, -20.]); far = 30.0; T = np.radians(As); R = [np.array([[1, 0, 0], [0, math.cos(t), math.sin(t)], [0, -math.sin(t), math.cos(t)]]) for t in T]
    def rooms(n):
        q = ((O - piv - [0, Fs[n[1]], Zs[n[0]]]) @ R[n[2]].T + piv - lo) / H; ok = ((q >= 0) & (q < N - 1)).all(1); return ok, map_coordinates(S, q[ok].T, order=1) if ok.any() else np.array([far])
    def val(n):
        """smallest distance from any part to the skin, with the head at this place"""
        if n not in G: G[n] = min(far, float(rooms(n)[1].min()))
        return G[n]
    z0, f0, a0 = [int(np.argmin(abs(q))) for q in (Zs, Fs, As)]; r = round(5 / step); st = max(((z, f, a0) for z in range(z0 - r, z0 + r + 1) for f in range(f0 - r, f0 + 2 * r + 1)), key=val); best = {st: val(st)}; hp = [(-val(st), st)]; done = set(); par = {}
    while hp:
        w, n = heapq.heappop(hp); w = -w
        if n in done: continue
        done.add(n)
        if Fs[n[1]] <= back or Zs[n[0]] <= low + step: break          # the helmet is off
        for m in ((n[0] + a, n[1] + b, n[2] + c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)):
            if m in done or not (0 <= m[0] < len(Zs) and 0 <= m[1] < len(Fs) and 0 <= m[2] < len(As)): continue
            v = min(w, val(m))
            if v > best.get(m, -99): best[m] = v; par[m] = n; heapq.heappush(hp, (-v, m))
    path = [n]
    while path[-1] in par: path.append(par[path[-1]])
    t = min(path[::-1], key=val); ok, d = rooms(t); hit = O[ok][np.argmin(d)]
    return [(Fs[f], Zs[z], As[a]) for z, f, a in path[::-1]], val(st), w, (Fs[t[1]], Zs[t[0]], As[t[2]], *hit)
def run(a):
    name, cm, key = a; _, inside, w, at = search(head(cm), SETS[key], *((2.5, -70, -170) if key in ('open', 'folded') else (5.0, -160, -250)))
    return '%-28s head %d cm: in place %5.1f mm free; best way out %6.1f mm at its tightest (head moved F %+.0f, z %+.0f, tilt %+.0f; touches the helmet at x %.0f F %.0f z %.0f)' % (name, cm, inside, w, *at)
if __name__ == '__main__':
    P = {k: m for k, m in load(soft=True).items() if not k.startswith('Soft') or k.startswith('Soft_Strip_Pad')}; skip = ('Ribbed_Trim', 'Fan', 'Mount', 'Pod', 'Tab', 'Face_Sp'); use = {k: m.simplify(.1) for k, m in P.items() if not k.startswith(skip)}; at = lambda p: skin([V.placed(k, m, *p) for k, m in use.items()]); shut = at(SHUT); E = END
    foam = [P['Chin_Cradle'].translate([0, 0, 8.0]), P['Nape_Shelf'].translate([0, 8.0, 0])]
    SETS.update(open=at(UP), folded=at((E, 0, 0)), shut=shut, foam=np.concatenate([shut, skin(foam)])); print('points on the parts:', {k: len(v) for k, v in SETS.items()}, flush=True)
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(run, [(n, cm, F) for n, F in (('back piece UP', 'open'), ('UP, strips folded in', 'folded'), ('SHUT, hard parts only', 'shut'), ('SHUT, 8 mm foam', 'foam')) for cm in (54, 58, 60)]): print(r, flush=True)
    print('Positive = passes with that much room.  Negative = the head would have to give by that much, so it stays in.')
    D = head(58); room = lambda q: map_coordinates(D, ((q - lo) / H).T, order=1, mode='constant', cval=99.0).min()
    print('smallest room to a 58 cm head inside while the back piece moves:', {p: round(float(room(at(p) - [0, 0, 5.0])), 1) for p in (SHUT, OUT, (1, FL, 0), (3, FL, 0), (6, FL, 0), (12, FL, 0), (20, FL, 0), UP)})
