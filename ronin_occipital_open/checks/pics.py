"""All pictures for the README, into ../pictures.   python3 pics.py [shut opening views helmet mechanism path lock gif]"""
from look import *
P = load(); D = os.path.join(ROOT, 'pictures'); os.makedirs(D, exist_ok=True); INK = (45, 45, 45); FL, END, TR = V.KNEE['FLARE'], V.ARM['OPEN'], V.LOCK['TRAVEL']; C = (0, -15, 62)
def put(im, az, el, size, scale, centre, notes, f=21):
    """notes: (point in the helmet, where the words go in the picture, words)"""
    M = view.cam(az, el); dr = ImageDraw.Draw(im); font = view.font(f)
    for p, at, t in notes:
        q = M @ (np.array(p, float) - centre) * scale; q = np.array([size[0] / 2 + q[0], size[1] / 2 - q[1]]); b = dr.multiline_textbbox(at, t, font=font); near = np.array([min(max(q[0], b[0] - 4), b[2] + 4), min(max(q[1], b[1] - 4), b[3] + 4)])
        dr.line([tuple(near), tuple(q)], fill=INK, width=2); dr.ellipse([*(q - 4), *(q + 4)], fill=INK); dr.multiline_text(at, t, fill=INK, font=font)
    return im
def shot(Q_, az, el, size, scale, centre, notes=(), title='', pose=SHUT, f=21, **kw): return put(pic(scene(Q_, pose, **kw), az, el, size, scale, centre, title), az, el, size, scale, centre, notes, f)
def save(ims, cols, f): paste(ims, cols, os.path.join(D, f)); print(f, flush=True)
def shut(): save([shot(P, a, 5, (760, 800), 2.1, (0, 5, 28), title=t, plain=True) for a, t in ((0, 'shut: front'), (90, 'side'), (180, 'back'), (145, ''))], 4, 'shut.png')
STEPS = ((SHUT, '1  shut'), ((0, 9, TR), '2  pull the red tabs, strips come off'), ((0, FL, 0), '3  strips swing out'), ((5, FL, 0), '4  back piece moves back'), ((17, 10, 0), '5  goes up'), ((END, 0, 0), '6  rests on top, clicks'))
def opening(): save([shot(P, 122, 8, (820, 800), 1.85, C, title=t, pose=p) for p, t in STEPS], 3, 'opening.png')
def views(): save([shot(P, a, e, (760, 800), 1.8, (0, 5, 65), title=t, pose=p, plain=a == 0) for a, e, p, t in ((0, 5, SHUT, 'front, shut'), (0, 5, (END, 0, 0), 'front, open'), (180, 5, (END, 0, 0), 'back, open: this is where the head goes in'), (90, 3, (END, 0, 0), 'side, open'))], 4, 'open_views.png')
def moved(M, mv): return {k: m.translate([v[0] * (0 if abs(sum(m.bounding_box()[::3])) < 2 else np.sign(sum(m.bounding_box()[::3]))), v[1], v[2]]) for k, m in M.items() for v in [next(q for n, q in mv.items() if k.startswith(n))]}
def helmet():
    mv = dict(Crown=(0, 40, 95), Door_Top=(0, -110, 95), Door_Back=(0, -150, 0), Door_Nape=(0, -150, -75), Strip=(75, -70, -60), Jaw=(0, 130, -60), Brow=(0, 130, 10), Side=(95, 0, 20), Pod=(150, 25, 20), Tab=(165, 25, -10), Mount=(40, 130, 70), Rail=(185, 25, 20), Arm_Base=(45, 0, 10), Arm=(20, -20, 0), Knee_Rear=(25, -75, 0), Knee_Strip=(50, -65, -30), Stud_Arm=(35, 60, -70), Lock_Body=(45, -55, -95), Lock_Slide=(30, -52, -125), Lock_Cover=(15, -50, -95), Chin_Cradle=(0, 40, -90), Chin_Mount=(25, 60, -60), Nape_Shelf=(0, -90, -40), Face_Sp=(60, 40, 10), Glasses=(20, 60, 20), Fan=(0, 20, 50)); E = moved(P, mv); save([shot(E, 125, 20, (1700, 1350), 2.3, (0, 0, 20))], 1, 'exploded_helmet.png')
