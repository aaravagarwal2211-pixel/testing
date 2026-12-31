"""Tools for the sheets of the book: pictures at an exact scale, measurement lines, labels, tables, charts.  All paper positions are in millimetres from the top left corner of an A4 sheet lying on its side."""
import html, json, math, os
import numpy as np
from PIL import Image, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); CACHE = os.path.join(HERE, 'cache'); PIC = os.path.join(CACHE, 'pic'); SMALLER = os.path.join(CACHE, 'book')
W, H, EDGE = 297.0, 210.0, 7.0          # sheet, and the frame on it
INK, NOTE, MOVE, GREY, HAIR, DEEP, WASH = '#000000', '#1f5fa8', '#c9301e', '#5f6670', '#c3ccd8', '#11345c', '#eef3f9'          # black = the part, blue = measurements and notes, red = what moves
DPMM = 11.0          # picture points per mm of paper, about 280 per inch
FONTS = {400: 'D-DIN-PRO-400-Regular.otf', 500: 'D-DIN-PRO-500-Medium.otf', 600: 'D-DIN-PRO-600-SemiBold.otf', 700: 'D-DIN-PRO-700-Bold.otf'}
SHEETS, _f = [], {}
esc = lambda s: html.escape(str(s), quote=False)
n_ = lambda v: ('%.2f' % v).rstrip('0').rstrip('.') if isinstance(v, float) else str(v)
data = lambda n: json.load(open(os.path.join(CACHE, n + '.json')))


def ttf(name):
    """the same letters with TrueType outlines, made once in the cache: Chromium puts only those into a PDF as a real font"""
    src, out = os.path.join(HERE, 'fonts', name), os.path.join(CACHE, 'fonts', name[:-4] + '.ttf')
    if not os.path.exists(out):
        from fontTools.pens.cu2quPen import Cu2QuPen; from fontTools.pens.ttGlyphPen import TTGlyphPen; from fontTools.ttLib import TTFont, newTable; f = TTFont(src); S, order, G = f.getGlyphSet(), f.getGlyphOrder(), {}
        for g in order: pen = TTGlyphPen(S); S[g].draw(Cu2QuPen(pen, f['head'].unitsPerEm / 2000, reverse_direction=True)); G[g] = pen.glyph()
        q = f['glyf'] = newTable('glyf'); q.glyphOrder, q.glyphs = order, G; f['loca'] = newTable('loca'); q.compile(f)
        for g in order: f['hmtx'][g] = (f['hmtx'][g][0], getattr(G[g], 'xMin', 0))
        m = f['maxp'] = newTable('maxp'); m.tableVersion, m.numGlyphs, m.maxZones = 0x00010000, len(order), 1; m.maxTwilightPoints = m.maxStorage = m.maxFunctionDefs = m.maxInstructionDefs = m.maxStackElements = m.maxSizeOfInstructions = m.maxComponentElements = 0; p = f['post']; p.formatType, p.extraNames, p.mapping, p.glyphOrder = 2.0, [], {}, order
        for t in ('CFF ', 'VORG'):
            if t in f: del f[t]
        f.sfntVersion = '\x00\x01\x00\x00'; os.makedirs(os.path.dirname(out), exist_ok=True); f.save(out)
    return out


def wide(s, size, weight=400):
    """width of a line of text in mm"""
    if weight not in _f: _f[weight] = ImageFont.truetype(os.path.join(HERE, 'fonts', FONTS[weight]), 200)
    return _f[weight].getlength(str(s)) / 200 * size


def sheet(title, scale=None, part=None, plain=False):
    """keeps a sheet: the function under it returns what stands on it"""
    def keep(f): SHEETS.append(dict(key=f.__name__, title=title, scale=scale, part=part, plain=plain, make=f)); return f
    return keep


# ---------- drawing with SVG ----------
def line(x1, y1, x2, y2, c=NOTE, w=.2, dash=None, cap='butt'): return f'<line x1="{n_(x1)}" y1="{n_(y1)}" x2="{n_(x2)}" y2="{n_(y2)}" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else '') + f' stroke-linecap="{cap}"/>'
def poly(p, c=INK, w=.25, fill='none', close=False, dash=None, op=None): return f'<path d="M{" L".join(f"{n_(float(a))} {n_(float(b))}" for a, b in p)}{"Z" if close else ""}" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' + (f' stroke-dasharray="{dash}"' if dash else '') + (f' fill-opacity="{op}"' if op else '') + '/>'
def rect(x, y, w, h, fill='none', c='none', s=.2, r=0): return f'<rect x="{n_(x)}" y="{n_(y)}" width="{n_(w)}" height="{n_(h)}" fill="{fill}" stroke="{c}" stroke-width="{s}"' + (f' rx="{r}"' if r else '') + '/>'
def dot(x, y, r=.55, c=NOTE, ring=None): return f'<circle cx="{n_(x)}" cy="{n_(y)}" r="{r}" fill="{c}"' + (f' stroke="{ring}" stroke-width=".3"' if ring else '') + '/>'


