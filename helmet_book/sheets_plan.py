"""What it costs, what can go wrong, the stages, and the first steps."""
from page import *; from charts import *; from refs import S
from sheets_next import go
import costs as C
PART = 'Costs, risks, plan'; SUMS = data('sums'); LIST = list(C.STAGES)


@sheet('What it costs', None, PART)
def costs():
    y = 30.0; X = (14.0, 135.0, 158.0); o = text(X[0], y, 'What', 3.2, DEEP, b=600) + text(X[1], y, 'From, Rs', 3.2, DEEP, 'end', 600) + text(X[2], y, 'To, Rs', 3.2, DEEP, 'end', 600) + line(14, y + 2.2, X[2], y + 2.2, DEEP, .35); y += 2.2; h = ''
    for k, (t, L) in C.STAGES.items():
        a, b = C.STAGE[k]; o += rect(14, y, X[2] - 14, 6.6, WASH) + text(15.5, y + 4.5, t, 3.2, DEEP, b=600) + (text(X[1], y + 4.5, C.near(a), 3.2, DEEP, 'end', 600) + text(X[2], y + 4.5, C.near(b), 3.2, DEEP, 'end', 600) if L else text(X[2], y + 4.5, 'free programs', 3.2, DEEP, 'end', 600)); y += 6.6
        for n, lo, hi, src in L: o += text(X[1], y + 3.7, f'{lo:,.0f}', 2.95, INK, 'end') + text(X[2], y + 3.7, f'{hi:,.0f}', 2.95, INK, 'end') + line(14, y + 5.15, X[2], y + 5.15, HAIR, .14); h += block(15.5, y + .75, 100, f'<p>{n}{S(*src)}</p>', 'body small'); y += 5.15
    o += line(14, y + .6, X[2], y + .6, DEEP, .35) + text(15.5, y + 6, 'All stages together', 3.6, INK, b=600) + text(X[1], y + 6, C.near(C.ALL[0]), 3.6, INK, 'end', 600) + text(X[2], y + 6, C.near(C.ALL[1]), 3.6, INK, 'end', 600)
    a = f'<h2>Already there</h2><p>XREAL One glasses, Anycubic Kobra 4 printer, laptop. They are not in the sums.</p><h2>Comes on top</h2><ul><li>Customs. The heat, depth and night cameras and the microphones come from abroad. The duty is about 31 %, so Rs {C.span(C.DUTY, -3)} more.{S("customs")}</li><li>Delivery, paint, and tools you may not have.</li><li>Failed prints. The largest part costs Rs 160 to 250.</li></ul>'
    b = f'<h2>If the AI should talk</h2><p>A Jetson costs Rs {C.span(C.JETSON)} more than the Raspberry Pi with its cooler ({go("ai_build")}). Decide before you buy either.</p><h2>If you also build the old helmet</h2><p>Rs {C.span(C.total(C.OLD))}, of which Rs 3,252 is electronics.{S("robu")} The strap, the battery alarm and a few plugs are not priced.</p><h2>For later</h2><p>Breathing radar about Rs {C.near(26 * C.RS)}.{S("mr60")} Ground sensor about Rs {C.near(69.95 * C.RS)}.{S("geo")} Two bare displays for your own glasses about Rs {C.near(418 * C.RS)}, without lenses.{S("oled")}</p>'
    c = '<h2>How sure is this</h2><p>Prices are from shops in December 2026. Dollar prices are counted with Rs 95. The number of screw packs is an estimate. Nothing has been ordered.</p>'
    return o, head(f'The new helmet costs Rs {C.span(C.STAGE["helmet"])}. Every stage together, Rs {C.span(C.ALL, -3)}', '') + h + block(172, 26, 111, a + b + c)


