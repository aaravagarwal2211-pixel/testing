"""The new helmet: the back opens by hand."""
from page import *
import sys
from sheets_old import head_line, hm, g_, PM
B, ND, SUMS = data('boxes'), data('new_data'), data('sums'); PART = 'New helmet'; LINK = ND['link']
INDEX = json.load(open(os.path.join(REPO, 'ronin_split_back', 'print_parts', 'parts_index.json')))
SHELL_CUT, MOVE_CUT_ = '#26323f', '#c9301e'


@sheet('New helmet: front and side', '1 : 2.5', PART)
def new_front():
    z0, s = 119.0, .4; a, b = Fig('new_front', s, pin=((0, 0, 0), (79, z0))), Fig('new_side', s, pin=((0, 0, 0), (201.5, z0))); o = a.img() + b.img(); A = lambda x, z: a.at((x, 0, z)); S = lambda F, z: b.at((0, F, z))
    o += axis(79, 43.5, 79, 176.5) + axis(20, z0, 280, z0) + cross(*S(0, 0), 1.8) + dim(A(130.5, -135.2), A(-130.5, -135.2), '261', 6.5) + dim(A(130.5, -135.2), A(130.5, 180.4), '315.6', -6.5); y = A(0, 25.3)[1]
    o += dim((A(80, 0)[0], y), (A(20.5, 0)[0], y), '59.5') + dim((A(20.5, 0)[0], y), (A(-20.5, 0)[0], y), '41') + dim(A(-50, 6.8), A(-50, 44), '37')
    o += dim(S(-128.8, -135.2), S(0, -135.2), '128.8', 6.5) + dim(S(0, -135.2), S(178.8, -135.2), '178.8', 6.5) + dim(S(-128.8, -135.2), S(178.8, -135.2), '307.6', 13.5) + dim(S(178.8, 180.4), S(178.8, 0), '180.4', -5) + dim(S(178.8, 0), S(178.8, -135.2), '135.2', -5)
    for F, z, n in ((20, 157, 'Crown'), (30, 108, 'Side'), (-88, 128, 'Back piece'), (-18, -26, 'Side strip'), (112, 47, 'Brow'), (125, -72, 'Jaw')): o += on(*S(F, z), n)
    o += note(152, 150, 'Hinge screws', S(-66, -17), a='end', size=2.9) + note(164, 160, 'Pull tab', S(-1, -65), a='end', size=2.9) + note(180, 168, 'Cap over the lock', S(14, -46), a='end', size=2.9) + note(160, 47, 'Cap over the joint', S(-37, 82), a='end', size=2.9)
    o += caption(79, 191.3, 'Front') + caption(201.5, 191.3, 'Right side')
    return o, head('New helmet: the same face, with a back that opens', 'Front and size are kept. The back is 8 mm longer than before and splits into three: one back piece, and a strip on each side that locks it.', 250)


@sheet('New helmet: back and top', '1 : 2.5', PART)
def new_back():
    z0, s = 119.0, .4; a, b = Fig('new_back', s, pin=((0, 0, 0), (79, z0))), Fig('new_top', s, pin=((0, 0, 0), (212, 123))); o = a.img() + b.img(); A = lambda x, z: a.at((x, 0, z)); T = lambda x, F: b.at((x, F, 0))
    o += axis(79, 43.5, 79, 176.5) + axis(212, 47, 212, 178.5) + axis(156, 123, 268, 123) + cross(*T(0, 0), 1.8)
    o += dim(A(-116.7, -43.9), A(-116.7, 170.2), '214', -10.5) + dim(A(-116.7, 25), A(116.7, 25), '233.4') + dim(T(-40, -14), T(40, -14), '80', -10) + dim(T(130.5, 178.8), T(130.5, 0), '178.8', -7) + dim(T(130.5, 0), T(130.5, -128.8), '128.8', -7)
    o += on(*A(0, 140), 'Back piece') + on(*T(-52, 48), 'Crown') + on(*T(0, -84), 'Back piece')
    o += note(136, 60, 'Air grille', A(20, 98), size=2.9) + note(136, 104, 'Black corner', A(66, 6), size=2.9) + note(136, 133, 'Side strip', A(98, -30), size=2.9) + note(136, 145, 'Chin cradle', A(70, -84), size=2.9) + note(136, 158, 'Jaw, from inside', A(30, -108), size=2.9)
    o += note(178, 170, 'Fan vents', T(-40, -16), a='end', size=2.9)
    o += caption(79, 191.3, 'Back') + caption(212, 191.3, 'Top, face upwards')
    return o, head('The back piece is 233 mm wide and 214 mm tall', 'It reaches from the crown down to the neck. When it is shut you see only thin lines of 0.3 to 0.4 mm, and foam tape behind them keeps the light out.', 236)