def text(x, y, s, size=2.8, c=INK, a='start', b=400, halo=False, turn=0, lead=1.28):
    """text; several lines with \\n; halo = white edge, for text on top of a drawing"""
    L = str(s).split('\n'); t = f' transform="rotate({turn} {n_(x)} {n_(y)})"' if turn else ''; body = ''.join(f'<tspan x="{n_(x)}" dy="{0 if i == 0 else n_(size * lead)}">{esc(q)}</tspan>' for i, q in enumerate(L)) if len(L) > 1 else esc(s)
    q = f'<text x="{n_(x)}" y="{n_(y)}" font-size="{n_(size)}" text-anchor="{a}" font-weight="{b}"{t}'; return (q + f' fill="#fff" stroke="#fff" stroke-width="1.1" stroke-linejoin="round" aria-hidden="true">{body}</text>' if halo else '') + q + f' fill="{c}">{body}</text>'


def tip(x, y, ux, uy, c=NOTE, l=2.1, w=.42): return f'<path d="M{n_(x)} {n_(y)}L{n_(x - ux * l - uy * w)} {n_(y - uy * l + ux * w)}L{n_(x - ux * l + uy * w)} {n_(y - uy * l - ux * w)}Z" fill="{c}"/>'          # head of an arrow that ends at (x, y)
def arrow(x1, y1, x2, y2, c=MOVE, w=.55, l=3.2, hw=1.05): d = math.hypot(x2 - x1, y2 - y1); u, v = (x2 - x1) / d, (y2 - y1) / d; return line(x1, y1, x2 - u * l * .8, y2 - v * l * .8, c, w) + tip(x2, y2, u, v, c, l, hw)


def dim(p, q, s, off=0.0, size=2.8, side=1, gap=1.0, c=NOTE):
    """measurement between two paper points: thin lines from the points, a line with two arrow heads moved out by off, the number on it.  off > 0 is to the right of the way p -> q"""
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); u = (q - p) / L; v = np.array([-u[1], u[0]]); a, b = p + v * off, q + v * off; o = ''
    if off: k = np.sign(off); o += line(*(p + v * gap * k), *(a + v * 1.2 * k), c, .13) + line(*(q + v * gap * k), *(b + v * 1.2 * k), c, .13)
    m = (a + b) / 2; g = math.degrees(math.atan2(u[1], u[0])); g -= 180 * round(g / 180); g = 90 if g == -90 else g; g = -90 if abs(g - 90) < .01 else g; t = math.radians(g); up = np.array([math.sin(t), -math.cos(t)]) * side; w = wide(s, size, 500); inside = L > 5.6
    o += (line(*a, *b, c, .18) + tip(*b, *u, c) + tip(*a, *-u, c)) if inside else (line(*(a - u * 5), *(b + u * 5), c, .18) + tip(*a, *u, c) + tip(*b, *-u, c)); at = m + up * (.95 if side > 0 else size * .95)
    if w > L - 1.5 and off == 0: at = b + u * (6 + w / 2) + up * (-size * .35)
    return o + text(*at, s, size, c, 'middle', 500, True, g if abs(g) > .01 else 0)


def note(x, y, s, *to, a='start', size=2.8, c=INK, b=400, shoulder=2.2, small=None):
    """label with thin lines to one or more points of the drawing.  (x, y) = where the text starts or ends"""
    k = -1 if a == 'start' else 1; ty = y - size * .34; o = ''.join(line(x + k * .9, ty, x + k * (.9 + shoulder), ty, NOTE, .18) + line(x + k * (.9 + shoulder), ty, px, py, NOTE, .18) + dot(px, py, .5) for px, py in to); return o + text(x, y, s, size, c, a, b) + (text(x, y + size * 1.25, small, size * .93, GREY, a) if small else '')


def caption(x, y, s, sub='', a='middle'): return text(x, y, s, 3.3, DEEP, a, 600) + (text(x, y + 4.1, sub, 2.9, GREY, a) if sub else '')
def axis(x1, y1, x2, y2, c=NOTE): return line(x1, y1, x2, y2, c, .15, '5 1.1 .9 1.1')          # centre line
def cross(x, y, r=1.5, c=NOTE): return line(x - r, y, x + r, y, c, .3) + line(x, y - r, x, y + r, c, .3) + f'<circle cx="{n_(x)}" cy="{n_(y)}" r="{r * .62}" fill="none" stroke="{c}" stroke-width=".25"/>'
def on(x, y, s, size=2.9, c=NOTE): return text(x, y, s, size, c, 'middle', 500, True)          # a name written on the part itself


