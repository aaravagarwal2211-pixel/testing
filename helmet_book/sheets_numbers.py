"""All the numbers: the spec list explained, filament, weight, fit, strength."""
import re
from page import *; from charts import *; from refs import S
from sheets_old import OLD, PM, hm, g_
SUMS = data('sums'); PART = 'Numbers'; KG = 1000 / PM; rs = lambda v: f'{round(v, -1):,.0f}'; LOW, HIGH = 800, 1256          # rupees per kg of PLA
NEW_G, OLD_G, BOX_G = 1207, 1041, 64


@sheet('Spec list 1: shape, fit and opening', None, PART)
def spec():
    R = [('Outside: wide, long, tall', '254 x 300 x 316 mm, and 261 mm wide with its side rails', '261 x 308 x 316 mm', 'The new back is 8 mm longer. That is the room for the hinges and for the pads behind your head.'),
         ('Wall', '2.65 mm, about 3 mm with ribs', 'the same', 'Stiff enough to keep its shape. A real helmet has a harder shell and 30 to 40 mm of foam behind it.' + S('liner')),
         ('Eye openings', 'two, 59.5 x 37 mm each, 41 mm apart', 'the same', 'The face was kept as it is. Nothing sits in front of the glasses.'),
         ('Fits heads', '54 to 58 cm, 60 cm is snug', '54 to 58 cm, 60 cm is too tight', 'Measured round the forehead. You enter the new one from behind, past the chin cradle, and that costs room.'),
         ('Tightest place', '6 mm between a servo and a 56 cm head, 3 mm at 58 cm', '3.3 mm while a 58 cm head goes in', 'Both are slim outside. The price is little room inside.'),
         ('View', '81 % of a field of 60 x 40 degrees, with bare eyes', '98 % of the XREAL picture has free view behind it', 'The nose bridge of the mask hides a strip from one eye. The other eye fills it in.'),
         ('What opens', 'jaw and brow, 249 g in one piece', 'the back piece, and one strip on each side', 'The old one opens to show your face. The new one opens so that you can get in and out without a strap.'),
         ('Way it travels', '39 mm forward, then 65 degrees up', 'strips 15 degrees out, then the back 100 mm up and 33 degrees over', 'Each has to clear an edge first: the old face your forehead plate, the new back your neck.'),
         ('Moved by', 'two MG995 servos and a button', 'your hands and two red tabs', 'No motor means no battery, no code and nothing that can stall.'),
         ('Time to open', '1.1 to 3.4 seconds, in four styles', 'as fast as your hands', 'The styles of the old helmet are in its Arduino code. Hold the button 3 seconds to change them.'),
         ('Force', 'at most 2.2 of about 10 kgf cm per servo', 'about 8 N to push past the click', 'The servo uses a fifth of its strength. 8 N is the weight of 0.8 kg.'),
         ('Stays open by', 'the servos, for 5 minutes, then it closes', 'a springy finger in the side band', 'The click holds 362 N mm. The back pulls with 165, so it holds more than twice the load.'),
         ('Stays shut by', 'the servos and the angle of the links', 'two hooks, each under a steel M5 screw', 'If the power fails, the old face may sag, depending on the friction in your servos. The new back cannot.'),
         ('Joints you can see', 'a gap of 1.6 mm round the face', 'lines of 0.3 to 0.4 mm', 'The old face needs its gap to move. Behind the new lines foam tape keeps the light out.'),
         ('Held on the head by', 'a 20 mm chin strap and foam', 'the chin cradle and a shelf under the skull', 'Without a strap, a head gets out of the shut helmet only if the foam gives way by 22 to 32 mm.')]
    return '', head('Same face and almost the same size, but two very different ways to open', '') + table(14, 26, 269, ('Spec', 'Old helmet', 'New helmet', 'What it means'), [(f'<b>{a}</b>', *r) for a, *r in R], (41, 66, 60, 102), cls='loose', size=9)