@sheet('New helmet: how it opens', '1 : 5', PART)
def new_opening():
    s, y0 = .2, 96.0; X = (43.5, 110.5, 177.5, 246); F_ = [Fig('new_step%d' % (i + 1), s, pin=((0, 0, 0), (x, y0))) for i, x in enumerate(X)]; o = ''.join(f.img() for f in F_)
    T = [('1  Shut', 'Both locks have clicked in.\nTug both to be sure.'), ('2  Pull', 'Pull both red tabs down\nand back. The locks let go.'), ('3  Swing out', 'Swing both strips out\nuntil they stop, 15 degrees.'), ('4  Lift', 'Push the back up and to the\nrear until it clicks.')]
    for f, (t, u) in zip(F_, T): o += text(f.x + 2, 134.5, t, 3.8, DEEP, b=600) + text(f.x + 2, 139.4, u, 3.0, '#30363d')
    p = F_[1].at((-104, 0, -64)); o += arrow(p[0] + 1.6, p[1] + 1.8, p[0] + 9.5, p[1] + 7.4); p = F_[2].at((-116, 50, -66)); o += arrow(p[0] - 1, p[1] + 3.4, p[0] - 8.6, p[1] + 6.2)
    q = F_[2].at((80, -30, -70)); o += arrow(q[0] + 3, q[1] + 4, q[0] + 9.6, q[1] + 1.4); p = F_[3].at((0, -120, 128)); o += poly(smooth_arc(p[0] - 17, p[1] + 26, 33, 4, 58)[:-2], MOVE, .7) + tip(*smooth_arc(p[0] - 17, p[1] + 26, 33, 4, 58)[-1], -.85, -.53, MOVE, 3.4, 1.1)
    c1 = '<h2>Putting it on</h2><p>Glasses first, with the cable down along your neck. Then go in face first from behind, chin into the cradle. Pull the back down with both hands and press each strip in until it clicks.</p>'; c2 = '<h2>If a lock jams</h2><p>Undo the four silver screws on the back piece beside the hinges, two on each side. The back then swings up while the strips stay locked. So never glue or fill those screws.</p>'; c3 = '<h2>Handle with care</h2><p>Keep the strips out while the back moves. Do not carry the helmet by the open back: a push of about 8 N, the weight of 0.8 kg, takes it past the click.</p>'
    return o, head('Pull, swing, lift: the back opens with two hands and no motor', 'Seen from behind on the left. The red parts move.', 236) + block(14, 156, 84, c1) + block(107, 156, 84, c2) + block(200, 156, 83, c3)


