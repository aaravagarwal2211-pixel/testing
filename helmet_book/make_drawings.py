"""Draws every picture of the book from the real 3D parts.   python3 make_drawings.py            all of them, four at a time
python3 make_drawings.py name name ...   only these.   Needs cache/old_data.json and cache/new_data.json (python3 data.py old; python3 data.py new).
Every picture gets a small .json with its camera, so that book.py can put measurements exactly where they belong."""
import json, math, os, subprocess, sys, time
import numpy as np
from models import *
OUT = os.path.join(CACHE, 'pic'); J = lambda n: json.load(open(os.path.join(CACHE, n + '.json')))
WHITE, PALE, DECO, INNER, SOFT, METAL = (255, 255, 255), (240, 242, 245), (203, 210, 219), (218, 209, 236), (238, 230, 210), (208, 213, 221); BLUE, TEAL, ORANGE, YELLOW, SLATE, RED, GREEN, MOVES = (166, 199, 242), (163, 216, 214), (250, 200, 142), (251, 230, 152), (160, 169, 183), (226, 84, 72), (170, 217, 172), (253, 226, 221)
GHOST = dict(ink=(140, 156, 178), tone=.05, crease=.35, soft=.18)
starts = lambda k, *p: k.startswith(p)
PADS = ('Soft_Pad', 'Soft_Nape', 'Soft_Strip_Pad', 'Soft_Rear_Pad')


def old_all(d='0', extra=True):
    """the old helmet with its crank turned by d degrees, and the bought parts"""
    D = old(); T = J('old_data')['poses'][d]['M']; E = {k: v for k, v in np.load(os.path.join(CACHE, 'old_extra.npz')).items()}
    if extra: D.update({k[:-2]: (E[k], E[k[:-1] + 't'], E[k[:-1] + 'n']) for k in E if k.endswith('|v')})
    G = dict(face=('Jaw', 'Brow'), serv=('Link_Servo', 'Crank'), guid=('Link_Guide',), arm=('Servo_Arm',), rod=('Push_Rod',)); return {k: next((moved(p, np.array(T[g])) for g, w in G.items() if k.startswith(w)), p) for k, p in D.items()}


def new_all(pose='shut', pads=True):
    D = new(); T = J('new_data')['poses'][pose]; return {k: moved(p, np.array(T[k])) if k in T else p for k, p in D.items() if pads or not k.startswith(PADS)}


def color_old(k):
    if starts(k, 'Servo_Arm', 'Push_Rod', 'Crank'): return RED
    if starts(k, 'Link'): return ORANGE
    if starts(k, 'Servo_Frame', 'Servo_Plate'): return TEAL
    if starts(k, 'Servo'): return BLUE
    if starts(k, 'Fan_Seat', 'Glasses', 'Strap', 'Electronics'): return INNER
    if starts(k, 'Fan', 'Nano', 'fan'): return GREEN
    return DECO if starts(k, 'Mount', 'Pod', 'Tab') else PALE


def color_new(k):
    for c, p in ((SOFT, ('Soft',)), (METAL, ('Metal', 'Button')), (RED, ('Lock_Slide',)), (SLATE, ('Lock',)), (BLUE, ('Band', 'Side_Band')), (TEAL, ('Crown_Bracket', 'Side_Bracket', 'Cap')), (ORANGE, ('Back_Bracket', 'Knee_Rear')), (YELLOW, ('Knee_Strip',)), (GREEN, ('Stud_Base', 'Guide')), (INNER, ('Forehead_Rest', 'Glasses', 'Chin', 'Fan_Seat', 'Face_Spacer', 'Nape_Shelf')), (DECO, ('Mount', 'Pod', 'Tab', 'Ribbed', 'Plug', 'Vent'))):
        if k.startswith(p): return c
    return PALE


def save(name, im, R, centre, k, size, **more): os.makedirs(OUT, exist_ok=True); im.convert('RGB').save(os.path.join(OUT, name + '.png')); json.dump(dict(R=np.asarray(R).tolist(), centre=list(centre), k=k, size=list(size), px=list(im.size), **more), open(os.path.join(OUT, name + '.json'), 'w'))


def view_(name, D, az, el, centre, size, k, color=lambda q: WHITE, **more): im, q = draw(list(D.values()), az, el, centre, k, size, fill=[color(n) for n in D], **more); save(name, im, q['R'], centre, k, size); return im, q


def plain(helmet, az, el, centre, size, k=6.0): return lambda name: view_(name, old_all(extra=False) if helmet == 'old' else new_all(pads=False), az, el, centre, size, k)