def balloon(x, y, n, to=None, r=2.7, c=NOTE): return ((line(x, y, *to, c, .18) + dot(*to, .5, c)) if to is not None else '') + f'<circle cx="{n_(x)}" cy="{n_(y)}" r="{r}" fill="#fff" stroke="{c}" stroke-width=".28"/>' + text(x, y + r * .36, n, r * 1.06, c, 'middle', 600)


def smooth_arc(cx, cy, r, a0, a1): a0, a1 = math.radians(a0), math.radians(a1); return [(cx + r * math.cos(a0 + (a1 - a0) * i / 48), cy - r * math.sin(a0 + (a1 - a0) * i / 48)) for i in range(49)]          # angles as on paper: 0 = right, 90 = up


class Fig:
    """a picture of the 3D parts, placed so that paper mm = real mm x scale.  at((x, F, z)) gives the paper position of a point of the helmet"""
    def __init__(self, name, scale, middle=None, pin=None, window=None, colours=160):
        """middle = where the middle of the drawn parts goes on the sheet;  or pin = ((x, F, z), (paper x, paper y)): that point goes there;  window = (left, right, low, high) in real mm of the picture: only this piece"""
        j = json.load(open(os.path.join(PIC, name + '.json'))); self.name, self.R, self.C, self.k, self.s, self.j = name, np.array(j['R']), np.array(j['centre'], float), j['k'], scale, j; src = os.path.join(PIC, name + '.png'); im = Image.open(src).convert('RGB'); w, h = im.size; c = self.R @ self.C; box = lambda u, v: ((u - c[0]) * self.k + w / 2, h / 2 - (v - c[1]) * self.k)
        if window: (x0, y1), (x1, y0) = box(window[0], window[2]), box(window[1], window[3]); b = (max(round(x0), 0), max(round(y0), 0), min(round(x1), w), min(round(y1), h))
        else: a = np.asarray(im); m = np.abs(a.astype(int) - a[0, 0]).max(2) > 6; y, x = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0)); b = (max(x[0] - 3, 0), max(y[0] - 3, 0), min(x[-1] + 4, w), min(y[-1] + 4, h))
        self.w, self.h = (b[2] - b[0]) / self.k * scale, (b[3] - b[1]) / self.k * scale; self.b, self.o = b, np.zeros(2)
        if pin: self.o = np.array(pin[1], float) - np.array(self.at(pin[0])); self.x, self.y = self.o[0] - (w / 2 - b[0]) / self.k * scale, self.o[1] - (h / 2 - b[1]) / self.k * scale
        else: self.x, self.y = middle[0] - self.w / 2, middle[1] - self.h / 2; self.o = np.array([self.x + (w / 2 - b[0]) / self.k * scale, self.y + (h / 2 - b[1]) / self.k * scale])
        os.makedirs(SMALLER, exist_ok=True); self.file = os.path.join(SMALLER, '%s_%d%s.png' % (name, round(scale * 1e4), '_%d_%d' % b[:2] if window else ''))
        if not os.path.exists(self.file) or os.path.getmtime(self.file) < os.path.getmtime(src):
            back = np.asarray(im)[0, 0]; im = im.crop(b); f = DPMM * scale / self.k; im = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS) if f < 1 else im; q = np.asarray(im).astype(int)
            if np.abs(q - q.mean(2, keepdims=True)).max() < 5: im = im.convert('L').point(lambda v: 255 if v > 252 else v).quantize(48, dither=Image.Dither.NONE)
            else:
                im = im.quantize(colours, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE); p = np.array(im.getpalette()).reshape(-1, 3); i = np.argmin(np.abs(p - back).sum(1)); p[i] = back; im.putpalette(p.astype(np.uint8).ravel().tolist())          # the paper keeps exactly its colour
            im.save(self.file, optimize=True)
    def at(self, p): d = self.R @ (np.asarray(p, float) - self.C) * self.s; return float(self.o[0] + d[0]), float(self.o[1] - d[1])
    def flat(self, u, v): c = self.R @ self.C; return float(self.o[0] + (u - c[0]) * self.s), float(self.o[1] - (v - c[1]) * self.s)          # paper position of a point given by its place in the picture, in real mm
    def px(self, x, y): return self.x + (x - self.b[0]) / self.k * self.s, self.y + (y - self.b[1]) / self.k * self.s          # from a point of the picture file
    def img(self): return f'<image href="file://{self.file}" x="{n_(self.x)}" y="{n_(self.y)}" width="{n_(self.w)}" height="{n_(self.h)}" preserveAspectRatio="none"/>'
    r = property(lambda s: s.x + s.w); bot = property(lambda s: s.y + s.h); mid = property(lambda s: s.x + s.w / 2)


