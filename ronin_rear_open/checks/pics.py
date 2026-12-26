"""All pictures for the README, into ../pictures"""
from look import *
from concurrent.futures import ThreadPoolExecutor
P = load(); D = os.path.join(ROOT, 'pictures'); C = (0, -45, 65)
def views(jobs, cols, f):
    paste([pic(*j[0], **j[1]) for j in jobs], cols, os.path.join(D, f)); print(f, flush=True)
def closed(): views([((scene(P, 0, True), a, 5), dict(size=(760, 800), scale=2.2, centre=(0, 5, 20), title=t)) for a, t in ((0, 'front'), (90, 'side'), (180, 'back'), (145, ''))], 4, 'shut.png')
def opened(): views([((scene(P, g), 125, 12), dict(size=(900, 900), scale=1.7, centre=C, title=t)) for g, t in ((0, '1  press both side buttons'), (55, '2  the back swings away and up'), (115, '3  open: put your face in first'))], 3, 'opening.png')
def exploded():
    mv = dict(Crown=(0, 40, 95), Door_Top=(0, -90, 95), Door_Back=(0, -130, 0), Door_Nape=(0, -130, -75), Jaw=(0, 130, -60), Brow=(0, 130, 10), Side=(95, 0, 0), Pod=(150, 25, 0), Tab=(165, 25, -30), Mount=(40, 130, 70), Rail=(185, 25, 0), Hinge_Front=(0, 25, 55), Hinge_Door=(0, -55, 55), Striker=(20, -85, 0), Latch_Lever=(38, -20, 0), Latch_Button=(130, 0, 0), Latch_Frame=(15, -20, 0), Chin_Cradle=(0, 40, -90), Chin_Mount=(25, 60, -60), Nape_Shelf=(0, -70, -40), Face_Spacer=(60, 40, 0), Face_Splice=(30, 40, -40), Glasses=(40, 20, 10), Fan=(0, 40, 60)); E = {}
    for k, m in P.items():
        v = next(q for n, q in mv.items() if k.startswith(n)); E[k] = m.translate([v[0] * np.sign(sum(m.bounding_box()[::3])) if abs(sum(m.bounding_box()[::3])) > 2 else 0, v[1], v[2]])
    views([((scene(E), 125, 22), dict(size=(1500, 1200), scale=2.1, centre=(0, 0, 30)))], 1, 'exploded.png')
def mech():
    cl = W.box((-200, 200), (-300, 300), (-300, W.DOOR['LATCH_Z'])); q = {**P}; import math
    def press(k, m): f, x = W.DOOR['PIVOT']; s = -1 if k.endswith('_Right') else 1; return m.translate([-s * 1.7, 0, 0]) if 'Button' in k else m.translate([-s * x, -f, 0]).rotate([0, 0, -s * 7.7]).translate([s * x, f, 0]) if 'Lever' in k else m
    pr = {k: press(k, m) for k, m in P.items()}; back = dict(size=(800, 800)); views([((scene(P, clip=cl), 0, 89), dict(size=(800, 800), scale=11, centre=(112, -15, 0), title='catch from above: shut')), ((scene(pr, clip=cl), 0, 89), dict(size=(800, 800), scale=11, centre=(112, -15, 0), title='button pressed: door is free')), ((scene(P, clip=W.box((-200, 0), (-300, 300), (-300, 400))), 90, 0), dict(size=(800, 800), scale=2.3, centre=(0, 5, 20), title='cut in half: shelf and chin cradle (green)'))], 3, 'catch_and_section.png')
def gif():
    t = np.concatenate([[0] * 5, 115 * (1 - np.cos(np.linspace(0, np.pi, 20))) / 2, [115] * 6]); fr = {}
    def f(a): return pic(scene(P, a), 118, 10, size=(720, 720), scale=1.55, centre=C)
    for a in t: fr.setdefault(round(float(a), 2), None)
    for a in fr: fr[a] = f(a).convert('P', palette=Image.ADAPTIVE, colors=96)
    s = [fr[round(float(a), 2)] for a in t]; s += s[::-1]; s[0].save(os.path.join(D, 'opening.gif'), save_all=True, append_images=s[1:], duration=80, loop=0, optimize=True); print('gif')
what = dict(closed=closed, opened=opened, exploded=exploded, mech=mech, gif=gif)
for k in sys.argv[1:] or what: what[k]()
