"""All pictures of the report.   python3 pictures.py scene.npz [names ...] renders the single frames, then   python3 pictures.py labels [names ...] puts them together with captions.
BLENDER_PY = python that has bpy (Blender as a module), WORK = folder for the single frames, SPP and SCALE = quality."""
from scene import *
import subprocess, tempfile
from PIL import Image, ImageDraw
from names import word, side, printed as print_list
PIC = os.path.join(ROOT, 'pictures'); WORK = os.environ.get('WORK', os.path.join(tempfile.gettempdir(), 'ronin_pictures')); os.makedirs(PIC, exist_ok=True); os.makedirs(WORK, exist_ok=True); NAMES = list(load(soft=True, metal=True)); INK, GREY = (28, 30, 34), (96, 101, 110)
MID_ = (12, FL, 0); font = view.font
def moves(p): return {k: matrix(k, *p).tolist() for k in NAMES if V.group(k)}
def shot(name, az, el, pose, centre, dist, w=1400, h=1400, **more): return dict(out=os.path.join(WORK, name + '.png'), az=az, el=el, centre=list(centre), dist=dist, lens=95, w=w, h=h, spp=int(os.environ.get('SPP', 64)), move=moves(pose) if isinstance(pose, tuple) else pose, **more)
def away(table):
    """exploded: [(start of the name, vector)]; the longest fitting start wins; mirrored on the right"""
    out = {}
    for k in NAMES:
        c = [(len(p), v) for p, v in table if k.startswith(p)]
        if c: M = np.eye(4); M[:3, 3] = np.array(max(c, key=lambda q: q[0])[1], float) * ([-1, 1, 1] if k.endswith('_Right') else [1, 1, 1]); out[k] = M.tolist()
    return out
w_ = lambda a, v=0: tuple(V.LW * a + V.LV * v)
WHOLE = [('Crown_Bracket', (0, -70, 42)), ('Metal_Crown_Axle', (52, -70, 42)), ('Side_Bracket', (0, -82, -4)), ('Cap', (52, 0, 0)), ('Metal_Front_Axle', (34, -82, -4)), ('Band', (0, -128, 30)), ('Side_Band', (0, -134, -6)), ('Back_Bracket', (0, -200, 30)), ('Metal_Back_Bracket_Axle', (52, -200, 30)),
    ('Rear_Shell', (0, -335, 10)), ('Vent', (0, -385, 10)), ('Vent_Slot', (20, -385, -8)), ('Metal_Rear_Screws', (0, -395, 10)), ('Soft_Rear_Trim', (0, -335, -34)), ('Soft_Nape', (0, -262, -104)), ('Soft_Rear_Pad', (0, -262, 6)), ('Soft_Strip_Pad', (10, -200, -66)), ('Nape_Shelf', (0, -262, -62)), ('Knee_Rear', (0, -215, -14)), ('Metal_Knee_Rear_Side_Axle', (34, -215, -14)), ('Metal_Knee_Rear_Axle', (0, -215, 44)), ('Metal_Knee_Rear_Screws', (36, -352, 10)),
    ('Strip', (75, -170, -70)), ('Knee_Strip', (38, -200, -66)), ('Metal_Strip_Screws', (112, -174, -70)), ('Soft_Strip_Trim', (75, -170, -100)), ('Button', (104, -128, -128)), ('Metal_Strip_Small', (104, -128, -128)), ('Lock_Body', (75, -22, -128)), ('Lock_Slide', (75, -60, -178)), ('Lock_Cover', (75, 2, -184)), ('Metal_Lock', (75, 2, -184)), ('Metal_Lock_Spring', (75, -40, -150)),
    ('Tray', (0, -62, -28)), ('Soft_Seal_Tray', (18, -62, -28)), ('Guide', (40, -112, -8)), ('Stud_Base', (40, 26, -88)), ('Metal_Stud', (66, 26, -88)), ('Metal_Stud_Screws', (58, 26, -88)), ('Soft_Seal_Crown', (0, -30, 8)), ('Metal_Crown_Rim', (0, -14, 34)), ('Metal_Side_Rim', (34, -20, 16)),
    ('Crown_L', (34, 40, 98)), ('Crown_R', (34, 40, 98)), ('Side_L', (34, 40, 0)), ('Side_R', (34, 40, 0)), ('Fan_Seat', (34, 40, 44)), ('Face_Spacer', (0, 150, 52)), ('Glasses_Guide', (0, 178, 0)), ('Chin_Mount', (0, 140, 24)), ('Chin_Cradle', (0, 205, 18)), ('Forehead_Rest', (0, 190, 45)), ('Soft_Pad_Forehead', (0, 190, 45)), ('Soft_Pad_Crown', (0, 175, 48)), ('Soft_Pad_Cheek', (0, 225, -95)), ('Soft_Seal_Brow', (0, 262, 58)), ('Jaw', (0, 345, 0)), ('Brow', (0, 345, 62)), ('Mount', (26, 440, 84)), ('Plug_Brow', (20, 452, 60)), ('Plug_Chin', (20, 430, -8)), ('Pod', (80, 90, -130)), ('Ribbed_Trim', (90, 90, -172)), ('Tab', (80, 30, -92)), ('Metal_Face', (80, 120, -20))]