@sheet('Risks, rules, open decisions', None, PART)
def risks():
    R = [('Parts do not fit or slide', 2, 2, f'Print the lock and hinge set first ({go("new_parts")}). Sand or scale by 0.1 to 0.2 mm.'),
         ('Glasses touch or fog up', 2, 2, f'Try them in the glued front first ({go("glasses_fit")}). Both fans on.'),
         ('A lock or hinge wears out', 2, 2, 'Open it 50 times on the table. Print hinges and locks in PETG.'),
         ('Neck gets tired', 2, 2, 'With all sensors 1.63 kg. Start with 10 minutes. Nothing heavy at the front.'),
         ('Heat and stale air', 2, 3, 'Fans, breaks, never alone in the first tests. A CO2 sensor later.'),
         ('Somebody trusts it as protection', 2, 3, f'It is a costume until a lab says otherwise. For riding, wear a helmet with the ISI mark.{S("isi")}'),
         ('You see less to the sides', 3, 2, 'Not in traffic, not on a bike, not on stairs.'),
         ('AI misses a person, or sees one too many', 3, 3, 'Mark only when two sensors agree. In a real rescue it is an extra pair of eyes, never the only one.'),
         ('AI invents an answer', 2, 3, 'It may only read the list and the guides. No medical decisions.'),
         ('Guess or marker is in the wrong place', 3, 2, 'Show guesses dashed. Fade them after 5 seconds. Never walk by markers alone.'),
         ('Update from XREAL stops the free programs', 2, 2, 'Write down the version. Update only after others have tested it.'),
         ('Plastic goes soft', 2, 2, 'PLA softens at 57 °C. Never leave the helmet in a parked car.'),
         ('Battery or computer gets hot', 1, 3, 'A ready power bank in the pocket. No bare cells near the head.'),
         ('Money goes into the wrong part', 2, 1, 'One stage at a time. Every stage ends with a test.')]
    X = (14.0, 72.0, 92.0, 111.0); W_ = 190.0; y = 31.0; HT = 11.2; o = ''.join(text(x, y, t, 3.1, DEEP, b=600) for x, t in zip(X, ('Risk', 'Likely', 'Harm', 'What to do'))) + line(14, y + 2.2, W_, y + 2.2, DEEP, .35); y += 2.2; h = ''; dots = lambda x, y, n: ''.join(f'<circle cx="{n_(x + 1.3 + i * 3.6)}" cy="{n_(y)}" r="1.25" fill="{DEEP if i < n else "#fff"}" stroke="{DEEP}" stroke-width=".25"/>' for i in range(3))
    for t, p, q, w in R: o += dots(X[1], y + HT / 2, p) + dots(X[2], y + HT / 2, q) + line(14, y + HT, W_, y + HT, HAIR, .16); h += block(14, y, 56, f'<p><b>{t}</b></p>', 'body small', f'height:{HT}mm;display:flex;align-items:center') + block(X[3], y, W_ - X[3], f'<p>{w}</p>', 'body small', f'height:{HT}mm;display:flex;align-items:center'); y += HT
    L = [('A covered face scares people', 'Do not wear it near banks, airports or police.'), ('Cameras see people', f'Ask before you record somebody, and delete what you do not need. India’s data law spares private use, not a product.{S("dpdp")}'), ('Buying abroad', f'Heat cameras can need a permit. Ask a customs broker first.{S("import_in")}'), ('Radio', 'Only the free bands, with ready modules.')]
    Q = ['Which laptop or phone drives the glasses, and does its USB-C socket give a picture?', 'Raspberry Pi, or a Jetson that can also run the talking helper?', 'How far should it see? 30 m is cheap. 100 m costs many times more.', 'What comes first: rescue, games, or walks at night?', 'Is one cable to the pocket fine?', 'Is a second version with a longer back and an impact liner worth a lab test?']
    return o, head('The largest risk is trusting it too much', '') + h + block(202, 26, 81, '<h2>Rules to keep</h2>') + table(202, 32.6, 81, None, [(f'<b>{a}</b><br>{b}',) for a, b in L], (81,), size=9) + block(202, 95, 81, '<h2>Open decisions</h2><ol>' + ''.join(f'<li>{q}</li>' for q in Q) + '</ol><h2>How this was judged</h2><p>One dot is low, three are high. These are estimates, nobody has measured them.</p>')


