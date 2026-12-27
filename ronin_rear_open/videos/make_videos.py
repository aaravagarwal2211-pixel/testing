"""Three films from the real parts.   python3 make_videos.py stills | 1 | 2 | 3      (run prepare.py first)
1 how the rear opening works   2 old and new side by side   3 old and new: what is inside, and what each is better at"""
import ctypes, math, os, pickle, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); TMP = os.environ.get('RONIN_CACHE', HERE); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'ronin_helmet_project', 'checks'))
import view; cv2.setNumThreads(1)
so = os.path.join(TMP, 'shade.so')
if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(os.path.join(HERE, 'shade.c')): subprocess.run(['cc', '-O3', '-ffast-math', '-shared', '-fPIC', '-o', so, os.path.join(HERE, 'shade.c'), '-lm'], check=True)
C = ctypes.CDLL(so); ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p); fl = ctypes.c_float
Z = pickle.load(open(os.path.join(TMP, 'video_assets.pkl'), 'rb')); A, POSE, AX, D = Z['A'], Z['pose'], Z['axis'], Z['latch']
FPS, WI, HE = 30, 1920, 1080; BG = (244, 243, 240); INK, SOFT = (38, 40, 42), (104, 106, 108)
GREY, TAN, SKIN, BLUE, RED, YEL, GRN, ORA, VIO, DARK = (150, 153, 150), (205, 154, 94), (222, 200, 182), (84, 138, 205), (226, 92, 80), (244, 200, 62), (104, 188, 122), (236, 132, 62), (150, 110, 190), (84, 85, 88)
FN = lambda w, s: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-%s.otf' % w, s) if os.path.exists('/usr/share/fonts/opentype/inter/Inter-Bold.otf') else view.font(s)
_f = {}
def font(w, s): return _f.setdefault((w, s), FN(w, s))
ease = lambda t: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(min(1., max(0., t))); ramp = lambda t, a, b: ease((t - a) / (b - a)); lerp = lambda a, b, u: a + (b - a) * u
# ---------------------------------------------------------------- movements, as 3x4 matrices
I = np.eye(3, 4)
def about_x(deg, F, z, dF=0, dz=0):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0, 0], [0, c, -s, F - c * F + s * z + dF], [0, s, c, z - s * F - c * z + dz]])
def door(deg): return about_x(-deg, *AX)
def lever(a, right=False): x, F = (-1 if right else 1) * D['PIVOT'][1], D['PIVOT'][0]; t = math.radians(a if right else -a); c, s = math.cos(t), math.sin(t); return np.array([[c, -s, 0, x - c * x + s * F], [s, c, 0, F - s * x - c * F], [0, 0, 1, 0]])
def button(p, right=False): M = I.copy(); M[0, 3] = p if right else -p; return M
def head(F, z, tilt): return about_x(-tilt, 0, -20, F, z)
def old_pose(g, d): i = min(max(d, 0), 101) * 2; k = min(int(i), len(POSE[g]) - 2); return lerp(POSE[g][k], POSE[g][k + 1], i - k)
LEV = np.array([(0, 0), (.25, 0), (.5, 6.9), (1.75, 6.9), (2, 6.8), (2.5, 6.5), (3, 5.5), (3.5, 4.3), (4, 3), (4.5, 1.7), (5, .5), (5.25, 0), (200, 0)])          # how far the tongue pushes the lever while the door shuts: worked out from the solids
W0 = np.array(Z['way'][::-1], float); W0 = np.r_[[[-55, -245, -30]], W0]; Ks = np.ones(5) / 5; W1 = np.stack([np.convolve(np.pad(W0[:, k], 2, mode='edge'), Ks, 'valid') for k in range(3)], 1); W1[-1] = (-2, 3, 0); LN = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W1[:, :2], axis=0), axis=1))]
def old_way(u): return [float(np.interp(u * LN[-1], LN, W1[:, k])) for k in range(3)]          # the searched path of the head into the old helmet, u 0..1
def new_way(u): return (lerp(-330, -5, u), 5, 0)
# ---------------------------------------------------------------- renderer
def project(p, az, el, size, scale, centre): q = (np.array(p, float) - centre) @ view.cam(az, el).T * scale; return np.array([size[0] / 2 + q[0], size[1] / 2 - q[1]])
LAY, LAST = {}, {}
def draw(items, buf, W, H, R, s, centre, first):
    zb, nb, cb = buf
    for i, (n, M, _) in enumerate(items):
        V, T, N, _ = A[n]; V = V @ M[:, :3].T + M[:, 3]; N = (N @ (R @ M[:, :3]).T.astype(np.float32)); Qv = (V - centre) @ R.T * s; Qv[:, 0] += W / 2; Qv[:, 1] = H / 2 - Qv[:, 1]; P = np.ascontiguousarray(Qv[T], np.float32); N = np.ascontiguousarray(N, np.float32); view.L.rast(ptr(P), ptr(N), ptr(np.full(len(T), first + i, np.int32)), ctypes.c_long(len(T)), W, H, ptr(zb), ptr(nb), ptr(cb))