SMALL = ('Strip', 'Knee', 'Lock', 'Button', 'Stud', 'Tray', 'Guide', 'Side_B', 'Cap', 'Metal', 'Soft', 'Vent_Slot', 'Pod', 'Tab', 'Ribbed', 'Fan_Seat', 'Chin_Mount', 'Glasses_Guide', 'Face_Spacer', 'Plug')
FAR = ['=' + k for k in NAMES if k.startswith(SMALL) and (k.endswith('_Left') or k + '_Right' in NAMES)]          # of the small pairs only the near one is shown;  =name: exactly this part
STACK = [('Button', w_(196)), ('Metal_Strip_Small', w_(196)), ('Strip', w_(150)), ('Soft_Strip_Trim', w_(150, 26)), ('Lock_Body', w_(52)), ('Metal_Lock_Spring', w_(27, 10)), ('Lock_Slide', w_(12, 16)), ('Lock_Cover', w_(-22)), ('Metal_Lock_Screws', w_(-48)), ('Metal_Stud', w_(-74)), ('Stud_Base', w_(-104)), ('Metal_Stud_Screws', w_(-88))]
LOCKSET = [k for k in NAMES if k.endswith('_Left') and k.startswith(('Strip', 'Lock', 'Button', 'Stud', 'Metal_Stud', 'Metal_Lock', 'Metal_Strip_Small', 'Soft_Strip_Trim'))]
STATIC = [k for k in NAMES if V.group(k) is None]; MOVING = [k for k in NAMES if V.group(k)]; BLUE, TEAL, ORANGE, YELLOW, GREEN = (.03, .20, .62), (.04, .40, .52), (.80, .30, .02), (.86, .52, .05), (.02, .30, .12)
XRAY = dict(Band=BLUE, Side_Band=BLUE, Crown_Bracket=TEAL, Side_Bracket=TEAL, Cap=TEAL, Back_Bracket=ORANGE, Knee_Rear=ORANGE, Knee_Strip=YELLOW, Lock_Body=(.10, .11, .13), Lock_Cover=(.10, .11, .13), Lock_Slide=(.62, .012, .01), Stud_Base=GREEN, Guide=GREEN)
PALE, DARK, PLUM, SAND = (.46, .47, .49), (.13, .135, .15), (.27, .16, .36), (.62, .52, .34); PRINTED = dict({k: PALE for k in ('Crown', 'Side', 'Jaw', 'Brow', 'Rear_Shell', 'Strip', 'Tray')}, **{k: DARK for k in ('Mount', 'Pod', 'Tab', 'Ribbed_Trim', 'Plug', 'Vent', 'Button')}, **{k: PLUM for k in ('Forehead_Rest', 'Glasses_Guide', 'Chin', 'Fan_Seat', 'Face_Spacer', 'Nape_Shelf')}, Soft=SAND, **XRAY)
SHELLS = [k for k in NAMES if k.startswith(('Rear_Shell', 'Tray_Right', 'Crown_L', 'Crown_R', 'Side_Right', 'Side_Left', 'Jaw', 'Brow', 'Mount', 'Pod_Right', 'Tab_Right', 'Strip_Right', 'Vent', 'Ribbed_Trim_Right', 'Soft_Rear_Trim', 'Soft_Strip_Trim_Right', 'Soft_Strip_Pad_Right', 'Plug'))]
WORKS = [k for k in NAMES if k.startswith(('Band', 'Crown_Bracket', 'Back_Bracket', 'Metal_Crown_Axle', 'Metal_Back_Bracket_Axle')) or (k.endswith('_Right') and k.startswith(('Side_Band', 'Side_Bracket', 'Cap', 'Knee', 'Lock_Slide', 'Lock_Body', 'Stud_Base', 'Guide', 'Metal_Stud', 'Metal_Knee_Rear_Axle', 'Metal_Front', 'Metal_Knee_Rear_Side')))]; SIDE_ = dict(w=1300, h=1300)
SHOTS = {q['out'].split(os.sep)[-1][:-4]: q for q in [
    shot('back_shut', 232, 5, SHUT, (0, 2, 24), 1010), shot('back_open', 212, -3, UP, (0, -18, 62), 1180, fill=.4, inner=1.5), shot('side_shut', 270, 0, SHUT, (0, 18, 62), 1230, **SIDE_), shot('side_open', 270, 0, UP, (0, 18, 62), 1230, **SIDE_), shot('rear_shut', 180, 3, SHUT, (0, -40, 52), 1230, **SIDE_), shot('rear_open', 180, -4, UP, (0, -40, 62), 1230, fill=.4, inner=1.5, **SIDE_), shot('front_shut', 312, 8, SHUT, (0, 4, 50), 1330, **SIDE_), shot('front_open', 312, 8, UP, (0, 4, 50), 1330, **SIDE_),
    *[shot('step%d' % i, 222, -3, p, (0, -12, 58), 1200, w=1000, h=1100, fill=.4, inner=1.2) for i, p in enumerate((PULL, OUT, MID_, UP), 1)],
    shot('near_lock', 255, -12, SHUT, (-112, 12, -42), 430, w=1200, h=900), shot('near_hinge', 228, 8, SHUT, (-104, -46, 4), 420, w=1200, h=900), shot('near_stud', 262, 0, UP, (-108, 8, -36), 470, w=1200, h=900), shot('near_inside', 137, -6, UP, (40, -30, 104), 760, w=1200, h=900, fill=.5, inner=1.5), shot('near_bands', 25, 30, UP, (0, -62, 182), 520, w=1200, h=900, fill=1.6), shot('near_strip', 128, -14, UP, (-128, -56, 44), 420, w=1200, h=900, fill=2.2, inner=1.0),
    shot('exploded', 255, 14, away(WHOLE), (0, 30, 34), 3400, w=3000, h=1700, hide=FAR, fit=.045, paint=PRINTED), shot('exploded_lock', 165, -4, away(STACK), tuple(V.LO + V.LW * 44 + np.array([0, -20, 12])), 1010, w=1900, h=1050, only=LOCKSET, fit=.05),
    shot('fit_shell', 284, 4, SHUT, (0, 10, 22), 1130, w=1200, h=1150, only=SHELLS), shot('fit_in', 284, 4, SHUT, (0, 10, 22), 1130, w=1200, h=1150, only=['Head', 'Xreal', 'Cable', 'Glasses_Guide', 'Forehead', 'Soft_Pad_Forehead', 'Soft_Pad_Crown', 'Chin', 'Nape', 'Soft_Nape'], paint=dict(PRINTED, Head=(.50, .45, .41), Xreal=(.012, .012, .014), Cable=(.70, .16, .01))), shot('fit_front', 356, 2, SHUT, (0, 12, 18), 1110, w=1200, h=1150, paint=dict(Head=(.42, .33, .27)), fill=.35),
    *[shot('shell%d' % i, 270, 4, p, (0, -4, 62), 1330, w=1100, h=1200, only=SHELLS) for i, p in enumerate((SHUT, MID_, UP), 1)], *[shot('works%d' % i, 270, 4, p, (0, -4, 62), 1330, w=1100, h=1200, only=WORKS, paint=XRAY) for i, p in enumerate((SHUT, MID_, UP), 1)], shot('near_panel', 186, 6, SHUT, (0, -100, 70), 640, w=1200, h=900), shot('ghost0', 270, 0, SHUT, (0, 8, 62), 1260, only=STATIC, **SIDE_), *[shot('ghost%d' % i, 270, 0, (a, FL, 0), (0, 8, 62), 1260, only=MOVING, **SIDE_) for i, a in enumerate((0, 5, 13, 23, END), 1)], shot('hero_front', 330, 4, SHUT, (0, 12, 18), 1110), shot('like_shut', 231, -9, SHUT, (0, 6, 14), 1090, roll=19, fill=.3, inner=.7), shot('like_open', 224, -9, UP, (0, -12, 52), 1290, roll=18, fill=.4, inner=1.5), *[shot(a + '_plain', *b) for a, b in (('back_shut', (232, 5, SHUT, (0, 2, 24), 1010)), ('back_open', (212, -3, UP, (0, -18, 62), 1180)))]]}