@sheet('The stages', None, PART)
def roadmap():
    ST = [('helmet', 'New helmet in PLA', 'First the lock and hinge set, then the rest. 46 printer hours.', 'Both locks click 50 times on the table. The head goes in without touching.'),
          (None, 'Glasses, steps 1 to 3', f'Your own picture in the helmet. Read the motion, steer the lens ({go("glasses_steps")}).', 'A marker on a door stays on that door while you turn your head.'),
          ('finder', 'Heat camera, one radar, first AI', f'On a table, with a laptop. The first real people finder. AI steps 1 to 3 ({go("ai_build")}).', 'It finds a person at 15 m in the dark in 9 of 10 tries.'),
          ('wear', 'On the helmet', 'Sensor seats, depth camera, pocket computer, power bank. AI steps 4 and 5.', 'You wear it for 30 minutes. Neck, heat and cable are fine. The marker is less than 100 ms late.'),
          ('ai', 'Local AI complete', 'It remembers, guesses the next seconds, listens and answers. AI steps 6 and 7. The programs are free.', 'After 2 seconds behind a screen, a friend is inside the circle in 9 of 10 tries.'),
          ('round', 'All round', 'Three more radars, rear camera, microphones, buzzers. AI step 8.', 'With closed eyes you point to where somebody walks, 9 of 10 times.'),
          ('shell', 'Better shell', 'Hinges and locks in PETG. One test plate, then one side with carbon and Kevlar.', 'The plate bends less than half as much as PLA. The radar still sees through its window.'),
          ('', 'Then decide', 'Your own display without the XREAL housing, or a version that protects.', 'Only with a second pair of glasses, or with an engineer and a test lab.')]
    X = (14.0, 24.0, 118.0, 197.0); y = 38.0; HT = 18.2; o = text(X[1], y, 'Stage', 3.2, DEEP, b=600) + text(X[2], y, 'Go on when', 3.2, DEEP, b=600) + text(X[3], y, 'Spent up to here, in Rs', 3.2, DEEP, b=600) + line(14, y + 2.2, 283, y + 2.2, DEEP, .35); y += 2.2; y1 = y; h = ''; a = b = 0; u = 60 / 100000; end = y + 7 * HT; o += ''.join(line(X[3] + v * u, y, X[3] + v * u, end, HAIR, .15) + text(X[3] + v * u, end + 4, f'{v:,}', 2.7, GREY, 'middle') for v in (0, 30000, 60000, 90000))
    for i, (k, t, w_, g) in enumerate(ST):
        o += balloon(17.2, y + 6.2, i + 1, r=3.1) + (line(14, y + HT, 283, y + HT, HAIR, .2) if i < 7 else ''); h += block(X[1], y + 2.8, 88, f'<p><b>{t}</b></p><p style="margin-top:.4mm">{w_}</p>', 'body small') + block(X[2], y + 2.8, 73, f'<p>{g}</p>', 'body small')
        if k: p = C.STAGE[k]; a += p[0]; b += p[1]
        if k != '': m = (a + b) / 2; o += bar(X[3], y + 5.4, m * u, 6, NEWC, 1.0) + text(X[3] + m * u + 1.8, y + 9.6, f'about {C.near(m, -3)}', 3.1, INK, b=600, halo=True)
        y += HT
    assert abs(m - sum(C.ALL) / 2) < 1; o += line(X[3], y1, X[3], end, INK, .25)
    return o, head('Eight stages. Each has a test that decides if the next one is worth it', 'You can stop after any stage and still have something to use.', 200) + h + block(197, end + 6.5, 86, f'<p>Middle of the lowest and highest prices on {go("costs")}. Customs and delivery come on top.</p>', 'body small')