def render(still, moving, az, el, size, scale, centre):
    """still, moving: lists of (piece, matrix, colour); the still ones are kept from picture to picture"""
    key = repr((still and [(a, c) for a, _, c in still], az, el, size, scale, centre)); full = key + repr([(a, np.round(M, 4).tolist(), c) for a, M, c in moving])
    if LAST.get('k') == full: return LAST['im'].copy()
    if full in LAST: return LAST[full].copy()
    W, H = size[0] * 2, size[1] * 2; R = view.cam(az, el); centre = np.array(centre, float)
    if key not in LAY:
        if len(LAY) > 3: LAY.pop(next(iter(LAY)))
        b = [np.full(W * H, -1e9, np.float32), np.zeros(W * H * 3, np.float32), np.full(W * H, -1, np.int32)]; draw(still, b, W, H, R, scale * 2, centre, 0); LAY[key] = b
    b = [q.copy() for q in LAY[key]]; draw(moving, b, W, H, R, scale * 2, centre, len(still)); hit = b[2] >= 0; o = np.zeros(W * H // 4, np.float32); C.down(ptr(b[0]), ptr(b[2]), W, H, fl(float(b[0][hit].min()) if hit.any() else 0), ptr(o)); z = o.reshape(size[1], size[0]); s = scale * 2
    ao = np.clip((cv2.GaussianBlur(z, (0, 0), 7) - z) / s / 14, 0, 1); ao2 = np.clip((cv2.GaussianBlur(z, (0, 0), 2.2) - z) / s / 2.2, 0, 1); col = np.array([c for *_, c in still + moving], np.float32); out = np.zeros(size[0] * size[1] * 3, np.float32)
    C.shade(ptr(b[1]), ptr(b[2]), ptr(np.ascontiguousarray(ao)), ptr(np.ascontiguousarray(ao2)), ptr(col), ptr(np.array(BG, np.float32)), W, H, ptr(out)); im = Image.fromarray(np.clip(out.reshape(size[1], size[0], 3) + .5, 0, 255).astype(np.uint8))
    if len(LAST) > 6: LAST.clear()
    LAST[full] = im; return im.copy()
# ---------------------------------------------------------------- the two helmets as lists of pieces
def nc(k, plain=False):
    if k.startswith(('Door', )): return TAN
    if k.startswith(('Hinge_Door', 'Striker')): return RED
    if k.startswith(('Hinge_Front', 'Latch_Frame')): return BLUE
    if k.startswith(('Latch_Lever', 'Latch_Button')): return YEL
    if k.startswith(('Chin', 'Nape_Shelf')): return GRN
    return DARK if k.startswith('Rail') else GREY
def new(deg=0, press=0, lev=None, half=False, glow=None, skip=()):
    """press 0..1; lev: lever angle if it is not the button that turns it"""
    pre = 'new/half/' if half else 'new/'; st, mv = [], []; a = 7.7 * press if lev is None else lev
    for n, (_, _, _, g) in A.items():
        k = n[len(pre):]
        if not n.startswith(pre) or '/' in k or k.startswith(skip or ('~',)): continue
        c = nc(k); right = k.endswith('_Right')
        if glow and k.startswith(glow[0]): c = tuple(lerp(np.array(c, float), np.array((255, 236, 120) if c == YEL else (150, 245, 170)), glow[1]))
        if g == 'fix' and not (glow and k.startswith(glow[0])): st.append((n, I, c))
        else: mv.append((n, I if g == 'fix' else door(deg) if g == 'door' else lever(a, right) if g == 'lever' else button(1.7 * press, right), c))
    return st, mv
def oc(k, inside):
    if k in ('Jaw', 'Brow'): return TAN
    if not inside: return DARK if k.startswith('Rail') else GREY
    for q, c in (('servo', BLUE), ('Servo_Arm', ORA), ('Push_Rod', ORA), ('Crank', ORA), ('Link', RED), ('Electronics', VIO), ('Nano', VIO), ('fan switch', VIO), ('Strap', GRN), ('Servo', (120, 150, 185)), ('screw', DARK), ('nut', DARK), ('crank', DARK), ('Rail', DARK)):
        if k.startswith(q): return c
    return GREY
def old(d=0, half=False, inside=False, skip=()):
    pre = 'old/half/' if half else 'old/'; st, mv = [], []
    for n, (_, _, _, g) in A.items():
        k = n[len(pre):]
        if not n.startswith(pre) or '/' in k or k.startswith(skip or ('~',)): continue
        (st if g == 'fix' else mv).append((n, I if g == 'fix' else old_pose(g, d), oc(k, inside or half)))
    return st, mv
HEAD = lambda way: [('head', head(*way), SKIN)]
def cut_catch(deg, lev, press): return [], [(n, door(deg) if g == 'door' else lever(lev) if g == 'lever' else button(1.7 * press) if g == 'button' else I, nc(n[8:])) for n, (_, _, _, g) in A.items() if n.startswith('new/cut/')]
def cut_hinge(deg): return [], [(n, door(deg) if g == 'door' else I, nc(n[10:])) for n, (_, _, _, g) in A.items() if n.startswith('new/hinge/')]
# ---------------------------------------------------------------- page furniture
def page(): return Image.new('RGB', (WI, HE), BG)
def text(im, xy, s, w='Regular', size=34, col=INK, anchor='la', a=1.0):
    if a > .01: ImageDraw.Draw(im).text(xy, s, fill=tuple(int(lerp(b, c, a)) for b, c in zip(BG, col)), font=font(w, size), anchor=anchor)
def caption(im, big, small='', a=1.0): text(im, (WI / 2, 940), big, 'SemiBold', 50, INK, 'mm', a); text(im, (WI / 2, 1002), small, 'Regular', 32, SOFT, 'mm', a)
def step(im, n, s):
    d = ImageDraw.Draw(im); d.rounded_rectangle([44, 36, 160 + d.textlength(s, font=font('SemiBold', 34)), 116], 40, fill=BG); d.ellipse([60, 48, 116, 104], fill=INK); d.text((88, 76), str(n), fill=BG, font=font('SemiBold', 32), anchor='mm'); d.text((136, 76), s, fill=INK, font=font('SemiBold', 34), anchor='lm')
def label(im, p, q, s, a=1.0, sub=''):
    """a line from the part (p) to the words at q"""
    if a < .02: return
    ov = im.copy(); d = ImageDraw.Draw(ov); right = q[0] >= p[0]; f = font('SemiBold', 30); w = max(d.textlength(s, font=f), d.textlength(sub, font=font('Regular', 25))); x0 = q[0] if right else q[0] - w; h = 76 if sub else 46
    d.line([tuple(p), (q[0] - 12 if right else q[0] + 12, q[1])], fill=INK, width=3); d.ellipse([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7], fill=INK); d.rounded_rectangle([x0 - 14, q[1] - h / 2, x0 + w + 14, q[1] + h / 2], 10, fill=(255, 255, 255)); d.text((x0, q[1] - (14 if sub else 0)), s, fill=INK, font=f, anchor='lm')
    if sub: d.text((x0, q[1] + 18), sub, fill=SOFT, font=font('Regular', 25), anchor='lm')
    im.paste(Image.blend(im, ov, a))
def arrow(im, p, q, col=INK, w=8, a=1.0, both=False):
    if a < .02: return
    ov = im.copy(); d = ImageDraw.Draw(ov); p, q = np.array(p, float), np.array(q, float); u = (q - p) / np.linalg.norm(q - p); n = np.array([-u[1], u[0]]); h = 3.2 * w; d.line([tuple(p + (u * h * .8 if both else 0)), tuple(q - u * h * .8)], fill=col, width=w)
    for e, s in ((q, 1),) + (((p, -1),) if both else ()): d.polygon([tuple(e), tuple(e - s * u * h + n * h * .55), tuple(e - s * u * h - n * h * .55)], fill=col)
    im.paste(Image.blend(im, ov, a))
def title(im, a, b, k): text(im, (WI / 2, 930), a, 'Bold', 64, INK, 'mm', k); text(im, (WI / 2, 1004), b, 'Regular', 34, SOFT, 'mm', k)
def closing(lines, small):
    def f(t, T):
        im = page()
        for i, (h, s) in enumerate(lines): k = ramp(t, .2 + .5 * i, .7 + .5 * i); y = 250 + i * 150; text(im, (420, y), h, 'Bold', 50, INK, 'lm', k); text(im, (420, y + 54), s, 'Regular', 34, SOFT, 'lm', k)
        text(im, (WI / 2, 985), small, 'Medium', 30, (176, 70, 50), 'mm', ramp(t, 1, 1.6)); return im
    return f
def one(L, az, el, scale, centre, extra=(), size=(WI, 890)): im = page(); im.paste(render(L[0], L[1] + list(extra), az, el, size, scale, centre), (0, 0)); return im
at = lambda p, az, el, scale, centre, size=(WI, 890), off=(0, 0): project(p, az, el, size, scale, centre) + off
# ================================================================ film 1
def f1_title(t, T): im = one(new(), round(lerp(152, 118, ease(t / T)), 2), 10, 2.35, (0, 5, 34)); title(im, 'How the rear opening works', 'No motors, no chin strap. Every movement here comes from the print files.', ramp(t, .2, .9)); return im
def f1_press(t, T):
    p = ramp(t, 1.6, 2.2) - ramp(t, 3.4, 4.0) + ramp(t, 4.2, 4.6); g = .5 + .5 * math.sin(t * 5) if t < 1.6 else 0; v = (112, 8, 3.6, (0, -15, 45)); im = one(new(0, round(p, 3), glow=('Latch_Button', round(g, 2))), *v); q = at((123, -12.5, 55), *v); arrow(im, q + (-150 + 40 * p, 60 - 16 * p), q + (-34 + 40 * p * 0, 13), RED, 10, ramp(t, .4, .9)); step(im, 1, 'Open'); caption(im, 'Press the two side buttons together', 'One on each side, above the ears. Each moves only 1.7 mm.'); return im
CV = (0, 89, 16.5, (113, -17, 0))
def cl(x, f): return at((x, f, 55), *CV)
def f1_catch(t, T):
    p = ramp(t, 2.6, 4.0); d = 7 * ramp(t, 5.4, 8.2); im = one(cut_catch(d, 7.7 * p, p), *CV); k = ramp(t, .5, 1.1) * (1 - ramp(t, 5.0, 5.4)); step(im, 1, 'Open: the catch, seen from above and cut through')
    M = lever(7.7 * p); tip = M[:, :3] @ [105.5, -28, 55] + M[:, 3]; label(im, cl(*tip[:2]), (520, 640), 'Tooth', k, 'sits in the window'); label(im, cl(105.8, -23), (1330, 520), 'Tongue of the door', k); label(im, cl(119 - 1.7 * p, -12.5), (1400, 345), 'Button', k); label(im, cl(111, .3), (1330, 130), 'Lever turns here', k)
    arrow(im, cl(131 - 1.7 * p, -12.5), cl(125.2 - 1.7 * p, -12.5), RED, 12, ramp(t, 2.2, 2.6) * (1 - ramp(t, 5, 5.4)))
    if t < 2.4: caption(im, 'Shut: the tooth holds the door', 'It reaches 3.3 mm into a window in the tongue.', ramp(t, .1, .5))
    elif t < 5.2: caption(im, 'Pressed: the lever pulls the tooth out', 'The tooth moves 3.6 mm, just more than the 3.3 mm it needs.', ramp(t, 2.4, 2.8))
    else: caption(im, 'The door is free', 'The tongue slides straight back out of the catch.', ramp(t, 5.2, 5.6))
    return im
SV = (118, 10, 1.72, (0, -40, 82))
def f1_swing(t, T):
    d = 115 * ramp(t, .5, 4.6); im = one(new(d, 1 - ramp(t, 1.5, 2)), *SV); step(im, 1, 'Open'); caption(im, 'The back swings away, then up', 'It turns on one hinge at the top.'); text(im, (1500, 200), '%d°' % round(d), 'Bold', 110, INK); return im
HV = (90, 0, 15.5, (0, -36, 168.5))
def f1_hinge(t, T):
    d = 115 * ramp(t, 1.8, 5.2); im = one(cut_hinge(d), *HV); step(im, 1, 'Open: inside the hinge, cut through'); k = ramp(t, .4, .9); a = ramp(t, 5.2, 5.6); c = at((10, *AX), *HV); label(im, c, (1420, 250), 'M4 hinge screw', k * (1 - a), 'tightened until it holds the door up'); s = AX + np.array([math.cos(math.radians(120)), math.sin(math.radians(120))]) * 4.4
    label(im, at((10, *s), *HV), (460, 200), 'End stop', a, 'red meets blue'); text(im, (1500, 700), '%d°' % round(d), 'Bold', 110, INK); caption(im, 'A hidden stop ends the swing at 115°' if t > 5.1 else 'Red turns with the door, blue stays with the front', 'Nothing hits the shell or the fans on the way.' if t > 5.1 else ''); return im
RV = (90, 0, 1.72, (0, -48, 82))
def f1_in(t, T): u = ramp(t, .4, 4.6); im = one(new(115, half=True), *RV, extra=HEAD(new_way(u))); step(im, 2, 'Put it on'); caption(im, 'Your face goes in first, from behind', 'Cut in half here. A 56 cm head passes with 8 mm to spare, before foam.'); return im
def f1_shut(t, T): d = 115 * (1 - ramp(t, .4, 3.6)); im = one(new(d, lev=float(np.interp(d, *LEV.T)), half=True), *RV, extra=HEAD(new_way(1))); step(im, 3, 'Shut'); caption(im, 'Swing the back down and push', 'The neck shelf (green) comes in under the back of the skull.'); return im
def f1_click(t, T):
    d = 6.6 - 6.6 * min(1, ramp(t, .5, 4.4)) if t < 4.6 else 0; w = 0
    if t > 6: w = max(0, math.sin((t - 6) * 4.2)) * .3
    im = one(cut_catch(d + w, float(np.interp(d, *LEV.T)), 0), *CV); step(im, 3, 'Shut: the catch closes by itself'); k = ramp(t, 4.4, 4.6) * (1 - ramp(t, 5.7, 6))
    if k > 0: text(im, (400, 560), 'Click', 'Bold', 96, RED, 'mm', k)
    if t > 6: arrow(im, cl(107.6, -35), cl(107.6, -41 - 2 * w), INK, 12, ramp(t, 6, 6.3)); caption(im, 'Pulling cannot open it', 'The pull runs through the lever and draws the tooth deeper in.', ramp(t, 5.9, 6.3))
    else: caption(im, 'The tongue pushes the tooth aside, then it snaps back', 'A small spring behind the lever returns it. The buttons are not touched.')
    return im
GV = (90, 0, 2.45, (0, 8, 32))
def f1_hold(t, T):
    s = 5 - 6 * abs(math.sin(max(0, min(t - 2.4, 4.0)) * math.pi / 2)); g = .5 + .5 * math.sin(t * 5); im = one(new(0, half=True, glow=(('Chin_Cradle', 'Nape_Shelf'), round(g, 2))), *GV, extra=HEAD((-5, s, 0))); step(im, 4, 'Why there is no strap'); k = ramp(t, .4, .9); label(im, at((0, 78, -95), *GV), (1330, 760), 'Chin cradle', k, 'moves 10 mm up or down, set once'); label(im, at((0, -80, -32), *GV), (560, 700), 'Neck shelf', k, 'part of the door'); arrow(im, at((0, 200, 40), *GV), at((0, 200, -10), *GV), RED, 12, ramp(t, 2.2, 2.5))
    caption(im, 'Your neck fits between them, your head does not', 'In the model a 56 cm head would have to squeeze about 30 mm to slip out. Foam is not shown.'); return im
F1 = [(f1_title, 4), (f1_press, 5), (f1_catch, 9), (f1_swing, 5.5), (f1_hinge, 7), (f1_in, 5.5), (f1_shut, 4.5), (f1_click, 8.6), (f1_hold, 7.5), (closing([('Open', 'Press both side buttons. The back swings up and stops at 115°.'), ('Put on', 'Face first, from behind.'), ('Shut', 'Push the back closed until both sides click.'), ('Take off', 'Press both buttons again. If one ever jams, take out the hinge screw.')], 'Computer model. Not printed or worn yet. For costume and display only, not protective headgear.'), 6)]
# ================================================================ films 2 and 3
def two(L, R, az, el, scale, cl_, cr, el2=None, eL=(), eR=(), az2=None, names=True):
    im = page(); s = (950, 830); im.paste(render(L[0], L[1] + list(eL), az, el, s, scale, cl_), (0, 60)); im.paste(render(R[0], R[1] + list(eR), az if az2 is None else az2, el, s, scale, cr), (970, 60)); d = ImageDraw.Draw(im); d.line([(960, 60), (960, 870)], fill=(214, 212, 206), width=3)
    if names:
        for x, a, b in ((60, 'Old', 'the face opens'), (1020, 'New', 'the back opens')): w = d.textlength(a, font=font('Bold', 44)); d.rounded_rectangle([x - 14, 44, x + w + 32 + d.textlength(b, font=font('Regular', 34)), 108], 12, fill=BG); d.text((x, 76), a, fill=INK, font=font('Bold', 44), anchor='lm'); w = d.textlength(a, font=font('Bold', 44)); d.text((x + w + 18, 78), b, fill=SOFT, font=font('Regular', 34), anchor='lm')
    return im
def f2_title(t, T): im = two(old(), new(), 0, 3, 2.3, (0, 0, 36), (0, 0, 36), eL=HEAD(old_way(1)), eR=HEAD(new_way(1))); caption(im, 'Same face, opened from the other side', 'Only the hinge on top and the two side buttons show from the front.', ramp(t, .2, .8)); return im
CL, CR = (0, 78, 108), (0, -48, 108); S2 = 1.6
def pt(p, right, az=90): return project(p, az, 0, (950, 830), S2, CR if right else CL) + ((970, 60) if right else (0, 60))
def sync(u): return old(101 * u, skip=()), new(115 * u, press=0)
def f2_open(t, T): u = ramp(t, .8, 4.8); im = two(*sync(u), 90, 0, S2, CL, CR); caption(im, 'Opening', 'Old: two motors push the face out, then lift it. New: you press two buttons and lift the back.'); return im
def f2_room(t, T):
    im = two(*sync(1), 90, 0, S2, CL, CR); k = ramp(t, .3, .9); d = ImageDraw.Draw(im); lab = lambda p, s: text(im, p, s, 'SemiBold', 30, RED, 'mm', k)
    a, b = pt((0, 179, -100), 0), pt((0, 318, -100), 0); arrow(im, a, b, RED, 6, k, True); lab((a + b) / 2 + (0, 34), '139 mm in front'); a, b = pt((0, -121, -80), 1), pt((0, -266, -80), 1); arrow(im, a, b, RED, 6, k, True); lab((a + b) / 2 + (0, 34), '145 mm behind'); a, b = pt((0, 60, 180), 1), pt((0, 60, 320), 1); arrow(im, a, b, RED, 6, k, True); text(im, a / 2 + b / 2 + (22, 0), '140 mm above', 'SemiBold', 30, RED, 'lm', k)
    caption(im, 'Space needed while opening', 'The old face stays low but swings out in front. The new back needs room behind and above.'); return im
def f2_in(t, T): u = ramp(t, .5, 5.0); im = two(old(101, half=True), new(115, half=True), 90, 0, S2, CL, CR, eL=HEAD(old_way(u)), eR=HEAD(new_way(u))); caption(im, 'Putting it on', 'Old: tip your head in from below. New: straight in from behind. Both cut in half.'); return im
def f2_shut(t, T): u = 1 - ramp(t, .5, 4.2); im = two(old(101 * u, half=True), new(115 * u, lev=float(np.interp(115 * u, *LEV.T)), half=True), 90, 0, S2, CL, CR, eL=HEAD(old_way(1)), eR=HEAD(new_way(1))); caption(im, 'Closing', 'Old: press the button and the motors shut it. New: push the back until both sides click.'); return im
def f2_hold(t, T):
    g = round(.5 + .5 * math.sin(t * 5), 2); im = two(old(0, half=True), new(0, half=True, glow=(('Chin_Cradle', 'Nape_Shelf'), g)), 90, 0, 2.25, (0, 25, 34), (0, 25, 34), eL=HEAD(old_way(1)), eR=HEAD(new_way(1))); q = lambda p, r: project(p, 90, 0, (950, 830), 2.25, (0, 25, 34)) + ((970, 60) if r else (0, 60)); k = ramp(t, .4, .9); d = ImageDraw.Draw(im)
    if k > .5: P = [tuple(q((0, *p), 0)) for p in ((-11, -36), (12, -62), (34, -84), (52, -95), (70, -96), (80, -90))]; d.line(P, fill=(60, 120, 80), width=13, joint='curve')
    label(im, q((0, 25, -75), 0), (425, 800), 'Chin strap', k, 'drawn in, not a printed part'); label(im, q((0, 78, -95), 1), (1500, 850), 'Chin cradle', k); label(im, q((0, -80, -32), 1), (1190, 760), 'Neck shelf', k); caption(im, 'What keeps it on your head', 'Old: a strap you fasten each time. New: a cradle and a shelf that close around you.'); return im
def f2_wear(t, T): u = ramp(t, .6, 3.2) - ramp(t, 5.0, 6.6); im = two(old(101 * u), new(), 58, 6, 1.9, (0, 60, 45), (0, 20, 45), eL=HEAD(old_way(1)), eR=HEAD(new_way(1))); caption(im, 'What the old one can still do better', 'It can show your face while you wear it. With the new one you take the helmet off.'); return im
F2 = [(f2_title, 4), (f2_open, 6), (f2_room, 5.5), (f2_in, 6), (f2_shut, 5.5), (f2_hold, 6.5), (f2_wear, 7.4), (closing([('Old: the face opens', 'One button, motors do the work, and you can show your face while wearing it.'), ('New: the back opens', 'No motors, no strap, straight in from behind. Needs both hands and room behind you.'), ('The same', 'The face and the outside size.')], 'Computer model. Neither version has been printed or worn. Costume and display only, not protective headgear.'), 6.5)]
def f3_title(t, T): im = two(old(0, half=True), new(0, half=True), 90, 0, 2.25, (0, 25, 34), (0, 25, 34)); caption(im, 'What is inside: old against new', 'Both helmets cut in half, seen from the left.', ramp(t, .2, .8)); return im
OV = (90, 0, 1.85, (0, 62, 45))
def f3_old_in(t, T):
    u = ramp(t, 4.4, 7.0) - ramp(t, 7.8, 9.8); im = one(old(101 * u, half=True), *OV); k = ramp(t, .5, 1.0) * (1 - ramp(t, 3.9, 4.3)); step(im, 'A', 'Old: the inside')
    label(im, at((0, 62, 112), *OV), (1330, 120), 'Servo motor', k, 'one on each side'); label(im, at((0, 50, 72), *OV), (520, 330), 'Arm, rod and crank', k, 'turn the motor into a push, then a lift'); label(im, at((0, 60, 18), *OV), (520, 560), 'Small computer', k, 'Arduino, with a battery in your pocket'); label(im, at((0, -11, -42), *OV), (520, 760), 'Strap anchor', k)
    caption(im, 'Two motors, a battery and a small computer', 'The motors must turn together, or the face goes crooked.' if t > 4.2 else ''); return im
def f3_old_out(t, T):
    u = ramp(t, 2.6, 5.4) - ramp(t, 6.2, 8.2); L = old(101 * u, inside=True, skip=('Pod_Left', 'Rail', 'Tab_Left', 'fan', 'Fan')); im = one(L, *OV); k = ramp(t, .4, .9) * (1 - ramp(t, 2.2, 2.6)); step(im, 'A', 'Old: outside, with the side cover off'); label(im, at((0, 33, 37), *OV), (480, 250), 'Two links on each side', k, 'carry the whole face'); caption(im, 'Four links guide the face out and up', '17 printed mechanism parts in all.'); return im
NV = (90, 0, 1.72, (0, -40, 82))
def f3_new_in(t, T):
    u = ramp(t, 4.4, 7.2) - ramp(t, 8.2, 10.4); d = 115 * u; g = 7.7 * ramp(t, 4.0, 4.4) if t < 7.6 else float(np.interp(d, *LEV.T)); im = one(new(d, lev=g if d < 12 else 0, half=True), *NV); k = ramp(t, .5, 1.0) * (1 - ramp(t, 3.7, 4.1)); step(im, 'B', 'New: the inside')
    label(im, at((0, *AX), *NV), (560, 130), 'Hinge', k, 'one screw'); label(im, at((0, -20, 55), *NV), (470, 470), 'Catch', k, 'one on each side, with a spring'); label(im, at((0, -80, -30), *NV), (560, 740), 'Neck shelf', k); label(im, at((0, 78, -92), *NV), (1330, 800), 'Chin cradle', k); caption(im, 'One hinge and two spring catches', '10 printed mechanism parts, worked by hand. Only the fans still need power.'); return im
ROWS = [('What moves', 'The face, out and up', 'The back, back and up'), ('Opened by', 'One button and two motors', 'Your hands and two buttons'), ('Power needed to open', 'Battery and Arduino', 'None'), ('Printed mechanism parts', '17', '10'), ('Keeps it on', 'Chin strap', 'Chin cradle and neck shelf'), ('Show your face while wearing it', 'Yes', 'No'), ('Hands needed', 'One', 'Two'), ('Plastic, printed solid', '935 cm³', '969 cm³')]
def f3_table(t, T):
    im = page(); d = ImageDraw.Draw(im); X = (110, 740, 1290); text(im, (X[1], 110), 'Old', 'Bold', 48, INK, 'lm'); text(im, (X[2], 110), 'New', 'Bold', 48, INK, 'lm')
    for i, r in enumerate(ROWS):
        k = ramp(t, .3 + .75 * i, .8 + .75 * i); y = 200 + i * 92
        if k > 0: d.line([(110, y - 46), (1810, y - 46)], fill=(214, 212, 206), width=2); [text(im, (x, y), s, w, 36, c, 'lm', k) for x, s, w, c in zip(X, r, ('Regular', 'Medium', 'Medium'), (SOFT, INK, INK))]
    return im
F3 = [(f3_title, 4), (f3_old_in, 10.4), (f3_old_out, 8.8), (f3_new_in, 11), (f3_table, 11), (closing([('Choose the old one', 'if you want it to open by itself, or to show your face while you wear it.'), ('Choose the new one', 'if you want fewer parts, no motors to set up, and no strap.')], 'Computer model. Neither version has been printed or worn. Costume and display only, not protective headgear.'), 6)]
FILMS = {'1': (F1, '1_how_it_opens_and_closes.mp4'), '2': (F2, '2_old_and_new_side_by_side.mp4'), '3': (F3, '3_old_and_new_inside.mp4')}
def frame(film, i):
    t = i / FPS
    for f, T in FILMS[film][0]:
        if t < T - 1e-6: im = f(t, T); k = min(1, (t + 1 / FPS) / .25, (T - t) / .25); return im if k >= 1 else Image.blend(page(), im, k)
        t -= T
def total(film): return int(round(sum(T for _, T in FILMS[film][0]) * FPS))
def piece(a):
    film, i0, i1, out = a; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (WI, HE), '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-threads', '1', out], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(frame(film, i).tobytes())
    p.stdin.close(); assert p.wait() == 0; return out
