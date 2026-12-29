"""Both locks are jammed: the four outside screws of the back piece beside the hinges (two each side) are undone; the back piece then lifts off its hinges on the middle bands alone.
Overlap in mm3 on the way.  Needs the back piece to be screwed, NOT glued, to Knee_Rear."""
from look import *
P = {k: m.simplify(.03) for k, m in load().items()}; off = {k: m for k, m in P.items() if k.startswith(('Rear_Shell', 'Back_Bracket', 'Vent', 'Nape'))}; near = W.box((-140, 140), (-170, 45), (-90, 260)); stay = {k: m ^ near for k, m in P.items() if k not in off and not k.startswith('Band')}; print('comes off:', list(off)); v = V.B1 - V.A1; bad = 0
for a in (.5, 1, 2, 4, 7, 11, 16, 25, 40, 60, 80):
    t = -np.radians(a); b = V.A1 + np.array([np.cos(t) * v[0] - np.sin(t) * v[1], np.sin(t) * v[0] + np.cos(t) * v[1]])
    for tip in (0, min(a / 3, 25)): h = {k + ' x ' + j: round(q, 1) for k, m in off.items() for j, n in stay.items() for q in [(V.turn(m, V.B1, b, tip) ^ n).volume()] if q > .5}; print('bands turned %4.1f, back piece tipped %4.1f, moved %5.1f mm: %s' % (a, tip, np.hypot(*(b - V.B1)), h or 'free'), flush=True)
