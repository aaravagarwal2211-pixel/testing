"""Every number the book works out by itself: filament, finished weight, balance, area of the shell, composite skins, sensor reach, power.   python3 sums.py   prints them and writes sums.json"""
import json, math, os, pickle, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); NEW = os.path.join(REPO, 'ronin_split_back')
PLA, WIRE = 1.24, math.pi * (1.75 / 2) ** 2; PER_M = PLA * WIRE          # g/cm3; mm2; grams per metre of 1.75 mm filament
out = {}


def solid(v, t):
    """volume (mm3), centre of the volume, area (mm2) of a closed mesh"""
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; n = np.cross(b - a, c - a); w = (a * n).sum(1) / 6; V = w.sum(); return V, ((a + b + c) / 4 * w[:, None]).sum(0) / V, np.linalg.norm(n, axis=1).sum() / 2


def new_helmet():
    ix = json.load(open(os.path.join(NEW, 'print_parts', 'parts_index.json'))); P = ix['parts']; raw = pickle.load(open(os.path.join(NEW, 'checks', 'parts.pkl'), 'rb')); D = {k: (np.asarray(v, float), np.asarray(t, np.int64)) for k, (v, t, up, n) in raw.items()}
    G = {'Front shell and face': ('Crown', 'Side_L', 'Side_R', 'Jaw', 'Brow', 'Face_Spacer', 'Pin'), 'Back piece and side strips': ('Rear_Shell', 'Strip', 'Vent', 'Tray'), 'Hinges, bands, locks, brackets': ('Knee', 'Band', 'Side_Band', 'Crown_Bracket', 'Side_Bracket', 'Back_Bracket', 'Lock', 'Stud', 'Guide', 'Button', 'Cap'),
         'Inside: chin, forehead, nape, fans, glasses': ('Chin', 'Forehead', 'Nape', 'Glasses', 'Fan', 'Cable'), 'Looks only: mount, pods, trim, caps': ('Mount', 'Pod', 'Tab', 'Ribbed', 'Plug')}
    find = lambda k: max(((len(p), g) for g, ps in G.items() for p in ps if k.startswith(p)), default=(0, None))[1]; tot = {g: [0, 0.0, 0.0] for g in G}; m = 0; c = np.zeros(3)
    for k, q in P.items():
        g = find(k); assert g, k; tot[g][0] += q['count']; tot[g][1] += q['grams'] * q['count']; tot[g][2] += q['hours'] * q['count']
    for k, q in P.items():
        if k not in D: print('not in the build:', k); continue
        V, C, A = solid(*D[k]); w = q['grams'] * q['count']; 
        if q['count'] == 2: C = C * [0, 1, 1]
        if k in ('Pin', 'Cable_Clip'): C = np.array([0, 20.0, 30.0])
        m += w; c += w * C
    printed = m; metal = foam = 0
    for k, (v, t) in D.items():
        V, C, A = solid(v, t)
        if k.startswith('Metal'): w = V / 1000 * 7.85; metal += w; m += w; c += w * C
        elif k.startswith('Soft'): w = V / 1000 * (1.2 if 'Trim' in k else .15 if 'Seal' in k else .04); foam += w; m += w; c += w * C
    return dict(groups={g: dict(pieces=a, grams=round(b, 2), hours=round(h, 1)) for g, (a, b, h) in tot.items()}, printed=printed, metal=metal, foam=foam, finished=m, centre=(c / m).round(1).tolist(), files=len(P), pieces=sum(q['count'] for q in P.values()), hours=sum(q['hours'] * q['count'] for q in P.values()))


def area():
    """outside of the shell of the new helmet that can be seen from outside, in cm2, by part"""
    Z = np.load(os.path.join(HERE, 'cache', 'scene.npz')); A = {}
    for k in {q.split('|')[0] for q in Z.files}:
        if not k.startswith(('Crown_L', 'Crown_R', 'Side_L', 'Side_R', 'Jaw', 'Brow', 'Rear_Shell', 'Strip')): continue
        v, t, m = Z[k + '|v'].astype(float), Z[k + '|t'], Z[k + '|m']; on = m == 0; p = v[t[on]]; A[k] = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1).sum() / 200
    return A


