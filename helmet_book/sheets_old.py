"""The old helmet: the face opens with two servos."""
from page import *
B, OD, SUMS = data('boxes'), data('old_data'), data('sums'); PART = 'Old helmet'
# number, name, start of the file name, pieces, size, grams each (with supports), minutes each, supports each, group
OLD = [(1, 'Jaw with the lower face', 'Jaw', 1, '241 x 171 x 170', 217, 353, 1.4, 'face'), (2, 'Brow', 'Brow', 1, '233 x 78 x 46', 34, 79, 1.6, 'face'), (3, 'Side, left and right', 'Side', 2, '127 x 184 x 205', 139, 295, 7.8, 'shell'), (4, 'Crown, left and right', 'Crown', 2, '203 x 44 x 108', 73, 143, 0, 'shell'), (5, 'Rear', 'Rear', 1, '227 x 85 x 144', 148, 237, 7.8, 'shell'), (6, 'Nape', 'Nape', 1, '216 x 78 x 49', 43, 101, 0, 'shell'),
       (7, 'Front mount, two halves', 'Mount', 2, '60 x 90 x 61', 17, 58, 1.0, 'looks'), (8, 'Side pod', 'Pod', 2, '19 x 63 x 52', 11, 39, .2, 'looks'), (9, 'Small tab under the pod', 'Tab', 2, '12 x 19 x 21', 1.3, 10, 0, 'looks'), (10, 'Servo frame', 'Servo_Frame', 2, '72 x 60 x 34', 16, 41, .6, 'drive'), (11, 'Servo plate', 'Servo_Plate', 2, '68 x 60 x 8', 5.1, 15, 0, 'drive'), (12, 'Servo arm', 'Servo_Arm', 2, '26 x 28 x 3', 1.3, 4, 0, 'drive'), (13, 'Push rod', 'Push_Rod', 2, '15 x 62 x 7', 1.9, 6, 0, 'drive'), (14, 'Crank', 'Crank_R', 2, '28 x 29 x 6', 2.3, 7, 0, 'drive'), (15, 'Crank cap', 'Crank_Cap', 2, '25 x 25 x 1', .3, 1, 0, 'drive'), (16, 'Driven link', 'Link_Servo', 2, '53 x 76 x 6', 3.6, 12, .9, 'drive'), (17, 'Guide link', 'Link_Guide', 2, '45 x 57 x 3', 1.8, 5, 0, 'drive'),
       (18, 'Electronics tray', 'Electronics', 1, '37 x 48 x 10', 5.9, 16, 0, 'inside'), (19, 'Fan seat', 'Fan_Seat', 2, '37 x 37 x 10', 4.4, 11, 0, 'inside'), (20, 'Glasses guide', 'Glasses', 2, '24 x 21 x 15', 3.2, 12, 0, 'inside'), (21, 'Strap anchor', 'Strap', 2, '16 x 25 x 30', 4.6, 22, 0, 'inside'), (22, 'Cable clip', '-', 10, '11 x 9 x 8', .5, 5, 0, 'inside'), (23, 'Pin that lines up a seam', '-', 34, '4 x 9 x 3', .178, 1.6, .1, 'inside')]
MORE = [('Pocket box', 1, '103 x 83 x 27', 47, 91), ('Lid of the pocket box', 1, '103 x 83 x 4', 17, 40), ('Joint test, print it first', 1, '77 x 20 x 30', 4.3, 21), ('Wide glasses guide, for 59 to 60 cm heads', 2, '21 x 21 x 15', 2.9, 12)]
PM = 1000 / SUMS['metres_per_kg']          # grams per metre of filament
hm = lambda m: f'{int(m) // 60} h {int(m) % 60:02d}' if m >= 60 else f'{m:.0f} min'
g_ = lambda v: f'{v:.1f}' if v < 9.95 else f'{v:.0f}'
SHELL_CUT, FACE_CUT, INNER_CUT = '#26323f', '#c9301e', '#5f7f8c'


