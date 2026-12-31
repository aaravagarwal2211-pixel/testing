"""Collects what the drawings need besides the shapes: how the parts move, and cuts through the helmets.   python3 data.py old | new
Writes cache/old_data.json, cache/old_extra.npz (servo, fan, Arduino) and cache/new_data.json.  The two run separately, because both projects have files with the same names."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); CACHE = os.path.join(HERE, 'cache')
unit = lambda q: np.asarray(q, float) / np.linalg.norm(q)


def loops(m, o, a, b, tidy=.02):
    """cut of the solid m by the plane through o with the paper directions a (right) and b (up): closed lines, in mm"""
    a, b = unit(a), unit(b); M = np.stack([a, b, np.cross(a, b)]); return [np.round(np.asarray(p), 2).tolist() for p in m.transform(np.column_stack([M, -M @ np.asarray(o, float)])).slice(0.0).simplify(tidy).to_polygons()]


def cuts(solids, planes):
    out = {}
    for name, (o, a, b) in planes.items(): out[name] = {k: q for k, m in solids.items() if (q := loops(m, o, a, b))}
    return out


PLANES = dict(middle=((.3, 0, 0), (0, 1, 0), (0, 0, 1)), eye=((0, 0, 30.0), (1, 0, 0), (0, 1, 0)))


def old():
    sys.path[:0] = [os.path.join(REPO, 'ronin_helmet_project', 'checks')]; sys.argv = ['hw.py', 'none']; import hw; from hw import R, Q, S, T2, A, Ap, Ps, P, man, arr; from lines import corner_normals; E = {}
    for k, m in (('Servo', hw.fix['servo']), ('Fan', hw.fan)):
        v, t = arr(m); n = corner_normals(v, t, 30); s = np.array([-1.0, 1, 1]); E[k + '_Left'] = (v, t, n); E[k + '_Right'] = (v * s, t[:, ::-1], n[:, ::-1] * s)
    for k in ('Nano with wires', 'fan switch'):
        v, t = arr(hw.fix[k].mirror([1, 0, 0])); E[k.replace(' ', '_').title()] = (v, t, corner_normals(v, t, 30))
    np.savez(os.path.join(CACHE, 'old_extra.npz'), **{f'{k}|{q}': a for k, w in E.items() for q, a in zip('vtn', w)}); poses = {}; way = lambda t, s: math.atan2(*((Ps + s) - (Ap + t))[::-1])
    for d in (0, 16.5, 33, 50, 67, 84, 101):
        a, C, D = R.pose(d); C0, B, D0 = (np.array(A[k]) for k in 'CBD'); q = Q.servo_angle(S, d); t0, s0, t1, s1 = Q.drive_tip(S, 0.), Q.arm_tip(S, 0.), Q.drive_tip(S, d), Q.arm_tip(S, q)
        M = dict(face=T2(a, C0, C - C0), serv=T2(math.radians(d), Ap), guid=T2(math.atan2(*(D - B)[::-1]) - math.atan2(*(D0 - B)[::-1]), B), arm=T2(S['SERVO_TURN'] * math.radians(q), Ps), rod=T2(way(t1, s1) - way(t0, s0), Ap + t0, t1 - t0))
        poses[str(d)] = dict(face=math.degrees(a), servo=q, C=C.tolist(), D=D.tolist(), rod_crank=(Ap + t1).tolist(), rod_arm=(Ps + s1).tolist(), M={k: np.vstack([np.asarray(m), [0, 0, 0, 1]]).tolist() for k, m in M.items()})
    solids = {k: man(v[0], v[1]) for k, v in P.items() if k not in ('Pin', 'Cable_Clip', 'Rail')}; solids.update({k + '_Right': m.mirror([1, 0, 0]) for k, m in list(solids.items()) if k in ('Link_Servo', 'Glasses_Guide', 'Crank_Cap', 'Push_Rod')}); solids.update({'Servo': hw.fix['servo'], 'Servo_Right': hw.fix['servo'].mirror([1, 0, 0]), 'Fan': hw.fan, 'Fan_Right': hw.fan.mirror([1, 0, 0])}); xs = float(np.mean([hw.xb, hw.xb + 38]))
    json.dump(dict(poses=poses, pivots={k: list(map(float, v)) for k, v in A.items()}, servo=Ps.tolist(), servo_x=float(hw.xb), cuts=cuts(solids, dict(PLANES, servo=((xs, 0, 0), (0, 1, 0), (0, 0, 1)), across=((0, 45.0, 0), (1, 0, 0), (0, 0, 1))))), open(os.path.join(CACHE, 'old_data.json'), 'w')); print('old: servo plane x %.1f' % xs, {k: round(p['face'], 1) for k, p in poses.items()}, {k: round(p['servo'], 1) for k, p in poses.items()})


def new():
    sys.path[:0] = [os.path.join(REPO, 'ronin_split_back', 'checks')]; import scene as X; V = X.V; P = X.load(True, True); names = list(P); poses = {}
    for n, p in dict(shut=(0, 0, 0), pull=(0, 0, X.TR), out=(0, X.FL, 0), mid=(12, X.FL, 0), high=(22, X.FL, 0), up=(X.END, X.FL, 0)).items(): poses[n] = {k: X.matrix(k, *p).tolist() for k in names if V.group(k)}
    near = lambda pose, keep: {k: V.placed(k, m, *pose) for k, m in P.items() if k.startswith(keep) and not k.endswith('_Right')}; C = cuts(P, PLANES); S = {}
    LOCK = ('Strip', 'Lock', 'Button', 'Stud', 'Tray', 'Side_L', 'Jaw', 'Metal_Stud_L', 'Metal_Lock_Spring', 'Soft_Strip_Trim', 'Soft_Seal_Tray'); HINGE = ('Strip', 'Rear_Shell', 'Knee', 'Tray', 'Metal_Knee_Rear_Axle', 'Soft_Seal_Tray', 'Side_L'); o = V.HA + V.KA * 3.0
    for n, pose in (('lock_shut', (0, 0, 0)), ('lock_pull', (0, 0, X.TR)), ('lock_out', (0, 4.2, 0))): S.update(cuts(near(pose, LOCK), {n: (V.LO, V.LV, V.LW)}))
    for n, pose in (('hinge_shut', (0, 0, 0)), ('hinge_out', (0, X.FL, 0))): S.update(cuts(near(pose, HINGE), {n: (o, V.KS, V.KN)}))
    q = V.along(np.array([48.0, -52.0, 120.0]), [0, 0, 1], 0, -40, 90); g = V.slope(q); t = V.unit(np.array([0, -1.0, 0]) - g * (g @ [0, -1.0, 0])); S.update(cuts(near((0, 0, 0), ('Crown_L', 'Rear_Shell', 'Soft_Seal_Crown', 'Side_L', 'Soft_Rear_Pad')), {'seam': (q, t, g)}))
    json.dump(dict(poses=poses, link={k: v for k, v in V.LINK.items() if isinstance(v, (int, float, tuple, list))}, number={k: V.number(k) for k in names if not k.startswith(('Metal', 'Soft'))}, group={k: V.group(k) for k in names}, motion={str(d): {k: [np.asarray(e, float).tolist() for e in v] for k, v in V.motion(float(d)).items()} for d in (0, 3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 33)}, LO=V.LO.tolist(), LV=V.LV.tolist(), LW=V.LW.tolist(), HA=np.asarray(V.HA).tolist(), KS=np.asarray(V.KS).tolist(), KN=np.asarray(V.KN).tolist(), KA=np.asarray(V.KA).tolist(), LN=float(V.LN), cuts=C, details=S), open(os.path.join(CACHE, 'new_data.json'), 'w')); print('new:', len(names), 'parts,', {k: len(v) for k, v in S.items()})


if __name__ == '__main__': os.makedirs(CACHE, exist_ok=True); dict(old=old, new=new)[sys.argv[1]]()