@sheet('New helmet: the way of the back piece', '1 : 2.9 and 1 : 1.6', PART)
def new_travel():
    f = Fig('new_travel', 1 / 2.9, pin=((0, 0, 0), (73, 128))); o = f.img(); m = ND['motion']; P_ = lambda F, z: f.at((0, F, z)); A1, B1, A2, B2 = (np.array(LINK[k]) for k in ('A1', 'B1', 'A2', 'B2')); low = []
    for k in sorted(m, key=float): b1, g = np.array(m[k]['rear'][1]), -math.radians(m[k]['rear'][2]); q = np.array([-128.0, .5]) - B1; low.append(b1 + [q[0] * math.cos(g) - q[1] * math.sin(g), q[0] * math.sin(g) + q[1] * math.cos(g)])
    from scipy.interpolate import PchipInterpolator; low = np.array(low); t_ = np.linspace(0, len(low) - 1, 60); e = [P_(*v) for v in np.stack([PchipInterpolator(np.arange(len(low)), low[:, i])(t_) for i in (0, 1)], 1)]; u = np.array(e[-1]) - np.array(e[-2]); u /= np.linalg.norm(u); o += poly(e[:-3], MOVE, .5) + tip(*e[-1], *u, MOVE, 3.2, 1.05) + text(18, 160, 'red: the way of the lowest tip', 2.9, MOVE) + text(18, 164.4, 'thin blue: the back piece when shut', 2.9, NOTE) + caption(73, 184, 'Right side, open')
    r = 1 / 1.6; Q = lambda v: (207 + v[0] * r, 180 - v[1] * r); g = -math.radians(33.0); C1 = np.array(m['33']['rear'][1]); d = B2 - B1; C2 = C1 + [d[0] * math.cos(g) - d[1] * math.sin(g), d[0] * math.sin(g) + d[1] * math.cos(g)]
    bar = lambda a, b, c, w=2.0: line(*Q(a), *Q(b), c, w, cap='round'); deg = lambda v: math.degrees(math.atan2(v[1], v[0])) % 360
    for c, a, b in ((A1, B1, C1), (A2, B2, C2)): o += poly(smooth_arc(*Q(c), np.linalg.norm(a - c) * r, deg(a - c), deg(b - c)), MOVE, .3)
    o += bar(A1, A2, '#8b95a1', 1.3) + bar(B1, B2, '#eab9b0', 1.8) + bar(A1, B1, '#b5cbe9') + bar(A2, B2, '#b5cbe9') + bar(C1, C2, MOVE, 1.8) + bar(A1, C1, NOTE) + bar(A2, C2, NOTE)
    for v, z in ((A1, 1.6), (A2, 1.6), (B1, 1.15), (B2, 1.15), (C1, 1.15), (C2, 1.15)): x, y = Q(v); o += f'<circle cx="{n_(x)}" cy="{n_(y)}" r="{z}" fill="#fff" stroke="{INK}" stroke-width=".45"/>'
    n = lambda a, b: '%.1f' % np.linalg.norm(a - b); o += dim(Q(B1), Q(A1), n(A1, B1), 4.5) + dim(Q(A2), Q(B2), n(A2, B2), -5) + dim(Q(B2), Q(B1), n(B1, B2), -5.5) + dim(Q(A2), Q(A1), n(A1, A2), 6.5); x0, y0, y1 = Q(B1)[0] - 13, Q(B1)[1], Q(C1)[1]; o += line(x0 - 1.5, y0, Q(B1)[0] - 2, y0, MOVE, .15) + line(x0 - 1.5, y1, Q(C1)[0] - 2, y1, MOVE, .15) + dim((x0, y0), (x0, y1), '%.0f' % (C1[1] - B1[1]), c=MOVE, side=1)
    o += caption(180, 184, 'The four pivots as lines')
    rows = [('Middle band, 2 pieces', n(A1, B1), '147°'), ('Side band, 2 pieces', n(A2, B2), '101°'), ('Pivots on the back piece', n(B1, B2), '33°'), ('Pivots on the front', n(A1, A2), 'fixed')]
    txt = '''<h2>Why it does not just hinge</h2><p>One hinge would swing the lower edge into your neck. Two pairs of bands of different length lift the whole piece 100 mm first and tip it only 33 degrees.</p><h2>The stops</h2><p>The strips stop at 17 to 18 degrees, the back piece at 34. A springy finger on each side bracket clicks into the side band and holds the back open.</p>'''
    return o, head('Two pairs of bands lift the back 100 mm and tip it 33 degrees', 'Blue bands turn on fixed points of the front. The back piece hangs on their other ends.', 236) + table(219, 42, 64, ('', 'mm', 'turns'), rows, (41, 11, 12), (1, 2)) + block(219, 74, 64, txt)