@sheet('Spec list 2: printing, weight, power and cost', None, PART)
def spec_print():
    box = OLD_G + BOX_G
    R = [('Files and pieces', '36 files, 83 pieces', '63 files, 99 pieces', '34 of the old pieces and 26 of the new ones are small pins that line up the seams.'),
         ('Filament', f'1,041 g or 349 m, plus 64 g or 21 m for the pocket box', '1,207 g or 405 m', f'One metre of 1.75 mm PLA weighs {PM:.2f} g. A 1 kg spool holds {KG:.0f} m.'),
         ('Support material in that', '34 g, broken off and thrown away', 'none, only 6 g of small feet that snap off', 'In the new files every part lies so that nothing hangs in the air.'),
         ('Printing time', '38 hours, plus 2.2 for the pocket box', '46 hours', 'Printer time, spread over 36 and 63 files. The longest is the jaw.'),
         ('Biggest part', 'jaw, 241 x 171 x 170 mm, 217 g, 5 h 53', 'jaw, the same size, 199 g, 5 h 06', 'You need 250 mm each way. The Kobra 4 has 260 mm.' + S('kobra')),
         ('Settings for the shell', '0.4 mm nozzle, 0.2 mm layers, 3 walls, 15 % infill', 'the same', 'Three walls from each side meet in the middle of a 2.65 mm wall. So the shell is almost solid, and more infill would change little.'),
         ('Settings for moving parts', '5 walls, solid', '6 walls, solid', 'These carry the load. Print them the way they lie in the file, so that the layers run along the force.'),
         ('Screws', '55, all M3', '47: M3, two M4, two M5', 'All standard sizes. Neither helmet needs melt-in inserts.'),
         ('Weight ready to wear', 'about 1.29 kg, with glasses 1.37 kg', 'about 1.30 kg, with glasses 1.38 kg', 'For comparison: a carbon motorcycle helmet from ROOF weighs 1.09 to 1.15 kg, impact foam included.' + S('ro200')),
         ('Balance point, from the ears', '39 mm in front and 58 mm above, open 58 and 91 mm', '22 mm in front and 38 mm above', 'The closer to the ears, the less your neck has to hold. The new one sits better.'),
         ('Power', '7.4 V battery with 1300 mAh, turned into 5.2 V, 5 A fuse', 'none', 'Battery, fuse, switch and regulator sit in a printed box in your pocket.'),
         ('Electronics in the helmet', 'two servos, Arduino Nano, two fans, button', 'seats for two fans, nothing else', 'The glasses take their power from the phone or computer they are plugged into.' + S('xr_connect')),
         ('Cables', 'about 1 m to the pocket, plus the glasses', 'only the glasses', 'The cable is about 4 mm thick and has a way of at least 12 mm.'),
         ('Cost of the filament', f'Rs {rs(box * LOW / 1000)} to {rs(box * HIGH / 1000)}, with the box', f'Rs {rs(NEW_G * LOW / 1000)} to {rs(NEW_G * HIGH / 1000)}', f'PLA costs about Rs {LOW} to {HIGH:,} per kg in India.' + S('pla_p', 'pla_p2')),
         ('Cost of the electronics', 'Rs 3,252 at Robu.in on 2 December 2026', 'none', 'Charger included.' + S('robu') + ' Screws, foam, plugs, strap and glue come on top for both.')]
    return '', head('Both weigh about 1.3 kg. The new one takes more filament, but no electronics', '') + table(14, 26, 269, ('Spec', 'Old helmet', 'New helmet', 'What it means'), [(f'<b>{a}</b>', *r) for a, *r in R], (41, 66, 60, 102), cls='loose', size=9)


KIND = dict(shell='Jaw Brow Side Crown Rear Nape', move='Servo Push_Rod Crank Link', inside='Electronics Fan_Seat Glasses Strap Cable Pin', looks='Mount Pod Tab Rail')


def old_groups():
    """grams of the old helmet by what the parts do, as the slicer gave them: left and right one by one, small parts times their number"""
    S = json.load(open(os.path.join(HERE, '..', 'ronin_helmet_project', 'checks', 'results', 'slice_new.json'))); g = dict.fromkeys(KIND, 0)
    for k, v in S.items():
        if k.startswith(('00_', 'Pocket', 'Glasses_Guide_Wide')): continue          # not part of the 1,041 g
        w = [q for q, names in KIND.items() if k.startswith(tuple(names.split()))]; assert len(w) == 1, (k, w); g[w[0]] += v['total'] * int((re.findall(r'_x(\d+)$', k) or [1])[0])
    return g


