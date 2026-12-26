"""Does the door swing freely?  Every moving part against every fixed one, 0 to 115 degrees; the catch pressed and released; overlaps when shut."""
from look import *
from concurrent.futures import ThreadPoolExecutor
P = load(); D = W.DOOR; lev = lambda k: k.startswith(('Latch_Lever', 'Latch_Button'))
def pressed(k, m, deg):
    """lever turned about its pivot, button in"""
    s = -1 if k.endswith('_Right') else 1; f, x = D['PIVOT']
    if 'Button' in k: return m.translate([-s * np.radians(deg) * (f - D['BUTTON'][0]), 0, 0])
    return m.translate([-s * x, -f, 0]).rotate([0, 0, -s * deg]).translate([s * x, f, 0])
def hits(A, B, least=0.5): return {'%s x %s' % (a, b): round(v, 1) for a, m in A.items() for b, n in B.items() for v in [(m ^ n).volume()] if v > least}
fix = {k: m for k, m in P.items() if not swings(k) and not lev(k)}; mov = {k: m for k, m in P.items() if swings(k)}; levers = {k: m for k, m in P.items() if lev(k)}; bad = 0
def report(t, h): global bad; bad += bool(h); print('%-58s %s' % (t, h or 'none'), flush=True)
def pairs(A): k = list(A); return {'%s x %s' % (a, b): round(v, 1) for i, a in enumerate(k) for b in k[i + 1:] for v in [(A[a] ^ A[b]).volume()] if v > 0.5}
with ThreadPoolExecutor(3) as ex:
    a, b, c = ex.submit(pairs, fix), ex.submit(pairs, mov), ex.submit(lambda: hits(levers, {**fix, **mov})); report('shut, front parts overlapping each other:', a.result()); report('shut, door parts overlapping each other:', b.result()); report('shut, catch levers against the rest:', c.result()); report('shut, buttons against levers:', pairs(levers))
    L = {k: P[k] for k in ('Latch_Lever', 'Latch_Button')}; top = 0
    while not hits({k: pressed(k, m, top + .1) for k, m in L.items()}, {k: P[k] for k in ('Latch_Frame_Left', 'Side_Left', 'Jaw')}, .3): top += .1; f, x = D['PIVOT']
    print('button pressed as far as it goes: lever turns %.1f degrees, button moves %.1f mm, tooth moves %.1f mm (it reaches %.1f mm into the window)' % (top, np.radians(top) * (f - D['BUTTON'][0]), np.radians(top) * (f - D['WINDOW'][1]), D['TONGUE_T'] - .3))
    free = {k: pressed(k, m, top) for k, m in levers.items()}; report('shut, buttons pressed, catch still caught:', hits(free, mov, .3))
    degs = [0, .5, 1, 2, 3, 4, 6, 8, 11, 15, 20, 30, 45, 60, 75, 90, 105, 113, 115]
    def at(d): S = {k: W.swung(m, d) for k, m in mov.items()}; return d, hits(S, {**fix, **free})
    for d, h in ex.map(at, degs): 
        if h: report('open %5.1f degrees, buttons pressed:' % d, h)
    print('swing checked at', degs)
    for d in (1, 2, 3): h = hits({k: W.swung(m, d) for k, m in mov.items() if k.startswith('Striker')}, levers, .2); print('buttons NOT pressed, door pulled open %d degrees: catch %s' % (d, 'holds ' + str(h) if h else 'FREE'))
    for d in (-3, 116, 118, 121): h = hits({'Hinge_Door': W.swung(P['Hinge_Door'], d)}, {'Hinge_Front': P['Hinge_Front']}, .3); print('end stop at %d degrees: %s' % (d, 'touches ' + str(h) if h else 'free'))
gap = lambda A, B: min((A[a].min_gap(B[b], 6), a, b) for a in A for b in B); lite = lambda A: {k: m.simplify(.05) for k, m in A.items()}
print('smallest gap shut, hinge: %.2f mm' % P['Hinge_Door'].min_gap(P['Hinge_Front'], 5)); print('smallest gap tongue to lever and frame: %.2f mm' % min(P['Striker_Left'].min_gap(P[k], 5) for k in ('Latch_Lever', 'Latch_Frame_Left'))); print('lever to frame: %.2f mm, button to wall: %.2f mm' % (P['Latch_Lever'].min_gap(P['Latch_Frame_Left'], 5), P['Latch_Button'].min_gap(P['Side_Left'], 5)))
print('PROBLEMS: %d' % bad); sys.exit(bool(bad))
