"""Room for padding: how far it is from the skin straight out to the shell, at six places, in both helmets, for heads of 54 to 60 cm.  Writes cache/room.json

The skull is the one of both projects: an egg of the given width, length and height.  Each place is a patch of 40 x 40 mm with 81 rays.
low = a tenth of the patch has less than this, middle = half of it.   python3 room.py"""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from models import *
HEADS = {54: (147, 192, 129), 56: (153, 200, 131), 58: (159, 208, 133), 60: (164, 215, 135)}          # width, length, height above the ear canals (ronin_parts.py)
SEAT = dict(old=lambda cm: 0.0, new=lambda cm: -2.0 if cm < 58 else -1.0); LIFT = 1.0          # how far the head sits forward, and how much higher (glasses.py of the new helmet)
SHELL = dict(old=('Brow', 'Crown', 'Side_Left', 'Side_Right', 'Rear', 'Nape'), new=('Brow', 'Crown_Left', 'Crown_Right', 'Side_Left', 'Side_Right', 'Strip', 'Rear_Shell'))
PLACE = {'Forehead': (0, 1, .55), 'Top, front': (0, .45, .9), 'Top, rear': (0, -.45, .9), 'Sides': (1, -.1, .25), 'Back': (0, -1, .12), 'Nape': (0, -1, -.3)}          # direction from the middle of the head


def hits(T, O, D):
    """distance from the points O along D to the first triangle"""
    a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; out = np.full(len(O), np.nan)
    for i, (o, d) in enumerate(zip(O, D)):
        h = np.cross(d, e2); q = np.einsum('ij,ij->i', e1, h); f = 1 / np.where(np.abs(q) > 1e-9, q, np.inf); s = o - a; u = f * np.einsum('ij,ij->i', s, h); w = np.cross(s, e1); v = f * (w @ d); r = f * np.einsum('ij,ij->i', e2, w); m = (u >= 0) & (v >= 0) & (u + v <= 1) & (r > .2)
        if m.any(): out[i] = r[m].min()
    return out


def helmet(name):
    D = old() if name == 'old' else new(); T = np.concatenate([p[0][p[1]] for k, p in D.items() if k.startswith(SHELL[name])]); mid = T.mean(1); wide = np.linalg.norm(T - mid[:, None], axis=2).max(1); out = {}
    for k, d in PLACE.items():
        for cm, (B, L, Hh) in HEADS.items():
            r = np.array([B / 2, L / 2, Hh - 35.0]); C = np.array([0, SEAT[name](cm), 35 + LIFT]); d = np.array(d, float); p = d / np.linalg.norm(d / r); n = p / r ** 2; n /= np.linalg.norm(n); a = np.cross([0, 0, 1.0], n); a /= np.linalg.norm(a); b = np.cross(n, a); q = np.array([p + i * a + j * b for i in np.linspace(-20, 20, 9) for j in np.linspace(-20, 20, 9)]); q /= np.linalg.norm(q / r, axis=1)[:, None]; m = q / r ** 2; m /= np.linalg.norm(m, axis=1)[:, None]
            w = mid - (p + C); u = w @ n; Q = T[(u > -30) & (u < 95) & (np.sqrt(np.maximum((w ** 2).sum(1) - u ** 2, 0)) < 50 + wide)]          # only the shell above this patch
            g = hits(Q, q + C, m); out.setdefault(k, {})[cm] = dict(low=round(float(np.nanpercentile(g, 10)), 1), middle=round(float(np.nanmedian(g)), 1), least=round(float(np.nanmin(g)), 1), miss=int(np.isnan(g).sum()))
    return out


if __name__ == '__main__':
    t = time.time()
    with ProcessPoolExecutor(2) as ex: R = dict(zip(SEAT, ex.map(helmet, SEAT)))
    json.dump(R, open(os.path.join(CACHE, 'room.json'), 'w'), indent=1)
    for h in R:
        print(h); [print('  %-11s' % k, '   '.join('%s cm: low %4.1f middle %4.1f least %4.1f%s' % (c, v['low'], v['middle'], v['least'], ' (%d rays miss)' % v['miss'] if v['miss'] else '') for c, v in q.items())) for k, q in R[h].items()]
    print('%.0f s' % (time.time() - t))
