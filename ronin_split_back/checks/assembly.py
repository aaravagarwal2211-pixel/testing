"""Can it be put together?  Every screw in the order of the instructions: is the way in free for the screw, does a 2 mm hex key reach its head (long arm 50 mm, or at least the short arm with room to turn),
and can the nut be dropped into its place?  And every printed part: is there a straight way in?  Only the parts that are already there at that step are in the way."""
from look import *
import math, time
Q, unit = V.Q, V.unit; P = {k: m.simplify(.02) for k, m in load(metal=True).items() if 'Spring' not in k}; P.update({k + '_Left': P.pop(k) for k in PAIRS}); LOG = []
for s in ('_Left', '_Right'):          # the generator draws the screws of the face and of the pods as one thing
    c = P.pop('Metal_Face_Screws' + s).decompose(); near = lambda m: min((math.hypot((b[1] + b[4]) / 2 - q[0], (b[2] + b[5]) / 2 - q[1]), n) for b in [m.bounding_box()] for n, l in (('Face', V.FACE), ('Pod', Q.POD_SCREWS)) for q in l)[1]; P.update({'Metal_%s_Screws%s' % (n, s): V.add([m for m in c if near(m) == n]) for n in ('Face', 'Pod')})
# every screw that the generator places: name, seat of the head, direction, length, nut (from, height), kind of head, radius
def recorded():
    real, rows, name = V.screw, [], [None]
    def spy(p, d, L, nut=None, head='button', r=1.5): rows.append([np.asarray(p, float), unit(d), L, nut, head, r]); return real(p, d, L, nut, head, r)
    class Book(dict):
        def __setitem__(s, k, x):
            for q in rows:
                if len(q) == 6: q.append(k[6:].replace('_Left', ''))
            dict.__setitem__(s, k, x)
    V.screw = spy; O = Book()
    try: V.metal(O); V.front_screws(O)
    finally: V.screw = real
    a3 = V.KNEE['REAR'][1][1]
    for q in rows:
        if q[6] == 'Knee_Rear_Axle': q[3] = (a3 + .1 - V.KNEE['REAR'][0][0] + .8, 4.0)          # drawn separately, with a flat side outwards
        if q[6] == 'Face_Screws' and q[4] == 'button': q[6] = 'Pod_Screws'
        if q[6] == 'Stud': q[3] = (V.LOCK['UNDER'] - 1.88, 4.0)
    return rows