def cover(helmet):
    """white lines on blueprint blue: the old one opens at the face, the new one at the back"""
    def run(name):
        paper, ink = (17, 52, 92), (232, 241, 250); D = old_all('101') if helmet == 'old' else new_all('up', pads=False); body = (27, 68, 114); hot = (66, 116, 172)
        col = (lambda k: hot if starts(k, 'Jaw', 'Brow', 'Link', 'Crank') else body) if helmet == 'old' else (lambda k: hot if J('new_data')['group'].get(k) else body)
        view_(name, D, *((42, 9, (0, 60, 48), (420, 440)) if helmet == 'old' else (138, 7, (0, 10, 48), (420, 440))), 4.6, col, paper=paper, ink=ink, tone=.34, weight=1.0)
    return run


def steps_old(d):
    def run(name): D = old_all(d); view_(name, D, 90, 0, (0, 100, 24), (470, 366), 3.4, lambda k: MOVES if starts(k, 'Jaw', 'Brow') else ORANGE if starts(k, 'Link') else RED if starts(k, 'Crank') else WHITE, weight=1.0)
    return run


def steps_new(pose, pull=False):
    def run(name): G = J('new_data')['group']; D = new_all(pose, pads=pose != 'shut' and pose != 'pull'); view_(name, D, 222, -3, tuple(np.array([0, -6, 58.0]) - 8 * cam(222, -3)[0]), (322, 412), 3.8, lambda k: RED if starts(k, 'Lock_Slide') else color_new(k) if not starts(k, 'Rear', 'Strip') and G.get(k) else MOVES if G.get(k) else SOFT if starts(k, 'Soft') else WHITE)
    return run


def travel(name):
    """side view: open helmet, the shut back piece as a ghost behind it"""
    a, _ = draw([p for p in new_all('shut', False).values()], 90, 0, (0, 4, 62), 4.0, (396, 420), fill=None, **GHOST); D = new_all('up'); G = J('new_data')['group']; im, q = draw(list(D.values()), 90, 0, (0, 4, 62), 4.0, (396, 420), fill=[RED if starts(k, 'Lock_Slide') else BLUE if starts(k, 'Band', 'Side_Band') else MOVES if G.get(k) else WHITE for k in D]); save(name, over(a, im, q['mask']), q['R'], (0, 4, 62), 4.0, (396, 420))


def xray(helmet, az, el, centre, size, k, only=None, without=()):
    """the shell as a ghost, the working parts in colour on top of it"""
    def run(name):
        D = old_all() if helmet == 'old' else new_all(pads=False); inside = (lambda q: starts(q, 'Servo', 'Push', 'Crank', 'Link', 'Glasses', 'Fan', 'Electronics', 'Nano', 'Strap')) if helmet == 'old' else (lambda q: starts(q, 'Band', 'Side_Band', 'Crown_Bracket', 'Side_Bracket', 'Back_Bracket', 'Knee', 'Lock', 'Stud', 'Guide', 'Chin', 'Glasses', 'Forehead_Rest', 'Fan_Seat', 'Nape_Shelf', 'Metal'))
        top = {q: p for q, p in D.items() if inside(q) and (only is None or only(q)) and not starts(q, *without)} if without else {q: p for q, p in D.items() if inside(q) and (only is None or only(q))}
        a, _ = draw([p for q, p in D.items() if not inside(q)], az, el, centre, k, size, **GHOST); im, q = draw(list(top.values()), az, el, centre, k, size, fill=[(color_old if helmet == 'old' else color_new)(n) for n in top]); save(name, over(a, im, q['mask'], .96), q['R'], centre, k, size)
    return run


def half(helmet, axis, limit, az, el, centre, size, k=5.0, glasses='Xreal'):
    """the helmet cut open: what lies behind the cut; the cut itself is drawn by book.py from the exact lines"""
    def run(name):
        n = np.eye(3)[axis]; D = old_all() if helmet == 'old' else new_all(); D = {q: clip(p, n, limit) for q, p in D.items()}; D = {q: p for q, p in D.items() if len(p[1])}; W = {q: clip(p, n, limit) for q, p in wearer(helmet).items() if q.startswith(glasses)}; D.update({q: p for q, p in W.items() if len(p[1])})
        view_(name, D, az, el, centre, size, k, lambda q: BLUE if starts(q, 'Xreal') else (color_old if helmet == 'old' else color_new)(q), tone=.16, ink=(70, 76, 88))
    return run