def mechanism():
    K = {k: m for k, m in P.items() if k.endswith('_Left') and k.startswith(('Arm', 'Knee', 'Strip', 'Lock', 'Stud'))}; E = moved(K, dict(Arm_Base=(0, 40, 35), Arm_Upper=(-32, 12, 22), Arm_Lower=(-32, 5, 0), Knee_Rear=(0, -28, 12), Knee_Strip=(0, -8, 0), Strip=(48, -5, 0), Stud_Arm=(-20, 62, -12), Lock_Body=(12, -5, -42), Lock_Slide=(-14, -5, -62), Lock_Cover=(-42, -5, -42)))
    m = lambda k: (lambda b: (b[:3] + b[3:]) / 2)(np.array(E[k + '_Left'].bounding_box())); s, z, c, a, e = (1800, 1300), 6.4, (92, -2, 5), 58, 18
    n = [(m('Arm_Base'), (1330, 90), 'front bracket: glued inside the front shell,\nwith the springy click finger'), (m('Arm_Upper'), (620, 70), 'upper arm, with the\nclick notch in its tail'), (m('Arm_Lower'), (60, 170), 'lower arm'), (m('Knee_Rear'), (50, 480), 'rear bracket: holds both arms\nand the knee hinge'), (m('Knee_Strip'), (60, 1010), "strip's half of the knee hinge:\ntwo screws, NO glue"), (m('Strip') + [3, 0, 0], (1000, 1230), 'side strip'), (m('Stud_Arm'), (1390, 640), 'stud on the front shell'), (m('Lock_Body'), (1250, 1100), 'lock housing'), (m('Lock_Slide') - [0, 0, 16], (560, 1240), 'red slide with pull tab\n(pen spring behind it)'), (m('Lock_Cover'), (60, 860), 'lock cover')]
    s, z, c, a, e = (1900, 1300), 5.0, (92, -5, 0), 270, 12; M = view.cam(a, e); q = {t: M @ (np.array(p) - c) for p, _, t in n}; left = sorted([t for t in q if t.startswith(('front', 'stud', 'side', 'lower', 'lock cover'))], key=lambda t: -q[t][1]); right = sorted([t for t in q if t not in left], key=lambda t: -q[t][1])
    at = {t: (40 if L is left else 1490, 110 + i * 1080 // (len(L) - 1)) for L in (left, right) for i, t in enumerate(L)}
    save([shot(E, a, e, s, z, c, [(p, at[t], t) for p, _, t in n], 'left side taken apart, seen from inside the helmet')], 1, 'exploded_mechanism.png')
def path():
    s, z, c = (850, 850), 2.7, (0, -45, 88); ims = []; tr = np.linspace(0, END, 40); M = view.cam(-90, 0); half = W.box((0, 200), (-250, 60), (-200, 330)); keep = ('Side_Left', 'Crown_Left', 'Door', 'Strip_Left', 'Arm', 'Knee', 'Nape', 'Stud_Arm_Left', 'Lock')
    for p, t in ((SHUT, 'shut, seen from inside'), ((9, FL, 0), 'on the way'), ((END, 0, 0), 'up')):
        im = pic(scene(P, p, clip=half, only=keep), -90, 0, s, z, c, t); dr = ImageDraw.Draw(im); xy = lambda q: (lambda r: (s[0] / 2 + r[0], s[1] / 2 - r[1]))(M @ (np.array([0, *q]) - c) * z)
        def mo(q, a): p0, p1, w = V.motion(a)['rear']; t_ = np.radians(w); f = np.array(q, float) - p0; return p1 + [np.cos(t_) * f[0] + np.sin(t_) * f[1], np.cos(t_) * f[1] - np.sin(t_) * f[0]]
        for q in (V.B1, V.B2, (-60, 165), (-88, -36)): dr.line([xy(mo(q, g)) for g in tr], fill=(205, 40, 40), width=4)
        for q, n in ((V.A1, 'A1'), (V.A2, 'A2'), (mo(V.B1, p[0]), 'B1'), (mo(V.B2, p[0]), 'B2')): r = xy(q); dr.ellipse([r[0] - 6, r[1] - 6, r[0] + 6, r[1] + 6], fill='white', outline=INK, width=3); dr.text((r[0] - 36, r[1] - 28), n, fill='white', font=view.font(24))
        ims.append(im)
    save(ims, 3, 'path.png')
def lock():
    keep = ('Strip_Left', 'Lock_', 'Stud_Arm_Left', 'Jaw', 'Side_Left', 'Knee', 'Door_N'); cl = W.box((60, 140), (-60, 25), (-200, V.LOCK['P'][2] - .05)); s, c = (850, 800), (108, -14, -30); a = []
    for p, t in ((SHUT, 'shut: slide sits behind the stud head'), ((0, 0, TR), 'tab pulled: slide lets go'), ((0, 12, TR), 'strip swings off the stud')): a.append(shot(P, 0, 89, s, 11, c, title=t, pose=p, clip=None if p[1] else cl, only=keep) if not p[1] else pic([(*tris(q), colour(k)) for k, m in P.items() if k.startswith(keep) for q in [V.placed(k, m, *p) ^ cl] if not q.is_empty()], 0, 89, s, 11, c, t))
    b = [shot(P, 95, 0, s, 7.5, (0, -15, -5), title='outside, shut'), shot(P, 95, -8, s, 7.5, (0, -15, -5), title='outside, strip out', pose=(0, FL, TR)), pic([(*tris(m if not k.startswith('Lock_Slide') else m.translate([0, 0, 0])), colour(k)) for k, m in P.items() if k in ('Lock_Body_Left', 'Lock_Slide_Left', 'Strip_Left')], -76, 0, s, 9.5, (100, -14, -30), 'inside, cover off: keyhole and spring slot')]; save(a + b, 3, 'lock.png')
def gif():
    e = lambda n: (1 - np.cos(np.linspace(0, np.pi, n))) / 2; L = [SHUT] * 5 + [(0, 0, TR * q) for q in e(4)] + [(0, FL * q, TR * (1 - q)) for q in e(7)] + [(END * q, FL * min(1, max(0, 1.6 - 1.6 * q)), 0) for q in e(18)] + [(END, 0, 0)] * 7; fr = {}
    for p in L: p = tuple(np.round(p, 2)); fr[p] = fr.get(p) or shot(P, 122, 8, (720, 720), 1.7, C, pose=p).convert('P', palette=Image.ADAPTIVE, colors=96)
    s = [fr[tuple(np.round(p, 2))] for p in L]; s += s[::-1]; s[0].save(os.path.join(D, 'opening.gif'), save_all=True, append_images=s[1:], duration=85, loop=0, optimize=True); print('opening.gif')
for k in sys.argv[1:] or ('shut', 'opening', 'views', 'helmet', 'mechanism', 'path', 'lock', 'gif'): globals()[k]()