SHELL = ('Crown_L', 'Crown_R', 'Side_L', 'Side_R'); FACE = SHELL + ('Jaw', 'Brow', 'Face_Spacer'); FRONT = FACE + ('Tray', 'Guide'); BRACKETS = ('Crown_Bracket', 'Side_Bracket'); ARMS = ('Band', 'Back_Bracket', 'Side_Band'); KNEES = ('Knee',)
STEPS = [  # screw, what is there already, shown as
    ('Face_Screws', FACE, 'face to the sides, before the pods, M3 x 12'), ('Pod_Screws', FACE + ('Metal_Face_Screws', 'Mount', 'Pod', 'Tab', 'Ribbed_Trim', 'Plug'), 'pods, from inside, M3 x 10'),
    ('Knee_Rear_Axle', KNEES, 'bench: long hinge screw M3 x 50'), ('Knee_Rear_Side_Axle', KNEES + ('Side_Band', 'Metal_Knee_Rear_Axle'), 'bench: side band on the hinge, M3 x 12'),
    ('Crown_Axle', ('Crown_Bracket', 'Band', 'Back_Bracket'), 'bench: middle bands to the crown bracket, M3 x 25'), ('Back_Bracket_Axle', ('Crown_Bracket', 'Band', 'Back_Bracket', 'Metal_Crown_Axle'), 'bench: middle bands to the back bracket, M3 x 25'),
    ('Stud', ('Stud_Base',), 'bench: stud M5 x 20 in its base, flat nut'), ('Stud', FRONT + ('Stud_Base', 'Mount', 'Pod', 'Ribbed_Trim', 'Tab', 'Chin_M'), 'stud on the recess: washer and lock nut M5', (V.LOCK['UNDER'] + 6.73, 4.9)), ('Stud_Screws', FRONT + ('Stud_Base', 'Metal_Stud_L', 'Metal_Stud_R', 'Mount', 'Pod', 'Ribbed_Trim', 'Tab', 'Chin_M'), 'stud base on the recess, M3 x 10'),
    ('Crown_Rim_Screws', FRONT + BRACKETS + ARMS + ('Metal_Crown_Axle', 'Metal_Back_Bracket_Axle'), 'crown bracket to the rim, M3 x 8'), ('Side_Rim_Screw', FRONT + BRACKETS, 'side brackets to the rim, M3 x 10'),
    ('Front_Axle', FRONT + BRACKETS + ARMS + KNEES + ('Metal_Knee_Rear_', 'Metal_Crown_Axle', 'Metal_Back_Bracket_Axle'), 'side bands to the front shell, M3 x 30'),
    ('Rear_Screws', FRONT + BRACKETS + ARMS + KNEES + ('Rear_Shell', 'Metal_Crown_Axle', 'Metal_Back_Bracket_Axle'), 'back piece to its bracket, M3 x 10'), ('Knee_Rear_Screws', FRONT + BRACKETS + ARMS + KNEES + ('Rear_Shell', 'Metal_Knee_Rear_Axle'), 'back piece to the hinges, M3 x 12'),
    ('Strip_Screws', FRONT + BRACKETS + ARMS + KNEES + ('Rear_Shell', 'Strip', 'Metal_Knee_Rear_Axle'), 'strips to the hinges, M3 x 12'), ('Lock_Screws', ('Strip', 'Lock_Body', 'Lock_Slide', 'Lock_Cover'), 'lock cover, M3 x 6'), ('Strip_Small', ('Strip', 'Lock_Body', 'Lock_Slide', 'Lock_Cover'), 'small screw beside the button, M3 x 8')]
POSE = {'Strip_Screws': UP, 'Rear_Screws': UP, 'Knee_Rear_Screws': UP}
L_ = lambda *k: tuple(q + '_Left' for q in k)
FITS = [  # moved together, what is there already, shown as
    (('Crown_Left', 'Side_Left'), ('Crown_Right', 'Side_Right'), 'one half of the shell to the other'), (('Crown_Left',), ('Side_Left',), 'crown on its side'), (L_('Fan_Seat'), SHELL, 'fan seat under the crown'), (('Brow',), SHELL, 'brow into the sides'), (('Jaw',), SHELL + ('Brow', 'Face_Spacer'), 'jaw into the sides, spacers there'), (('Jaw', 'Face_Spacer_Left', 'Face_Spacer_Right'), SHELL + ('Brow',), 'jaw with spacers on it, into the sides'), (L_('Mount'), FACE + ('Mount_Right',), 'mount'),
    (L_('Pod'), FACE + ('Metal_Face_Screws',), 'pod, face screws there'), (L_('Tab'), FACE + ('Metal_Face_Screws', 'Pod'), 'tab on its pod'), (L_('Ribbed_Trim'), FACE + ('Metal_Face_Screws', 'Pod', 'Tab'), 'ribbed trim on its pod'), (L_('Plug_Brow'), FACE + ('Mount', 'Pod', 'Tab'), 'plug in the brow'), (L_('Plug_Chin'), FACE + ('Mount', 'Pod', 'Tab'), 'plug in the chin'), (L_('Chin_Mount'), FACE + ('Metal_Face_Screws', 'Pod', 'Metal_Pod_Screws', 'Tray', 'Guide'), 'cradle holder at the cheek'), (('Chin_Cradle',), FACE + ('Metal_Face_Screws', 'Pod', 'Metal_Pod_Screws', 'Tray', 'Guide', 'Chin_Mount'), 'chin cradle'), (L_('Glasses_Guide'), FACE + ('Metal_Face_Screws', 'Pod', 'Metal_Pod_Screws', 'Tray', 'Guide', 'Chin'), 'guide for the glasses'), (('Forehead_Rest',), FACE + ('Mount', 'Chin', 'Glasses_Guide', 'Tray', 'Guide'), 'forehead rest'),
    (L_('Knee_Strip'), L_('Knee_Rear'), 'strip half of the hinge into the other half'), (L_('Side_Band'), L_('Knee_Rear', 'Knee_Strip'), 'side band on the hinge'), (L_('Band'), ('Crown_Bracket',), 'middle band into the crown bracket'), (L_('Band'), ('Back_Bracket',), 'middle band into the back bracket'),
    (L_('Tray'), FACE + ('Metal_Face_Screws', 'Pod', 'Metal_Pod_Screws', 'Mount'), 'recess into the front shell'), (L_('Guide'), L_('Tray', 'Side'), 'guide on the recess'), (L_('Stud_Base'), L_('Tray', 'Side') + ('Jaw',), 'stud base on the recess'), (L_('Side_Bracket'), FRONT[:6] + ('Tray',), 'side bracket into the front shell'), (('Crown_Bracket',), FRONT[:6], 'crown bracket under the crown'),
    (L_('Cap'), L_('Side', 'Side_Bracket'), 'round cap'), (('Vent',), ('Rear_Shell',), 'grille into the back piece'), (('Back_Bracket',), ('Rear_Shell', 'Vent'), 'back bracket into the back piece'), (('Nape_Shelf',), ('Rear_Shell', 'Vent', 'Back_Bracket'), 'nape shelf into the back piece'), (L_('Vent_Slot'), ('Rear_Shell',), 'black corner into the back piece'),
    (L_('Knee_Rear', 'Knee_Strip', 'Side_Band'), ('Rear_Shell', 'Back_Bracket', 'Nape_Shelf'), 'hinge with side band into the back piece'), (L_('Strip', 'Lock_Body', 'Lock_Slide', 'Lock_Cover', 'Button'), L_('Knee_Strip', 'Knee_Rear') + ('Rear_Shell',), 'finished strip on its hinge'),
    (L_('Lock_Body'), L_('Strip'), 'lock body into the strip'), (L_('Lock_Slide'), L_('Strip', 'Lock_Body'), 'red slide into the lock'), (L_('Lock_Cover'), L_('Strip', 'Lock_Body', 'Lock_Slide'), 'lock cover'), (L_('Button'), L_('Strip'), 'round button')]
