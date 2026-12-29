"""Printed joints have play.  The back piece with its strips and hinges is pushed 0.4 mm out of its place in fourteen directions, all along the way up: does anything scrape then?   python3 loose.py [mm]
At the start the slanted seam and its 0.4 mm line touch of course; so the way is checked from the moment the strips are out and the back piece has tipped a quarter of a degree."""
from motion import *
if __name__ == '__main__':
    play = float((sys.argv + ['0.4'])[1]); D = [V.unit(q) * play for q in ([1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1], [1, 1, 1], [1, 1, -1], [1, -1, 1], [1, -1, -1], [-1, 1, 1], [-1, 1, -1], [-1, -1, 1], [-1, -1, -1])]
    Q_ = {k: m for k, m in P.items() if 'Metal' not in k}; tot = {}
    def one(p):
        A = {k: V.placed(k, m, *p) for k, m in Q_.items()}
        if 0 < p[0] < END: A['Side_Bracket_Left'], A['Side_Bracket_Right'] = bent, V.both(bent)
        go = {k: m for k, m in A.items() if V.group(k) in ('rear', 'strip')}; stay = {k: m for k, m in A.items() if V.group(k) is None}; bb = {k: np.array(m.bounding_box()) for k, m in A.items()}; hit = {}
        for a, m in go.items():
            for b, n in stay.items():
                if (bb[a][:3] - play > bb[b][3:]).any() or (bb[b][:3] - play > bb[a][3:]).any(): continue
                v = max((m.translate(d.tolist()) ^ n).volume() for d in D)
                if v > .5: hit['%s x %s' % (a, b)] = round(v, 1)
        return p, hit
    steps = [(0, f, TR) for f in (8, FL)] + [(a, FL, 0) for a in (.25, .5, 1, 1.5, 2, 3, 4, 6, 9, 12, 16, 20, 25, 30, END)]; bad = 0
    with ThreadPoolExecutor(int(os.environ.get('N', 3))) as ex:
        for p, hit in ex.map(one, steps): print('tipped %5.2f, strips out %4.1f: %s' % (p[0], p[1], hit or 'nothing scrapes'), flush=True); bad += bool(hit)
    print('%d of %d positions scrape with %.1f mm of play' % (bad, len(steps), play))