def drive(name):
    """the drive of the old helmet, side view, life size on paper"""
    D = {k: p for k, p in old_all().items() if k.endswith('_Left') and starts(k, 'Servo', 'Push', 'Crank', 'Link')}; a, _ = draw([p for k, p in old_all().items() if starts(k, 'Side_Left', 'Jaw')], 90, 0, (0, 48, 72), 11.0, (150, 172), **GHOST); im, q = draw([D[k] for k in D], 90, 0, (0, 48, 72), 11.0, (150, 172), fill=[color_old(k) for k in D]); save(name, over(a, im, q['mask']), q['R'], (0, 48, 72), 11.0, (150, 172))


OLD_PLACE = dict(Mount=(-385, 178), Brow=(-330, 78), Jaw=(-330, -72), Glasses_Guide=(-172, 92), Pod=(-172, 8), Tab=(-172, -58), Strap_Anchor=(-172, -120), Crown=(0, 176), Side=(0, -20), Fan_Seat=(182, 196), Fan=(240, 190), Rear=(206, 32), Nape=(206, -118), Electronics_Tray=(338, 96), Nano=(392, 96), Fan_Switch=(430, 96),
    Servo_Frame=(-372, -222), Servo_Plate=(-288, -222), Servo=(-212, -222), Servo_Arm=(-158, -222), Push_Rod=(-118, -222), Crank=(-76, -222), Crank_Cap=(-36, -222), Link_Servo=(18, -222), Link_Guide=(82, -222))          # millimetres to the right and up from the middle of the sheet


def exploded(helmet):
    def run(name):
        away = lambda k, T: np.array(max(((len(p), v) for p, v in T if k.startswith(p)), default=(0, (0, 0, 0)))[1], float) * ([-1, 1, 1] if k.endswith('_Right') else [1, 1, 1])
        if helmet == 'old':
            D = old_all(); twin = [k for k in D if k.endswith('_Left') and k[:-5] + '_Right' in D and not starts(k, 'Side', 'Crown', 'Mount')]; D = {k: p for k, p in D.items() if k not in twin}; az, el, C, size, k, col = 255, 14, (0, 0, 0), (930, 540), 4.2, color_old; R = cam(az, el); G = {}
            for q in D: G.setdefault(max((p for p in OLD_PLACE if q.startswith(p)), key=len), []).append(q)
            for g, qs in G.items():
                w = np.concatenate([D[q][0] for q in qs]) @ R.T; m = (w.min(0) + w.max(0)) / 2; d = (OLD_PLACE[g][0] - m[0]) * R[0] + (OLD_PLACE[g][1] - m[1]) * R[1]
                for q in qs: D[q] = (D[q][0] + d, D[q][1], D[q][2])
        else:
            sys.path[:0] = [os.path.join(NEW, 'checks')]; import pictures as P; D = {k: (p[0] + away(k, P.WHOLE), p[1], p[2]) for k, p in new_all().items() if '=' + k not in P.FAR}; az, el, C, size, k, col = 255, 14, (0, 30, 34), (1160, 640), 3.4, color_new
        im, q = draw(list(D.values()), az, el, C, k, size, fill=[col(n) for n in D], weight=.95); c = q['c'][::2, ::2]; names = list(D); np.savez_compressed(os.path.join(OUT, name + '_ids.npz'), ids=c.astype(np.int16)); save(name, im, q['R'], C, k, size, names=names, ids_per_mm=q['K'] / 2)
    return run


def parts_boxes():
    """simple boxes for the sensors of the idea sketch: (name, centre, size, turn about the vertical axis, tip)"""
    import manifold3d as mf; B = {}
    def box(name, at, size, az=0.0, tip=0.0, cut=4.0, lens=()):
        w, d, h = size; e = min(cut, d * .7); m = mf.Manifold.batch_hull([mf.Manifold.cube([w, d - e, h - 2 * cut], True).translate([0, -e / 2, 0]), mf.Manifold.cube([w - 2 * cut, d - e, h], True).translate([0, -e / 2, 0]), mf.Manifold.cube([w - 2 * cut - e, d, h - 2 * cut - e], True)]); L = [mf.Manifold.cylinder(dp, r / 2, r / 2, 48).rotate([-90, 0, 0]).translate([u, d / 2 - .5, v]) for u, v, r, dp in lens]
        for i, q in enumerate([m] + L): q = q.rotate([tip, 0, 0]).rotate([0, 0, -az]).translate(list(at)).to_mesh(); v, t = np.asarray(q.vert_properties)[:, :3].astype(float), np.asarray(q.tri_verts).astype(np.int64); B[name + ('' if i == 0 else '_Lens%d' % i)] = (v, t, corner_normals(v, t, 30))
    box('Sensor_Front', (0, 153, 104), (91, 17.5, 28), lens=((-37, 0, 13, 3), (0, 0, 10, 3), (37, 0, 13, 3))); box('Sensor_Heat', (0, 149, 133), (34, 17, 26), cut=3.5, lens=((0, 0, 15, 4),))
    for s, q in ((1, '_Left'), (-1, '_Right')): box('Sensor_Side' + q, (s * 126.5, 47, 54), (46, 7, 26), az=s * 90, cut=3.0)
    box('Sensor_Back', (0, -121.5, 40), (50, 10, 34), az=180, lens=((0, 0, 13, 3),)); return B