@sheet('New helmet: cut open', '1 : 2.8', PART)
def new_cut():
    s = 1 / 2.8; a, b = Fig('new_half', s, pin=((0, 0, 0), (73, 108))), Fig('new_eye', s, pin=((0, 0, 0), (212, 113))); o = a.img() + b.img(); col = lambda k: MOVE_CUT_ if k.startswith(('Rear_Shell', 'Strip')) else '#e0912f' if k.startswith(('Crown_Bracket', 'Back_Bracket', 'Knee', 'Side_Band', 'Band')) else '#cdbf93' if k.startswith('Soft') else '#7d8794' if k.startswith('Metal') else '#8f82ab' if k.startswith(('Chin', 'Forehead', 'Nape', 'Glasses')) else SHELL_CUT
    for f, w in ((a, 'middle'), (b, 'eye')):
        for k, L in ND['cuts'][w].items(): o += cut_path(L, f.flat, col(k), '#fff', .1)
        o += poly(head_line(f.flat, w, 'new'), GREY, .35, dash='1.6 1', close=w == 'eye')
    S = a.flat; T = b.flat; o += on(*S(26, 92), 'Head, 56 cm', 2.9, GREY) + on(*T(0, 5), 'Head, 56 cm', 2.9, GREY)
    R = lambda y, t, p, small=None: note(139, y, t, p, size=2.9, small=small); L = lambda y, t, p: note(29, y, t, p, a='end', size=2.9)
    o += R(48, 'Front mount', S(128, 142)) + R(72, 'Foam on the', S(93, 78)) + text(139, 75.7, 'forehead rest', 2.9) + R(88, 'XREAL One', S(119, 47)) + note(108, 163, 'Chin cradle', S(77, -97), size=2.9) + note(64, 163, 'Pad in the strip', S(-20, -52), a='end', size=2.9)
    o += L(52, 'Middle band', S(-72, 130)) + L(66, 'Bracket', S(-93, 95)) + L(80, 'Foam pad', S(-88, 58)) + L(95, 'Side band', S(-50, 50)) + L(121, 'Shelf', S(-107, -16)) + L(133, 'Hinge', S(-66, 2))
    o += note(266, 61, 'Lens', T(36, 116), size=2.9) + note(266, 73, 'Forehead rest', T(66, 84), size=2.9) + note(266, 100, 'Side pod', T(127, 60), size=2.9) + note(266, 134, 'Hinge', T(101, -58), size=2.9) + note(266, 150, 'Back piece', T(44, -104.8), size=2.9) + note(166, 133, 'Pad in the strip', T(-84, -28), a='end', size=2.9) + note(166, 154, 'Neck roll', T(-12, -88), a='end', size=2.9)
    o += caption(73, 169.5, 'Cut down the middle') + caption(212, 169.5, 'Cut at eye height, seen from above')
    c1 = '<h2>Getting in</h2><p>Free space at the tightest spot while the head goes in: 8.9, 6.3, 3.3 and 0 mm with a 54, 56, 58 and 60 cm head.</p>'; c2 = '<h2>Glasses</h2><p>Free space from the XREAL One to anything hard: 7.7, 7.1, 5.0 and 1.4 mm with a 54, 56, 58 and 60 cm head.</p>'; c3 = '<h2>Colours of the cut</h2><p>Dark: the fixed front. Red: the back piece. Orange: brackets and hinges. Sand: foam. The dashed line is an average head.</p>'
    return o, head('Cut open: the glasses sit 7 mm clear of anything hard', 'Both cuts come straight from the print files, with foam in place. The wall is 2.65 mm thick, about 3 mm with its ribs.', 236) + block(14, 175, 84, c1, 'body small') + block(107, 175, 84, c2, 'body small') + block(200, 175, 83, c3, 'body small')


