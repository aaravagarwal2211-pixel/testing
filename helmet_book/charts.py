"""Charts for the sheets, drawn in paper mm.  Blue = the new helmet, grey = the old one; other colours in a fixed order, each with a name beside it."""
from page import *
NEWC, OLDC = '#257de0', '#98a2ae'; CAT = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2', '#ec4647']; STEP = ['#cce3fd', '#a9cdf9', '#84b9f3', '#5b9deb', '#257de0', '#1c63b5', '#154e90', '#0e3d7e']          # last: light to dark blue
GOOD, WARN, BAD = '#0aac23', '#fbb315', '#dc3c3d'


def bar(x, y, w, h, c, r=1.0):
    """bar to the right: square where it starts, round at its end"""
    r = max(min(r, w / 2, h / 2), 0); return f'<path d="M{n_(x)} {n_(y)}h{n_(w - r)}a{n_(r)} {n_(r)} 0 0 1 {n_(r)} {n_(r)}v{n_(h - 2 * r)}a{n_(r)} {n_(r)} 0 0 1 {n_(-r)} {n_(r)}h{n_(-(w - r))}z" fill="{c}"/>'


def legend(x, y, items, gap=7.0, size=2.9):
    """small squares with names, side by side; (x, y) = left end of the line of text"""
    o = ''
    for c, t in items: o += rect(x, y - size * .78, 2.9, 2.9, c, r=.5) + text(x + 4.3, y, t, size); x += 4.3 + wide(t, size) + gap
    return o


def ruler(X, values, y0, y1, fmt='%g', size=2.7, below=True, c=HAIR):
    """thin upright lines at the values, with numbers under (or above) them"""
    return ''.join(line(X(v), y0, X(v), y1, c, .15) + text(X(v), y1 + 3.7 if below else y0 - 1.4, fmt % v if isinstance(fmt, str) else fmt(v), size, GREY, 'middle') for v in values)


def mark(x, y, kind, r=1.45):
    """status mark: fits, snug, too tight.  Never colour alone, there is always a word beside it"""
    if kind == 'good': return f'<circle cx="{n_(x)}" cy="{n_(y)}" r="{r}" fill="{GOOD}"/>' + poly([(x - .62, y + .02), (x - .15, y + .5), (x + .68, y - .5)], '#fff', .38)
    if kind == 'warn': return f'<path d="M{n_(x)} {n_(y - r * 1.05)}L{n_(x + r * 1.15)} {n_(y + r * .9)}H{n_(x - r * 1.15)}Z" fill="{WARN}" stroke="{WARN}" stroke-width=".35" stroke-linejoin="round"/>' + line(x, y - .5, x, y + .3, '#000', .36, cap='round') + dot(x, y + .86, .2, '#000')
    return f'<circle cx="{n_(x)}" cy="{n_(y)}" r="{r}" fill="{BAD}"/>' + line(x - .52, y - .52, x + .52, y + .52, '#fff', .38, cap='round') + line(x - .52, y + .52, x + .52, y - .52, '#fff', .38, cap='round')
