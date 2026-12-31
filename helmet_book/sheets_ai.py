"""The local AI: what it does with all the sensors, and how to build it step by step."""
from page import *; from charts import *; from refs import S
from sheets_next import man, go, PART
import costs as C
W_ = '#4a525c'
def box(x, y, w, h, t, u='', c=INK, f='#fff'):
    n = u.count('\n') + 1 if u else 0; top = y + (h - (3.4 + 3.5 * n)) / 2 + 2.7; return rect(x, y, w, h, f, c, .32, .8) + text(x + w / 2, top, t, 3.0, INK, 'middle', 600) + (text(x + w / 2, top + 3.8, u, 2.6, GREY, 'middle') if u else '')
def path(*p, c=W_, w=.35): return (poly(p[:-1], c, w) if len(p) > 2 else '') + arrow(*p[-2], *p[-1], c, w, 2.0, .7)


@sheet('Local AI: what it does', None, PART)
def local_ai():
    y0 = 37.5; o = text(14, y0 - 3.6, 'On the helmet', 3.2, DEEP, b=600) + rect(56, y0 - 9, 183, 72, WASH, 'none', r=1.5) + text(60, y0 - 3.6, 'In the pocket, without internet', 3.2, DEEP, b=600) + text(283, y0 - 3.6, 'To the wearer', 3.2, DEEP, 'end', 600)
    N = ['Heat camera', 'Depth camera', 'Radars', 'Microphones', 'Ground sensor']; F = [(0, 1, 'Person finder', 'marks people in pictures'), (2, 2, 'Distance and speed', 'also through smoke'), (3, 3, 'Sound sorter', 'voice, breath, cough'), (4, 4, 'Knock finder', 'taps in rubble')]
    Y = [y0 + i * 12.4 for i in range(5)]
    for t, y in zip(N, Y): o += box(14, y, 30, 9.8, t)
    for a, b, t, u in F:
        yy, h = Y[a], Y[b] - Y[a] + 9.8; o += box(62, yy, 38, h, t, u) + path((100, yy + h / 2), (107, yy + h / 2))
        for y in Y[a:b + 1]: o += path((44, y + 4.9), (62, y + 4.9))
    x, w = 107.0, 70.0; o += rect(x, y0, w, 59.4, '#fff', INK, .32, .8) + text(x + 3, y0 + 5.2, 'One list of everybody', 3.2, INK, b=600) + text(x + w - 3, y0 + 5.2, 'example', 2.6, GREY, 'end') + line(x, y0 + 7.8, x + w, y0 + 7.8, INK, .25)
    for i, (n, p, q, c) in enumerate((('1', '12 m, to the left', 'heat and radar agree, seen now', NEWC), ('2', '9 m, behind the wall', 'guessed, last seen 2 seconds ago', '#fff'), ('3', 'near sensor 4', 'knocking, 8 seconds ago', '#fff'))):
        y = y0 + 16.8 + i * 17; o += (line(x, y - 8.5, x + w, y - 8.5, HAIR, .18) if i else '') + f'<circle cx="{x + 6}" cy="{y}" r="3.1" fill="{c}" stroke="{NEWC}" stroke-width=".45"' + (' stroke-dasharray="1.1 .8"' if i else '') + '/>' + text(x + 6, y + 1.1, n, 3.1, '#fff' if not i else DEEP, 'middle', 600) + text(x + 12, y - .5, p, 3.1, INK, b=600) + text(x + 12, y + 3.7, q, 2.75, GREY)
    G = [('Guess', 'the next 5 seconds'), ('Helper', 'answers questions'), ('Warning', 'who is close, and where')]; T = [('XREAL One', 'markers'), ('Speakers', 'voice'), ('Buzzers', 'left, right')]; YY = [y0 + i * 22 for i in range(3)]
    for (a, b), (c, d), y in zip(G, T, YY): o += path((177, y + 7.7), (189, y + 7.7)) + box(189, y, 44, 15.4, a, b) + path((233, y + 7.7), (251, y + 7.7)) + box(251, y, 32, 15.4, c, d)
    # from above: a walk behind a wall
    k = 7.0; X0, Y0 = 36.0, 140.5; v = 1.34; o += text(14, 110.2, 'The guess, seen from above', 4.23, DEEP, b=600); P = lambda t: (X0 + (3.2 + v * t) * k, Y0); wall = (53.0, 84.0); wy = Y0 + 1.5 * k
    for t in (5, 4, 3, 2, 1): r = .7 * t * k; o += f'<circle cx="{n_(P(t)[0])}" cy="{Y0}" r="{n_(r)}" fill="{NEWC}" fill-opacity=".055" stroke="{NEWC}" stroke-width=".22" stroke-dasharray="1.3 .9"/>'
    o += rect(wall[0], wy, wall[1] - wall[0], 2.0, '#6d7682') + text((wall[0] + wall[1]) / 2, wy + 5.4, 'wall', 2.8, GREY, 'middle')
    o += line(X0 - 8, Y0, *P(0), NEWC, .9) + line(*P(0), *P(5), NEWC, .5, '1.6 1.1') + dot(*P(0), 1.5, NEWC, '#fff')
    for t in (1, 2, 3, 4, 5): o += dot(*P(t), .85, '#fff', NEWC) + text(P(t)[0], Y0 - 2.2, f'{t} s', 2.7, DEEP, 'middle', 500, halo=True)
    o += text(X0 - 8, Y0 - 3, 'seen', 2.9, DEEP, b=600) + text(P(0)[0], Y0 - 4.4, 'last seen', 2.8, DEEP, 'middle', halo=True)
    me = (X0 + 1.2 * k, Y0 + 3.5 * k); o += line(*me, X0 - 7, Y0 + 2, GREY, .18, '1 1') + line(*me, *P(0), GREY, .18, '1 1') + dot(*me, 1.7, INK, '#fff') + text(me[0] + 3.4, me[1] + 1, 'wearer', 2.9, INK, b=600) + line(X0 + 12.5 * k, Y0 + 3.5 * k, X0 + 14.5 * k, Y0 + 3.5 * k, INK, .35) + text(X0 + 13.5 * k, Y0 + 3.5 * k - 1.2, '2 m', 2.8, INK, 'middle')
    a = f'<p>A walking person covers 1.34 m in a second.{S("walk")} The guess goes on in a straight line, which does about as well as large networks.{S("cv")} In tests it was 0.8 m off on average, and 1.6 m after 4.8 seconds.{S("cv2")} So the circle grows by 0.7 m a second and fades after 5.</p>'
    R = [('Find people', 'YOLO or YOLOX, the smallest size', f'about 5 ms a picture{S("yolo_j", "yolo_j2")}'), ('Sort sounds', 'small network of its own', f'97 % right on its own recordings{S("hear")}'), ('Listen to you', 'Whisper, base size', f'20 s of speech in 0.9 s{S("whisper")}'), ('Answer', 'Llama 3.2, 3 billion parameters', f'about 30 words a second{S("llm_j")}'), ('Speak', 'Piper', f'as fast as you listen, on a Pi 5{S("piper")}')]
    b = f'<h2>It helps, it does not command</h2><p>The helper reads the list and a few stored guides: first aid, the helmet manual, the map. “How many people are here?” “Two. One is 12 m to your left. One went behind the wall 2 seconds ago.” If the answer is not in there, it says “I don’t know”.</p><h2>Under rubble nobody walks</h2><p>There it guesses the place, not the path. Rescue teams lay out six vibration sensors, and the strongest signal is the nearest.{S("delsar")} One ground sensor is the start.</p>'
    return o, head('A local AI turns all the sensors into one list of people', '') + block(14, 171, 126, a) + block(150, 106, 133, '<h2>Free programs for each job</h2>') + table(150, 112.6, 133, ('Job', 'Program', 'Speed or quality'), [(f'<b>{p}</b>', q, r) for p, q, r in R], (25, 50, 58), size=9) + block(150, 151, 133, b)