@sheet('New helmet: what is inside', '1 : 3.2', PART)
def new_inside():
    s, y0 = 1 / 3.2, 103.0; a, b = Fig('new_xray_side', s, pin=((0, 0, 0), (67, y0))), Fig('new_xray_back', s, pin=((0, 0, 0), (171, y0))); o = a.img() + b.img(); S = lambda F, z: a.at((0, F, z)); K = lambda x, z: b.at((x, 0, z)); n = lambda x, y, k, *p: ''.join(line(x, y, *q, NOTE, .18) + dot(*q, .5) for q in p) + balloon(x, y, k)
    o += n(52, 41.5, 19, S(-48, 163)) + n(31, 46, 22, S(-72, 130)) + n(19.5, 60, 25, S(-96, 98)) + n(80, 41.5, 17, S(-12, 161)) + n(75, 72, 20, S(-26, 84)) + n(17.5, 77, 23, S(-52, 48)) + n(16.5, 92, 29, S(-70, 8)) + n(15.5, 108, 26, S(-108, -14)) + n(31, 125, 31, S(-50, -10)) + n(47, 133, 32, S(6, -52)) + n(62, 139, 33, S(-1, -64)) + n(119, 59, 13, S(122, 76)) + n(122, 73, 14, S(36, 40)) + n(84, 143, 15, S(77, -90)) + n(103, 139, 16, S(80, -62))
    o += n(171, 62, 19, K(0, 158)) + n(171, 77, 25, K(0, 100)) + n(206, 46, 17, K(40, 164)) + n(219, 66, 20, K(100, 88)) + n(219, 80, 23, K(80, 46)) + n(219, 94, 29, K(96, 2)) + n(219, 111, 33, K(104, -60)) + n(171, 139, 15, K(0, -84)) + n(135, 137, 16, K(-95, -72)) + n(171, 118, 26, K(0, -6)) + n(134, 46, 22, K(-16, 142))
    o += caption(76, 152, 'Right side') + caption(171, 152, 'Back')
    rows = [(19, 'Bracket in the crown'), (22, 'Middle bands'), (25, 'Bracket in the back piece'), (20, 'Side bracket, click finger'), (23, 'Side bands'), ('29, 31', 'Two halves of the hinge'), (32, 'Lock body and cover'), (33, 'Red slide'), (13, 'Forehead rest'), (14, 'Glasses guide'), (17, 'Fan seat, fan optional'), (26, 'Shelf under the skull'), (15, 'Chin cradle'), (16, 'Holder of the cradle')]
    c1 = '<h2>What carries the back piece</h2><p>Two bands in the middle and one on each side. They end in brackets glued and screwed to the crown and the sides. A middle band holds 12 times its load, a side band 3 times.</p>'; c2 = '<h2>What holds your head</h2><p>No strap. The chin rests in the cradle, the shelf and the neck roll reach under the back of the skull. Shut, a head can only slip out if 22 to 32 mm of foam give way.</p>'; c3 = '<h2>No wires</h2><p>Nothing here needs power. The seats for two 30 mm fans are kept from the old helmet, and ten clips lead the cable of the glasses to the back.</p>'
    return o, head('Brackets, bands, hinges and locks hide between shell and head', 'The shell is drawn as a thin outline. The numbers are those of the parts list.', 236) + table(229, 41, 54, ('No.', 'Part'), rows, (14, 40)) + block(14, 160, 84, c1) + block(107, 160, 84, c2) + block(200, 160, 83, c3)


def lock_cut(where, x, y, w, h, span, s):
    """one of the cut drawings of the lock, the hinge or the seam"""
    tint = lambda k: next(c for p, c in (('Lock_Slide', '#d9473a'), ('Lock_Body', '#a9c3e8'), ('Lock_Cover', '#d5e1f4'), ('Button', '#eceef1'), ('Stud_Base', '#a5d2b0'), ('Metal', '#8b94a0'), ('Soft', '#d9cda6'), ('Knee_Rear', '#efa759'), ('Knee_Strip', '#f6dd92'), ('Strip', '#f2c3b9'), ('Rear_Shell', '#f2c3b9'), ('', '#c6ccd4')) if k.startswith(p)); f = lambda a, b: (x + (a - span[0]) * s, y + (span[3] - b) * s); D = ND['details'][where]; return window(x, y, w, h, ''.join(cut_path(D[k], f, tint(k), '#1a2027', .22) for k in sorted(D, key=lambda k: (k.startswith('Metal'), k.startswith('Soft'))))), f