def pixel(p, j): return tuple(float(q) for q in pixels(p, j))
def ground(w, h): y = np.linspace(0, 1, h)[:, None, None]; a, b = np.array([248, 249, 251.]), np.array([224, 227, 231.]); return Image.fromarray(np.broadcast_to(a + (b - a) * y ** 1.3, (h, w, 3)).astype(np.uint8))
def frame(name, size=None):
    im = Image.open(os.path.join(WORK, name + '.png')).convert('RGBA'); g = ground(*im.size); g.paste(im, (0, 0), im); return g if size is None else g.resize(size, Image.LANCZOS)
def chip(im, text, size=30, at=(24, 22)): d = ImageDraw.Draw(im); f = font(size); b = d.textbbox((0, 0), text, font=f); d.text(at, text, fill=INK, font=f); return im
def grid(ims, cols, gap=10, bg=(255, 255, 255)):
    w, h = ims[0].size; s = Image.new('RGB', (w * cols + gap * (cols - 1), h * -(-len(ims) // cols) + gap * (-(-len(ims) // cols) - 1)), bg); [s.paste(m, ((i % cols) * (w + gap), (i // cols) * (h + gap))) for i, m in enumerate(ims)]; return s
def save(im, name, q=90): p = os.path.join(PIC, name); im.convert('RGB').save(p, quality=q); print(name, im.size, '%.0f kB' % (os.path.getsize(p) / 1000), flush=True)
def leader(d, a, b, text, r=19, f=26, side=None):
    """thin line from the part (a) to a numbered dot (b)"""
    d.line([a, b], fill=(255, 255, 255), width=6); d.ellipse([a[0] - 7, a[1] - 7, a[0] + 7, a[1] + 7], fill=(255, 255, 255)); d.line([a, b], fill=INK, width=2); d.ellipse([a[0] - 4, a[1] - 4, a[0] + 4, a[1] + 4], fill=INK); d.ellipse([b[0] - r, b[1] - r, b[0] + r, b[1] + r], fill=(255, 255, 255), outline=INK, width=3); d.text(b, text, fill=INK, font=font(f), anchor='mm')
def tag(d, a, b, text, f=26, anchor='lm'):
    """thin line from the part (a) to a word (b)"""
    d.line([a, b], fill=(255, 255, 255), width=6); d.line([a, b], fill=INK, width=2); d.ellipse([a[0] - 5, a[1] - 5, a[0] + 5, a[1] + 5], fill=(255, 255, 255), outline=INK, width=2); x0, y0, x1, y1 = d.textbbox(b, text, font=font(f), anchor=anchor); d.rounded_rectangle([x0 - 10, y0 - 7, x1 + 10, y1 + 7], 8, fill=(255, 255, 255), outline=(190, 194, 200), width=1); d.text(b, text, fill=INK, font=font(f), anchor=anchor)
P_ = {}
def parts():
    if not P_: P_.update(load(soft=True, metal=True))
    return P_
def named(k, names): return any(k == q[1:] if q[0] == '=' else k.startswith(q) for q in names)          # the same rule as in render.py
def shown(j): return [k for k in NAMES if (not j.get('only') or named(k, j['only'])) and not named(k, j.get('hide', []))]
def fit(j):
    """moves the camera so that everything shown fills the picture, with this share of it free at the edges"""
    V_ = []
    for k in shown(j):
        m = parts()[k]
        M = np.array(j['move'].get(k, np.eye(4))); V_.append(tris(m)[0][::7] @ M[:3, :3].T + M[:3, 3])
    v = np.concatenate(V_); free = j.pop('fit'); a, e = math.radians(j['az']), math.radians(j['el']); d = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)]); r = np.cross([0, 0, 1.0], d); r /= np.linalg.norm(r); u = np.cross(d, r)
    for _ in range(12):
        x, y = pixels(v, j); s_ = max(np.ptp(x) / j['w'], np.ptp(y) / j['h']) / (1 - 2 * free); mm = j['dist'] * 36 / j['lens'] / max(j['w'], j['h']); j['centre'] = (np.array(j['centre']) + r * ((x.max() + x.min() - j['w']) / 2 * mm) - u * ((y.max() + y.min() - j['h']) / 2 * mm)).tolist(); j['dist'] *= s_
    return j
