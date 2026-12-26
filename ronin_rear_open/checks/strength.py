"""Hand calculation of the new parts under a costume-size load.  Not a safety test: printed PLA varies, and nothing here says the helmet protects anybody."""
from look import *
d = W.DOOR; P = load(); pull = 100.0; print('Load: somebody pulls the closed helmet with %.0f N (about 10 kg) against the shelf at the back.  PLA is taken as 25 MPa in the layers, 12 MPa across them.' % pull)
arm = d['AXIS_Z'] + 25; lat = d['AXIS_Z'] - d['LATCH_Z']; one = pull * arm / lat / 2; w0, w1 = d['WINDOW']; rows = [('each catch carries (N)', one, None)]
rows += [('tongue beside its window, pull', one / ((d['TONGUE_H'] - d['WINDOW_H']) * d['TONGUE_T']), 25), ('tooth, pressure on its face', one / (d['TOOTH_H'] * (d['TONGUE_T'] - 0.3)), 25), ('tooth, shear', one / (d['TOOTH_H'] * 6.0), 12), ('lever, bending beside the tooth', one * 4.3 / (d['LEVER_H'] * d['LEVER_T'] ** 2 / 6), 25)]
rows += [('frame glue on the side wall, 300 mm2', one / 300, 3)]
hinge = pull * (arm - lat) / lat; rows += [('hinge carries (N)', hinge, None), ('hinge middle knuckle round the bolt', hinge / (2 * (d['KNUCKLE_R'] - d['BOLT_R']) * 2 * d['KNUCKLE_W']), 25), ('hinge leaf glue, 700 mm2', hinge / 700, 3)]
xe = 84.0; b, t = d['CHIN_F'][1] - d['CHIN_F'][0], d['CHIN_T']; rows += [('chin cradle, bending in the middle', pull * 2 * xe / 8 / (b * t * t / 6), 25), ('chin cradle sags (mm)', pull * (2 * xe) ** 3 / (110 * 3000 * b * t ** 3 / 12), None)]
for n, v, lim in rows: print('%-42s %7.2f %s' % (n, v, '' if lim is None else 'MPa, limit %d: %.1f times spare' % (lim, lim / v)))
D = [m for k, m in P.items() if swings(k)]; V = sum(m.volume() for m in D); 
def cg(m): v, t = tris(m); a = v[t]; w = np.einsum('ij,ij->i', a[:, 0], np.cross(a[:, 1], a[:, 2])) / 6; return (a.sum(1) / 4 * w[:, None]).sum(0) / w.sum()
c = sum(m.volume() * cg(m) for m in D) / V; r = c[1:] - W.AX; g = V * 1.24e-6 * 9.81; print('door: about %.0f g printed solid; weight arm shut %.0f mm' % (V * 1.24e-3, r[0]))
for a in (0, 45, 90, 115): q = np.radians(-a); print('  open %3d degrees: its weight turns it %s with %.2f Nm' % (a, 'shut' if (x := r[0] * np.cos(q) - r[1] * np.sin(q)) < 0 else 'open', abs(x) * g / 1000))