def filament(G=dict(new=1207, old=1041, old_box=64), price=(800, 1256)):
    """grams -> metres of 1.75 mm wire, spools of 1 kg, rupees.  price: lowest and highest PLA price per kg that was found in India"""
    return {k: dict(grams=g, metres=round(g / PER_M), rupees=[round(g / 1000 * p, -1) for p in price]) for k, g in G.items()}


CLOTH = dict(carbon=(1.78, 70.0), aramid=(1.44, 30.0), glass=(2.55, 25.0)); RESIN = 1.15          # g/cm3 of the fibre; GPa along the threads of a 0/90 cloth at 50 % fibre
def layer(kind, cloth=200.0, resin=200.0):
    """one hand-laid layer: thickness in mm, grams per m2, share of fibre, GPa along the threads"""
    d, E = CLOTH[kind]; f, r = cloth / d / 1000, resin / RESIN / 1000; return dict(mm=f + r, gsm=cloth + resin, share=f / (f + r), E=E * f / (f + r) / .5)


def stack(L):
    """bending stiffness (N m) and pulling stiffness (kN/mm) of a wall built from (GPa, mm) layers, from outside to inside"""
    z = np.concatenate([[0], np.cumsum([t for E, t in L])]); E = np.array([E for E, t in L]); A = (E * np.diff(z)).sum(); m = (E * (z[1:] ** 2 - z[:-1] ** 2) / 2).sum() / A; return dict(bend=float((E * ((z[1:] - m) ** 3 - (z[:-1] - m) ** 3) / 3).sum()), pull=float(A), mm=float(z[-1]))


def shells(cm2, today):
    """weight and stiffness of the outer shell in different materials.  today = grams of the shell parts in PLA (they are not solid everywhere, so other plastics are scaled from it)"""
    C, K, G = layer('carbon'), layer('aramid'), layer('glass'); m2 = cm2 / 1e4; plastic = lambda name, rho, E: (name, round(today * rho / PLA), stack([(E, 3.0)])); skin = lambda q: q['gsm'] * m2; R = [plastic('PLA, 3 mm, as now', 1.24, 2.75), plastic('PETG, 3 mm', 1.28, 2.05), plastic('PA6-CF, 3 mm', 1.09, 4.43)]
    core = m2 * 1e4 * .16 * 1.09 * 1.12; R.append(('PA6-CF 1.6 mm + 1 carbon + 1 Kevlar', round(core + skin(C) + skin(K)), stack([(C['E'], C['mm']), (4.43, 1.6), (K['E'], K['mm'])]))); core = m2 * 1e4 * .16 * 1.24 * 1.12
    for n, q in (('Moulded: 2 glass + 3 carbon + 2 Kevlar', [G] * 2 + [C] * 3 + [K] * 2), ('Moulded: 4 carbon + 1 Kevlar', [C] * 4 + [K])): R.append((n, round(sum(map(skin, q)) * 1.05), stack([(x['E'], x['mm']) for x in q])))
    return dict(layers={k: {a: round(b, 3) for a, b in layer(k).items()} for k in CLOTH}, gram_per_layer=round(400 * m2, 1), options=[dict(name=n, grams=g, mm=round(q['mm'], 2), bend=round(q['bend'], 2), pull=round(q['pull'], 1)) for n, g, q in R])


def heat(cams=(('256 x 192, 56 degrees wide', 256, 56.0), ('160 x 120, 57 degrees wide', 160, 57.0)), tall=1.8, points=(('something warm is there', 3.6), ('a program can find it', 6.0), ('it is a person', 14.0), ('what the person is doing', 28.0))):
    """distance at which a standing person fills so many picture points"""
    return {n: {w: round(px / 2 / math.tan(math.radians(a / 2)) * tall / p, 1) for w, p in points} for n, px, a in cams}


