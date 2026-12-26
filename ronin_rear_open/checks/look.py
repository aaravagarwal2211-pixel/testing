"""Pictures of the helmet from the last build.  Used by the other checks too: load() gives {name: [solid in helmet position, up, count]}"""
import os, pickle, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OLD = os.path.join(os.path.dirname(ROOT), 'ronin_helmet_project'); sys.path[:0] = [ROOT, os.path.join(OLD, 'checks')]
import numpy as np, manifold3d as mf, rear_open as W, view
from PIL import Image, ImageDraw
PARTS = os.path.join(os.environ.get('RONIN_CACHE', os.path.join(ROOT, 'print_parts')), 'parts.pkl')
PAIRS = ('Rail', 'Glasses_Guide', 'Latch_Lever', 'Latch_Button', 'Face_Spacer')          # printed twice: the left one is stored
def load():
    out = {}
    for k, (V, T, up, n) in pickle.load(open(PARTS, 'rb')).items():
        if k in ('Pin', 'Cable_Clip') or k.startswith('Test'): continue
        m = mf.Manifold(mf.Mesh(V.astype(np.float32), T.astype(np.uint32))); out[k] = m
        if k in PAIRS: out[k + '_Right'] = m.mirror([1, 0, 0])
    return out
def swings(k): return k.startswith(W.DOOR_PARTS)
COL = dict(Crown=(150, 153, 150), Side=(150, 153, 150), Door_Top=(196, 150, 96), Door_Back=(196, 150, 96), Door_Nape=(182, 138, 88), Jaw=(150, 153, 150), Brow=(150, 153, 150), Pod=(150, 153, 150), Tab=(150, 153, 150), Mount=(125, 128, 128), Rail=(80, 80, 84), Hinge_Front=(90, 140, 200), Hinge_Door=(225, 95, 85), Striker=(225, 95, 85), Latch_Lever=(240, 200, 70), Latch_Button=(250, 225, 120), Latch_Frame=(90, 140, 200), Chin=(110, 185, 125), Nape_Shelf=(110, 185, 125), Face_Spacer=(120, 90, 160), Glasses=(140, 170, 190), Fan=(140, 170, 190), Face_Splice=(120, 90, 160))
def colour(k, plain=False): return (150, 153, 150) if plain and not k.startswith(('Rail', 'Mount', 'Hinge')) else next(c for q, c in COL.items() if k.startswith(q))
def tris(m): q = m.to_mesh(); return np.asarray(q.vert_properties)[:, :3].astype(float), np.asarray(q.tri_verts).astype(np.int64)
def scene(P, deg=0, plain=False, only=None, clip=None):
    out = []
    for k, m in P.items():
        if only and not k.startswith(only): continue
        if deg and swings(k): m = W.swung(m, deg)
        if clip is not None: m = m ^ clip
        if not m.is_empty(): out.append((*tris(m), colour(k, plain)))
    return out
def pic(sc, az, el, size=(800, 800), scale=2.0, centre=(0, 0, 40), title=''):
    im = view.render(sc, az, el, size, scale, centre, ss=2)
    if title: ImageDraw.Draw(im).text((16, 12), title, fill=(50, 50, 50), font=view.font(26))
    return im
def paste(ims, cols, path):
    w, h = ims[0].size; S = Image.new('RGB', (w * cols, h * -(-len(ims) // cols)), 'white'); [S.paste(m, ((i % cols) * w, (i // cols) * h)) for i, m in enumerate(ims)]; S.save(path)