def pixels(p, j):
    """where points of the model lie in the picture"""
    a, e = math.radians(j['az']), math.radians(j['el']); d = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)]); r = np.cross([0, 0, 1.0], d); r /= np.linalg.norm(r); u = np.cross(d, r); q = np.asarray(p, float) - (np.array(j['centre']) + d * j['dist']); k = j['lens'] / 36 * max(j['w'], j['h']) / -(q @ d); t = math.radians(j.get('roll', 0)); r, u = math.cos(t) * r - math.sin(t) * u, math.sin(t) * r + math.cos(t) * u; return j['w'] / 2 + q @ r * k, j['h'] / 2 - q @ u * k
def job(n):
    j = dict(SHOTS[n]); return fit(j) if 'fit' in j else j
def render(npz, names, scale=1.0):
    J = [job(n) for n in names]
    for j in J: j['w'], j['h'] = int(j['w'] * scale), int(j['h'] * scale)
    p = os.path.join(WORK, 'jobs_%d.json' % os.getpid()); json.dump(dict(npz=[os.path.abspath(q) for q in npz.split(',')], threads=int(os.environ.get('THREADS', 0)), plain=all(n.endswith('_plain') for n in names), jobs=J), open(p, 'w')); r = subprocess.run([os.environ['BLENDER_PY'], '-W', 'ignore', os.path.join(HERE, 'render.py'), p], capture_output=True, text=True); print('\n'.join(q for q in r.stdout.splitlines() if q.endswith(' s')), r.stderr[-1500:] if r.returncode else '', flush=True)

# ---------------------------------------------------------------------------------------------- captions, arrows, numbers
RED = (200, 30, 24); flip = lambda p: np.asarray(p, float) * [-1, 1, 1]; where = lambda k, p, pose: (lambda M: M[:3, :3] @ np.asarray(p, float) + M[:3, 3])(matrix(k, *pose))
def view_(name, w):
    """the frame, w dots wide, and where a point of the model lies in it"""
    j = job(name); return frame(name, (w, round(w * j['h'] / j['w']))), lambda p: np.array(pixel(p, j)) * w / j['w']
def arrow(im, pts, width=11, col=RED):
    """arrow along a line of points, with a white rim"""
    p = [np.asarray(q, float) for q in pts]; d = ImageDraw.Draw(im); u = p[-1] - p[-2]; u /= np.linalg.norm(u); n = np.array([-u[1], u[0]]); L = width * 3.0
    for g, c in ((5, (255, 255, 255)), (0, col)):
        body = [tuple(q) for q in p[:-1]] + [tuple(p[-1] - u * (L - 2))]; d.line(body, fill=c, width=width + 2 * g, joint='curve'); r = (width + 2 * g) / 2; d.ellipse([body[0][0] - r, body[0][1] - r, body[0][0] + r, body[0][1] + r], fill=c); e = g * 1.6; d.polygon([tuple(q) for q in (p[-1] + u * e * 1.3, p[-1] - u * (L + g) + n * (width * 1.5 + e), p[-1] - u * (L + g) - n * (width * 1.5 + e))], fill=c)
def caption(im, title, text='', size=34):
    """white strip under a picture with one or two lines"""
    h = int(size * 1.9 + (size * 1.25 * len(text.split('\n')) if text else 0)); out = Image.new('RGB', (im.size[0], im.size[1] + h), (255, 255, 255)); out.paste(im, (0, 0)); d = ImageDraw.Draw(out); d.text((6, im.size[1] + size * .35), title, fill=INK, font=font(size)); d.multiline_text((6, im.size[1] + size * 1.65), text, fill=GREY, font=font(int(size * .8)), spacing=size * .3) if text else None; return out