@sheet('Old helmet: front and side', '1 : 2.5', PART)
def old_front():
    z0, s = 119.0, .4; a, b = Fig('old_front', s, pin=((0, 0, 0), (78, z0))), Fig('old_side', s, pin=((0, 0, 0), (199.5, z0))); o = a.img() + b.img(); A = lambda x, z: a.at((x, 0, z)); S = lambda F, z: b.at((0, F, z))
    o += axis(78, 43.5, 78, 176.5) + axis(20, z0, 280, z0) + cross(*S(0, 0), 1.8)
    # sizes on the front
    o += dim(A(126.8, -135.2), A(-126.8, -135.2), '253.6', 6.5) + dim(A(126.8, -135.2), A(126.8, 180.4), '315.6', -7.5); y = A(0, 25.3)[1]
    o += dim((A(80, 0)[0], y), (A(20.5, 0)[0], y), '59.5') + dim((A(20.5, 0)[0], y), (A(-20.5, 0)[0], y), '41') + dim(A(-50, 6.8), A(-50, 43.8), '37')
    # sizes on the side
    o += dim(S(-120.7, -135.2), S(0, -135.2), '120.7', 6.5) + dim(S(0, -135.2), S(178.9, -135.2), '178.9', 6.5) + dim(S(-120.7, -135.2), S(178.9, -135.2), '299.6', 13.5) + dim(S(178.9, 180.4), S(178.9, 0), '180.4', -6.5) + dim(S(178.9, 0), S(178.9, -135.2), '135.2', -6.5)
    for F, z, n in ((8, 157, 'Crown'), (-8, 100, 'Side'), (-82, 62, 'Rear'), (-78, -26, 'Nape'), (103, 48, 'Brow'), (118, -62, 'Jaw'), (47, 63, 'Pod')): o += on(*S(F, z), n)
    o += note(132.5, 52, 'Front mount,', A(-38, 135), size=2.9) + text(132.5, 55.8, 'looks only', 2.9) + note(170, 46, 'Fan vent', S(-1, 170), a='end', size=2.9) + text(131.5, z0 - 1.4, 'Ear canal height', 2.8, NOTE)
    o += caption(78, 191.3, 'Front', a='middle') + caption(199.5, 191.3, 'Right side')
    return o, head('Old helmet: 254 mm wide, 300 mm long, 316 mm tall', 'The brow and the jaw are glued into one face, and that face opens. A gap of 1.6 mm runs all round it. The shell is 2.65 mm thick everywhere.', 236)


@sheet('Old helmet: back and top', '1 : 2.5', PART)
def old_back():
    z0, s = 119.0, .4; a, b = Fig('old_back', s, pin=((0, 0, 0), (78, z0))), Fig('old_top', s, pin=((0, 0, 0), (205, 122))); o = a.img() + b.img(); A = lambda x, z: a.at((x, 0, z)); T = lambda x, F: b.at((x, F, 0))
    o += axis(78, 43.5, 78, 176.5) + axis(20, z0, 134, z0) + axis(205, 47, 205, 174.5) + axis(149, 122, 264, 122) + cross(*T(0, 0), 1.8)
    o += dim(A(-108, 136), A(-108, 0), '136', 14) + dim(A(-108, 0), A(-108, -8.3), '8.3', 14) + dim(A(-113.5, 60), A(113.5, 60), '227', 0) + dim(A(-55.4, -124), A(55.4, -124), '110.8', 11.5)
    o += dim(T(-40, -14), T(40, -14), '80', -10) + dim(T(126.8, 178.9), T(126.8, 0), '178.9', -8) + dim(T(126.8, 0), T(126.8, -120.7), '120.7', -8)
    o += on(*A(0, 158), 'Crown') + on(*A(52, 96), 'Rear') + on(*A(0, -31), 'Nape') + on(*T(-60, 60), 'Crown') + on(*T(0, -72), 'Rear') + on(*T(-78, 125), 'Jaw')
    px, py = A(-104.5, 48); o += note(41, 99, 'Button hole', (px + .6, py), size=2.9, small='12.2 mm') + note(173, 166, 'Two 30 mm fans', T(-40, -14), a='end', size=2.9, small='blow air out here')
    o += caption(78, 191.3, 'Back') + caption(205, 191.3, 'Top, face upwards')
    return o, head('The back is one smooth shape, glued from eight parts', 'Two crowns, two sides, rear, nape and the two halves of the front mount stay fixed. The seams lie 136 mm above and 8.3 mm below the ear canals, and 36 mm behind them.', 236)