def cut_path(loops, f, fill, c='#1a2027', w=.16): return '' if not loops else '<path fill-rule="evenodd" d="' + ''.join('M' + 'L'.join('%s %s' % tuple(n_(q) for q in f(a, b)) for a, b in p) + 'Z' for p in loops) + f'" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>'


def window(x, y, w, h, body, c=HAIR):
    """shows body only inside this frame"""
    window.n = getattr(window, 'n', 0) + 1; i = 'w%d' % window.n; return f'<clipPath id="{i}">{rect(x, y, w, h)}</clipPath><g clip-path="url(#{i})">{body}</g>' + (rect(x, y, w, h, 'none', c, .2) if c else '')


def numbered(f, want, r=2.7, far=26):
    """balloons round an exploded view.  want = {number: test for the names of the parts}; the biggest visible part that fits gets the number.  The places are kept, because the search takes some seconds"""
    keep = os.path.join(CACHE, 'balloons_%s_%d.json' % (f.name, round(f.s * 1e4))); src = os.path.join(PIC, f.name + '_ids.npz')
    if not os.path.exists(keep) or os.path.getmtime(keep) < os.path.getmtime(src):
        from balloons import places; I = np.load(src)['ids'][::2, ::2]; q = f.k / 2 / f.s; size = np.bincount(I[I >= 0], minlength=len(f.j['names'])); best = {}
        for i, k in enumerate(f.j['names']):
            for n, t in want.items():
                if t(k) and size[i] > best.get(n, (0, 0))[0]: best[n] = (int(size[i]), i)
        P = places(I, [i for _, (_, i) in best.items()], r * q, far * q); json.dump({n: None if p is None else [[float(v) * 2 for v in e] for e in p] for n, p in zip(best, P)}, open(keep, 'w'))
    o = ''; D = json.load(open(keep)); [print('  no room for number', n) for n, p in D.items() if p is None]; return ''.join(balloon(*f.px(*p[1]), n, f.px(*p[0]), r) for n, p in D.items() if p), [n for n in want if str(n) not in D]


# ---------- text blocks and tables ----------
def block(x, y, w, body, cls='body', style=''): return f'<div class="{cls}" style="left:{n_(x)}mm;top:{n_(y)}mm;width:{n_(w)}mm;{style}">{body}</div>'
def head(title, lead='', w=150, x=14.0, y=13.0): return block(x, y, 269, f'<h1>{title}</h1>', 'headline') + (block(x, y + 10.2, w, f'<p>{lead}</p>', 'lead') if lead else '')


def table(x, y, w, cols, rows, widths=None, right=(), cls='', bold=(), foot=0, size=None):
    """cols = headings; right = numbers of columns that stand to the right; foot = that many last rows are sums"""
    g = '<colgroup>' + ''.join(f'<col style="width:{n_(q)}mm">' for q in widths) + '</colgroup>' if widths else ''; al = lambda i: ' class="r"' if i in right else ''; th = '<thead><tr>' + ''.join(f'<th{al(i)}>{c}</th>' for i, c in enumerate(cols)) + '</tr></thead>' if cols else ''
    tr = ''.join('<tr%s>' % (' class="sum"' if foot and i >= len(rows) - foot else '') + ''.join(f'<td{al(j)}>{"<b>%s</b>" % c if j in bold else c}</td>' for j, c in enumerate(r)) + '</tr>' for i, r in enumerate(rows)); return f'<table class="{cls}" style="left:{n_(x)}mm;top:{n_(y)}mm;width:{n_(w)}mm;{"font-size:%spt;" % size if size else ""}">{g}{th}<tbody>{tr}</tbody></table>'


# ---------- sources ----------
class Sources:
    """numbers for the sources, in the order in which they are first used"""
    def __init__(self, known): self.known, self.used = known, []
    def __call__(self, *keys):
        for k in keys:
            assert k in self.known, 'unknown source ' + k
            if k not in self.used: self.used.append(k)
        return '<sup>' + ',&#8202;'.join(f'<a href="#s{self.used.index(k) + 1}">{self.used.index(k) + 1}</a>' for k in keys) + '</sup>'