def legend(im, words, cols, size=25, signs=None):
    """numbers and names in columns under a picture"""
    rows = -(-len(words) // cols); h = int(rows * size * 1.75 + size * 1.2); out = Image.new('RGB', (im.size[0], im.size[1] + h), (255, 255, 255)); out.paste(im, (0, 0)); d = ImageDraw.Draw(out); w = im.size[0] / cols
    for i, t in enumerate(words): x, y = 26 + (i // rows) * w, im.size[1] + size * 1.3 + (i % rows) * size * 1.75; r = size * .72; d.ellipse([x - r + 14, y - r, x + r + 14, y + r], outline=INK, width=2); d.text((x + 14, y), signs[i] if signs else str(i + 1), fill=INK, font=font(int(size * .8)), anchor='mm'); d.text((x + 46, y), t, fill=INK, font=font(size), anchor='lm')
    return out
def middle(k, table): m = parts()[k].bounding_box(); return (np.array(m[:3]) + m[3:]) / 2 + np.array(away(table).get(k, np.eye(4).tolist()))[:3, 3]
def sign(k, rows): return 'ABCDEFGHIJ'[[q[0] for q in rows if q[0].startswith(('Metal', 'Soft'))].index(k)] if k.startswith(('Metal', 'Soft')) else str(V.number(k))          # number of the print file; a letter for what is bought
def numbers(im, at, table, rows):
    """a number at each part; a fourth entry 'on' moves the dot from the empty middle of the part to its nearest plastic, 'one' to the nearest screw of a set"""
    d = ImageDraw.Draw(im)
    for i, (k, (dx, dy), _, *on) in enumerate(rows, 1):
        p = middle(k, table)
        if on == ['one']: q = parts()[k].decompose(); big = max(e.volume() for e in q); b = at(p) + np.array([dx, dy]); p = min([np.array(e.bounding_box()).reshape(2, 3).mean(0) + p - np.array(parts()[k].bounding_box()).reshape(2, 3).mean(0) for e in q if e.volume() > .6 * big], key=lambda e: np.linalg.norm(at(e) - b))
        elif on: v = tris(parts()[k])[0] + np.array(away(table).get(k, np.eye(4).tolist()))[:3, 3]; q = np.stack([at(e) for e in v]); p = v[np.argmin(np.linalg.norm(q - at(p), axis=1))]
        a = at(p); leader(d, tuple(a), (a[0] + dx, a[1] + dy), sign(k, rows))
def c_open_shut(): save(grid([chip(view_(n, 1200)[0], t, 44, (34, 28)) for n, t in (('like_shut', 'Shut'), ('like_open', 'Open'))], 2), 'shut_and_open.jpg')
def c_title(): save(grid([chip(view_(n, 800)[0], t, 36, (26, 22)) for n, t in (('like_shut', 'The new back, shut'), ('like_open', 'Open'), ('hero_front', 'The face stays'))], 3), 'title.jpg')
def c_plain(): save(grid([chip(view_(n + '_plain', 1200)[0], t, 44, (34, 28)) for n, t in (('back_shut', 'Shut, plain print'), ('back_open', 'Open, plain print'))], 2), 'plain_print.jpg')
def c_sides(): save(grid([chip(view_(n + e, 800)[0], t + ', ' + w, 32, (24, 20)) for e, w in (('_shut', 'shut'), ('_open', 'open')) for n, t in (('side', 'Side'), ('rear', 'Back'), ('front', 'Front'))], 3), 'all_sides.jpg')
def c_steps():
    A = [view_('step%d' % i, 640) for i in (1, 2, 3, 4)]; im, at = A[0]; tab = V.LO + V.LV * 25 + V.LW * 6
    arrow(im, [at(flip(tab + V.LV * e)) for e in (16, 48)]); im, at = A[1]; tip = V.LO + V.LW * 12 + V.LU * 34; q, e = [where('Strip_Left', tip, (0, b, 0)) for b in (FL, FL + 1)]; u = (e - q) / np.linalg.norm(e - q); arrow(im, [at(flip(q + u * b)) for b in (7, 80)]); im, at = A[2]; p = np.array([0, -140.0, 62]); arrow(im, [at(where('Rear_Shell', p, (a, 0, 0)) + [0, -10, 0]) for a in np.linspace(.5, 13, 14)])
    T = (('1  Pull both red tabs', 'The slides let go of the studs.'), ('2  Swing the strips out', 'About %d degrees each.' % FL), ('3  Push the back piece up', 'It goes back first, then up.'), ('4  It clicks and stays up', 'To shut: pull down, press strips in.')); save(grid([caption(im, *t, 33) for (im, _), t in zip(A, T)], 4, 12), 'how_it_opens.jpg')
def guide_middle(): b = parts()['Guide_Left'].bounding_box(); return (np.array(b[:3]) + b[3:]) / 2
def c_mechanism():
    A = []
    for i, p in enumerate((SHUT, MID_, UP), 1):
        a, at = view_('shell%d' % i, 860); s, m = [Image.open(os.path.join(WORK, n + '%d.png' % i)).convert('RGBA').resize(a.size, Image.LANCZOS) for n in ('shell', 'works')]; g = ground(*a.size); g.paste(s, (0, 0), s.split()[3].point(lambda q: int(q * .30))); g.paste(m, (0, 0), m); A.append((g, at, p))
    mid = lambda a, b, x: np.array([-x, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2]); L = V.LINK; T = lambda i, k, p, q, t, anchor='lm': tag(ImageDraw.Draw(A[i][0]), tuple(A[i][1](where(k, p, A[i][2]))), q, t, 25, anchor)
    T(0, 'Band_Right', mid(L['A1'], L['B1'], 16), (596, 128), 'middle bands (2)', 'mm'); T(0, 'Side_Band_Right', mid(L['A2'], L['B2'], 80), (392, 640), 'side band', 'rm'); T(0, 'Crown_Bracket', (-14, -47, 161), (392, 150), 'bracket in the crown', 'rm'); T(0, 'Side_Bracket_Right', (-84, -22, 82), (330, 470), 'side bracket', 'rm'); T(0, 'Back_Bracket', (-10, -99, 84), (664, 250), 'back bracket', 'lm'); T(0, 'Knee_Strip_Right', flip(V.HA + V.KA * 4), (640, 730), 'knee hinge', 'lm'); T(0, 'Lock_Slide_Right', flip(V.LO + V.LV * 22), (470, 880), 'lock with red tab', 'mm')
    T(1, 'Stud_Base_Right', flip(V.LO), (250, 905), 'steel stud', 'mm'); T(1, 'Lock_Body_Right', flip(V.LO + V.LV * 13 + V.LU * -9), (560, 800), 'strip swings out', 'lm'); T(2, 'Guide_Right', flip(guide_middle()), (470, 850), 'guide for the strip', 'mm'); T(2, 'Side_Band_Right', (-80, *L['A2']), (330, 440), 'clicks here and stays up', 'rm')
    save(grid([caption(g, t, w, 34) for (g, _, _), t, w in zip(A, ('Shut', 'On the way', 'Open'), ('Locks hold strips and back piece.', 'Strips out. The bands guide the back piece.', 'A springy finger holds it. No motor.'))], 3, 12), 'mechanism.jpg')
def c_path():
    F_ = [Image.open(os.path.join(WORK, 'ghost%d.png' % i)).convert('RGBA') for i in range(6)]; j = job('ghost0'); w = 1300; size = (w, round(w * j['h'] / j['w'])); F_ = [f.resize(size, Image.LANCZOS) for f in F_]; g = ground(*size); fade = lambda im, a: g.paste(im, (0, 0), im.split()[3].point(lambda q: int(q * a)))
    fade(F_[0], 1); fade(F_[1], .55); [fade(F_[i], a) for i, a in ((2, .30), (3, .34), (4, .42))]; fade(F_[5], 1); at = lambda p: np.array(pixel(p, j)) * w / j['w']; d = ImageDraw.Draw(g)
    for k, p in (('Rear_Shell', (0, -128.0, 30.0)), ('Rear_Shell', (0, -44.0, 166.0))): arrow(g, [at(where(k, p, (a, 0, 0))) for a in np.linspace(0, END, 40)], 8)
    save(caption(g, 'The path is always the same: a little back, then up, then it tips over the crown', '', 32), 'path.jpg')
def ids(j, ks, q=.5):
    """which of the parts ks is seen at each dot of the picture (q: smaller than the picture), -1 = paper"""
    w, h = int(j['w'] * q), int(j['h'] * q); zb, nb, cb = np.full(w * h, -1e9, np.float32), np.zeros(w * h * 3, np.float32), np.full(w * h, -1, np.int32); ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p); a, e = math.radians(j['az']), math.radians(j['el']); d = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])
    for i, k in enumerate(ks): v, t = tris(parts()[k]); M = np.array(j['move'].get(k, np.eye(4))); v = v @ M[:3, :3].T + M[:3, 3]; x, y = pixels(v, j); f = np.ascontiguousarray(np.stack([x * q, y * q, 1e6 / (j['dist'] - (v - j['centre']) @ d)], 1)[t], np.float32); n = np.zeros_like(f); c = np.full(len(t), i, np.int32); view.L.rast(ptr(f), ptr(n), ptr(c), ctypes.c_long(len(t)), w, h, ptr(zb), ptr(nb), ptr(cb))
    return cb.reshape(h, w)