def idea(az, el, centre, size, k=4.2):
    def run(name): D = new_all(pads=False); B = parts_boxes(); D.update(B); view_(name, D, az, el, centre, size, k, lambda q: (40, 46, 58) if 'Lens' in q else RED if q == 'Sensor_Heat' else BLUE if q == 'Sensor_Front' else GREEN if q.startswith('Sensor_Side') else YELLOW if q == 'Sensor_Back' else WHITE)
    return run


def glasses(az, el, centre, size, k=11.0, without='Plug'):
    def run(name): D = {k: p for k, p in wearer().items() if k.startswith('Xreal') and not k.endswith(without)}; view_(name, D, az, el, centre, size, k, lambda q: BLUE if 'Lens' in q else PALE if 'Temple' in q or 'Hinges' in q else WHITE)
    return run


def glasses_in(name):
    """the new helmet cut at eye height, seen from above, with a 56 cm head as a ghost and the whole glasses on top of it"""
    C, size, k = (0, 25, 20), (280, 330), 6.0; n = np.eye(3)[2]; D = {q: clip(p, n, 30.0) for q, p in new_all().items()}; D = {q: p for q, p in D.items() if len(p[1])}; W = wearer(); a, _ = draw(list(D.values()), 0, 90, C, k, size, fill=[color_new(q) for q in D], tone=.12, ink=(120, 128, 142))
    hd = clip(W['Head'], n, 58.0); b, q = draw([hd], 0, 90, C, k, size, fill=[(236, 228, 220)], tone=.1, ink=(150, 140, 132)); a = over(a, b, q['mask'], .8); X = {q_: p for q_, p in W.items() if q_.startswith('Xreal')}; g, q = draw(list(X.values()), 0, 90, C, k, size, fill=[BLUE if 'Lens' in q_ else (120, 168, 226) for q_ in X], tone=.2, ink=(18, 52, 98)); save(name, over(a, g, q['mask']), q['R'], C, k, size)


SMALL = ('Side_Band_Left', 'Band_Left', 'Side_Bracket_Left', 'Crown_Bracket', 'Back_Bracket', 'Knee_Rear_Left', 'Knee_Strip_Left', 'Lock_Body_Left', 'Lock_Slide_Left', 'Lock_Cover_Left', 'Button_Left', 'Stud_Base_Left', 'Guide_Left', 'Cap_Left')
FACE = dict(Side_Bracket_Left=(-1, 0, 0), Crown_Bracket=(0, 0, 1), Back_Bracket=(0, 1, 0.12), Button_Left=(.973, .037, -.227), Cap_Left=(.897, -.378, .229), Lock_Slide_Left=(-.888, .112, .446), Knee_Rear_Left=(-.875, .442, .196), Lock_Body_Left=(-.888, .112, .446), Knee_Strip_Left=(-.875, .442, .196))          # looked at from this side; all others: from above, as they lie in the printer
def small(name):
    """the moving and locking parts one by one, long side level, for the full-size sheet"""
    import pickle; from shapely.geometry import MultiPoint; raw = pickle.load(open(os.path.join(NEW, 'checks', 'parts.pkl'), 'rb')); out = {}; os.makedirs(OUT, exist_ok=True)
    for k in SMALL:
        v, t = np.asarray(raw[k][0], float), np.asarray(raw[k][1], np.int64); w = np.array(FACE.get(k, raw[k][2]), float); w /= np.linalg.norm(w); h = np.array([0, 0, 1.0]) if abs(w[2]) < .9 else np.array([0, 1.0, 0]); a = np.cross(h, w); a /= np.linalg.norm(a); b = np.cross(w, a); p = np.stack([v @ a, v @ b], 1)
        q = np.array(MultiPoint(p).minimum_rotated_rectangle.exterior.coords)[:4]; e = q[1:3] - q[0:2]; e = e[np.argmax(np.linalg.norm(e, axis=1))]; g = math.atan2(e[1], e[0]); g -= math.pi * round(g / math.pi); a, b = a * math.cos(g) + b * math.sin(g), -a * math.sin(g) + b * math.cos(g); R = np.stack([a, b, w]); m = v @ R.T; lo, hi = m.min(0), m.max(0); size = hi - lo
        im, z = draw([(v, t, corner_normals(v, t, 30))], 0, 0, R.T @ ((lo + hi) / 2), 11.0, (size[0] + 3, size[1] + 3), fill=[color_new(k)], R=R, weight=1.0); im.convert('RGB').save(os.path.join(OUT, 'small_%s.png' % k)); json.dump(dict(R=R.tolist(), centre=(R.T @ ((lo + hi) / 2)).tolist(), k=11.0, size=[size[0] + 3, size[1] + 3], px=list(im.size), box=size.round(1).tolist()), open(os.path.join(OUT, 'small_%s.json' % k), 'w')); print(k, size.round(1))