@sheet('Local AI: how to build it', None, PART)
def ai_build():
    T = [('First finder', f'Laptop, heat camera, a ready person finder. No training yet.', 'It marks a person at 15 m in the dark in 9 of 10 tries, with less than one false alarm in 10 minutes.'),
         ('Teach it', f'Record heat pictures and mark the people in them. Advised: 1,500 pictures with 10,000 marked people.{S("train")} FLIR gives 26,442 away, but not for products.{S("flir_set")}', 'In pictures it has never seen, it misses fewer than 1 person in 10.'),
         ('Join heat and radar', 'The camera gives the direction, the radar the distance.', 'The distance is right to half a metre, from 1 to 6 m.'),
         ('Show it', 'A marker in the glasses, held still by their motion sensor.', 'The marker stays on the person while the head turns, less than 100 ms late.'),
         ('Into the pocket', 'The same programs move from the laptop to the pocket computer.', 'Everything runs for 30 minutes in airplane mode and does not overheat.'),
         ('Remember and guess', 'The list, the straight line and the growing circle.', 'A friend walks behind a screen. After 2 seconds they are inside the circle in 9 of 10 tries.'),
         ('Listen and answer', 'Whisper hears the question, Llama answers, Piper speaks.', '50 questions. Every answer stands in the list or in the guides, or it says “I don’t know”.'),
         ('Hear and feel', 'Microphones and the ground sensor join the list.', 'It tells knocking and voices from other noise in 9 of 10 tries.')]
    X = (14.0, 24.0, 100.0); y = 33.0; HT = 19.8; o = text(X[1], y, 'Step', 3.2, DEEP, b=600) + text(X[2], y, 'Go on when', 3.2, DEEP, b=600) + line(14, y + 2.2, 168, y + 2.2, DEEP, .35); y += 2.2; h = ''
    for i, (t, w, g) in enumerate(T): yy = y + i * HT; o += balloon(17.2, yy + 6.2, i + 1, r=3.1) + (line(14, yy + HT, 168, yy + HT, HAIR, .2) if i < 7 else ''); h += block(X[1], yy + 2.6, 73, f'<p><b>{t}</b></p><p style="margin-top:.3mm">{w}</p>', 'body small') + block(X[2], yy + 2.6, 68, f'<p>{g}</p>', 'body small')
    J = [('Laptop', 'nothing', 'yes', 'too big for a pocket'), (f'Raspberry Pi 5 with 13 TOPS board', f'26,700{S("pi_robu", "hat")}', 'no', '2 h 40'), ('Raspberry Pi 5 with AI HAT+ 2', f'about {C.near(26700 + (200 - 70) * C.RS, -3)}{S("hatp2")}', f'slowly, 5 to 7 words a second{S("hatp2r")}', 'not known'), ('Jetson Orin Nano Super', f'32,500 to 55,000{S("jet_in", "jet_in2")}', f'yes, about 30 words a second{S("llm_j")}', '1 h 40 to 2 h 20')]
    a = f'<p style="margin-top:1mm">All four find people in pictures. For a helper that talks, take the Jetson. The talking part needs about 5.3 of its 8 GB memory,{S("llama_m")} so it gets tight. Its picture comes from a DisplayPort socket, so the glasses need another adapter.{S("jet_dp")}</p>'
    b = f'<h2>What it gets wrong</h2><ul><li>It misses people. In heat pictures such finders scored 72 to 95 of 100, depending on their training.{S("therm_ap", "therm_ap2")}</li><li>It makes things up. Small talking models put something false into about 24 of 100 summaries.{S("made_up")}</li><li>The guess fails when somebody turns or stops.</li></ul><h2>Rules it has to follow</h2><ul><li>A solid marker only when two sensors agree. A guess is always dashed.</li><li>It reads out and warns. It gives no orders, and nothing aims at anybody.</li><li>Recordings stay in the helmet and get deleted.</li><li>The helmet works with the AI switched off.</li></ul><h2>If it becomes a product</h2><p>A closed product needs a paid licence for YOLO.{S("agpl")} YOLOX is free for that too.{S("yolox")}</p>'
    return o, head('Eight steps, each with a test. The first four run on a laptop', '') + h + block(178, 26, 105, '<h2>Which computer</h2>') + table(178, 32.4, 105, ('Computer', 'Rs', 'Talks', 'Battery lasts'), [(f'<b>{p}</b>', *q) for p, *q in J], (33, 24, 27, 21), size=8.6) + block(178, 78, 105, a, 'body small') + block(178, 99, 105, b, 'body small')