def places(I, items, r, far=150, keep=40, tries=400):
    """a free place for a number near every part: [(dot on the part, middle of the number)].  I: from ids(); items: numbers in I that belong to one label.  Short lines, that cross neither each other nor another number nor, if possible, another part"""
    from scipy.ndimage import distance_transform_edt as edt
    g = np.random.default_rng(4); h, w = I.shape; gap = edt(I < 0); C = []; ang = np.radians(np.arange(0, 360, 12)); rad = np.arange(r + 9, far, 7.0); step = (np.stack([np.cos(ang), np.sin(ang)], 1)[:, None] * rad[None, :, None]).reshape(-1, 2)
    for n, i in enumerate(items):
        m = I == i; y, x = np.nonzero(m); lo = np.array([x.min(), y.min()]) - 1; e = edt(np.pad(m[y.min():y.max() + 1, x.min():x.max() + 1], 1)); q = np.argwhere(e >= min(e.max() * .7, 9.0))[:, ::-1] + lo; q = q[g.choice(len(q), min(len(q), 500), replace=False)]; A = [q[np.argmin(np.abs(q - q.mean(0)).sum(1))]]
        while len(A) < min(16, len(q)): A.append(q[np.argmax(np.min([np.abs(q - a).sum(1) for a in A], 0))])
        for a in A:
            c = a + step; ok = (c > r + 6).all(1) & (c[:, 0] < w - r - 6) & (c[:, 1] < h - r - 6); c = c[ok]; c = c[gap[c[:, 1].astype(int), c[:, 0].astype(int)] > r + 3]
            if not len(c): continue
            s_ = np.linspace(0, 1, 40)[None, :, None]; l = (a + (c - a)[:, None] * s_).astype(int); on = I[l[..., 1], l[..., 0]]; cost = np.linalg.norm(c - a, axis=1) / r + .5 * ((on >= 0) & (on != i)).sum(1); o = np.argsort(cost)[:keep]; C += [(cost[z], n, *a, *c[z]) for z in o]
    C = np.array(sorted(C)); C = np.concatenate([C[C[:, 1] == n][:keep] for n in range(len(items))]); who, a, b = C[:, 1].astype(int), C[:, 2:4], C[:, 4:6]; side = lambda p, q, c: (q[..., 0] - p[..., 0]) * (c[..., 1] - p[..., 1]) - (q[..., 1] - p[..., 1]) * (c[..., 0] - p[..., 0]); a1, b1, a2, b2 = a[:, None], b[:, None], a[None], b[None]
    near = lambda p, q, c: np.linalg.norm(c - (p + (q - p) * np.clip(((c - p) * (q - p)).sum(-1, keepdims=True) / ((q - p) ** 2).sum(-1, keepdims=True), 0, 1)), axis=-1); no = (np.linalg.norm(b1 - b2, axis=-1) < 2 * r + 6) | ((side(a1, b1, a2) * side(a1, b1, b2) < 0) & (side(a2, b2, a1) * side(a2, b2, b1) < 0)); x_ = near(a1, b1, b2) < r + 5; no |= x_ | x_.T | (near(a1, b1, a2) < 6) | (near(a1, b1, a2) < 6).T; no[who[:, None] == who[None]] = False; rows = [np.nonzero(who == n)[0] for n in range(len(items))]; best = (1e9, None)
    for _ in range(tries):
        take = {}
        for n in g.permutation(len(items)):
            ok = [z for z in rows[n] if not no[z, list(take.values())].any()] if take else rows[n]
            if len(ok): take[n] = ok[0]
        for _ in range(3):
            for n in range(len(items)): rest = [z for q, z in take.items() if q != n]; ok = [z for z in rows[n] if not no[z, rest].any()]; take.update({n: ok[0]} if ok else {})
        cost = sum(C[z, 0] for z in take.values()) + 200 * (len(items) - len(take)); best = min(best, (cost, take), key=lambda q: q[0])
    return [(tuple(a[best[1][n]]), tuple(b[best[1][n]])) if n in best[1] else None for n in range(len(items))]