JOBS = dict(small=small, cover_old=cover('old'), cover_new=cover('new'),
    old_front=plain('old', 0, 0, (0, 20, 22), (290, 336)), old_side=plain('old', 90, 0, (0, 29, 22), (330, 336)), old_back=plain('old', 180, 0, (0, 20, 22), (290, 336)), old_top=plain('old', 0, 90, (0, 29, 20), (290, 330)),
    new_front=plain('new', 0, 0, (0, 20, 22), (290, 336)), new_side=plain('new', 90, 0, (0, 25, 22), (336, 336)), new_back=plain('new', 180, 0, (0, 20, 22), (290, 336)), new_top=plain('new', 0, 90, (0, 25, 20), (290, 336)),
    old_step1=steps_old('0'), old_step2=steps_old('33'), old_step3=steps_old('101'), old_drive=drive, old_xray_side=xray('old', 270, 0, (0, 29, 22), (330, 336), 5.0), old_xray_back=xray('old', 180, 0, (0, 20, 22), (290, 336), 5.0), old_xray_top=xray('old', 0, 90, (0, 29, 20), (290, 330), 5.0), old_half=half('old', 0, .3, 90, 0, (0, 24, 14), (330, 356)), old_eye=half('old', 2, 30.0, 0, 90, (0, 29, 20), (280, 324)), old_exploded=exploded('old'),
    new_step1=steps_new('shut'), new_step2=steps_new('pull'), new_step3=steps_new('out'), new_step4=steps_new('up'), new_travel=travel, new_xray_side=xray('new', 90, 0, (0, 25, 22), (336, 336), 5.0), new_xray_back=xray('new', 180, 0, (0, 20, 22), (290, 336), 5.0), new_half=half('new', 0, .3, 90, 0, (0, 24, 14), (336, 356)), new_eye=half('new', 2, 30.0, 0, 90, (0, 25, 20), (280, 330)), aim_half=half('new', 0, .3, 90, 0, (0, 24, 14), (336, 356), glasses=('Xreal_Frame', 'Xreal_Lens')), aim_eye=half('new', 2, 30.0, 0, 90, (0, 25, 20), (280, 330), glasses=('Xreal_Frame', 'Xreal_Lens')), new_exploded=exploded('new'),
    idea_front=idea(38, 12, (0, 25, 14), (330, 376)), idea_back=idea(218, 10, (0, 20, 14), (330, 376)), idea_top=lambda n: view_(n, dict(new_all(pads=False), **parts_boxes()), 0, 90, (0, 25, 20), (290, 336), 4.0, lambda q: (40, 46, 58) if 'Lens' in q else RED if q == 'Sensor_Heat' else BLUE if q == 'Sensor_Front' else GREEN if q.startswith('Sensor_Side') else YELLOW if q == 'Sensor_Back' else WHITE),
    glasses_in=glasses_in, glasses_front=glasses(0, 0, (0, 60, 28), (182, 66), without=('Plug', 'Hinges')), glasses_side=glasses(90, 0, (0, 36, 28), (180, 66)), glasses_top=glasses(0, 90, (0, 36, 28), (182, 180)))
if __name__ == '__main__':
    n = sys.argv[1:]
    if len(n) == 1: t = time.time(); JOBS[n[0]](n[0]); print('%-16s %.0f s' % (n[0], time.time() - t), flush=True)
    else:
        todo, run, bad = list(n or JOBS), [], 0
        while todo or run:
            while todo and len(run) < 4: q = todo.pop(0); run.append((q, subprocess.Popen([sys.executable, os.path.abspath(__file__), q], env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))))
            time.sleep(.2); done = [r for r in run if r[1].poll() is not None]; run = [r for r in run if r[1].poll() is None]
            for q, p in done:
                if p.returncode: bad += 1; print('FAILED', q)
        print('done, %d failed' % bad); sys.exit(bool(bad))
