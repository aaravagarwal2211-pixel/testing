"""All pictures for the README, into ../pictures.   python3 pics.py [shut opening helmet mechanism hinge lock parts gif]"""
from look import *
P = load(); D = os.path.join(ROOT, 'pictures'); os.makedirs(D, exist_ok=True); END = V.LINK['OPEN']; C = (0, -45, 65); INK = (45, 45, 45)
def put(im, az, el, size, scale, centre, notes, f=21):
    """notes: (point in the helmet, where the words go in the picture, words)"""
    R = view.cam(az, el); dr = ImageDraw.Draw(im); font = view.font(f)
    for p, at, t in notes:
        q = R @ (np.array(p, float) - centre) * scale; q = np.array([size[0] / 2 + q[0], size[1] / 2 - q[1]]); b = dr.multiline_textbbox(at, t, font=font); near = np.array([min(max(q[0], b[0] - 4), b[2] + 4), min(max(q[1], b[1] - 4), b[3] + 4)])
        dr.line([tuple(near), tuple(q)], fill=INK, width=2); dr.ellipse([*(q - 4), *(q + 4)], fill=INK); dr.multiline_text(at, t, fill=INK, font=font)
    return im
def shot(P, az, el, size, scale, centre, notes=(), title='', deg=0, f=21, **kw): return put(pic(scene(P, deg, **kw), az, el, size, scale, centre, title), az, el, size, scale, centre, notes, f)
def save(ims, cols, f): paste(ims, cols, os.path.join(D, f)); print(f, flush=True)
def screw(x0, x1, q, head=2.9, nut=True): c = lambda a, b, r, r2=None: mf.Manifold.cylinder(b - a, r, r if r2 is None else r2, 40).rotate([0, 90, 0]).translate([a, *q]); m = c(x0, x1, 1.5) + c(x1 - 1.8, x1, 1.5, head); return m + (c(x0 + .3, x0 + 2.8, 3.1)) if nut else m
def shut(): save([shot(P, a, 5, (760, 800), 2.2, (0, 5, 20), title=t, plain=True) for a, t in ((0, 'shut: front'), (90, 'side'), (180, 'back'), (145, ''))], 4, 'shut.png')
def opening(): save([shot(P, 122, 10, (760, 820), 1.55, C, title=t, deg=a) for a, t in ((0, '1  shut and locked'), (14, '2  buttons pressed: moves back first'), (45, '3  swings up'), (END, '4  open: put your face in first'))], 4, 'opening.png'); save([shot(P, a, e, (760, 820), 1.75, c, title=t, deg=g, plain=a == 0) for a, e, g, c, t in ((0, 5, 0, (0, 5, 65), 'front, shut'), (0, 5, END, (0, 5, 65), 'front, open'), (180, 8, END, (0, 0, 65), 'back, open'), (90, 5, END, (0, -35, 65), 'side, open'))], 4, 'open_views.png')
def moved(M, mv): return {k: m.translate([v[0] * (0 if abs(sum(m.bounding_box()[::3])) < 2 else np.sign(sum(m.bounding_box()[::3]))), v[1], v[2]]) for k, m in M.items() for v in [next(q for n, q in mv.items() if k.startswith(n))]}
def helmet():
    mv = dict(Crown=(0, 40, 95), Door_Top=(0, -90, 95), Door_Back=(0, -130, 0), Door_Nape=(0, -130, -75), Jaw=(0, 130, -60), Brow=(0, 130, 10), Side=(95, 0, 0), Pod=(150, 25, 0), Tab=(165, 25, -30), Mount=(40, 130, 70), Rail=(185, 25, 0), Hinge_Front=(0, 20, 45), Hinge_Door=(0, -60, 45), Link=(0, -20, 30), Striker=(20, -85, 0), Latch_Lever=(38, -20, 0), Latch_Button=(130, 0, 0), Latch_Frame=(15, -20, 0), Chin_Cradle=(0, 40, -90), Chin_Mount=(25, 60, -60), Nape_Shelf=(0, -70, -40), Face_Sp=(60, 40, 0), Glasses=(20, 60, 20), Fan=(0, 20, 50)); E = moved(P, mv); save([shot(E, 125, 22, (1700, 1350), 2.35, (0, 0, 30))], 1, 'exploded_helmet.png')