@sheet('Old helmet: how it opens', '1 : 4.5', PART)
def old_opening():
    s, y0 = 1 / 4.5, 87.0; X = (40.8, 121.5, 211.1); L = [Fig('old_step%d' % (i + 1), s, pin=((0, 0, 0), (x, y0))) for i, x in enumerate(X)]; o = ''.join(f.img() for f in L); P_ = OD['poses']; C = [np.array(P_[k]['C']) for k in ('0', '33', '101')]
    for f, c in zip(L, C): o += cross(*f.at((0, 0, 0)), 1.2)
    m = L[1].at((0, 128, -58)); o += arrow(m[0] - 8.6, m[1] - 2.4, m[0] + 8.6, m[1] + 2.4) + text(L[1].x + 2, 111, '38.8 mm forward,\n11 mm down', 2.9, MOVE, 'start', 500)
    q = L[2].at((0, 205, 128)); arc = smooth_arc(q[0], q[1] + 8, 13, 5, 92); o += poly(arc[:-2], MOVE, .55) + tip(*arc[-1], -1, -.05, MOVE, 3.2, 1.05) + text(q[0] - 1, q[1] + 8, '65°', 3.6, MOVE, 'middle', 600)
    for f, n, t in zip(L, ('1  Shut', '2  Pushed out', '3  Open'), ('The servos stand at 0 degrees.', 'At 44 degrees the face is clear of the forehead.', 'At 125 degrees the eyes and mouth are free.')): o += text(f.x if n[0] != '2' else f.x + 0, 123.6, n, 3.7, DEEP, b=600) + text(f.x, 128.2, t, 2.9, GREY)
    # face angle against servo angle
    from scipy.interpolate import PchipInterpolator
    V = sorted((p['servo'], p['face']) for p in P_.values()); f = PchipInterpolator(*zip(*V)); gx, gy, gw, gh = 26.0, 184.0, 96.0, 38.0; U = lambda a, b: (gx + a / 130 * gw, gy - b / 70 * gh)
    for v in (0, 20, 40, 60): o += line(*U(0, v), *U(130, v), HAIR, .15) + text(gx - 1.6, U(0, v)[1] + 1, '%d°' % v, 2.7, GREY, 'end')
    for v in (0, 44, 83, 125): o += text(U(v, 0)[0], gy + 3.7, '%d°' % v, 2.7, GREY, 'middle')
    o += poly([U(a, float(f(a))) for a in np.linspace(0, 125, 90)], MOVE, .7)
    for a, t, dx, dy, an in ((0, 'shut', 1.5, -2.2, 'start'), (43.8, 'pushed out', -1, -2.6, 'middle'), (125, 'open', -2.4, .4, 'end')): p = U(a, float(f(a))); o += dot(*p, .95, MOVE, '#fff') + text(p[0] + dx, p[1] + dy, t, 2.8, INK, an)
    o += text(gx - 6, gy - gh - 5.2, 'Angle of the face', 2.9, DEEP, b=600) + text(gx + gw, gy + 7.6, 'Angle of the servos', 2.9, DEEP, 'end', 600)
    txt = '''<h2>One button does everything</h2><ul><li>Short press: open or close. A press while it moves turns it round.</li><li>Hold 0.8 seconds: fans on or off.</li><li>Hold 3 seconds: next opening style. There are four: two steps, slow and heavy, mechanical notches, one quick sweep.</li><li>After 5 minutes open, the face closes by itself so that the servos do not overheat the plastic.</li></ul>'''
    why = '''<h2>Why it pushes first</h2><p>The brow sits under the edge of the forehead. If the face only turned, it would hit that edge. So two links carry it 39 mm forward first, and only then swing it up.</p><p>The servo turns 125 degrees for the whole way. Some MG995 turn less, so test yours before printing the drive.</p>'''
    return o, head('The face pushes forward 39 mm, then swings up 65 degrees', 'Seen from the right side. The red part moves, everything else stays on the head.', 236) + block(134, 137, 77, txt) + block(219, 137, 64, why)


