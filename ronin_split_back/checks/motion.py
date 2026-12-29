"""Does it open and shut freely?  Every part against every other: shut, tabs pulled, strips swinging out, back piece going up; what holds when it is shut; end stop."""
from look import *
from concurrent.futures import ThreadPoolExecutor
P = {k: m.simplify(.02).translate([0, 0, .002 * k.startswith('Crown_L') + .002 * k.startswith('Crown_R')]) for k, m in load(metal=True).items() if 'Spring' not in k}; bad = 0
kind = lambda k: ('slide' if 'Slide' in k else 'strip') + k[-5:] if V.group(k) == 'strip' else V.group(k)
def pairs(A, same=False, least=.4):
    k = list(A); bb = {q: np.array(A[q].bounding_box()) for q in k}; apart = lambda a, b: (bb[a][:3] > bb[b][3:]).any() or (bb[b][:3] > bb[a][3:]).any(); own = lambda a, b: 'Metal' in a or 'Metal' in b
    return {'%s x %s' % (a, b): round(v, 1) for i, a in enumerate(k) for b in k[i + 1:] if not apart(a, b) and ((same and not own(a, b)) or kind(a) != kind(b)) for v in [(A[a] ^ A[b]).volume()] if v > least}
# the springy finger that clicks into the round end of the side band: lifted out of the notch while the band turns
C2 = V.bands2(); x0, x1 = V.LINK['SIDE']; r = C2['root']; RND = V.RND; zone = V.Q.slab(C2['finger'].offset(.3, RND, 2, 16) - C2['foot'].offset(.2, RND, 2, 32), x0 - .5, x1 + .2); full = P['Side_Bracket_Left']; tip = full ^ zone; ways = [V.turn(tip, r, r, s * np.degrees(.75 / V.LINK['FINGER'][0])) for s in (1, -1)]; away = lambda m: np.hypot(*(tris(m)[0][:, 1:] - V.A2).T).min(); bent = (full - zone) + max(ways, key=away)
def at(*pose, P=P):
    A = {k: V.placed(k, m, *pose) for k, m in P.items()}
    if 0 < pose[0] < END and 'Side_Bracket_Left' in A: A['Side_Bracket_Left'], A['Side_Bracket_Right'] = bent, V.both(bent)
    return A
def report(t, h): global bad; bad += bool(h); print('%-60s %s' % (t, h or 'none'), flush=True)
if __name__ == '__main__':
    report('shut, parts overlapping:', pairs({k: m.translate([(-.05 if 'Right' in k else .05) if k.startswith('Ribbed_Trim') else 0, 0, 0]) for k, m in P.items()}, True))
    steps = [('tabs pulled', PULL)] + [('tabs pulled, strips out %4.1f' % a, (0, a, TR)) for a in (.5, 1, 1.5, 2, 3, 4, 6, 8, 10, 12, 13.5, FL)] + [('strips out, back tipped %4.1f' % a, (a, FL, 0)) for a in (.25, .5, 1, 1.5, 2, 3, 4, 5, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, END)]
    with ThreadPoolExecutor(3) as ex:
        for (t, p), h in zip(steps, ex.map(lambda s: pairs(at(*s[1])), steps)):
            if h: report(t, h)
    print(len(steps), 'positions checked, parts touching in', bad)
    left = {k: m for k, m in P.items() if k in ('Lock_Slide_Left', 'Lock_Cover_Left', 'Stud_Base_Left', 'Strip_Left', 'Lock_Body_Left', 'Metal_Stud_Left')}
    for a in (.1, .2, .3, .6, 1): h = pairs(at(0, a, 0, P=left), least=.1); print('tab NOT pulled, strip pushed out %.1f degrees: %s' % (a, 'held ' + str(h) if h else 'still free play'))
    for a in (.1, .2, .3, .5, 1): h = pairs(at(a, 0, 0, P=left), least=.1); print('strips shut, back pulled open %.1f degrees (%.1f mm at the bands): %s' % (a, np.hypot(*(V.joints(a, V.SG)[0] - V.B1)), 'held ' + str(h) if h else 'still free play'))
    H = {k: m for k, m in P.items() if k.endswith('_Left') and V.group(k) == 'strip' or k in ('Rear_Shell', 'Knee_Rear_Left')}
    for a in (FL + 1, FL + 2, FL + 3, FL + 5): h = pairs(at(0, a, 0, P=H), least=.3); print('past the end, strip out %.1f: %s' % (a, 'touches ' + str(h) if h else 'free'))
    N = {k: m for k, m in P.items() if k.startswith(('Side_B', 'Band', 'Crown', 'Back_B', 'Rear', 'Knee_R', 'Side_L'))}
    for a in (END + .5, END + 1, END + 2, END + 3): h = pairs(at(a, FL, 0, P=N), least=.1); print('past the end, tip %.1f: %s' % (a, 'touches ' + str(h) if h else 'free'))
    L = {k: m for k, m in P.items() if k.endswith('_Left') and V.group(k) == 'strip'}; F = V.add([m.simplify(.05) for k, m in P.items() if V.group(k) is None and not k.endswith('_Right')])
    print('strips must be out at least (back tipped by, degrees):', [(a, next((f for f in np.arange(0, 45, 3) if all((V.placed(k, m, a, f) ^ F).volume() < .3 for k, m in L.items())), None)) for a in (1, 3, 6, 10, 15, 20, 26, END)])
    print('PROBLEMS: %d' % bad); sys.exit(bool(bad))