@sheet('Filament', None, PART)
def filament():
    g = old_groups(); N = {k: v['grams'] for k, v in SUMS['new']['groups'].items()}; n = dict(shell=N['Front shell and face'] + N['Back piece and side strips'], move=N['Hinges, bands, locks, brackets'], inside=N['Inside: chin, forehead, nape, fans, glasses'], looks=N['Looks only: mount, pods, trim, caps']); assert abs(sum(n.values()) - NEW_G) < 2 and abs(sum(g.values()) - OLD_G) < 1, (sum(n.values()), sum(g.values()))
    x0, y0, k = 58.0, 39.5, 78 / 900; X = lambda v: x0 + v * k; h, step = 4.8, 18.0; rows = [('shell', 'Shell and face', 'the part you see'), ('move', 'Moving parts', 'servo drive; hinges, bands, locks'), ('inside', 'Inside', 'chin cradle, shelf, guides'), ('looks', 'Looks', 'front mount, pods, trim')]
    o = text(14, 29.75, 'Where the filament goes, in grams', 4.23, DEEP, b=600) + legend(14, 36, [(OLDC, 'old helmet, 1,041 g'), (NEWC, 'new helmet, 1,207 g')]) + ruler(X, (0, 200, 400, 600, 800), y0, y0 + step * 4 - 1.6, size=2.7) + line(x0, y0, x0, y0 + step * 4 - 1.6, '#7b8592', .25)
    for i, (key, t, sub) in enumerate(rows):
        y = y0 + 2.2 + i * step; o += text(x0 - 3, y + 4.4, t, 3.2, INK, 'end', 600) + text(x0 - 3, y + 8.5, sub, 2.75, GREY, 'end')
        for j, (v, c) in enumerate(((g[key], OLDC), (n[key], NEWC))): yy = y + j * (h + .7); o += bar(x0, yy, v * k, h, c) + text(X(v) + 1.4, yy + h * .73, f'{v:.0f} g', 2.9, INK, b=500)
    a = '<h2>Why the new one needs 166 g more</h2><p>The shells weigh almost the same. Bands, hinges and locks need more than twice as much as the servo drive, and the chin cradle and the shelf under the skull are new. In return it has no support waste.</p>'
    q = lambda v: math.ceil(v * 1.15 / 1000); R = [(t, f'{v:,} g', f'{v / PM:,.0f} m', f'{v * 1.15 / 1000:.2f} kg', q(v), f'Rs {q(v) * LOW:,} to {q(v) * HIGH:,}') for t, v in (('New helmet', NEW_G), ('Old helmet with pocket box', OLD_G + BOX_G), ('Both', NEW_G + OLD_G + BOX_G))]
    F = [('Jaw', '199 g', '67 m', '5 h 06', '160 to 250'), ('Back piece', '158 g', '53 m', '4 h 25', '130 to 200'), ('Side', '118 g', '40 m', '3 h 48', '90 to 150'), ('Lock parts, one side', '101 g', '34 m', '5 h 24', '80 to 130')]
    vol = NEW_G / 1.24; M = [('PLA', '1,207 g', f'Rs {rs(NEW_G * LOW / 1000)} to {rs(NEW_G * HIGH / 1000)}' + S('pla_p', 'pla_p2'), '57 °C' + S('pla_d'), 'First print. Stiff and easy. It can warp in a parked car: a dashboard in the sun reaches about 69 °C.' + S('car')), ('PETG', f'{vol * 1.28:,.0f} g', f'Rs {rs(vol * 1.28 * .888)} to {rs(vol * 1.28 * 2.027)}' + S('petg_p'), '69 °C' + S('petg_d'), 'Hinges, bands and locks. It bends before it breaks.'), ('ASA', f'{vol * 1.05:,.0f} g', f'about Rs {rs(vol * 1.05 * 1.098)}' + S('asa_p'), '100 °C' + S('heat_t'), 'Sun and heat. Wants a closed printer and fresh air in the room.'), ('Nylon with carbon', f'{vol * 1.09:,.0f} g', 'no price found', '186 °C' + S('pa_d'), 'Core for carbon skins. Needs dry filament and a hard nozzle.')]
    c = '<h2>How the numbers were made</h2><p>Every file went through a slicer with a profile close to the Kobra 4. That gives the grams and hours. Metres follow from the weight. Prices are what shops in India showed in December 2026, without delivery.</p><h2>Colours</h2><p>Only the two red slides of the new helmet need a second colour, 3.2 g. Everything else can come from the same black spool.</p>'; q = 'loose'; v = 9
    return o, head('Three 1 kg spools print both helmets, with 15 % to spare', '') + block(14, 121, 128, a) + block(14, 147, 128, c) + block(158, 26, 125, '<h2>Spools to buy</h2>') + table(158, 32.5, 125, ('For', 'Grams', 'Length', 'With 15 %', 'Spools', 'PLA'), R, (39, 16, 17, 16, 13, 24), (1, 2, 3, 4), q, size=v) + block(158, 66.5, 125, '<h2>What a failed print costs</h2>') + table(158, 73, 125, ('New helmet', 'Grams', 'Length', 'Time', 'Rs'), F, (45, 18, 18, 20, 24), (1, 2, 3), q, size=v) + block(158, 114, 125, '<h2>The new helmet in other plastics</h2>') + table(158, 120.5, 125, ('Plastic', 'Weight', 'Cost', 'Softens at', 'Good for'), M, (20, 15, 25, 16, 49), (1,), q, size=v)


