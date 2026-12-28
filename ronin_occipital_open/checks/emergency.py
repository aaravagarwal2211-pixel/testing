"""Both locks are jammed: the four outside screws of the rear shell (two each side) are undone and the shell is pulled off, brackets, arms and strips stay.  Overlap in mm3 for each way of pulling.
Needs the rear shell to be screwed, NOT glued, to Knee_Rear."""
from look import *
P = load(); near = W.box((-140, 140), (-160, 45), (-80, 230)); shell = [k for k in P if k.startswith(('Door', 'Nape'))]; print('comes off:', shell); stay = {k: m ^ near for k, m in P.items() if k not in shell}
for n, d in (('straight back', (0, -1, 0)), ('back and a little up', (0, -.97, .26)), ('back and a little down', (0, -.97, -.26))):
    for s in (.5, 1, 2, 4, 8, 15, 30, 60):
        h = {k + ' x ' + j: round(v, 1) for k in shell for j, m in stay.items() for v in [(P[k].translate([q * s for q in d]) ^ m).volume()] if v > .5}; print('%-24s %4.1f mm: %s' % (n, s, h or 'free'))