@sheet('New helmet: lock, hinge and seam', 'as given', PART)
def new_details():
    o = ''; X = (14, 106.5, 199); w, s1, s2 = 84, (-30, 37.2, -13, 24.5), (-21, 21, -14, 9.5); y1, h1, y2, h2 = 44.0, 46.9, 118.0, 47.0; F1 = []
    for x, k in zip(X, ('lock_shut', 'lock_pull', 'lock_out')): q, f = lock_cut(k, x, y1, w, h1, s1, 1.25); o += q; F1.append(f)
    q, fa = lock_cut('hinge_shut', X[0], y2, w, h2, s2, 2.0); o += q; q, fb = lock_cut('hinge_out', X[1], y2, w, h2, s2, 2.0); o += q; q, fc = lock_cut('seam', X[2], y2, w, h2, (-14, 14, -9.6, 6.07), 3.0); o += q
    lab = lambda f, u, v, t, *p, an='middle', up=True: ''.join(line(*(np.array(f(u, v)) + [0, .9 if up else -2.6]), *f(*q), NOTE, .18) + dot(*f(*q), .45) for q in p) + text(*f(u, v), t, 2.75, INK, an)
    o += lab(F1[0], -9, 21.2, 'button', (5.6, 15.4)) + lab(F1[0], 13, 21.2, 'strip', (11, 12.6)) + lab(F1[0], 27, 21.2, 'red slide', (24, 7.6)) + lab(F1[0], 28.4, -11.6, 'recess plate', (21, -4.2), up=False) + lab(F1[0], 13.4, -11.6, 'wedge base', (6.2, .8), up=False) + lab(F1[0], -20, 17.4, 'steel screw M5', (-2, 8.6)) + lab(F1[0], 31.4, -.6, 'spring', (15.5, 4.4), up=False)
    o += lab(fa, -14, 7.4, 'back piece', (-12, 3.4)) + lab(fa, 14, 7.4, 'strip', (13, 3.6)) + lab(fa, -8.6, -11.6, 'hinge half in the back piece', (-13, .7), up=False) + lab(fa, 14.6, -11.6, 'half in the strip', (10, -2.6), up=False) + lab(fa, 1.4, 7.4, 'axle', (0, .6)) + lab(fb, 15.6, -9, 'flange', (12.9, 1.0), up=False)
    o += lab(fc, -8.6, 4.2, 'front', (-6, -1.4)) + lab(fc, 8, 4.2, 'back piece', (8, -1)) + lab(fc, 8, -8.4, 'foam tape', (7, -3.1), up=False) + lab(fc, .8, 4.2, '0.4 mm', (.55, -.7))
    a, b, c = F1; p = b(23, 13.8); q = b(30, 13.8); o += arrow(*p, *q) + arrow(*c(-26, 11), *c(-26, 19))
    for x, y, t, u in ((X[0], y1 + h1, 'Lock, shut', 'Scale 1.25 : 1. The red slide hooks under the head of a steel screw.'), (X[1], y1 + h1, 'Lock, tab pulled', 'Scale 1.25 : 1. The slide is 3 mm further out and clear of the screw.'), (X[2], y1 + h1, 'Strip swinging out', 'Scale 1.25 : 1. Nothing holds it any more.'), (X[0], y2 + h2, 'Hinge, shut', 'Scale 2 : 1. A steel screw M3 x 50 is the axle.'), (X[1], y2 + h2, 'Hinge, strip out 15 degrees', 'Scale 2 : 1. The flange on the right stops it.'), (X[2], y2 + h2, 'Seam', 'Scale 3 : 1. The front reaches 8 mm under the back piece.')): o += text(x, y + 5.2, t, 3.4, DEEP, b=600) + text(x, y + 9.6, u, 2.9, GREY)
    return o, head('The lock hooks onto one steel screw, the hinge turns on another', 'Exact cuts through the print files. Red and pale red parts move, grey parts belong to the front.', 236)


@sheet('New helmet: moving parts at full size', '1 : 1', PART)
def new_small():
    names = {'Back_Bracket': (14, 27, 25, 'Bracket in the back piece'), 'Knee_Rear_Left': (127, 27, 29, 'Hinge, half in the back piece'), 'Knee_Strip_Left': (229, 27, 31, 'Hinge, half in the strip'), 'Side_Band_Left': (14, 102.5, 23, 'Side band'), 'Band_Left': (14, 132, 22, 'Middle band'), 'Crown_Bracket': (14, 157, 19, 'Bracket in the crown'), 'Side_Bracket_Left': (127, 87, 20, 'Side bracket'), 'Stud_Base_Left': (181, 96, 37, 'Wedge base of the stud'), 'Lock_Body_Left': (127, 137, 32, 'Lock body'), 'Lock_Cover_Left': (178, 136, 34, 'Lock cover'), 'Lock_Slide_Left': (229, 83, 33, 'Red slide'), 'Button_Left': (229, 113, 35, 'Button'), 'Cap_Left': (256, 111, 21, 'Round cap'), 'Guide_Left': (229, 145, 38, 'Strip guide')}; o = ''
    for k, (x, y, num, t) in names.items():
        f = Fig('small_' + k, 1.0, middle=(0, 0)); bx = f.j['box']; f = Fig('small_' + k, 1.0, middle=(x + bx[0] / 2, y + bx[1] / 2)); o += f.img(); yy = y + bx[1] + 4.6; o += text(x, yy, f'{num}  {t}', 2.95, INK, b=600) + text(x, yy + 3.8, ' x '.join('%g' % v for v in bx), 2.75, NOTE)
    o += line(233, 180, 283, 180, NOTE, .3) + line(233, 178, 233, 182, NOTE, .3) + line(283, 178, 283, 182, NOTE, .3) + text(258, 178.4, '50 mm', 2.9, NOTE, 'middle', 500) + text(233, 186, 'Printed at 100 % on A4, this', 2.7, GREY) + text(233, 189.6, 'line is exactly 50 mm long.', 2.7, GREY) + text(127, 189.6, 'Blue sizes: as the part lies on this sheet, long side level.', 2.7, GREY)
    return o, head('The parts that carry, turn and lock, at full size', '')