@sheet('First steps', None, PART)
def first_steps():
    P = [('Lock and hinge set', 5.4, 101, '12 pieces'), ('Front shell, face, inside', 23.8, 729, '53 pieces'), ('Back, right side, looks', 16.7, 377, '34 pieces')]; assert abs(sum(p[1] for p in P) - 45.9) < .05 and sum(p[2] for p in P) == 1207
    x = 14.0; u = 269 / 45.9; y = 34.0; o = text(14, y - 2.6, 'Printer time, to scale: 45.9 hours, 1,207 g', 3.4, DEEP, b=600); col = ('#0e3d7e', '#257de0', '#84b9f3')
    for (t, hr, g, n), c in zip(P, col): w = hr * u; o += rect(x, y, w - .8, 9, c, r=1) + text(x + .4, y + 13.6, t, 3.1, INK, b=600) + text(x + .4, y + 17.8, f'{hr:g} h, {g} g', 2.9, GREY) + text(x + w - 3, y + 6, n, 3.0, '#fff' if c != col[2] else INK, 'end', 500); x += w
    T = [('Buy PLA, screws, foam, glue', f'About Rs {C.span(C.STAGE["helmet"])} ({go("costs")}).', 'Two spools, all screws of the list on ' + go('new_hardware') + '.'),
         ('Print the lock and hinge set', '5.4 hours, 101 g.', 'It clicks and opens 50 times by hand. If not, only 101 g are lost.'),
         ('Print front, face and inside parts', '23.8 hours, 729 g. Glue the front.', 'The head goes in. The real XREAL One goes in and out without touching. Only now glue in guides and forehead rest.'),
         ('Print the rest and put it together', '16.7 hours, 377 g.', 'The back runs freely. 50 openings on the table, then 10 on the head with somebody beside you.'),
         ('Wear it', '10 minutes, then 30.', 'Neck, breath, fog and noise are fine. Write down what is not.'),
         ('Own picture in the glasses', f'Glasses steps 1 to 3 ({go("glasses_steps")}). Free.', 'A marker on a door stays on that door.'),
         ('Heat camera, radar, first AI', f'About Rs {C.span(C.STAGE["finder"])}, on a table.', 'It finds a person at 15 m in the dark, 9 of 10 times.'),
         ('Decide about the rest', f'About Rs {C.near(C.STAGE["wear"][0], -3)} to {C.near(C.STAGE["wear"][1], -3)} for the next stage.', 'Go on only if step 7 was convincing.')]
    X = (14.0, 24.0, 84.0, 150.0); y = 63.0; HT = 11.9; o += ''.join(text(a, y, t, 3.2, DEEP, b=600) for a, t in zip(X[1:], ('Step', 'Time, weight or money', 'Done when'))) + line(14, y + 2.2, 283, y + 2.2, DEEP, .35); y += 2.2; h = ''
    o += line(17.2, y + HT / 2, 17.2, y + 7.5 * HT, NOTE, .3)
    for i, (a, b, c) in enumerate(T): o += balloon(17.2, y + HT / 2, i + 1, r=3.1) + (line(24, y + HT, 283, y + HT, HAIR, .16) if i < 7 else ''); h += ''.join(block(xx, y, w, f'<p>{q}</p>', 'body small', f'height:{HT}mm;display:flex;align-items:center') for xx, w, q in ((X[1], 58, f'<b>{a}</b>'), (X[2], 64, b), (X[3], 133, c))); y += HT
    o += line(14, y + 1.5, 283, y + 1.5, DEEP, .25); N = ['Nothing is printed yet. All numbers of both helmets come from 3D models, slicer runs and calculations.', 'Nobody has reported a Raspberry Pi with an XREAL One. Test the picture before you buy the Pi.', 'No measured power use of the glasses was found. The 3 W are a guess.']; M = ['Radar through the wall and the carbon shells are calculated, not measured.', 'The reach of the heat cameras is the best case. Warm evenings cut it a lot.', 'The speeds of the AI come from other people’s tests, not from this helmet.']; li = lambda K: '<ul>' + ''.join(f'<li>{q}</li>' for q in K) + '</ul>'
    return o, head('The first test needs 101 g of plastic and 5.4 printer hours', '') + h + block(14, y + 4.5, 132, '<h2>Not proven yet</h2>' + li(N), 'body small') + block(152, y + 11, 131, li(M), 'body small')