@sheet('Old helmet: the drive', '1 : 1', PART)
def old_drive():
    f = Fig('old_drive', 1.0, pin=((0, 45, 72), (76, 114)), window=(-14, 112, -3, 147)); o = f.img() + rect(f.x, f.y, f.w, f.h, 'none', HAIR, .25); p = {k: f.at((0, *v)) for k, v in OD['pivots'].items()}; q = OD['poses']['0']; S = f.at((0, *OD['servo'])); rc, ra = f.at((0, *q['rod_crank'])), f.at((0, *q['rod_arm'])); A, B_, C, D = (p[k] for k in 'ABCD')
    d = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1]); L = dict(AC=d(A, C), BD=d(B_, D), AB=d(A, B_), CD=d(C, D), arm=d(S, ra), rod=d(rc, ra), crank=d(A, rc))
    for a, b in ((A, B_), (C, D)): o += line(*a, *b, NOTE, .2, '2 1')
    o += dim(C, A, '%.1f' % L['AC'], -13) + dim(D, B_, '%.1f' % L['BD'], 12) + dim(C, D, '%.1f' % L['CD'], 9) + dim(A, B_, '%.1f' % L['AB']) + dim(rc, ra, '%.1f' % L['rod'], -13)
    for k, v in p.items(): o += dot(*v, .9, '#fff', NOTE) + text(v[0] + dict(A=-5.6, B=4.4, C=-4.4, D=4.0)[k], v[1] + dict(A=4.6, B=-2.6, C=4.4, D=4.6)[k], k, 4.2, NOTE, 'middle', 600, True)
    o += dot(*S, .9, '#fff', NOTE) + note(f.r + 4, 62, 'Servo axis', S, size=3) + note(f.r + 4, 47, 'Servo in its plate and frame', f.at((0, 78, 108)), size=3) + note(f.r + 4, 76, 'Push rod', f.at((0, 48, 92)), size=3) + note(f.r + 4, 97, 'Crank, screwed to the driven link', f.at((0, 58, 68)), size=3) + note(f.r + 4, 130, 'Guide link', f.at((0, 58, 34)), size=3) + note(f.r + 4, 146, 'Driven link', f.at((0, 26, 22)), size=3) + note(f.r + 4, 162, 'C and D: the two screws in the face', (D[0] + 1.6, D[1] + .8), size=3)
    rows = [('A to C, driven link', '%.1f' % L['AC']), ('B to D, guide link', '%.1f' % L['BD']), ('A to B, on the helmet', '%.1f' % L['AB']), ('C to D, on the face', '%.1f' % L['CD']), ('Push rod, screw to screw', '%.1f' % L['rod']), ('Servo arm, axis to screw', '%.1f' % L['arm']), ('Crank, axis to screw', '%.1f' % L['crank'])]; ang = [(f'{float(k):.0f}°', '%.0f°' % v['servo'], '%.0f°' % (v['face'] + 0)) for k, v in OD['poses'].items() if k != '16.5']
    svgx = 205; return o, head('One servo on each side turns two links. This is the drive at full size', 'Right side, seen from outside. A and B are fixed on the helmet, C and D are the two screws in the face.', 236) + block(svgx, 40, 78, '<h2>Lengths, mm</h2>') + table(svgx, 46.5, 78, ('From, to', 'mm'), rows, (58, 20), (1,)) + block(svgx, 96.5, 78, '<h2>Angles on the way up</h2>') + table(svgx, 103, 78, ('Crank', 'Servo', 'Face'), ang, (26, 26, 26), (0, 1, 2)) + block(svgx, 145, 78, '<h2>Forces</h2><p>The servos need 0.45 kgf cm with the face shut and at most 2.2 kgf cm on the way up. An MG995 gives about 10, so there is plenty left.</p><p>If the face jams, a stalled servo pushes with 16 to 25 N and loads crank and arm close to what PLA can take. Those two parts are better in PETG.</p>')


def head_line(at, where, helmet='old'):
    """outline of a 56 cm head where the helmet is cut; at = the figure's flat()"""
    p = os.path.join(CACHE, 'head_cuts.json')
    if not os.path.exists(p):
        from lines import mesh_cut; from models import wearer; json.dump({h: dict(middle=mesh_cut(v, t, np.array([.3, 0, 0]), (0, 1, 0), (0, 0, 1)), eye=mesh_cut(v, t, np.array([0, 0, 30.0]), (1, 0, 0), (0, 1, 0))) for h in ('old', 'new') for v, t, _ in [wearer(h)['Head']]}, open(p, 'w'))
    from shapely.geometry import LineString, box; q = LineString(max(json.load(open(p))[helmet][where], key=len)); q = q if where == 'eye' else q.intersection(box(-200, -112, 200, 200)); from shapely.ops import linemerge; q = linemerge(q) if q.geom_type.startswith('Multi') else q; q = max(q.geoms, key=lambda e: e.length) if hasattr(q, 'geoms') else q; return [at(a, b) for a, b in q.coords]