def st(j): k, n, u = j; f, T = FILMS[k][0][n]; return f(round(u * T * FPS) / FPS, T).resize((640, 360), Image.LANCZOS)
if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        jobs = [(k, n, u) for k in sys.argv[2:] or '123' for n in range(len(FILMS[k][0])) for u in (.3, .62, .9)]

        for k in sys.argv[2:] or '123':
            J = [j for j in jobs if j[0] == k]
            with ProcessPoolExecutor(4) as ex: ims = list(ex.map(st, J, chunksize=3))
            S = Image.new('RGB', (1920, 360 * (len(J) // 3)), 'white'); [S.paste(m, (640 * (i % 3), 360 * (i // 3))) for i, m in enumerate(ims)]; S.save(os.path.join(TMP, 'stills_%s.png' % k)); print('stills', k, flush=True)
    for film in [q for q in sys.argv[1:] if sys.argv[1] != 'stills']:
        n = total(film); e = np.linspace(0, n, 25).astype(int); ps = [(film, int(a), int(b), os.path.join(TMP, 'film%s_%02d.mp4' % (film, i))) for i, (a, b) in enumerate(zip(e, e[1:]))]
        with ProcessPoolExecutor(4) as ex: fs = list(ex.map(piece, ps))
        L = os.path.join(TMP, 'film%s.txt' % film); open(L, 'w').write(''.join("file '%s'\n" % f for f in fs)); o = os.path.join(HERE, FILMS[film][1]); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', L, '-c', 'copy', '-movflags', '+faststart', o], check=True); print(o, n / FPS, 's', os.path.getsize(o) // 1024, 'kB', flush=True)
