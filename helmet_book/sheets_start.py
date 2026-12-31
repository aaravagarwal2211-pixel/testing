"""Cover and the project on one page."""
from page import *; from charts import *; import costs as C
B, SUMS = data('boxes'), data('sums')


@sheet('Cover', plain=True)
def cover():
    w = '#e8f1fa'; soft = '#a9c4e0'; o = rect(0, 0, W, H, DEEP) + rect(EDGE, EDGE, W - 2 * EDGE, H - 2 * EDGE, 'none', w, .35)
    a, b = Fig('cover_old', .35, middle=(83, 117), colours=96), Fig('cover_new', .372, middle=(222, 82), colours=96); o += a.img() + b.img()
    o += text(17, 35, 'Novum Bellator', 19, w, b=600) + text(17.6, 45.5, 'Drawings, numbers and the way forward', 6.1, w)
    o += text(17.6, 172.5, 'Old helmet', 4.6, w, b=600) + text(17.6, 178.6, 'Two servos push the face forward and lift it.', 3.5, soft) + text(168, 158.4, 'New helmet', 4.6, w, b=600) + text(168, 164.5, 'The back opens by hand and swings up.', 3.5, soft)
    x, y, r = 168, 173, W - EDGE; o += line(x, y, r, y, w, .3) + line(x, y, x, H - EDGE, w, .3) + line(x, y + 10, r, y + 10, w, .2) + line(x, y + 20, r, y + 20, w, .2) + line(x + 41, y + 10, x + 41, y + 20, w, .2) + line(x + 78, y + 10, x + 78, y + 20, w, .2)
    o += text(x + 3.5, y + 6.4, 'For costume and testing. This is not protective headgear.', 3.5, w, b=600) + text(x + 3.5, y + 16.3, '31 December 2026', 3.3, w) + text(x + 44.5, y + 16.3, 'Millimetres', 3.3, w) + text(x + 81.5, y + 16.3, f'{len(SHEETS)} sheets', 3.3, w) + text(x + 3.5, y + 26.2, 'Outer shape: “Devtac Ronin Respirator Helmet” by Just/SDA, CC BY 4.0, changed.', 3.05, soft)
    return o, ''


@sheet('The project on one page', part='Start')
def short():
    go = lambda k: f'<a href="#{k}">sheet {page_of(k)}</a>'; H_ = C.STAGE['helmet']; keys = [s['key'] for s in SHEETS]; o = ''
    a = '<h2>What it is</h2><p>Novum Bellator is a 3D printed helmet with a Ronin face, for costume and as a test model. The wearer keeps XREAL One AR glasses on inside, and they are the helmet’s screen. There are two versions. The old one opens its face with two servos. The new one opens at the back by hand, without motor, battery or strap.</p><p>Later, heat cameras, radar and a local AI should find people in the dark and in smoke, for rescue, for the night and for games.</p>'
    ST = [('good', 'Both helmets are designed, every part has a print file.'), ('good', 'Collisions, strength, weight and glasses fit are checked on the computer.'), ('warn', f'The XREAL One fits heads up to 58 cm. At 60 cm it is too tight ({go("glasses_fit")}).'), ('bad', 'Nothing is printed or bought yet. The real glasses were never inside.'), ('bad', f'Sensors and local AI are a plan. None of it is built ({go("local_ai")}).')]; y = 68.0; h = block(14, y, 124, '<h2>Where it stands</h2>')
    for i, (k, t) in enumerate(ST): yy = y + 9.4 + i * 6.7; o += mark(15.6, yy, k); h += block(20, yy - 1.95, 118, f'<p>{t}</p>', 'body small')
    N = [('1', 'Lock and hinge set', '101 g, 5.4 printer hours', 'It clicks 50 times.'), ('2', 'Whole new helmet', f'Rs {C.span(H_)}, 46 printer hours', 'Head and glasses go in.'), ('3', 'First people finder', f'Rs {C.span(C.STAGE["finder"])}', 'It finds a person at 15 m.')]
    h += block(14, 114, 124, '<h2>What is needed next</h2>') + table(14, 120.4, 124, ('', 'Step', 'Needs', 'Then go on when'), [(a_, f'<b>{b}</b>', c, d) for a_, b, c, d in N], (6, 34, 48, 36), size=9) + block(14, 145, 124, f'<p><b>The decision now:</b> buy the material and print the new helmet, or not. All stages up to a carbon shell cost Rs {C.span(C.ALL, -3)} ({go("roadmap")}). The risks are on {go("risks")}, the first steps on {go("first_steps")}.</p>') + block(14, 164, 124, '<h2>Where it can lead</h2><p>A local AI in the pocket, without internet, turns all sensors into one list of people. It guesses where they go next and answers questions. Carbon fibre and Kevlar make the shell 3.5 times as stiff and 20 % lighter. They do not make it protect a head: that takes an impact liner and lab tests.</p>')
    R = [('Opens', 'the whole face, forward and up', 'the back, up and to the rear'), ('Moved by', 'two servos and a button', 'your hands, two red pull tabs'), ('Wide x long x tall', '254 x 300 x 316 mm', '261 x 308 x 316 mm'), ('Filament', '1,041 g, 349 m', '1,207 g, 405 m'), ('Printer time', '38 hours', '46 hours'), ('Pieces', '83 in 36 files', '99 in 63 files'), ('Weight with glasses', 'about 1.4 kg', 'about 1.4 kg'), ('Fits heads', '54 to 58 cm, 60 cm is snug', '54 to 58 cm'), ('Material, Rs', C.span(C.total(C.OLD)), C.span(H_))]
    p, q = Fig('old_step3', 1 / 8.2, middle=(180, 47.5)), Fig('new_travel', 1 / 8.2, middle=(248, 45.5)); o += p.img() + q.img() + caption(180, 73, 'Old helmet, open') + caption(248, 73, 'New helmet, open')
    parts = [('Old helmet', 'old_front', 'old_parts'), ('New helmet', 'new_front', 'new_hardware'), ('Numbers, fit, strength', 'spec', 'strength'), ('Glasses, sensors, local AI, materials', 'forward', 'ideas'), ('Costs, risks, stages, first steps', 'costs', 'first_steps'), ('Sources', 'sources', 'sources_more')]; cont = ''.join(f'<tr><td><a href="#{a_}">{n}</a></td><td class="r">{page_of(a_) if a_ in keys else "?"}{" to %d" % page_of(b) if b in keys else ""}</td></tr>' for n, a_, b in parts)
    h += table(150, 77.5, 133, ('', 'Old helmet', 'New helmet'), R, (33, 51, 49), size=9) + block(150, 143, 72, '<h2>Contents, by sheet</h2>') + f'<table style="left:150mm;top:149.4mm;width:74mm;font-size:9pt"><tbody>{cont}</tbody></table>'
    x, y = 236.0, 146.6; o += text(x, y, 'How to read the drawings', 4.23, DEEP, b=600) + rect(x, y + 4, 9, 5.6, '#fff', INK, .5) + text(x + 12, y + 8, 'black: the part', 3.0) + dim((x, y + 17), (x + 9.6, y + 17), '14') + text(x + 12, y + 17.4, 'blue: sizes, names', 3.0) + rect(x, y + 22, 9, 5.6, '#f6d5cf', MOVE, .4) + text(x + 12, y + 26, 'red: moves', 3.0) + text(x, y + 34, 'Sizes come from the real\n3D files. Weights, strengths\nand times are calculated.', 2.9, GREY)
    return o, head('Two helmets are designed. The next step is to print the new one', '') + block(14, 26, 124, a) + h