@sheet('Old helmet: what is inside', '1 : 3.5', PART)
def old_inside():
    s, y0 = 1 / 3.5, 96.0; a, b, c = Fig('old_xray_side', s, pin=((0, 0, 0), (76, y0))), Fig('old_xray_back', s, pin=((0, 0, 0), (165, y0))), Fig('old_xray_top', s, pin=((0, 0, 0), (246, 93))); o = a.img() + b.img() + c.img(); S, K, T = (lambda x, F, z: a.at((x, F, z))), (lambda x, F, z: b.at((x, F, z))), (lambda x, F, z: c.at((x, F, z)))
    o += balloon(103, 48, 'A', S(-90, 62, 118)) + balloon(22, 58, 'B', S(-85, 85, 100)) + balloon(90, 63, 'C', S(-98, 49, 92)) + balloon(29, 88, 'D', S(-108, 37, 40)) + balloon(22, 71, 'D', S(-108, 74, 52)) + balloon(83, 38.6, 'E', S(-40, -14, 158)) + balloon(27, 108, 'F', S(-100, 74, 20)) + balloon(92, 106, 'G', S(-109, -10, -38)) + balloon(98, 76, 'H', S(-97, 33, 42)) + balloon(103, 91, 'I', S(-108, -58, 48))
    o += balloon(165, 72, 'A', K(-65, 60, 118)) + line(165, 72, *K(65, 60, 118), NOTE, .18) + dot(*K(65, 60, 118), .5) + balloon(165, 72, 'A') + balloon(165, 100, 'F', K(-98, 60, 14)) + balloon(246, 76, 'E', T(-40, -14, 160)) + line(246, 76, *T(40, -14, 160), NOTE, .18) + dot(*T(40, -14, 160), .5) + balloon(246, 76, 'E') + balloon(246, 60, 'A', T(66, 60, 118)) + line(246, 60, *T(-66, 60, 118), NOTE, .18) + dot(*T(-66, 60, 118), .5) + balloon(246, 60, 'A')
    o += caption(76, 142.6, 'Left side') + caption(165, 142.6, 'Back') + caption(246, 142.6, 'Top, face upwards')
    def row(x, y, k, t, sub): return balloon(x + 2.7, y, k) + text(x + 7.6, y - .3, t, 3.3, INK, b=600) + text(x + 7.6, y + 3.8, sub, 2.9, GREY)
    R = [('A', 'Two servos MG995', '55 g each, 6 mm from a 56 cm head'), ('B', 'Servo plate and frame', 'the plate comes out with 4 screws'), ('C', 'Push rod, servo arm, crank', 'see the drive at full size'), ('D', 'Driven link and guide link', '3 mm thick, outside the wall'), ('E', 'Two fans, 30 x 30 x 10 mm', '5 V, blow warm air out at the top'), ('F', 'Arduino Nano and fan switch', 'on a tray in front of the left ear'), ('G', 'Strap anchors', 'for a 20 mm chin strap'), ('H', 'Glasses guides', 'keep the XREAL arms in place'), ('I', 'Push button, 12 mm', 'behind the left ear')]
    for i, r in enumerate(R): o += row((14, 104, 194)[i // 3], 156.5 + (i % 3) * 12.4, *r)
    return o, head('Everything that works is hidden inside the shell', 'The shell is drawn as a thin outline here. The battery, fuse, switch and regulator are not in the helmet but in a box for the pocket.', 236)


@sheet('Old helmet: cut open', '1 : 2.8', PART)
def old_cut():
    s = 1 / 2.8; a, b = Fig('old_half', s, pin=((0, 0, 0), (74, 108))), Fig('old_eye', s, pin=((0, 0, 0), (212, 113))); face = ('Jaw', 'Brow'); o = a.img() + b.img()
    for k, L in OD['cuts']['middle'].items(): o += cut_path(L, a.flat, FACE_CUT if k in face else SHELL_CUT, '#fff', .12)
    for k, L in OD['cuts']['eye'].items(): o += cut_path(L, b.flat, FACE_CUT if k in face else '#e08a2c' if k.startswith('Link') else INNER_CUT if k.startswith(('Pod', 'Elec')) else SHELL_CUT, '#fff', .1)
    o += poly(head_line(a.flat, 'middle'), GREY, .35, dash='1.6 1') + poly(head_line(b.flat, 'eye'), GREY, .35, dash='1.6 1', close=True); S = lambda F, z: a.flat(F, z); T = lambda x, F: b.flat(x, F)
    o += on(*S(-22, 60), 'Head, 56 cm', 2.9, GREY) + on(*T(0, 5), 'Head, 56 cm', 2.9, GREY)
    o += note(123, 47, 'Front mount', S(119, 150), size=2.9) + note(134, 62, 'Servo in its frame', S(80, 116), size=2.9) + note(134, 73, 'Crank and push rod', S(54, 78), size=2.9) + note(134, 85, 'XREAL One', S(114.5, 42), size=2.9) + note(26, 53, 'Fan', S(-22, 158), a='end', size=2.9) + note(26, 118, 'Arm of the', S(-34, 14), a='end', size=2.9) + text(26, 121.7, 'glasses', 2.9, INK, 'end') + note(33, 145, 'Strap anchor', S(-20, -42), a='end', size=2.9) + note(63, 156, 'Arduino on its tray', S(70, 18), a='end', size=2.9)
    o += caption(74, 167, 'Cut down the middle') + caption(212, 167, 'Cut at eye height, seen from above')
    o += note(267, 66, 'Lens', T(38, 114), size=2.9) + note(267, 100, 'Links', T(108, 38), size=2.9) + note(267, 78, 'Side pod', T(121, 62), size=2.9) + note(173, 58, 'Tray', T(-99, 66), a='end', size=2.9)
    V = lambda k: f"{data('room')['old'][k]['56']['middle']:.0f}"; A_ = f'<h2>Room for foam</h2><p>With a 56 cm head: {V("Forehead")} mm at the forehead, {V("Top, rear")} to {V("Top, front")} mm on top, {V("Sides")} mm at the sides. At the back and nape only {V("Nape")} to {V("Back")} mm, and 12 mm right in the middle.</p>'; B__ = '<h2>The tight spot</h2><p>The servos sit at the temples: 6 mm from a 56 cm head, 3 mm at 58 cm, almost nothing at 60 cm. Only 2 mm felt fits there.</p>'; C_ = '<h2>Colours of the cut</h2><p>Dark: the fixed shell. Red: the face that moves. The dashed line is an average head.</p>'
    return o, head('Cut open: a 56 cm head has 6 mm to spare at the servos', 'Both cuts come straight from the print files. The helmet stands on two foam pads on top of the head, and those pads set the height of the eyes.', 236) + block(14, 173.5, 84, A_, 'body small') + block(108, 173.5, 84, B__, 'body small') + block(202, 173.5, 81, C_, 'body small')


@sheet('Old helmet: wiring', None, PART)
def old_wiring():
    q = .163; X, Y = (lambda x: 14.5 + (x - 20) * q), (lambda y: 34 + (y - 60) * q); R, K, S, F = '#c62828', '#1c1c1c', '#e07b00', '#2f6fc4'; o = ''
    box = lambda x, y, w, h, t, sub=(), fill='#fff': rect(X(x), Y(y), w * q, h * q, fill, INK, .3) + text(X(x + w / 2), Y(y) + 4.2, t, 3.2, INK, 'middle', 600) + ''.join(text(X(x + w / 2), Y(y) + 8 + i * 3.5, s, 2.75, '#3c424a', 'middle') for i, s in enumerate(sub)); ln = lambda c, *p, w=.62: poly([(X(a), Y(b)) for a, b in p], c, w); dt = lambda c, x, y: dot(X(x), Y(y), .95, c); tx = lambda x, y, t, s=2.75, c=INK, a='start', b=400: text(X(x), Y(y), t, s, c, a, b)
    for x, w, t in ((20, 470, 'In the pocket box'), (560, 1040, 'In the helmet')): o += rect(X(x), Y(60), w * q, 865 * q, WASH) + tx(x + 18, 92, t, 3.6, DEEP, b=600)
    o += box(50, 740, 190, 130, 'Battery', ('2S LiPo, 7.4 V, 1300 mAh', 'alarm on its white plug', '')) + box(50, 560, 190, 80, 'Fuse 5 A', ('close to the battery',)) + box(50, 390, 190, 80, 'Main switch', ('round rocker, 10 A',)) + box(50, 170, 190, 130, 'Regulator XL4015', ('set it to 5.2 V before', 'you connect the helmet'))
    o += ln(R, (110, 740), (110, 640)) + ln(R, (110, 560), (110, 470)) + ln(R, (110, 390), (110, 300)) + tx(122, 350, 'in +', c=R) + ln(K, (215, 740), (215, 690), (290, 690), (290, 336), (205, 336), (205, 300)) + tx(214, 328, 'in −', c=K)
    PY, GY = 150, 880; o += ln(R, (240, 200), (400, 200), (400, PY), (1560, PY), w=.95) + ln(K, (240, 270), (400, 270), (400, GY), (1560, GY), w=.95) + tx(250, 190, 'out +', c=R) + tx(250, 294, 'out −') + ''.join(rect(X(505), Y(y - 18), 40 * q, 36 * q, '#fff', INK, .3) for y in (PY, GY)) + ''.join(tx(525, 226 + i * 23, t, 2.75, '#3c424a', 'middle') for i, t in enumerate(('Plug with', '2 pins', '(XT30).', 'The cable', 'comes', 'off. It is', 'about 1 m', 'long.')))
    o += tx(1560, PY - 16, '+5.2 V', 3.2, R, 'end', 600) + tx(1560, GY + 32, 'ground, shared by everything', 3.2, K, 'end', 600) + tx(1216, 257, 'red', 2.7, R, 'end') + tx(1482, 258, 'brown', 2.7) + tx(1140, 285, 'orange', 2.7, S)
    o += ln(R, (610, PY), (610, 470)) + ln(K, (610, 500), (610, GY)) + ln(K, (585, 470), (635, 470), w=.8) + ln(K, (585, 500), (635, 500), w=.8) + dt(R, 610, PY) + dt(K, 610, GY) + tx(628, 460, '+', 3.4, R, b=600) + tx(645, 482, '1000 µF') + tx(645, 504, '10 V or more,') + tx(645, 526, 'near the servos')
    o += box(800, 330, 200, 330, 'Arduino Nano', (), '#dfeaf7') + ''.join(tx(812, y + 6, t, 2.9, b=600) for y, t in ((400, '5V'), (610, 'GND'))) + ''.join(tx(988, y + 6, t, 2.9, a='end', b=600) for y, t in ((390, 'D10'), (440, 'D9'), (520, 'D5'), (600, 'D2')))
    o += ln(R, (800, 400), (750, 400), (750, PY)) + dt(R, 750, PY) + rect(X(738), Y(255), 24 * q, 44 * q, '#fff', R, .5) + tx(774, 254, 'Small plug: pull it out', 2.75, R, b=600) + tx(774, 276, 'while the USB cable', 2.75, R, b=600) + tx(774, 298, 'is in', 2.75, R, b=600) + ln(K, (800, 610), (750, 610), (750, GY)) + dt(K, 750, GY) + tx(900, 690, 'USB socket points down', 2.75, '#3c424a', 'middle')
    for y, n, pin, ex in ((205, 'Servo “Left”', 390, 1060), (345, 'Servo “Right”', 440, 1090)): o += box(1270, y, 200, 105, n, ('MG995, 180 degree type', 'red, brown, orange')) + ln(R, (1270, y + 60), (1225, y + 60), (1225, PY)) + ln(K, (1470, y + 60), (1515, y + 60), (1515, GY)) + ln(S, (1000, pin), (ex, pin), (ex, y + 85), (1270, y + 85)) + dt(R, 1225, PY)
    o += dt(K, 1515, GY) + box(1270, 490, 200, 85, 'Two fans, 5 V', ('30 mm, side by side',)) + ln(R, (1270, 530), (1225, 530), (1225, PY)) + box(1180, 640, 190, 110, 'Fan switch IRLZ44N', ('seen from the front:', 'gate, drain, source')) + ln(F, (1370, 575), (1370, 610), (1275, 610), (1275, 640)) + tx(1288, 632, 'drain', 2.7, F) + ln(S, (1000, 520), (1110, 520), (1110, 695), (1180, 695)) + tx(1118, 686, 'gate', 2.7) + ln(K, (1345, 750), (1345, GY)) + dt(K, 1345, GY) + tx(1355, 780, 'source', 2.7)
    o += ln(K, (1130, 695), (1130, 745)) + rect(X(1120), Y(745), 20 * q, 50 * q, '#fff', INK, .4) + ln(K, (1130, 795), (1130, GY)) + dt(S, 1130, 695) + dt(K, 1130, GY) + tx(1150, 818, '10 kΩ, gate to ground', 2.75) + box(860, 745, 170, 74, 'Button', ('behind the left ear',)) + ln(S, (1000, 600), (1060, 600), (1060, 782), (1030, 782)) + ln(K, (945, 819), (945, GY)) + dt(K, 945, GY)
    y = 181.6; o += ''.join(line(x, y, x + 6, y, c, .95) + text(x + 7.6, y + 1, t, 2.8) for x, c, t in ((14.5, R, 'plus'), (32, K, 'ground (minus)'), (66, S, 'signal'), (86, F, 'fan minus, switched')))
    foot = '<p>Plus, ground and servo wires: 20 AWG or thicker. For the rest thin jumper wire is enough. <b>In the old files Left and Right are swapped:</b> “Left” is the wearer’s right side. If a servo starts at the wrong end while you set it up, swap the wires on D9 and D10.</p>'
    return o, head('A pocket box feeds two servos, two fans and an Arduino', '') + block(125, 178.6, 158, foot, 'body small')


@sheet('Old helmet: every part', '1 : 3.4', PART)
def old_exploded():
    f = Fig('old_exploded', 1 / 3.4, middle=(149, 112)); start = lambda *p: (lambda k: k.startswith(p)); want = {n: start(k) for n, _, k, *_ in OLD if k != '-'}; want[10], want[11], want[14] = start('Servo_Frame'), start('Servo_Plate'), start('Crank_Right'); want.update(A=lambda k: k in ('Servo_Right', 'Servo_Left'), B=lambda k: k in ('Fan_Right', 'Fan_Left'), C=start('Nano')); b, left = numbered(f, want)
    if left: print('  old exploded view: not shown', left)
    o = f.img() + b; o += text(283, 189, 'A: servo.  B: fan.  C: Arduino Nano.  Not drawn: 10 cable clips (22), 34 pins (23), screws, foam, wires.', 2.9, GREY, 'end')
    return o, head('Every part of the old helmet', 'The numbers are the numbers in the list on the next sheet. Of parts that come in pairs, most are drawn once. Bottom row: the drive.', 236)


@sheet('Old helmet: parts list', None, PART)
def old_parts():
    kind = dict(face='3 walls, 15 %', shell='3 walls, 15 %', looks='3 walls, 15 %', inside='3 walls, 15 %', drive='5 walls, solid'); rows = []; G = T = 0
    for n, name, k, c, size, g, m, sup, grp in OLD: rows.append((n, name, c, size, g_(g), f'{g * c / PM:.0f}' if g * c > 3.2 else f'{g * c / PM:.1f}', g_(g * c), hm(m * c), g_(sup) if sup else '0', '5 walls, solid' if k.startswith('Strap') else kind[grp])); G += g * c; T += m * c
    rows.append(('', 'Clip-on side rails, not in this book', 2, '', '5.8', '4', '12', '30 min', '0', '')); rows.append(('', 'Whole helmet, as the slicer counts it', 83, '', '', '349', '1,041', '38 h', '34', '')); more = ''.join(f'<tr><td>{n}</td><td class="r">{c}</td><td class="r">{g_(g)}</td><td class="r">{hm(m)}</td></tr>' for n, c, s_, g, m in MORE)
    side = f'''<h2>Not in the total</h2><table style="position:static;width:72mm"><thead><tr><th>Part</th><th class="r">Pieces</th><th class="r">g each</th><th class="r">Time each</th></tr></thead><tbody>{more}</tbody></table>
<h2>Settings</h2><p>PLA, 0.4 mm nozzle, 0.2 mm layers. Tree supports with “critical regions only”. An 8 mm brim for 1, 3, 4 and 5. Printed solid, as listed, the drive takes about 30 g and 1 hour more than the total here.</p>
<h2>Print these first</h2><p>The joint test, then one set of 10 to 15 with your real servo (26 g, 1 h 15), then one side.</p>
<h2>Left out on purpose</h2><p>The two side rails of the old files copy the profile of a real gun rail. They are not drawn or developed here. The plain trim plate of the new helmet does the same for the looks.</p>'''
    return '', head('Old helmet: 1,041 g of PLA in 36 files, 83 pieces', '') + table(14, 26, 186, ('No.', 'Part', 'Pieces', 'Size, mm', 'g each', 'm all', 'g all', 'Time all', 'Support, g each', 'Print'), rows, (9, 54, 13, 27, 13, 13, 13, 17, 14, 23), (2, 4, 5, 6, 7, 8), '', foot=1, size=8.5) + block(211, 26, 72, side, 'body small')