HEAD = [('Helmet as designed, with screws and foam', 1300, (21.6, 37.5)), ('XREAL One glasses', 84, (62, 30)), ('Heat camera (Topdon TC001 in its case)', 30, (149, 133)), ('Depth camera (OAK-D Lite)', 61, (153, 104)), ('Four small radars', 20, (40, 50)), ('Rear camera', 12, (-121, 40)), ('Microphones, two buzzers', 14, (0, 60)), ('USB hub, at the back', 25, (-105, 90)), ('Printed plates and screws', 45, (90, 90)), ('Cables on the head', 40, (0, 60))]
def head():
    w = np.array([q[1] for q in HEAD], float); p = np.array([q[2] for q in HEAD], float); return dict(list=[(n, g) for n, g, _ in HEAD], total=float(w.sum()), added=float(w[2:].sum()), centre=((w[:, None] * p).sum(0) / w.sum()).round(1).tolist())


POWER = [('Computer (Raspberry Pi 5 with AI board)', 11.5), ('Depth camera with its own AI chip', 4.0), ('XREAL One glasses', 3.0), ('Four radars', 1.8), ('Two fans', 1.0), ('Rear camera', 1.0), ('Microphones', 0.8), ('Heat camera', 0.35)]
def power(eff=.85, hours=(2, 3, 4)): w = sum(q[1] for q in POWER); return dict(list=POWER, use=round(w, 1), from_battery=round(w / eff, 1), wh={h: round(w / eff * h) for h in hours}, bank_20000mAh=dict(wh=74, hours=round(74 / (w / eff), 1)))


def slab(f, mm, eps=2.75, loss=.011):
    """share of the radar power that goes through a flat plate (straight on), and that is thrown back"""
    n = np.sqrt(eps * (1 - 1j * loss)); r = (1 - n) / (1 + n); p = np.exp(-2j * np.pi * n * mm / (299.792 / f)); q = 1 - r * r * p * p; return float(abs((1 - r * r) * p / q) ** 2), float(abs(r * (1 - p * p) / q) ** 2)


def radar():
    out = {}
    for name, f in (('24 GHz', 24.125), ('60 GHz', 62.0)): lam = 299.792 / f / math.sqrt(2.75); out[name] = dict(half_wave=round(lam / 2, 2), thin=round(lam / 8, 2), walls={str(t): [round(q, 3) for q in slab(f, t)] for t in (1.0, 1.5, 2.65, 3.0, 3.75)})
    return out


def lag(ms=(20, 100), turn=100.0, far=10.0, up=(100, 74)): return dict(delay={m: dict(degrees=turn * m / 1000, metres=round(math.tan(math.radians(turn * m / 1000)) * far, 2)) for m in ms}, offset_deg={d: round(math.degrees(math.atan(up[0] / 1000 / d)), 1) for d in (1, 2, 5, 10, 20)})


def picture(diagonal=50.0, w=16, h=9): t = math.tan(math.radians(diagonal / 2)); q = math.hypot(w, h); return [round(2 * math.degrees(math.atan(t * x / q)), 1) for x in (w, h)] + [round(1920 / (2 * math.degrees(math.atan(t * w / q))))]


if __name__ == '__main__':
    N = new_helmet(); A = area(); P = json.load(open(os.path.join(NEW, 'print_parts', 'parts_index.json')))['parts']; today = sum(q['grams'] * q['count'] for k, q in P.items() if k.startswith(('Crown_L', 'Crown_R', 'Side_L', 'Side_R', 'Jaw', 'Brow', 'Rear_Shell', 'Strip')))
    out = dict(new=N, area={k: round(a) for k, a in sorted(A.items())}, area_cm2=sum(A.values()), per_metre=PER_M, metres_per_kg=1000 / PER_M, filament=filament(), shell_today=today, shells=shells(sum(A.values()), today), heat=heat(), head=head(), power=power(), radar=radar(), lag=lag(), picture=picture()); json.dump(out, open(os.path.join(HERE, 'cache', 'sums.json'), 'w'), indent=1)
    for k, v in out.items(): print(k, '=', json.dumps(v) if not isinstance(v, float) else round(v, 3))