# weight of the old helmet: printed parts without supports and rails from the slicer, the rest estimated from typical parts
OLD_W = [('Printed parts', 1005, 1207), ('Servos, fans, Arduino, wires', 173, 0), ('Screws and springs', 50, 76), ('Foam, trim, strap', 60, 17)]
@sheet('Weight and balance', '1 : 3', PART)
def weight():
    f = Fig('new_side', 1 / 3, pin=((0, 0, 0), (62, 110))); A = lambda F, z: f.at((0, F, z)); o = f.img() + cross(*A(0, 0), 1.8) + axis(*A(0, 175), *A(0, -128)); pts = [('New helmet', 21.6, 37.5, NEWC, (128, 88)), ('New helmet with sensors and glasses', 29.3, 44.5, '#0e3d7e', (128, 73)), ('Old helmet, shut', 39, 58, OLDC, (128, 58)), ('Old helmet, open', 58, 91, '#5f6670', (128, 43))]
    for t, F, z, c, (x, y) in pts: p = A(F, z); o += line(x - 1.2, y - 1, *p, NOTE, .18) + f'<circle cx="{n_(p[0])}" cy="{n_(p[1])}" r="1.75" fill="{c}" stroke="#fff" stroke-width=".6"/>' + text(x, y, t, 3.1, INK, b=600) + text(x, y + 4, f'{F:.0f} mm in front, {z:.0f} mm above', 2.8, GREY)
    o += text(A(0, 0)[0] - 3, A(0, 0)[1] + 4.6, 'Ear canal', 2.9, NOTE, 'end', halo=True)
    o += caption(70, 163, 'Where the weight sits, seen from the right')
    tot = [sum(r[i] for r in OLD_W) for i in (1, 2)]; R = [(a, f'{b:,} g', f'{c:,} g' if c else 'none') for a, b, c in OLD_W] + [('Helmet', f'{tot[0]:,} g', f'{tot[1]:,} g'), ('With the XREAL One, 84 g', f'{tot[0] + 84:,} g', f'{tot[1] + 84:,} g')]; assert abs(tot[1] - 1300) < 2
    x0, y0, k = 236.0, 105.0, 38 / .8; GL = .084 * 9.81 * .062; N = [('New helmet', 1.300 * 9.81 * .0216 + GL, NEWC), ('New with sensors', 1.631 * 9.81 * .0293, '#0e3d7e'), ('Old helmet, shut', 1.288 * 9.81 * .039 + GL, OLDC), ('Old helmet, open', 1.288 * 9.81 * .058 + GL, '#5f6670')]
    o += text(192, 92, 'How hard it tips your head forward', 4.23, DEEP, b=600) + text(192, 96.6, 'in N m, always with the glasses on', 2.9, GREY) + ruler(lambda v: x0 + v * k, (0, .2, .4, .6), 100, 100 + 4 * 8.4, '%g') + line(x0, 100, x0, 133.6, '#7b8592', .25)
    for i, (t, v, c) in enumerate(N): y = 102 + i * 8.4; o += text(x0 - 2.5, y + 3.4, t, 2.9, INK, 'end') + bar(x0, y, v * k, 4.6, c) + text(x0 + v * k + 1.4, y + 3.4, '%.2f' % v, 2.9, INK, b=500)
    a = '<h2>What it does to your neck</h2><p>Your neck muscles must hold back whatever sits in front of the ears. The new helmet pulls 40 % less than the old one with its face shut, and 58 % less than the old one with its face open.</p><p>In a study with up to 2.07 kg on the head, neck load and pain rose with the weight.' + S('neck') + ' So keep everything you add small, and put batteries in a pocket.</p>'
    b = '<h2>How sure is this</h2><p>The new helmet was added up part by part, with real screws and foam. For the old one, everything except the printed parts is an estimate, good to about 50 g.</p>'
    return o, head('Both weigh 1.3 kg, but the new one sits closer to your ears', 'Weight in front of the ears pulls your head down. The closer the points are to the cross, the better.', 236) + block(192, 26, 91, '<h2>What it weighs, ready to wear</h2>') + table(192, 32.5, 91, ('', 'Old', 'New'), R, (51, 20, 20), (1, 2), 'loose', foot=2, size=9) + block(192, 146, 91, a) + block(14, 172, 150, b)


