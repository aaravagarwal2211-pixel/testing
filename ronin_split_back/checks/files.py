"""Every STL file as it lies in the printer, WITHOUT supports.   python3 files.py [file.stl ...]
Is the file closed and one single piece?  Does it fit on the bed?  Does it hold on to the bed?  And layer by layer: where is plastic laid on air, how far does a free end stick out, how long is a bridge?"""
import glob, math, os, sys, time
import numpy as np, manifold3d as mf
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt
HERE = os.path.dirname(os.path.abspath(__file__)); PARTS = os.path.join(os.path.dirname(HERE), 'print_parts'); RND = mf.JoinType.Round; LAYER, DOT, BED, DROP = .2, .25, 250, .7          # layer, grid, longest side, and up to this height a loose piece simply rests on the bed
FREE, BRIDGE = 3.0, 15.0          # longer than this is looked at one by one, mm
HOLD, BRIM = .2, 5.0          # careful value for PLA on a warm bed (N/mm2); width of the brim, mm
def needed(h): return 2 + h / 30          # push at the top that a part of this height should take before it comes off the bed, N: the taller, the more
KNOWN = dict(          # places that were looked at: longest free end and bridge there, mm, and why they may stay.  Anything longer is reported again
    Jaw=(4, 12, 'crown of a smooth arch, inside, 24 mm up'), Mount=(7, 17, 'underside of the bar, hidden against the brow; a rib that snaps off carries its middle'), Crown_Bracket=(8, 15, 'wall between two ears, held at both ends, hidden inside'), Side_Bracket=(4.5, 14, 'the springy finger rests on a cone 0.3 mm below it'),
    Rear_Shell=(4.5, 8, 'thin slivers between the three bars in the grille opening, covered by the grille'), Back_Bracket=(5.5, 11, 'upper edge of the air opening, held at both ends, hidden inside'), Vent=(5, 12, 'slats between upright bars, seen only from below'), Knee_Rear=(4.5, 10, 'glue face between ribs that snap off'), Knee_Strip=(3.5, 26, 'narrow ledge, 3 mm deep, inside the strip'), Lock_Body=(9, 21, 'ceiling of the slot for the slide; its middle has 0.7 mm of room, so it may sag'))


def read(path):
    """corners and triangles of an STL file, exactly as written"""
    d = np.fromfile(path, np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), offset=84); v, t = np.unique(d['v'].reshape(-1, 3), axis=0, return_inverse=True); return v, t.reshape(-1, 3)


def closed(t):
    """every edge is used exactly once in each direction, and no triangle is a line"""
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]).astype(np.int64); n = t.max() + 1; a, b = e[:, 0] * n + e[:, 1], e[:, 1] * n + e[:, 0]; return len(np.unique(a)) == len(a) and np.array_equal(np.sort(a), np.sort(b)) and (e[:, 0] != e[:, 1]).all()


def raster(cs, b):
    w, h = int((b[2] - b[0]) / DOT) + 3, int((b[3] - b[1]) / DOT) + 3; n = np.zeros((h, w), np.int16)
    for p in cs.to_polygons(): im = Image.new('1', (w, h)); ImageDraw.Draw(im).polygon([(float((x - b[0]) / DOT + 1), float((y - b[1]) / DOT + 1)) for x, y in p], fill=1); n += np.asarray(im).astype(np.int16) * (1 if np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) > 0 else -1)
    return n > 0


def spans(s, below, c, far=26.0):
    """for the piece c of the layer s that hangs over the layer below: how far its free end is from it, and the shortest way across a bridge"""
    b = np.array(c.bounds()) + [-far - 1, -far - 1, far + 1, far + 1]; box = mf.CrossSection([[(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])]], mf.FillRule.EvenOdd); A, B = raster(s ^ box, b), raster(below ^ box, b); P = np.argwhere(raster(c, b) & A & ~B)
    if not len(P): return 0.0, 0.0
    if len(P) > 160: P = P[np.random.default_rng(0).choice(len(P), 160, replace=False)]
    d = edt(~B) * DOT; best = np.full(len(P), 1e9); k = np.arange(1, int(far / DOT))[None]
    for t in np.radians(np.arange(0, 180, 15)):
        L, ok = np.zeros(len(P)), np.ones(len(P), bool)
        for g in (1, -1): i = np.round(P[:, :1] + g * k * math.sin(t)).astype(int).clip(0, A.shape[0] - 1); j = np.round(P[:, 1:] + g * k * math.cos(t)).astype(int).clip(0, A.shape[1] - 1); on, air = B[i, j], ~A[i, j]; fo, fa = np.where(on.any(1), on.argmax(1), 10 ** 6), np.where(air.any(1), air.argmax(1), 10 ** 6); ok &= fo < fa; L += np.minimum(fo, 10 ** 5) * DOT
        best = np.where(ok & (L < best), L, best)
    free = best > 1e8; return float(d[P[free, 0], P[free, 1]].max()) if free.any() else 0.0, float(best[~free].max()) if (~free).any() else 0.0