@sheet('New helmet: every part', '1 : 4.1', PART)
def new_exploded():
    f = Fig('new_exploded', 1 / 4.1, middle=(148.5, 113)); num = ND['number']; want = {}
    for k, n in num.items(): want.setdefault(n, []).append(k)
    b, left = numbered(f, {n: (lambda k, L=tuple(L): k in L) for n, L in sorted(want.items())}, 2.45, 22)
    if left: print('  new exploded view: not shown', left)
    return f.img() + b + text(283, 190, 'Without numbers: foam and trim in sand, screws in dark grey. Not drawn: 26 pins (6) and 10 cable clips (18).', 2.9, GREY, 'end'), head('Every part of the new helmet, 99 pieces', 'The numbers are the numbers in the list on the next sheet and in the file names.', 236)


NAMES = {1: 'Crown', 2: 'Side of the front', 3: 'Jaw with the lower face', 4: 'Brow', 5: 'Face spacer', 6: 'Pin that lines up a seam', 7: 'Front mount, looks', 8: 'Side pod, looks', 9: 'Small tab, looks', 10: 'Ribbed trim, looks', 11: 'Cap in the brow', 12: 'Cap in the chin', 13: 'Forehead rest for foam', 14: 'Glasses guide', 15: 'Chin cradle', 16: 'Holder of the cradle', 17: 'Fan seat', 18: 'Cable clip', 19: 'Bracket in the crown', 20: 'Side bracket, click finger', 21: 'Round cap', 22: 'Middle band', 23: 'Side band', 24: 'Back piece', 25: 'Bracket in the back', 26: 'Shelf under the skull', 27: 'Air grille', 28: 'Black corner', 29: 'Hinge half, back piece', 30: 'Side strip', 31: 'Hinge half, strip', 32: 'Lock body', 33: 'Red slide with tab', 34: 'Lock cover', 35: 'Round button', 36: 'Recess plate', 37: 'Wedge base of the stud', 38: 'Strip guide'}


@sheet('New helmet: parts list', None, PART)
def new_parts():
    T = {}; tot = [0, 0, 0]
    for k, p in INDEX['parts'].items(): n = int(os.path.basename(p['file'])[:2]); t = T.setdefault(n, dict(c=0, g=0, h=0, s=p['size'], one=p['grams'], solid='solid' in p['file'], m=p['hours'] * 60)); t['c'] += p['count']; t['g'] += p['count'] * p['grams']; t['h'] += p['count'] * p['hours'] * 60
    rows = [(n, NAMES[n] + (' <span class="blue">*</span>' if n in (20, 23) or n >= 29 else ''), t['c'], ' x '.join('%.0f' % v for v in t['s']), g_(t['one']) if t['one'] >= .95 else '%.2f' % t['one'], g_(t['g'] / PM) if t['g'] / PM < 9.95 else '%.0f' % (t['g'] / PM), hm(t['h']), 'solid' if t['solid'] else 'shell') for n, t in sorted(T.items())]; assert len(rows) == 38 and sum(t['c'] for t in T.values()) == 99, (len(rows), sum(t['c'] for t in T.values())); G = sum(t['g'] for t in T.values()); M = sum(t['h'] for t in T.values()); assert abs(G - INDEX['total']['grams']) < 1.5 and abs(M / 60 - INDEX['total']['hours']) < .3, (G, M / 60)
    c = ('No.', 'Part', 'Pieces', 'Size, mm', 'g each', 'm all', 'Time all', 'Print'); w = (8, 43, 13, 26, 13, 11, 15.5, 11); tab = lambda x, r: table(x, 26, 131, c, r, w, (2, 4, 5, 6), 'loose', size=8.4)
    a = f'<h2>Totals</h2><p>{G:,.0f} g, {G / PM:.0f} m of filament and {M / 60:.0f} hours, in 63 files. No supports. Small feet that snap off (5.8 g) and brims (1.8 g) are included. Sizes: as the part stands in the printer.</p>'; b = '<h2>Settings</h2><p>PLA, 0.4 mm nozzle, 0.2 mm layers. Shell: 3 walls, 15 % infill. Solid: 6 walls, 100 %. 14 files need a 5 mm brim, the list in the print folder names them.</p>'; d = '<h2><span class="blue">*</span> Print these first</h2><p>The left piece of 20, 23 and 29 to 38: 12 files, 101 g, 5.4 hours. They make one whole lock, hinge and click. Try them by hand before the big shells.</p>'
    return '', head('New helmet: 1,207 g of PLA in 63 files, no supports', '') + tab(14, rows[:19]) + tab(152, rows[19:]) + block(14, 166, 84, a) + block(107, 166, 84, b) + block(199, 166, 84, d)