FIT = [('Head going in from behind', (8.9, 6.3, 3.3, -.2)), ('Glasses to anything hard, worn right', (7.7, 7.1, 5.0, 1.4)), ('Glasses worn 2 mm off or tilted', (5.9, 5.2, 3.1, None)), ('Glasses to the soft foam cord', (6.9, 4.2, 2.1, 1.3)), ('Putting it on and off with glasses', (8.2, 6.3, 3.4, 0))]
SERVO = ('Servo to the temple', (None, 5.7, 3.0, .5)); HEADS = {54: (147, 192), 56: (153, 200), 58: (159, 208), 60: (164, 215)}
@sheet('Which heads fit', '1 : 2.6', PART)
def fit():
    s = 1 / 2.6; f = Fig('new_eye', s, pin=((0, 0, 0), (67, 100))); o = f.img(); ND = data('new_data'); from sheets_new import MOVE_CUT_, SHELL_CUT
    col = lambda k: MOVE_CUT_ if k.startswith(('Rear_Shell', 'Strip')) else '#e0912f' if k.startswith(('Crown_Bracket', 'Back_Bracket', 'Knee', 'Side_Band', 'Band')) else '#cdbf93' if k.startswith('Soft') else '#7d8794' if k.startswith('Metal') else '#8f82ab' if k.startswith(('Chin', 'Forehead', 'Nape', 'Glasses')) else SHELL_CUT
    for k, L in ND['cuts']['eye'].items(): o += cut_path(L, f.flat, col(k), '#fff', .1)
    ramp = dict(zip(HEADS, ('#84b9f3', '#257de0', '#154e90', MOVE))); seat = {54: -2, 56: -2, 58: -1, 60: -1}
    for cm, (w, l) in HEADS.items(): p = [f.flat(w / 2 * math.cos(t), l / 2 * math.sin(t) + seat[cm]) for t in np.linspace(0, 2 * math.pi, 121)]; o += poly(p, ramp[cm], .5, close=True)
    for i, (cm, c) in enumerate(ramp.items()): y = 88 + i * 6.4; o += line(56, y, 62.5, y, c, .7) + text(64.5, y + 1.05, f'{cm} cm', 3.1, INK, b=500)
    o += caption(67, 156, 'Four head sizes in the new helmet, at eye height'); kind = lambda v, a=4.0, b=2.0: 'good' if v >= a else 'warn' if v >= b else 'bad'
    X = [204, 226, 248, 270]; y = 31; o += ''.join(text(x, y, f'{c} cm', 3.2, DEEP, 'middle', 600) for x, c in zip(X, HEADS)) + text(140, y, 'New helmet, free space in mm', 4.0, DEEP, b=600) + line(140, y + 2.2, 283, y + 2.2, DEEP, .35)
    def row(y, t, V, show, last=False):
        q = text(140, y + 1.1, t, 3.1, INK) + line(140, y + 4, 283, y + 4, HAIR, .16)
        for x, v in zip(X, V): q += text(x, y + 1.1, '–', 3.1, GREY, 'middle') if v is None else (mark(x - 6, y, show(v)) if show else '') + text(x + (1.6 if show else 0), y + 1.1, 'touches' if v == 0 and show else f'{v:.1f}' if show else f'{v:.0f}', 3.1, INK, 'middle', 500)
        return q
    for i, (t, V) in enumerate(FIT): o += row(38 + i * 7.7, t, [v if v is None or v > 0 else 0 for v in V], kind)
    y = 38 + 5 * 7.7; o += text(140, y + 1.3, 'Verdict', 3.2, INK, b=600) + ''.join(mark(x - 9, y + .1, k) + text(x - 6.6, y + 1.3, t, 3.2, INK, b=600) for x, t, k in zip(X, ('fits', 'fits', 'snug', 'too tight'), ('good', 'good', 'warn', 'bad')))
    y = 91; o += text(140, y, 'Old helmet, free space in mm', 4.0, DEEP, b=600) + ''.join(text(x, y, f'{c} cm', 3.2, DEEP, 'middle', 600) for x, c in zip(X, HEADS)) + line(140, y + 2.2, 283, y + 2.2, DEEP, .35) + row(98, *SERVO, kind)
    for i, (t, V) in enumerate(data('room')['old'].items()): o += row(105.7 + i * 7.0, t + (', room for foam' if i == 0 else ''), [V[str(c)]['middle'] for c in HEADS], None)
    y = 105.7 + 6 * 7.0 + .6; o += text(140, y + 1.3, 'Verdict', 3.2, INK, b=600) + ''.join(mark(x - 9, y + .1, k) + text(x - 6.6, y + 1.3, t, 3.2, INK, b=600) for x, t, k in zip(X, ('fits', 'fits', 'snug', 'very snug'), ('good', 'good', 'warn', 'warn')))
    o += ''.join(mark(x, 160.6, k) + text(x + 2.6, 161.7, t, 2.9, GREY) for x, k, t in ((141.5, 'good', '4 mm or more'), (170, 'warn', '2 to 4 mm'), (193, 'bad', 'less than 2 mm, or it touches'))) + text(283, 161.7, '– not checked', 2.9, GREY, 'end')
    a = '<h2>What to do with this</h2><p>The head size is measured round the forehead. Room for foam means: straight out from the skin to the shell, typical for a spot of 4 x 4 cm. The new shell has the same room, and 5 to 7 mm more at the nape. The heads and the glasses are models, good to about 2 mm. So try your own glasses with the glued front before you glue in the guides and the forehead rest.</p>'
    b = '<h2>It stays on without a strap</h2><p>With the new helmet shut and 8 mm of foam at chin and nape, a head slips out only if the foam gives way by 22, 26, 29 or 32 mm (54 to 60 cm). Foam of 8 mm cannot do that.</p>'
    return o, head('Both fit heads from 54 to 58 cm. At 60 cm it gets too tight', '') + block(14, 166, 118, b) + block(140, 166, 143, a)