def count(k): return ' x%d' % k if k > 1 else ''
def legend_all(im, cols=4, size=31, grey=()):
    """numbers, names and how many to print, in columns under a picture"""
    L = {}; [L.setdefault(V.number(k), [k.replace('_Left', '').replace('_Right', ''), 0]) for k in print_list()]
    for k, d in print_list().items(): L[V.number(k)][1] += d['count']
    rows = -(-len(L) // cols); h = int(rows * size * 1.72 + size * 1.0); out = Image.new('RGB', (im.size[0], im.size[1] + h), (255, 255, 255)); out.paste(im, (0, 0)); d = ImageDraw.Draw(out); w = im.size[0] / cols
    for i, (n, (k, c)) in enumerate(sorted(L.items())):
        x, y = 34 + (i // rows) * w, im.size[1] + size * 1.25 + (i % rows) * size * 1.72; r = size * .76; ink = GREY if n in grey else INK; d.ellipse([x - r + 18, y - r, x + r + 18, y + r], outline=ink, width=3); d.text((x + 18, y), str(n), fill=ink, font=font(int(size * .84)), anchor='mm'); d.text((x + 56, y), word(k) + count(c), fill=ink, font=font(size), anchor='lm')
    return out
def c_exploded():
    im, at = view_('exploded', 3000); j = job('exploded'); ks = shown(j); I = ids(j, ks); size = np.bincount(I[I >= 0], minlength=len(ks)); best = {}
    for i, k in enumerate(ks):
        if not k.startswith(('Metal', 'Soft')) and size[i] and size[i] > best.get(V.number(k), (0, 0))[0]: best[V.number(k)] = (size[i], i)
    d = ImageDraw.Draw(im); P = places(I, [i for _, (_, i) in sorted(best.items())], 15)
    for (n, _), p in zip(sorted(best.items()), P):
        if p: leader(d, tuple(2 * q for q in p[0]), tuple(2 * q for q in p[1]), str(n), r=30, f=33)
        else: print('no room for number', n)
    missing = sorted({V.number(k) for k in print_list()} - set(best)); print('not drawn:', missing); d.text((34, 30), 'Every printed part.  The numbers are the numbers in front of the STL files.', fill=INK, font=font(40)); d.text((34, 84), 'Not printed: screws (silver and black), foam and rubber trim (sand).  Of small pairs only one is drawn.  6 and 18 are on the parts sheet.', fill=GREY, font=font(31)); save(legend_all(im, grey=missing), 'exploded_helmet.jpg')
def c_parts():
    """every print file as it lies in the printer, with its settings"""
    import pickle
    from concurrent.futures import ProcessPoolExecutor
    L = {}; [L.setdefault(V.number(k), []).append(k) for k in print_list()]; w, h, cols, top = 372, 404, 8, 150; rows = -(-len(L) // cols); out = Image.new('RGB', (cols * w + 24, top + rows * h + 20), (255, 255, 255)); d = ImageDraw.Draw(out)
    d.text((26, 22), 'Every file as it lies in the printer.  Supports: off for all of them.', fill=INK, font=font(42)); x = 28
    for c, t in ((LIE['shell'], 'folder shell_3_walls: 3 walls, 15 % infill'), (LIE['solid'], 'folder solid_6_walls: 6 walls, 100 % infill'), (LIE['feet'], 'thin feet and ribs in the file: snap them off after printing')): d.rounded_rectangle([x, 92, x + 34, 122], 6, fill=tuple(int(.78 * q) for q in c)); d.text((x + 46, 107), t, fill=INK, font=font(29), anchor='lm'); x += 100 + d.textlength(t, font=font(29))
    with ProcessPoolExecutor(3) as ex: ims = list(ex.map(lying, [ks[0] for _, ks in sorted(L.items())]))
    for i, ((n, ks), im) in enumerate(zip(sorted(L.items()), ims)):
        x, y = 12 + (i % cols) * w, top + (i // cols) * h; q = print_list()[ks[0]]; out.paste(im, (x + 6, y)); f = 20; name = ks[0].replace('_Left', '').replace('_Right', ''); d.rounded_rectangle([x + 5, y, x + w - 7, y + h - 12], 12, outline=(208, 212, 218), width=2); d.ellipse([x + 16, y + 10, x + 62, y + 56], fill=(255, 255, 255), outline=INK, width=3); d.text((x + 39, y + 33), str(n), fill=INK, font=font(25), anchor='mm')
        d.text((x + 18, y + 294), name, fill=INK, font=font(25)); d.text((x + 18, y + 326), ('_Left and _Right' if len(ks) > 1 else 'print %d' % q['count'] if q['count'] > 1 else 'one file') + ('.  Brim' if q.get('brim') else ''), fill=(190, 40, 30) if q.get('brim') else INK, font=font(f)); d.text((x + 18, y + 354), '%.0f x %.0f x %.0f mm' % tuple(q['size']) + ('   %.*f g each' % (q['grams'] < 10, q['grams']) if 'grams' in q else ''), fill=GREY, font=font(f))
    q = print_list().values(); n = sum(e['count'] for e in q); T = json.load(open(os.path.join(ROOT, 'print_parts', 'parts_index.json'))).get('total'); x, y = 12 + (len(L) % cols) * w + 18, top + (rows - 1) * h + 30
    if len(L) % cols and T: d.multiline_text((x, y), 'Together\n%d pieces from %d files\n%d g of PLA, %d hours of printing\nsupports: none\nthin feet and ribs: %.0f g' % (n, len(q), T['grams'], T['hours'], T['feet']), fill=INK, font=font(30), spacing=16)
    save(out, 'parts_sheet.jpg')
LIE = dict(shell=(168, 173, 180), solid=(222, 156, 74), feet=(206, 52, 36), bed=(206, 216, 230))
def lying(k, w=360, h=286):
    """one part on the bed, the snap-off feet in red"""
    import pickle
    j = V.named(k) if k.endswith(('_Left', '_Right')) else k; v, t, up, n = pickle.load(open(os.path.join(HERE, 'parts.pkl'), 'rb'))[j]; M = V.Q.frame(np.asarray(up, float) / np.linalg.norm(up)); P = [(v @ M.T, t.astype(np.int64), LIE['solid' if V.folder(j)[1] == 'o' else 'shell'])]; e = pickle.load(open(os.path.join(HERE, 'feet.pkl'), 'rb')).get(j); P += [(e[0] @ M.T, e[1].astype(np.int64), LIE['feet'])] if e else []
    a = np.concatenate([q[0] for q in P]); lo, hi = a.min(0), a.max(0); g = max(4, .06 * np.ptp(a, axis=0).max()); bed = tris(mf.Manifold.cube([hi[0] - lo[0] + 2 * g, hi[1] - lo[1] + 2 * g, .6 + .004 * g]).translate([lo[0] - g, lo[1] - g, lo[2] - .62 - .004 * g])); P.append((*bed, LIE['bed'])); best = (0, None); a = np.concatenate([a, bed[0]])
    for az in range(0, 360, 30):
        im = view.render([p[:3] for p in P[:-1]], az, 26, size=(90, 72), scale=60 / np.ptp(a, axis=0).max(), centre=(lo + hi) / 2, ss=1, bg=(255, 255, 255)); s_ = (np.asarray(im).min(2) < 235).sum(); best = max(best, (s_, az))
    R = view.cam(best[1], 26); q = (a - (lo + hi) / 2) @ R.T; sc = min((w - 16) / np.ptp(q[:, 0]), (h - 46) / np.ptp(q[:, 1])); c = (lo + hi) / 2 + R.T @ np.array([(q[:, 0].max() + q[:, 0].min()) / 2, (q[:, 1].max() + q[:, 1].min()) / 2, 0]); return view.render(P, best[1], 26, size=(w, h), scale=sc, centre=c, bg=(255, 255, 255)).convert('RGB')
LOCK_ROWS = [('Button_Left', (30, -70), 'Round button (cap)'), ('Metal_Strip_Small_Left', (40, 60), 'M3 x 8 button head'), ('Strip_Left', (60, -90), 'Side strip'), ('Soft_Strip_Trim_Left', (-70, 80), 'Rubber edge trim', 'on'), ('Lock_Body_Left', (-20, -100), 'Lock body, glued into the strip'), ('Metal_Lock_Spring_Left', (20, 90), 'Spring from a ball pen'), ('Lock_Slide_Left', (-60, 80), 'Red slide with pull tab'), ('Lock_Cover_Left', (100, -120), 'Lock cover'), ('Metal_Lock_Screws_Left', (-70, 60), 'M3 x 6 (4)', 'one'), ('Metal_Stud_Left', (50, -90), 'Steel stud, M5 x 20'), ('Metal_Stud_Screws_Left', (-80, 60), 'M3 x 10 countersunk (2)', 'one'), ('Stud_Base_Left', (-60, -60), 'Wedge base on the front')]
def c_lock(): im, at = view_('exploded_lock', 1900); numbers(im, at, STACK, LOCK_ROWS); save(legend(im, [q[2] for q in LOCK_ROWS], 3, signs=[sign(q[0], LOCK_ROWS) for q in LOCK_ROWS]), 'exploded_lock.jpg')
def c_close(): save(grid([caption(view_(n, 800)[0], t, '', 28) for n, t in (('near_lock', 'Lock: red tab, silver button, rubber trim'), ('near_hinge', 'Knee hinge: two and two screws, tight line'), ('near_panel', 'Raised panel with air grille'), ('near_stud', 'Open: steel stud on its recess plate'), ('near_strip', 'Open: lock inside the strip'), ('near_bands', 'Open: the two middle bands'))], 3, 12), 'close_ups.jpg')
def c_glasses():
    """head and glasses inside the shut helmet: shell see-through from the side, as it is from the front, and what one eye sees"""
    a, at = view_('fit_shell', 1060); s, m = [Image.open(os.path.join(WORK, n + '.png')).convert('RGBA').resize(a.size, Image.LANCZOS) for n in ('fit_shell', 'fit_in')]; g = ground(*a.size); g.paste(m, (0, 0), m); g.paste(s, (0, 0), s.split()[3].point(lambda q: int(q * .26))); d = ImageDraw.Draw(g)
    D = np.load(os.environ['WEARER']); mean = lambda n: D[n + '|v'].mean(0); arm = D['Xreal_Temple_Socket|v']; arm = arm[arm[:, 1] > arm[:, 1].max() - 45].mean(0)
    for p, q, t, an in ((arm, (.17, .575), 'XREAL One', 'mm'), (middle('Glasses_Guide_Right', []), (.62, .20), 'guide for the temple', 'mm'), (middle('Forehead_Rest', []), (.17, .24), 'forehead rest', 'mm'), (mean('Cable_Wire'), (.76, .80), 'cable, down behind the jaw', 'mm')): tag(d, tuple(at(p)), (int(a.size[0] * q[0]), int(a.size[1] * q[1])), t, 27, an)
    f = view_('fit_front', 1060)[0]; e = Image.open(os.environ['WEARER'][:-4] + '_eye.png').convert('RGB'); q = max(1060 / e.size[0], g.size[1] / e.size[1]); e = e.resize((round(e.size[0] * q), round(e.size[1] * q)), Image.LANCZOS); x, y = (e.size[0] - 1060) // 2, (e.size[1] - g.size[1]) // 2; e = e.crop((x, y, x + 1060, y + g.size[1]))
    save(grid([caption(im, *t, 34) for im, t in ((g, ('Head of 58 cm with the glasses', 'Shell drawn see-through.  Head and glasses are stand-ins.')), (f, ('From the front, shut', 'No lens or cover in front of the glasses.')), (e, ('What the right eye sees', 'Red: where the glasses show their picture.')))], 3, 12), 'glasses_inside.jpg')
LABELS = dict(title=c_title, shut_and_open=c_open_shut, plain_print=c_plain, all_sides=c_sides, how_it_opens=c_steps, mechanism=c_mechanism, path=c_path, exploded_helmet=c_exploded, parts_sheet=c_parts, exploded_lock=c_lock, close_ups=c_close, glasses_inside=c_glasses)
if __name__ == '__main__' and sys.argv[1] == 'labels': [LABELS[n]() for n in (sys.argv[2:] or LABELS)]
if __name__ == '__main__' and sys.argv[1].endswith('.npz'): render(sys.argv[1], sys.argv[2:] or list(SHOTS), float(os.environ.get('SCALE', 1)))
