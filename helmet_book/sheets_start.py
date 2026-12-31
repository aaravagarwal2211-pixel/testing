"""Cover and the short version."""
from page import *
B, SUMS = data('boxes'), data('sums')


@sheet('Cover', plain=True)
def cover():
    w = '#e8f1fa'; soft = '#a9c4e0'; o = rect(0, 0, W, H, DEEP) + rect(EDGE, EDGE, W - 2 * EDGE, H - 2 * EDGE, 'none', w, .35)
    a, b = Fig('cover_old', .35, middle=(83, 117), colours=96), Fig('cover_new', .372, middle=(222, 82), colours=96); o += a.img() + b.img()
    o += text(17, 35, 'Ronin helmet', 19, w, b=600) + text(17.6, 45.5, 'Drawings, numbers and the way forward', 6.1, w)
    o += text(17.6, 172.5, 'Old helmet', 4.6, w, b=600) + text(17.6, 178.6, 'Two servos push the face forward and lift it.', 3.5, soft) + text(168, 158.4, 'New helmet', 4.6, w, b=600) + text(168, 164.5, 'The back opens by hand and swings up.', 3.5, soft)
    x, y, r = 168, 173, W - EDGE; o += line(x, y, r, y, w, .3) + line(x, y, x, H - EDGE, w, .3) + line(x, y + 10, r, y + 10, w, .2) + line(x, y + 20, r, y + 20, w, .2) + line(x + 41, y + 10, x + 41, y + 20, w, .2) + line(x + 78, y + 10, x + 78, y + 20, w, .2)
    o += text(x + 3.5, y + 6.4, 'For costume and testing. This is not protective headgear.', 3.5, w, b=600) + text(x + 3.5, y + 16.3, '31 December 2026', 3.3, w) + text(x + 44.5, y + 16.3, 'Millimetres', 3.3, w) + text(x + 81.5, y + 16.3, f'{len(SHEETS)} sheets', 3.3, w) + text(x + 3.5, y + 26.2, 'Outer shape: “Devtac Ronin Respirator Helmet” by Just/SDA, CC BY 4.0, changed.', 3.05, soft)
    return o, ''


@sheet('The short version', part='Start')
def short():
    go = lambda k, t: f'<a href="#{k}">{t} {page_of(k)}</a>'
    left = '''<h2>What the book says</h2><ul>
<li><b>Old helmet.</b> Two servos push the whole face forward and lift it. It needs 1,041 g of filament, 38 hours of printing and about Rs 3,250 of electronics.</li>
<li><b>New helmet.</b> The back opens by hand, the way the ROOF Djagger does. No motor, no battery. It needs 1,207 g, 46 hours, and no support material at all.</li>
<li><b>Filament.</b> Three 1 kg spools of PLA are enough for both, with 15 % in reserve.</li>
<li><b>XREAL One.</b> It can be the helmet’s screen today. Free programs already read its motion sensor and set its dimming. Open a pair only after that works, and never your only one.</li>
<li><b>Finding people.</b> Start with a heat camera and one small radar. “Water detection” is real: radar waves bounce off the water in a body.</li>
<li><b>Carbon fibre and Kevlar.</b> Over a printed core they make the shell 3.5 times as stiff and 20 % lighter. They do not make it protect a head. That takes a 30 to 40 mm impact liner and lab tests.</li></ul>'''
    rows = [('Opens', 'the whole face, forward and up', 'the back, up and to the rear'), ('Moved by', 'two MG995 servos and a button', 'your hands, two red pull tabs'), ('Outside: wide x long x tall', '254 x 300 x 316 mm', '261 x 308 x 316 mm'), ('Filament', '1,041 g, 349 m', '1,207 g, 405 m'), ('Support material in that', '34 g', '0 g'), ('Printing time', '38 h', '46 h'), ('Files to print', '36', '63'), ('Pieces to put together', '83', '99'), ('Ready to wear, with glasses', 'about 1.4 kg', 'about 1.4 kg'), ('Fits heads', '54 to 58 cm, 60 cm is snug', '54 to 58 cm')]
    parts = [('Old helmet', 'old_front', 'old_parts'), ('New helmet', 'new_front', 'new_hardware'), ('All the numbers', 'spec', 'strength'), ('The way forward', 'forward', 'risks'), ('Sources', 'sources', 'sources_more')]; keys = [s['key'] for s in SHEETS]; cont = ''.join(f'<tr><td><a href="#{a}">{n}</a></td><td class="r">{page_of(a) if a in keys else "?"}{" to %d" % page_of(b) if b in keys else ""}</td></tr>' for n, a, b in parts)
    a, b = Fig('old_step3', 1 / 6.5, middle=(48, 160)), Fig('new_travel', 1 / 6.5, middle=(111, 156)); svg = a.img() + b.img() + caption(48, 188.6, 'Old, open') + caption(111, 188.6, 'New, open'); y = 171.5; svg += line(150, y - 6.2, 283, y - 6.2, HAIR, .2) + text(150, y, 'How to read the drawings', 4.23, DEEP, b=600)
    svg += rect(150, y + 4, 12, 6.4, '#fff', INK, .5) + text(165, y + 8.3, 'black: the part', 3.1) + dim((197, y + 9.2), (211, y + 9.2), '14') + text(214, y + 8.3, 'blue: sizes and names', 3.1) + rect(252, y + 4, 9, 6.4, '#f6d5cf', MOVE, .4) + text(264, y + 8.3, 'red: moves', 3.1)
    return svg, head('Both helmets are fully designed. Neither has been printed yet.', 'Every drawing comes from the real 3D files, so the sizes are exact. Weights, strengths and times are calculated.', 230) + block(14, 40, 126, left) + table(150, 40, 133, ('', 'Old helmet', 'New helmet'), rows, (41, 47, 45)) + block(150, 111, 60, '<h2>Contents, by sheet</h2>') + f'<table style="left:150mm;top:117.5mm;width:62mm"><tbody>{cont}</tbody></table>' + block(222, 111, 61, '<h2>Still open</h2><p>Only a print can show the real fit, friction, wear and comfort. The first test pieces are listed on ' + go('new_parts', 'sheet') + '. Prices are from December 2026 and may have changed. Nothing has been ordered.</p>')
