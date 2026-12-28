"""Does it open and shut freely?  Every part against every other: shut, tabs pulled, strips swinging out, back piece going up; what holds when shut; gaps."""
from look import *
from concurrent.futures import ThreadPoolExecutor
P = {k: m.simplify(.02) for k, m in load().items()}; END, FL, TR = V.ARM['OPEN'], V.KNEE['FLARE'], V.LOCK['TRAVEL']; bad = 0
kind = lambda k: ('slide' if 'Slide' in k else 'strip') + k[-5:] if V.group(k) == 'strip' else V.group(k)
def pairs(A, same=False, least=.4):
    k = list(A); return {'%s x %s' % (a, b): round(v, 1) for i, a in enumerate(k) for b in k[i + 1:] if same or kind(a) != kind(b) for v in [(A[a] ^ A[b]).volume()] if v > least}
nose = V.W.add([V.rod(V.NOSE + V.FU * q, 1.75, 80, 95) for q in (0, .4)])          # the finger is meant to be pushed out here
for k, q in (('Arm_Base_Left', nose), ('Arm_Base_Right', V.both(nose))): P[k] = P[k] - q
def at(*pose, P=P): return {k: V.placed(k, m, *pose) for k, m in P.items()}
def report(t, h): global bad; bad += bool(h); print('%-60s %s' % (t, h or 'none'), flush=True)
if __name__ == '__main__':
    report('shut, parts overlapping:', pairs({k: m.translate([(-.05 if 'Right' in k else .05) if k.startswith('Rail') else 0, 0, 0]) for k, m in P.items()}, True))
    steps = [('tabs pulled', (0, 0, TR))] + [('tabs pulled, strips out %4.1f' % a, (0, a, TR)) for a in (1, 2, 4, 6, 9, 12, 16, FL)] + [('strips out, back tipped %4.1f' % a, (a, FL, 0)) for a in (.25, .5, 1, 1.5, 2, 3, 4, 5, 6, 8, 10, 13, 16, 19, 22, 25, 28, 30, END)]
    with ThreadPoolExecutor(4) as ex:
        for (t, p), h in zip(steps, ex.map(lambda s: pairs(at(*s[1])), steps)):
            if h: report(t, h)
    print(len(steps), 'positions checked')
    left = {k: m for k, m in P.items() if k in ('Lock_Slide_Left', 'Lock_Cover_Left', 'Stud_Arm_Left', 'Strip_Left', 'Lock_Body_Left')}
    for a in (.3, .6, 1, 2): h = pairs(at(0, a, 0, P=left), least=.1); print('tab NOT pulled, strip pushed out %.1f degrees: %s' % (a, 'held ' + str(h) if h else 'still free play'))
    for a in (.1, .2, .3, .5, 1): h = pairs(at(a, 0, 0, P=left), least=.1); print('strips shut, back pulled open %.1f degrees (%.1f mm at the arms): %s' % (a, np.hypot(*(V.joints(a, V.SG)[0] - V.B1)), 'held ' + str(h) if h else 'still free play'))
    N = {k: m for k, m in P.items() if k.endswith('_Left') and k.startswith(('Arm', 'Knee', 'Side', 'Crown', 'Strip', 'Lock', 'Stud')) or k in ('Door_Back', 'Door_Top')}
    for a in (END + .7, END + 1.5, END + 2.5, END + 4): h = pairs(at(a, FL, 0, P=N), least=.1); print('past the end, tip %.1f: %s' % (a, 'touches ' + str(h) if h else 'free'))
    G = {}; ps = [(a, FL, 0) for a in (0, 3, 8, 16, 24, END)]; near = V.W.box((60, 140), (-140, 40), (-80, 230))
    for i, j in (('Arm_Upper_Left', 'Arm_Lower_Left'), ('Arm_Upper_Left', 'Arm_Base_Left'), ('Arm_Lower_Left', 'Arm_Base_Left'), ('Arm_Upper_Left', 'Knee_Rear_Left'), ('Arm_Lower_Left', 'Knee_Rear_Left'), ('Arm_Upper_Left', 'Side_Left'), ('Arm_Lower_Left', 'Side_Left'), ('Arm_Lower_Left', 'Strip_Left'), ('Door_Back', 'Side_Left'), ('Strip_Left', 'Side_Left')):
        G[i, j] = min(float(V.placed(i, P[i] ^ near, *p).min_gap(V.placed(j, P[j], *p), 4)) for p in ps if not ('Side' in j and 'Arm' not in i and p[0] == 0)); print('smallest gap on the way %-16s %-16s %.2f mm' % (i, j, G[i, j]))
    # least swing of the strips that lets the back piece pass
    L = {k: m for k, m in P.items() if k.endswith('_Left') and V.group(k) == 'strip'}; F = V.add([m.simplify(.05) for k, m in P.items() if V.group(k) is None and not k.endswith('_Right')])
    out = []
    for a in (1, 3, 6, 10, 15, 20, 26, END): out.append((a, next((f for f in np.arange(0, 45, 3) if all((V.placed(k, m, a, f) ^ F).volume() < .3 for k, m in L.items())), None)))
    print('strips must be out at least (tip, degrees):', out)
    print('PROBLEMS: %d' % bad); sys.exit(bool(bad))