def mechanism():
    H = {k: m for k, m in P.items() if k.startswith(('Hinge', 'Link'))}; E = moved(H, dict(Hinge_Front=(0, 22, 26), Hinge_Door=(0, -34, 0), Link_Rear=(0, 0, 0), Link_Front=(30, 0, 0))); a = [(V.A1, 'A1', 12), (V.B1, 'B1', 12), (V.A2, 'A2', 21), (V.B2, 'B2', 21)]; s, c, z = (1700, 1050), (12, -28, 158), 9.0; sc = scene(E); [sc.append((*tris(screw(52 + (0 if h > 12 else -14), 52 + (0 if h > 12 else -14) + (30 if h > 12 else 16), q)), (120, 122, 126))) for q, n, h in a]
    n = [((8, 24, 200), (1120, 20), 'front bracket: 4 screws to the crown, no glue'), ((-8, -100, 150), (60, 940), 'door bracket: glued + 4 screws to the door'), ((0, -50, 150), (60, 60), 'rear link (one, in the middle)'), ((41, -22, 141), (980, 960), 'front links (a pair, one each side)'), ((84, *V.A2), (1330, 420), 'M3 x 30 screws at A2 and B2\n(their nuts set the friction)'), ((54, *V.A1), (1330, 560), 'M3 x 16 screws at A1 and B1')]
    top = put(pic(sc, 118, 22, s, 7.2, c, 'HINGE  (hidden under the crown)'), 118, 22, s, 7.2, c, n)
    K = {k: m for k, m in P.items() if k in ('Striker_Left', 'Latch_Lever', 'Latch_Button', 'Latch_Frame_Left')}; K['Side_Left'] = P['Side_Left'] ^ W.box((60, 140), (-30, 12), (18, 100)); E = moved(K, dict(Striker=(-8, -62, 0), Latch_Lever=(-14, 0, 0), Latch_Button=(52, 0, 0), Latch_Frame=(-62, 0, 0), Side=(26, 0, 0))); c2 = (96, -30, 56); bb = {k: np.array(m.bounding_box()) for k, m in E.items()}; mid = lambda k: (bb[k][:3] + bb[k][3:]) / 2; px, pf = V.W.DOOR['PIVOT'][1], V.W.DOOR['PIVOT'][0]
    n = [(mid('Latch_Button') + [4, -5, 0], (1370, 560), 'button: press to open,\nquarter turn = safe'), (mid('Side_Left') + [4, -8, 25], (1130, 70), 'side wall of the helmet (part)'), (mid('Latch_Frame_Left') + [-6, -8, 22], (90, 90), 'frame: glued inside the side wall'), (mid('Latch_Lever') + [0, -12, 18], (620, 60), 'lever with two teeth\n(spring behind it)'), (mid('Striker_Left') + [0, 0, -20], (560, 980), 'striker: glued inside the door, two windows for the two teeth')]
    low = shot(E, 146, 22, s, 6.6, c2, n, 'LOCK  (one on each side, left one shown, seen from behind)'); save([top, low], 1, 'exploded_mechanism.png')
def hinge():
    s, z, c = (850, 850), 4.6, (0, -52, 160); ims = []; tr = np.linspace(0, END, 40); R = view.cam(90, 0)
    for a, t in ((0, 'shut'), (30, 'part open'), (END, 'open')):
        im = pic(scene(P, a, clip=W.box((-60, 4.4), (-300, 60), (60, 330))) if a < 0 else scene({k: m ^ W.box((-60, 3), (-300, 60), (60, 330)) if k.startswith(('Crown', 'Door', 'Hinge', 'Link_Rear', 'Nape')) else m for k, m in P.items() if k.startswith(('Crown', 'Door', 'Hinge', 'Nape')) or k in ('Link_Rear', 'Link_Front_Left')}, a), 90, 0, s, z, c, t); dr = ImageDraw.Draw(im); xy = lambda q: (lambda p: (s[0] / 2 + p[0], s[1] / 2 - p[1]))(R @ (np.array([0, *q]) - c) * z); mo = lambda q, k, g: V.move2(__import__('shapely').Point(*q), k, g).coords[0]
        for q in (V.B1, V.B2, (-83, 176), (-92, 60)): dr.line([xy(mo(q, 'door', g)) for g in tr], fill=(205, 60, 50), width=3)
        for q, n in ((V.A1, 'A1'), (V.A2, 'A2'), (mo(V.B1, 'door', a), 'B1'), (mo(V.B2, 'door', a), 'B2')): p = xy(q); dr.ellipse([p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6], fill='white', outline=INK, width=3); dr.text((p[0] + 9, p[1] - 27 if n[0] == 'A' else p[1] + 7), n, fill=INK, font=view.font(24))
        ims.append(im)
    save(ims, 3, 'hinge_path.png')