@sheet('The glasses inside the helmet', '1 : 2.6', PART)
def glasses_fit():
    f = Fig('glasses_in', 1 / 2.6, pin=((0, 0, 0), (67, 97))); A = lambda x, F: f.at((x, F, 40)); o = f.img(); go = lambda k: f'<a href="#{k}">sheet {page_of(k)}</a>'
    o += note(103, 40, 'about 7 mm', A(56, 114), size=2.9, b=600, small='to the side shell') + note(31, 40, 'about 4 mm', A(-67, 112), a='end', size=2.9, b=600, small='to the foam cord') + note(118, 66, 'about 7 mm', A(81.5, 35), size=2.9, b=600, small='to the guide', shoulder=1.2) + note(21, 131, 'Plug', A(-60, -51), size=2.9, a='end', shoulder=1) + on(*A(0, 106), 'XREAL One', 2.9, DEEP) + on(*A(0, 10), 'head, 56 cm', 2.9, GREY)
    o += caption(67, 156, 'The glasses on a 56 cm head, seen from above', 'Cut at eye height. Blue: the glasses. Purple: forehead rest and guides.')
    y = 171; o += text(14, y, 'Free space from the glasses to anything hard', 3.6, DEEP, b=600) + line(14, y + 2, 132, y + 2, DEEP, .3)
    for i, (c, v, k, t) in enumerate((('54 cm', '8 mm', 'good', 'fits'), ('56 cm', '7 mm', 'good', 'fits'), ('58 cm', '5 mm', 'warn', 'snug'), ('60 cm', '1 mm', 'bad', 'too tight'))): x = 14 + i * 30.5; o += text(x, y + 7.2, c, 3.0, GREY) + text(x, y + 13, v, 4.4, INK, b=600) + mark(x + 1.5, y + 17.6, k) + text(x + 4, y + 18.7, t, 3.0, INK, b=500)
    I = [('Not the real pair yet', 'The glasses here are a 3D model built from the data sheet and pictures, good to about 2 mm.', 'Try the real pair in the glued front before the guides and the forehead rest go in.'),
         ('Heads over 58 cm', 'At 60 cm only 1 mm is left, and the head itself touches the chin cradle.', 'Leave the cradle out. For comfort it needs a larger shell.'),
         ('Foam cord at the forehead', 'On a 58 cm head it touches the glasses softly when they sit 2 mm off.', 'Trim the cord at that spot.'),
         ('Buttons out of reach', 'With the helmet shut, no finger gets to the buttons on the glasses.', f'Set them before you shut it, or by program ({go("glasses_steps")}).'),
         ('Fog and heat', 'Not tested. The model says nothing about breath on the lenses.', 'Fit both fans. Wear it 10 minutes first, then 30.'),
         ('Normal spectacles', 'The check assumes that none are worn under the XREAL One.', 'Use lens inserts made for the XREAL.')]
    G = 'Clear view past the helmet for 98 to 99 % of the picture, with both eyes. One eye alone: 69 to 76 %.|The helmet goes on and comes off with the glasses on the nose.|The parts that move stay at least 16 mm away from the glasses, and 11 mm from the plug.|The cable has a way out at least 12 mm wide. It is about 4 mm thick.|Nothing sits in front of the lenses.'.split('|')
    b = '<p>The guides stood in the way by up to 4.5 mm and were moved. A forehead rest now stops the head in the same place every time. The head sits 3.5 mm further back, and the foam cord got 1 mm thinner.</p>'
    return o, head('The XREAL One fits heads up to 58 cm. At 60 cm it is too tight', '') + block(142, 26, 141, '<h2>What works</h2><ul>' + ''.join(f'<li>{q}</li>' for q in G) + '</ul>') + block(142, 63, 141, '<h2>Known issues</h2>') + table(142, 69.6, 141, ('Issue', 'What the check shows', 'What to do'), [(f'<b>{a}</b>', b_, c) for a, b_, c in I], (32, 56, 53), size=9, cls='loose') + block(142, 151, 141, '<h2>Already fixed</h2>' + b + '<h2>Only a print can show</h2><p>If the real pair matches the model, how it feels after half an hour, and if the temples slide in without catching.</p>')