CSS = '\n'.join(f"@font-face{{font-family:'DIN';font-weight:{w};src:url('file://{ttf(f)}')}}" for w, f in FONTS.items()) + f'''
@page{{size:297mm 210mm;margin:0}} *{{box-sizing:border-box;margin:0;padding:0}} html,body{{background:#fff}}
body{{font-family:'DIN','Inter','DejaVu Sans',sans-serif;color:{INK};font-size:9.6pt;line-height:1.36;-webkit-print-color-adjust:exact;font-feature-settings:'kern'}}
.sheet{{position:relative;width:297mm;height:210mm;overflow:hidden;break-after:page}} .sheet:last-child{{break-after:auto}}
.sheet>svg{{position:absolute;left:0;top:0;width:297mm;height:210mm;overflow:visible}} svg text{{font-family:'DIN','Inter','DejaVu Sans',sans-serif}}
.sheet>div,.sheet>table{{position:absolute}} h1{{font-size:20.5pt;line-height:1.12;font-weight:600;color:{DEEP};letter-spacing:-.1px;text-wrap:balance}} .lead{{font-size:11pt;line-height:1.36;color:#20262e}}
h2{{font-size:12pt;line-height:1.2;font-weight:600;color:{DEEP};margin:0 0 1.2mm}} p+p,ul+p,ol+p{{margin-top:1.8mm}} .body h2:not(:first-child){{margin-top:4.2mm}}
ul,ol{{padding-left:4.3mm}} li+li{{margin-top:1.1mm}} li::marker{{color:{NOTE}}} b{{font-weight:600}} sup{{font-size:6.6pt;line-height:0;vertical-align:3pt;color:{NOTE};font-weight:400}} a{{color:{NOTE};text-decoration:none}} .grey{{color:{GREY}}} .red{{color:{MOVE}}} .blue{{color:{NOTE}}} .small{{font-size:8.5pt;line-height:1.34}}
table{{border-collapse:collapse;font-size:8.8pt;line-height:1.26;font-variant-numeric:tabular-nums;font-feature-settings:'kern','tnum'}} th{{text-align:left;font-weight:600;color:{DEEP};border-bottom:.35mm solid {DEEP};padding:0 2mm 1mm 0;vertical-align:bottom}} td{{border-bottom:.16mm solid {HAIR};padding:.85mm 2mm .85mm 0;vertical-align:top}} .r{{text-align:right}} th.r,td.r{{padding-right:2.4mm}} tr.sum td{{font-weight:600;border-bottom:none;border-top:.3mm solid {DEEP};padding-top:1.1mm}} tr.sum+tr.sum td{{border-top:none;font-weight:400;padding-top:0}}
.refs p{{display:grid;grid-template-columns:6.2mm 1fr;margin:0 0 1.35mm;line-height:1.28}} .refs b{{color:{DEEP}}}
.tight td{{padding-top:.52mm;padding-bottom:.52mm}} .loose td{{padding-top:1.25mm;padding-bottom:1.25mm}}
'''


def strip(i, n, title, scale):
    """title block along the bottom edge of the frame"""
    y = H - EDGE - 7.0; cells = [(f'Sheet {i} of {n}', 27), (title, None), ((f'Scale {scale}' if scale else 'No scale'), 34), ('Millimetres', 25), ('31 December 2026', 33), ('Novum Bellator', 28)]; free = W - 2 * EDGE - sum(w for _, w in cells if w); o = rect(EDGE, EDGE, W - 2 * EDGE, H - 2 * EDGE, 'none', DEEP, .35) + line(EDGE, y, W - EDGE, y, DEEP, .35); x = EDGE
    for k, (s, w) in enumerate(cells): o += (line(x, y, x, H - EDGE, DEEP, .2) if k else '') + text(x + 3, y + 4.55, s, 2.75, DEEP, b=600 if k in (0, 1) else 400); x += w or free
    return o


def build(path, only=None, ctx=None):
    n = len(SHEETS); out = []
    for i, s in enumerate(SHEETS, 1):
        if only and s['key'] not in only: continue
        svg, rest = s['make'](); out.append(f'<section class="sheet" id="{s["key"]}"><svg viewBox="0 0 297 210" xmlns="http://www.w3.org/2000/svg">{"" if s["plain"] else strip(i, n, s["title"], s["scale"])}{svg}</svg>{rest}</section>')
    open(path, 'w').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Novum Bellator: drawing book</title><style>{CSS}</style></head><body>{"".join(out)}</body></html>'); return len(out)
def page_of(key): return next((i for i, s in enumerate(SHEETS, 1) if s['key'] == key), '?')          # '?' only while the book is still being written