@sheet('New helmet: screws and assembly', None, PART)
def new_hardware():
    R = [('M3 x 12 button head, silver', 8, 'nut, cup washer', 'hinges, the screws you see'), ('M3 x 10 button head, silver', 3, 'nut, cup washer', 'back piece, never longer'), ('M3 x 50 button head, black', 2, 'spring washer, lock nut', 'axles of the hinges'), ('M3 x 25 button head', 4, 'lock nut', 'ends of the middle bands'), ('M3 x 30 button head', 2, 'lock nut', 'side bands to the front'), ('M3 x 12 button head', 2, 'nut', 'side bands to the hinges'), ('M5 x 20 button head', 2, 'thin nut, washer, lock nut', 'the studs'), ('M3 x 10 countersunk', 6, 'washer and nut for 4 of them', 'stud bases, side brackets'), ('M3 x 8 countersunk', 2, '', 'bracket in the crown'), ('M3 x 8 button head, silver', 2, '', 'beside the buttons'), ('M3 x 6 button head', 8, '', 'lock covers'), ('M3 x 12 countersunk', 4, 'nut', 'face to the sides'), ('M4 x 16', 2, 'nut, washer', 'chin cradle'), ('Spring from a ball pen', 1, 'at most 4.5 mm wide', 'cut in two, 12 mm each'), ('Foam tape 8 x 1 mm', '0.8 m', '', 'rim of the front'), ('Black foam cord, 5 mm', '0.4 m', '', 'seam of the forehead'), ('Grey rubber edge trim', '0.5 m', 'for 2.5 to 3 mm sheet', 'lower edge of the back'), ('Soft foam, 8 to 10 mm', '', '', 'pads, neck roll, forehead')]; from costs import STAGE, span; W_ = f'<h2>What it all weighs and costs</h2><p>Printed parts 1,207 g, screws and springs 76 g, foam and trim 17 g. Ready to wear: 1,300 g. Everything together costs about Rs {span(STAGE["helmet"])} (<a href="#costs">sheet {page_of("costs")}</a>).</p>'
    steps = '''<h2>Order of assembly</h2><ol><li><b>Locks.</b> Glue the lock body into its strip. Spring, red slide, cover, four M3 x 6. The slide must run freely.</li><li><b>Hinges.</b> Push both halves together, slide in the M3 x 50 from below, drop the lock nut in from the side. Screw on the side band.</li><li><b>Middle bands.</b> Screw them to the bracket in the crown and to the bracket in the back.</li><li><b>Studs.</b> M5 x 20 through the wedge base, thin nut tight behind it.</li><li><b>Front.</b> Glue crown, sides and mounts, with a pin in every pair of holes. Screw on the face before the pods, they cover the screws. Then the inside parts.</li><li><b>Hang it up.</b> Side bands to the front, lock nut outside, then the round caps.</li><li><b>Back piece.</b> Screw it to the bracket and to the hinges, no glue.</li><li><b>Strips.</b> Two silver screws each, no glue. Shut it and check that both locks click.</li><li><b>Soft parts.</b> Foam cord and tape first, then trim and pads. Hold a lamp inside and close what still shines.</li></ol><p>Open and shut it 50 times on a table before you wear it. The first time, have someone beside you with a 2 mm hex key.</p>'''
    return '', head('One 2 mm hex key fits the four screws that free the back', 'Nothing here has been bought. Every screw is a standard size.', 236) + table(14, 42, 158, ('What', 'How many', 'With', 'Where'), R, (49, 18, 45, 46), (1,)) + block(184, 41, 99, steps) + block(14, 170, 158, W_)
