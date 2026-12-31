"""Loads the parts of both helmets, in the place they have on the head, with the direction of their surfaces.

old()  the first helmet: the whole face opens with two servos (ronin_helmet_project)
new()  the second helmet: the back opens by hand (ronin_split_back)
The clip-on side rails of the old helmet are left out on purpose; they are not part of these drawings."""
import os, pickle, sys
from lines import *
CACHE = os.path.join(HERE, 'cache'); TWICE = ('Link_Servo', 'Glasses_Guide', 'Crank_Cap', 'Push_Rod', 'Servo_Arm', 'Face_Spacer')


def flip(v, t, n): s = np.array([-1.0, 1, 1]); return v * s, t[:, ::-1], n[:, ::-1] * s


def keep(name, make):
    os.makedirs(CACHE, exist_ok=True); p = os.path.join(CACHE, name + '.npz')
    if os.path.exists(p): Z = np.load(p); return {k[:-2]: (Z[k].astype(float), Z[k[:-1] + 't'], Z[k[:-1] + 'n'].astype(float)) for k in Z.files if k.endswith('|v')}
    D = make(); np.savez(p, **{f'{k}|{q}': a.astype(np.int32 if q == 't' else np.float32) for k, w in D.items() for q, a in zip('vtn', w)}); return D


def old():
    def make():
        import common as C; D = {}
        for k, (v, t, up, count) in C.load_parts().items():
            if k in ('Pin', 'Cable_Clip', 'Rail'): continue
            v, t = C.arr(C.man(v, t).simplify(.01)); D[k] = (v, t, corner_normals(v, t))
            if count == 2: D[k + '_Right'] = flip(*D[k]); D[k + '_Left'] = D.pop(k)
        return D
    return keep('old', make)


def new():
    def make():
        import subprocess; p = os.path.join(CACHE, 'scene.npz')
        if not os.path.exists(p): subprocess.run([sys.executable, os.path.join(NEW, 'checks', 'scene.py'), p], check=True)
        Z = np.load(p); return {k[:-2]: (Z[k].astype(float), Z[k[:-1] + 't'], Z[k[:-1] + 'n'].astype(float)) for k in Z.files if k.endswith('|v')}
    return keep('new', make)


def wearer(helmet='new'):
    """the 56 cm head with the glasses (head56.py makes it), where it sits in this helmet: in the new one 2 mm further back than in the old one"""
    Z = np.load(os.path.join(CACHE, 'wearer.npz')); d = np.array([0, 2.0 if helmet == 'old' else 0, 0]); return {k[:-2]: (Z[k].astype(float) + d, Z[k[:-1] + 't'], Z[k[:-1] + 'n'].astype(float)) for k in Z.files if k.endswith('|v')}


def moved(p, M):
    """a part (points, triangles, normals) moved by the 4 x 4 matrix M"""
    v, t, n = p; return v @ M[:3, :3].T + M[:3, 3], t, n @ M[:3, :3].T