def way(move, there):
    """best straight direction out: how much it touches on the first 25 mm"""
    m = V.add([P[k] for k in move]); b = np.array(m.bounding_box()); box = mf.Manifold.cube((b[3:] - b[:3] + 60).tolist()).translate((b[:3] - 30).tolist()); A = V.add([P[k] ^ box for k in P if k.startswith(there) and k not in move]); n = 160; i = np.arange(n) + .5; f = np.arccos(1 - 2 * i / n); t = math.pi * (1 + 5 ** .5) * i; D = [unit(q) for q in ([1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1], V.KN, -V.KN, V.KS, -V.KS, V.LW, -V.LW, V.LV, -V.LV, V.LU, -V.LU)] + list(np.stack([np.cos(t) * np.sin(f), np.sin(t) * np.sin(f), np.cos(f)], 1))
    best = (1e9, None)
    for d in D:
        worst = 0
        for q in (.4, 1, 2, 3.5, 6, 10, 16, 25):
            worst = max(worst, (m.translate((d * q).tolist()) ^ A).volume())
            if worst >= best[0]: break
        else: best = (worst, d)
        if best[0] < .3: break
    return best
def ring(d, n=24): a = unit(np.cross(d, [0, 0, 1.0]) if abs(d[2]) < .9 else np.cross(d, [1.0, 0, 0])); b = np.cross(d, a); return [a * math.cos(t) + b * math.sin(t) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
def check(row, there, carry):
    """shapes are made where the screw sits in the shut helmet, then carried along to the position in which it is fitted"""
    p, d, L, nut, head, r, name = row; k = r / 1.5; big = carry(Q.cylinder(p, d, -80, L + 30, 60)); near = {q: c for q, m in there.items() for c in [m ^ big] if c.volume() > 0}; hr, hh = (2.85 * k, 1.65 * k) if head == 'button' else (3.0 * k, 0.0)
    def hit(m): m = carry(m); return {q: round(v, 1) for q, c in near.items() for v in [(c ^ m).volume()] if v > .25}
    shank = Q.cylinder(p, d, -L - hh - 4, L, r - .02 if nut else 1.2) + Q.cylinder(p, d, -L - hh - 4, -hh - .02 if head == 'button' else -.02, hr - .02); way = hit(shank)          # a screw that cuts its own thread may touch at its end
    key = lambda n: Q.cylinder(p, d, -n, -hh * .6 - .05, 1.2); free = next((n for n in (55, 40, 30, 22, 18, 14, 10) if not hit(key(n))), 0); turns = 360
    if 0 < free < 55: ball = lambda q: mf.Manifold.sphere(1.2, 12).translate(q.tolist()); ok = [not hit(mf.Manifold.batch_hull([ball(p - d * 17.5), ball(p - d * 17.5 + q * 45)])) for q in ring(d)]; run = turns = 0; [(run := run + 1 if x else 0, turns := max(turns, run)) for x in ok + ok]; turns = min(turns, len(ok)) * 360 / len(ok)
    where, stops = '-', {}
    if nut:
        rn = (3.12 if k < 1.2 else 4.55); a, b = ring(d, 4)[:2]; hexes = [mf.Manifold.batch_hull([mf.Manifold.sphere(.01, 4).translate((p + d * z + rn * (a * math.cos(t) + b * math.sin(t))).tolist()) for z in (nut[0] + .04, nut[0] + nut[1] - .04) for t in np.radians(np.arange(0, 360, 60) + e)]) for e in range(0, 60, 5)]; body = min(hexes, key=lambda m: sum(hit(m).values())); stops = hit(body)          # turned so that it fits its trap best
        sweep = lambda v, far: mf.Manifold.batch_hull([body, body.translate((np.asarray(v) * far).tolist())]); where = 'NO ROOM' if stops else next((n for n, v in [('from behind', d)] + [('from the side', unit(q + d * e)) for e in (0, .5) for q in ring(d, 16)] if not hit(sweep(v, 14))), 'NO WAY')
    return way, free, turns, where, not way and (free >= 55 or (free >= 18 and turns >= 60)) and where[:2] != 'NO', stops
if __name__ == '__main__':
    t0 = time.time(); R = recorded(); bad = 0; print('%-50s %-2s %-6s %-32s %s' % ('step', 'n', 'way in', 'hex key', 'nut goes in'))
    for name, there, title, *other in STEPS:
        pose = POSE.get(name, SHUT); A = {k: V.placed(k, m, *pose) for k, m in P.items() if k.startswith(there) and not k.startswith('Metal_' + name)}; rows = [q[:3] + [other[0] if other else q[3]] + q[4:] for q in R if q[6] == name]; assert rows, name
        carry = lambda m: V.placed(('Strip_' if name == 'Strip_Screws' else 'Rear_' if name in POSE else 'Side_') + 'Left', m, *pose); out = [check(q, A, carry) for q in rows]; ok = all(o[4] for o in out); bad += not ok; f = min(o[1] for o in out); u = min(o[2] for o in out); why = {k: v for o in out for q in (o[0], o[5]) for k, v in q.items()}
        print('%-50s %-2d %-6s %-32s %-26s %s' % (title, len(rows), 'NO' if any(o[0] for o in out) else 'free', 'long arm' if f >= 55 else 'short arm, %d mm, turns %d deg' % (f, u) if f >= 18 else 'ONLY %d mm' % f, ', '.join(sorted({o[3] for o in out})), 'ok' if ok else '<-- PROBLEM ' + str(why)), flush=True)
    print('\n%-50s %-10s %s' % ('part', 'way in', 'pushed in towards (x, front, up); x > 0 is the left side as you look at the face'))
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        for (mv, there, title), (v, d) in zip(FITS, ex.map(lambda q: way(*q[:2]), FITS)): bad += v > 1.5; print('%-50s %-10s %-24s %s' % (title, 'free' if v < 1.5 else '%.1f mm3' % v, np.round(-d, 2), 'ok' if v < 1.5 else '<-- PROBLEM'), flush=True)
    print('PROBLEMS: %d   (%.0f s)' % (bad, time.time() - t0)); sys.exit(bool(bad))