def lock():
    z = V.LOCK['TEETH'][0]; s, c = (800, 800), (112, -11.5, 0); cl = W.box((0, 200), (-60, 30), (-300, z)); pr = {k: pressed(k, m, 7.8) for k, m in P.items()}; sf = {k: safe(k, m) if 'Button' in k else m for k, m in P.items()}; zz = V.LOCK['Z']; cb = W.box((0, 200), (-60, 30), (-300, zz)); keep = ('Side', 'Door', 'Latch', 'Striker')
    a = [shot(P, 0, 89, s, 11, c, title='shut: tooth sits in the window', clip=cl, only=keep), shot(pr, 0, 89, s, 11, c, title='button pressed: door is free', clip=W.box((0, 200), (-60, 30), (-300, zz + V.LOCK['PRONG'])), only=keep), shot(sf, 0, 89, s, 11, c, title='button on SAFE: it cannot push', clip=W.box((0, 200), (-60, 30), (-300, zz)), only=keep)]
    b = [shot(P, 90, 0, s, 11, (0, -18, 62), title='outside: button live', only=('Side', 'Latch_B', 'Door')), shot(sf, 90, 0, s, 11, (0, -18, 62), title='outside: button turned to safe', only=('Side', 'Latch_B', 'Door')), shot(P, 270, 0, s, 7.5, (0, -20, 62), title='from inside: two teeth, two windows', only=('Side_Left', 'Latch_Lever', 'Latch_Frame_Left', 'Striker_Left', 'Door_Back'), clip=W.box((60, 200), (-90, 40), (10, 115)), skip=('Latch_Lever_R',))]; save(a + b, 3, 'lock.png')
def parts():
    import json, common as K
    A = K.load_parts(); gone = ('Servo', 'Crank', 'Push', 'Link', 'Electronics', 'Strap', 'Pin', 'Cable'); chg = ('Crown', 'Rear', 'Nape', 'Side'); sc = lambda f, col: [(v, t, col(k)) for k, (v, t, u, n) in A.items() if f(k) and k not in ('Pin', 'Cable_Clip')]; col = lambda k: (215, 85, 75) if k.startswith(gone) else (235, 180, 85) if k.startswith(chg) else SHELL
    save([pic(sc(lambda k: True, col), 118, 10, (900, 900), 2.4, (0, 5, 20), 'old helmet: grey kept, orange changed'), pic(sc(lambda k: k.startswith(gone), col) + sc(lambda k: k.startswith(('Side_Right', 'Jaw')), col), 118, 10, (900, 900), 2.4, (0, 5, 20), 'red: old opening system, all removed')], 2, 'old_parts.png')
def gif():
    t = np.concatenate([[0] * 5, END * (1 - np.cos(np.linspace(0, np.pi, 20))) / 2, [END] * 6]); fr = {}
    for a in np.round(t, 2): fr[a] = fr.get(a) or shot(P, 118, 10, (720, 720), 1.45, C, deg=float(a)).convert('P', palette=Image.ADAPTIVE, colors=96)
    s = [fr[a] for a in np.round(t, 2)]; s += s[::-1]; s[0].save(os.path.join(D, 'opening.gif'), save_all=True, append_images=s[1:], duration=80, loop=0, optimize=True); print('opening.gif')
for k in sys.argv[1:] or ('shut', 'opening', 'helmet', 'mechanism', 'hinge', 'lock', 'parts', 'gif'): globals()[k]()