def study(m):
    """places where a layer reaches more than 1 mm past the two below (one layer of air is the gap over the thin feet: they carry it): (height, area, free end, bridge).  Islands: pieces that start in the air: (from, until they join the rest, how far away, area when they join)"""
    m = m.simplify(.03); out, islands = [], []; below = m.slice(LAYER * .5); n = int(m.bounding_box()[5] / LAYER); two = below; live = [(c, c.bounds(), None) for c in below.decompose()]
    for i in range(1, n):
        s = m.slice(LAYER * (i + .5)); z = LAYER * i; now = []
        for c in s.decompose():
            if c.area() < .1: continue          # too small for the nozzle: the slicer leaves it out
            b = c.bounds(); on = [q for q in live if q[1][0] < b[2] and b[0] < q[1][2] and q[1][1] < b[3] and b[1] < q[1][3] and (q[0] ^ c).area() > .02]; loose = [q[2] for q in on if q[2] is not None]
            if not on and z < DROP: now.append((c, b, None)); continue          # it rests on the bed
            if not on: islands.append(dict(start=z, end=None, far=spans(s, below, c)[0], area=c.area())); now.append((c, b, islands[-1])); continue
            if len(loose) < len(on):
                for q in loose: q['end'] = q['end'] or z
                now.append((c, b, None)); continue
            for q in loose[1:]: q['end'] = q['end'] or z
            loose[0]['area'] = max(loose[0]['area'], c.area()); now.append((c, b, loose[0]))
        both = below + two; w = s - both.offset(1.0, RND, 2, 12)
        if z >= DROP and w.area() > .2: out += [(z, c.area(), *spans(s, both, c)) for c in w.decompose() if c.area() > .2]
        two, below, live = below, s, now
    return out, [(q['start'], q['end'] or 1e9, q['far'], q['area']) for q in islands]


def push(s, h):
    """how hard one can push sideways at the top of a part of this height before what stands on the bed (outline s) comes off, in the weakest direction, N"""
    q = np.concatenate(s.hull().to_polygons()); w = [(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) / 2, p) for p in s.to_polygons()]; x = lambda p: p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]; c = sum(((p + np.roll(p, -1, 0)) * x(p)[:, None]).sum(0) / 6 for _, p in w) / s.area()
    a = np.radians(np.arange(0, 360, 5)); return HOLD * s.area() * ((q - c) @ np.stack([np.cos(a), np.sin(a)])).max(0).min() / h


def stand(m, v):
    """area on the bed, height, push it can take without and with a brim"""
    s = m.slice(.1); h = float(np.ptp(v[:, 2])); return s.area(), h, push(s, h), push(s.offset(BRIM, RND, 2, 24), h)


def one(path):
    v, t = read(path); v = v - v.min(0) * [0, 0, 1]; m = mf.Manifold(mf.Mesh(v.astype(np.float32), t.astype(np.uint32))); good = closed(t) and m.status() == mf.Error.NoError and m.volume() > 0; return os.path.basename(path)[:-4], good, len(m.decompose()), np.ptp(v, axis=0), stand(m, v), study(m)


def table(files, say=print):
    """checks all files; returns what the slicing check needs: {file name: needs a brim}, and the number of problems"""
    from concurrent.futures import ProcessPoolExecutor
    t0 = time.time(); bad = 0; brims = {}; say('%-26s %-7s %-6s %-17s %9s %13s %9s %7s' % ('file', 'closed', 'pieces', 'size, mm', 'on bed', 'holds', 'free end', 'bridge'))
    with ProcessPoolExecutor(4) as ex:
        for k, good, n, size, (area, h, hold, held), (S_, I) in ex.map(one, files):
            free, bridge = max([q[2] for q in S_], default=0), max([q[3] for q in S_], default=0); name = k[3:].split('_x')[0].replace('_Left', '').replace('_Right', ''); air = [q for q in I if q[1] - q[0] > .5 or q[3] > 4]; brims[k] = brim = hold < needed(h); wrong = not good or n != 1 or size.max() > BED or bool(air) or (brim and held < needed(h)); long_ = free > FREE or bridge > BRIDGE; most = KNOWN.get(name, (0, 0, '')); new = long_ and (free > most[0] or bridge > most[1]); bad += wrong or new
            say('%-26s %-7s %-6d %-17s %5.0f mm2 %13s %6.1f mm %4.1f mm  %s' % (k, 'yes' if good else 'NO', n, '%.0f x %.0f x %.0f' % tuple(size), area, '%.0f N' % hold if not brim else 'brim: %.0f N' % held, free, bridge, '; '.join(w for w in ('<-- PROBLEM' if wrong else '', ('<-- LOOK' if new else most[2]) if long_ else '', 'starts in the air: ' + ', '.join('%.1f to %s mm high, %.1f mm away, %.1f mm2' % (q[0], '%.1f' % q[1] if q[1] < 1e6 else 'its end', q[2], q[3]) for q in I) if I else '') if w)))
    say('\n%d files, %d need a brim, PROBLEMS: %d   (%.0f s)\non bed: plastic that touches the bed.  holds: push at its top that it takes before it comes off the bed (%.1f N/mm2; less than 2 N + 1 N for every 30 mm of height: it gets a brim of %.0f mm).\nfree end, bridge: longest of the whole part; from %.0f and %.0f mm on, the place was looked at.' % (len(files), sum(brims.values()), bad, time.time() - t0, HOLD, BRIM, FREE, BRIDGE)); return brims, bad


if __name__ == '__main__': sys.exit(bool(table(sys.argv[1:] or sorted(glob.glob(os.path.join(PARTS, '*', '*.stl')), key=os.path.basename), lambda *a: print(*a, flush=True))[1]))
