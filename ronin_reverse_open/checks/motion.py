"""Does the door move freely?  Everything that moves against everything else, shut to open; the locks pressed, let go, safe; end stops; gaps."""
from look import *
from concurrent.futures import ThreadPoolExecutor
P = {k: m.simplify(.02) for k, m in load().items()}; END = V.LINK['OPEN']; key = lambda k: k.startswith(('Latch_Lever', 'Latch_Button')); bad = 0
def report(t, h): global bad; bad += bool(h); print('%-64s %s' % (t, h or 'none'), flush=True)
def cross(A, least=0.4):
    """overlaps between parts of different moving groups"""
    k = list(A); g = [V.group(q) for q in k]; return {'%s x %s' % (k[i], k[j]): round(v, 1) for i in range(len(k)) for j in range(i + 1, len(k)) if g[i] != g[j] for v in [(A[k[i]] ^ A[k[j]]).volume()] if v > least}
def pairs(A, least=0.5): k = list(A); return {'%s x %s' % (a, b): round(v, 1) for i, a in enumerate(k) for b in k[i + 1:] for v in [(A[a] ^ A[b]).volume()] if v > least}
report('shut, parts overlapping each other:', pairs({k: m.translate([(-.05 if 'Right' in k else .05) if k.startswith('Rail') else 0, 0, 0]) for k, m in P.items()}))          # the rail lies flat on its pod: 0.03 mm for rounding
L = {k: P[k] for k in ('Latch_Lever', 'Latch_Button')}; stop = {k: P[k] for k in ('Latch_Frame_Left', 'Side_Left', 'Jaw')}; hit = lambda A, B, least=.3: {'%s x %s' % (a, b): round(v, 1) for a, m in A.items() for b, n in B.items() for v in [(m ^ n).volume()] if v > least}
top = 0
while not hit({k: pressed(k, m, top + .1) for k, m in L.items()}, stop): top += .1
d = dict(W.DOOR, **V.LOCK); f, x = d['PIVOT']; print('button pressed as far as it goes: lever turns %.1f degrees, button moves %.1f mm, teeth move %.1f mm (they reach %.1f mm into the windows)' % (top, np.radians(top) * (f - d['BUTTON'][0]), np.radians(top) * (f - d['WINDOW'][1]), d['TONGUE_T'] - .3))
free = {k: pressed(k, m, top) for k, m in P.items()}; degs = [0, .5, 1, 1.5, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 18, 22, 26, 30, 36, 42, 48, 54, 60, 66, 72, 78, 81, END]
with ThreadPoolExecutor(4) as ex:
    for a, h in zip(degs, ex.map(lambda a: cross({k: V.placed(k, m, a) for k, m in free.items()}), degs)):
        if h: report('open %5.1f degrees, buttons pressed:' % a, h)
print('door path checked at', degs)
st = {k: m for k, m in P.items() if k.startswith('Striker')}; lv = {k: m for k, m in P.items() if key(k)}
for a in (.3, .5, 1, 2): h = hit({k: V.placed(k, m, a) for k, m in st.items()}, lv, .15); print('buttons not pressed, door pulled open %.1f degrees: %s' % (a, 'held ' + str(h) if h else 'still free play'))
teeth = P['Latch_Lever']; cut = W.box((95, 120), (-40, -20), (0, V.LOCK['Z'])); print('  each tooth alone, pulled 1 degree: lower %.1f, upper %.1f mm3' % tuple((V.placed('Striker_Left', P['Striker_Left'], 1) ^ q).volume() for q in (teeth ^ cut, teeth - cut)))
b = safe('', P['Latch_Button']); u = b.translate([-np.radians(top) * (f - d['BUTTON'][0]), 0, 0]); report('button turned to safe and pushed all the way in, touches lever:', hit({'button': u}, {'Latch_Lever': P['Latch_Lever']}, .05)); report('button turned to safe, at rest, touches anything:', hit({'button': b}, {k: P[k] for k in ('Latch_Lever', 'Latch_Frame_Left', 'Side_Left')}, .05))
light = {k: m.simplify(.05) for k, m in free.items() if k.startswith(('Hinge', 'Link', 'Door_Top', 'Crown', 'Fan'))}
for a in (-1, -2, END + .5, END + 1, END + 2, END + 3):
    h = cross({k: V.placed(k, m, a) for k, m in light.items()}, .1); print('past the end, %5.1f degrees: %s' % (a, 'touches ' + str(h) if h else 'free'))
R = {}; print = __import__('functools').partial(print, flush=True); near = W.box((-30, 30), (-130, 60), (120, 260)); P0 = {k: (P[k] ^ near).simplify(.04) for k in P if k.startswith(('Hinge', 'Link', 'Door_Top', 'Crown', 'Fan'))}; zone = W.box((90, 130), (-45, 10), (20, 90)); P1 = {k: (P[k] ^ zone).simplify(.04) for k in ('Striker_Left', 'Latch_Lever', 'Latch_Frame_Left', 'Latch_Button', 'Side_Left', 'Door_Back')}
def gap(a, b, A, B, s=5): R[a, b] = min(R.get((a, b), 99), A.min_gap(B, s))
for a in (0, 10, 25, 45, 65, END):
    A = {k: V.placed(k, P0[k], a) for k in ('Hinge_Front', 'Hinge_Door', 'Link_Rear', 'Link_Front_Left', 'Door_Top', 'Crown_Left', 'Fan_Seat_Left')}
    for i, j in (('Link_Rear', 'Hinge_Front'), ('Link_Rear', 'Hinge_Door'), ('Link_Front_Left', 'Hinge_Front'), ('Link_Front_Left', 'Hinge_Door'), ('Hinge_Front', 'Hinge_Door'), ('Link_Rear', 'Crown_Left'), ('Link_Front_Left', 'Crown_Left'), ('Link_Rear', 'Door_Top'), ('Link_Front_Left', 'Door_Top'), ('Door_Top', 'Crown_Left'), ('Link_Front_Left', 'Fan_Seat_Left'), ('Hinge_Door', 'Crown_Left')): gap(i, j, A[i], A[j])
for q, v in R.items(): print('smallest gap %-18s %-18s %.2f mm' % (*q, v))
for i, j in (('Striker_Left', 'Latch_Lever'), ('Striker_Left', 'Latch_Frame_Left'), ('Latch_Lever', 'Latch_Frame_Left'), ('Latch_Button', 'Side_Left'), ('Latch_Button', 'Latch_Frame_Left'), ('Door_Back', 'Side_Left')): print('smallest gap %-18s %-18s %.2f mm (shut)' % (i, j, P1[i].min_gap(P1[j], 5)))
print('PROBLEMS: %d' % bad); sys.exit(bool(bad))
