"""Cut-through drawings of the lock, the hinge and the seam, straight from the print parts -> pictures/sections.png.   python3 sections.py"""
from pictures import *
COLOUR = {'Strip': (196, 158, 104), 'Rear_Shell': (176, 180, 188), 'Knee_Rear': (222, 122, 40), 'Knee_Strip': (240, 190, 80), 'Lock_Slide': (214, 48, 38), 'Lock_Body': (92, 138, 196), 'Lock_Cover': (140, 180, 224), 'Button': (206, 210, 216), 'Stud_Base': (86, 168, 104), 'Tray': (104, 110, 122), 'Guide': (60, 64, 70), 'Side_L': (138, 146, 158), 'Crown_L': (138, 146, 158), 'Crown_R': (138, 146, 158), 'Jaw': (138, 146, 158), 'Metal': (232, 236, 242), 'Soft': (44, 46, 50), 'Soft_Nape': (150, 154, 160), 'Soft_Pad': (92, 94, 100), 'Soft_Strip_Pad': (176, 180, 186), 'Soft_Strip_Trim': (104, 108, 114), 'Soft_Rear_Trim': (104, 108, 114), 'Band': (60, 96, 170), 'Side_Band': (60, 96, 170), 'Side_Bracket': (60, 150, 170), 'Crown_Bracket': (60, 150, 170), 'Back_Bracket': (222, 122, 40), 'Cap': (60, 150, 170)}
def tint(k): q = [c for c in COLOUR if k.startswith(c)]; return COLOUR[max(q, key=len)] if q else (170, 174, 180)
def cut(parts, o, a, b, c, span, px, ss=3):
    """parts cut by the plane (o + s a + t b, moved by c along the normal); span = (s0, s1, t0, t1)"""
    a, b = V.unit(a), V.unit(b); n = np.cross(a, b); M = np.stack([a, b, n]); k = px * ss / (span[1] - span[0]); W_, H_ = px * ss, int(round(k * (span[3] - span[2]))); im = Image.new('RGB', (W_, H_), (250, 250, 251)); d = ImageDraw.Draw(im)
    for name, m in sorted(parts.items(), key=lambda q: (q[0].startswith('Metal'), q[0].startswith('Soft'))):
        ps = m.transform(np.column_stack([M, -M @ np.asarray(o, float)])).slice(float(c)).to_polygons()
        if not ps: continue
        area = lambda p: ((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()) / 2; ps = [(area(np.asarray(p)), np.asarray(p)) for p in ps]; mask = Image.new('L', im.size, 0); dm = ImageDraw.Draw(mask); q = lambda p: [((x - span[0]) * k, (span[3] - y) * k) for x, y in p]
        for A, p in sorted(ps, key=lambda t: -abs(t[0])): dm.polygon(q(p), fill=255 if A > 0 else 0)
        im.paste(tint(name), (0, 0), mask)
        for A, p in ps: w = q(p); d.line(w + w[:2], fill=(30, 32, 36), width=ss + 1, joint='curve')
    im = im.resize((px, H_ // ss), Image.LANCZOS); return im, lambda s, t: ((s - span[0]) * k / ss, (span[3] - t) * k / ss)
def panel(title, parts, frame_, span, px, tags=(), arrow=None):
    im, at = cut(parts, *frame_, span, px); d = ImageDraw.Draw(im)
    for p, q, text, anchor in tags: tag(d, at(*p), at(*q), text, 21, anchor)
    if arrow:
        (x0, y0), (x1, y1) = at(*arrow[0]), at(*arrow[1]); L = math.hypot(x1 - x0, y1 - y0); u, v = (x1 - x0) / L, (y1 - y0) / L; d.line([(x0, y0), (x1 - u * 14, y1 - v * 14)], fill=(200, 30, 24), width=9); d.polygon([(x1, y1), (x1 - u * 26 - v * 15, y1 - v * 26 + u * 15), (x1 - u * 26 + v * 15, y1 - v * 26 - u * 15)], fill=(200, 30, 24))
    out = Image.new('RGB', (im.size[0], im.size[1] + 54), (255, 255, 255)); out.paste(im, (0, 54)); ImageDraw.Draw(out).text((6, 10), title, fill=INK, font=font(27)); return out
if __name__ == '__main__':
    P = load(soft=True, metal=True); near = lambda pose, keep_: {k: V.placed(k, m, *pose) for k, m in P.items() if k.startswith(keep_) and not k.endswith('_Right')}
    LOCK_ = ('Strip', 'Lock', 'Button', 'Stud', 'Tray', 'Side_L', 'Jaw', 'Metal_Stud_L', 'Metal_Lock_Spring', 'Soft_Strip_Trim', 'Soft_Seal_Tray'); f = (V.LO, V.LV, V.LW, 0.0) if not V.LFLIP else (V.LO, V.LV, V.LW, 0.0); s1 = (-30, 36.5, -13, 24.5); A = []
    A.append(panel('Locked', near(SHUT, LOCK_), f, s1, 780, [((3.0, 6.2), (-14, 17.6), 'red slide hooks under the head', 'mm'), ((-3.2, 9.3), (-27.5, 5.6), 'steel stud', 'lm'), ((7.6, 3.2), (13.5, -6.0), 'wedge pulls it tight', 'lm'), ((13.7, 6.3), (17, 16.0), 'spring', 'lm')]))
    A.append(panel('Tab pulled: the slide is clear of the stud', near(PULL, LOCK_), f, s1, 780, arrow=((23, 13.8), (30, 13.8)))); A.append(panel('Strip swings out', near((0, 4.2, 0), LOCK_), f, s1, 780, arrow=((-26, 12.0), (-26, 19.0))))
    HINGE = ('Strip', 'Rear_Shell', 'Knee', 'Tray', 'Metal_Knee_Rear_Axle', 'Soft_Seal_Tray', 'Side_L'); flip = V.KSIGN; a_ = 3.0; h = lambda q: (V.HA + V.KA * q, V.KS, V.KN); n = np.cross(V.KS, V.KN); s2 = (-21, 21, -14, 9.5); o = V.HA + V.KA * a_
    A.append(panel('Hinge, shut: the strip lies over the back piece', near(SHUT, HINGE), (o, V.KS, V.KN, 0.0), s2, 780, [((0, 0), (-6, -11.2), 'M3 x 50 steel axle', 'mm'), ((V.LN + 1.0, 3.6), (4, 8.2), '0.4 mm line, cut at a slant', 'mm')])); A.append(panel('Hinge, strip swung out %d degrees' % FL, near(OUT, HINGE), (o, V.KS, V.KN, 0.0), s2, 780, [((V.LN + 1.6, .9), (9.5, -11.2), 'this flange stops the strip', 'mm')]))
    SEAM = ('Crown_L', 'Rear_Shell', 'Soft_Seal_Crown', 'Side_L', 'Soft_Rear_Pad'); q = V.along(np.array([48.0, -52.0, 120.0]), [0, 0, 1], 0, -40, 90); g = V.slope(q); t = np.cross([1.0, 0, 0], g); t = V.unit(np.array([0, -1.0, 0]) - g * (g @ [0, -1.0, 0])); s3 = (-14, 14, -9.6, 6.07)
    A.append(panel('Seam: the front rim reaches 8 mm under the back piece', near(SHUT, SEAM), (q, t, g, 0.0), s3, 780, [((4, -3.05), (6.5, -8.0), 'foam tape on the rim', 'mm'), ((0.2, -1.2), (0, 4.6), '0.4 mm line, nothing behind it to see through', 'mm')]))
    h = max(p.size[1] for p in A[:3]), max(p.size[1] for p in A[3:]); out = Image.new('RGB', (780 * 3 + 40, sum(h) + 20), (255, 255, 255))
    for i, p in enumerate(A): out.paste(p, ((i % 3) * 800, 0 if i < 3 else h[0] + 20))
    save(out, 'sections.png')