@sheet('How strong the parts are', None, PART)
def strength():
    import re; T = open(os.path.join(REPO, 'ronin_split_back', 'checks', 'results', 'strength.txt')).read(); find = lambda s: float(re.search(re.escape(s) + r'.*?breaks at about (\d+) times', T).group(1))
    G = [('New helmet, locks', [('Red slide, strip pulled out, 50 N', find('red slide: strip pulled out')), ('Recess plate pulled outwards, 100 N', find('recess: pulled outwards')), ('Lock cover, pushed by the slide, 50 N', find('lock cover, 50 N')), ('Recess plate pulled back, 100 N', find('recess: pulled back')), ('Stud plate, back piece pulled, 100 N', find('stud plate: back piece'))]), ('New helmet, hinges and back', [('Edge of the back piece, tab pushed 10 N outwards', find('edge of the back piece')), ('Hinge in the strip, tab pushed 10 N outwards', find('hinge, strip side: 10 N')), ('Hinge in the strip, 50 N on the axle', find('hinge, strip side, 50 N')), ('Hinge in the back, 50 N along the band', find('hinge, back side, 50 N along')), ('Hinge in the back, 50 N on the axle', find('hinge, back side, 50 N on'))]), ('New helmet, bands and brackets', [('Side band, 10 N sideways', find('side band pushed sideways')), ('Middle band, 10 N sideways', find('middle band pushed')), ('Bracket in the crown, 50 N on each band', find('bracket in the crown')), ('Bracket in the back, 50 N on each band', find('bracket in the back')), ('Bracket at the side, 50 N', find('bracket at the side'))]), ('Old helmet', [('Crank, servo stalled and face jammed', 45 / 45), ('Servo arm, the same', 45 / 43), ('Driven link, the same', 45 / 39), ('Driven link, 10 N sideways', 45 / 37), ('Push rod, servo stalled and face jammed', 45 / 21), ('Driven link, normal lifting', 45 / 7), ('Servo frame, servo stalled and face jammed', 45 / 5)])]
    x0, x1, y0 = 96.0, 178.0, 33.0; X = lambda v: x0 + (x1 - x0) * math.log10(v) / 2; o = ''; y = y0; rows = []
    for t, L in G:
        o += text(14, y + 3.2, t, 3.3, DEEP, b=600); y += 6.6
        for n, v in L: rows.append((y, n, v, OLDC if t.startswith('Old') else NEWC)); y += 5.35
        y += 2.6
    end = y - 2; o = ''.join(line(X(v), y0 + 4, X(v), end, HAIR, .15) + text(X(v), end + 4, f'{v}', 2.7, GREY, 'middle') for v in (2, 5, 10, 20, 50, 100)) + line(X(1), y0 + 1, X(1), end, MOVE, .45, '1.4 1') + text(X(1), end + 4, '1', 2.7, MOVE, 'middle', 600) + text(X(1), y0 - 1, 'breaks here', 2.8, MOVE, 'middle') + text(x1, end + 8.6, 'Breaks at so many times the load. Each step on the scale multiplies.', 2.8, GREY, 'end') + o
    for y, n, v, c in rows: o += text(x0 - 3.4, y + 1.05, n, 2.85, INK, 'end') + line(X(1), y, X(v), y, c, .45) + f'<circle cx="{n_(X(v))}" cy="{n_(y)}" r="1.35" fill="{c}" stroke="#fff" stroke-width=".4"/>' + text(X(v) + 2.4, y + 1.05, f'{v:.0f}' if v >= 2.5 else f'{v:.1f}', 2.85, INK, b=500)
    a = '<h2>New helmet</h2><p>The weakest places are thin on purpose: the side band has to pass between shell and head, and the edge of the back piece has to stay slim. Both hold three times the load you put on them by hand.</p><p>10 N is a careless push at the tab. 50 to 100 N, the weight of 5 to 10 kg, is a hard tug.</p>'
    b = '<h2>Old helmet</h2><p>In normal use everything holds more than six times its load. If the face jams while the servo keeps pushing, crank and servo arm come close to breaking. Print those two in PETG. A push of 10 N from the side against the open face bends the links by 12 mm, so do not lean it on anything.</p>'
    c = '<h2>What this does not say</h2><p>These loads come from wearing and handling. A fall or a blow is hundreds of times harder, and neither helmet protects from that.</p><p>The figures assume solid PLA that breaks at 45 MPa along the layers and 20 MPa across them. Real prints are weaker, so test the lock and hinge set by hand first.</p>'
    f = Fig('new_xray_side', 1 / 6.7, pin=((0, 0, 0), (246, 171))); A = lambda F, z: f.at((0, F, z)); o += f.img() + note(218, 162, 'Side band', A(-44, 62), a='end', size=2.9, small='3 times') + note(218, 173, 'Edge of the back', A(-90, -10), a='end', size=2.9, small='3 times') + note(226, 186, 'Red slide', A(-1, -64), a='end', size=2.9, small='4 times')
    return o, head('In normal use every part holds at least three times its load', '') + block(200, 30, 83, a + b + c)
