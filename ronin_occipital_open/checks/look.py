"""Loads the last build (parts.pkl, written by occipital.py) and draws it.  Used by all other checks."""
import os, pickle, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); OLD = os.path.join(REPO, 'ronin_helmet_project'); sys.path[:0] = [ROOT, os.path.join(OLD, 'checks')]
import numpy as np, manifold3d as mf, occipital as V, view
from PIL import Image, ImageDraw
W = V.W; PAIRS = ('Rail', 'Glasses_Guide', 'Face_Spacer')          # printed twice: the left one is stored
def load():
    out = {}
    for k, (v, t, up, n) in pickle.load(open(os.path.join(HERE, 'parts.pkl'), 'rb')).items():
        if k in ('Pin', 'Cable_Clip') or k.startswith('Test'): continue
        m = mf.Manifold(mf.Mesh(v.astype(np.float32), t.astype(np.uint32))); out[k] = m
        if k in PAIRS: out[k + '_Right'] = m.mirror([1, 0, 0])
    return out
SHELL = (150, 153, 150); BACK = (196, 150, 96); COL = dict(Crown=SHELL, Side=SHELL, Door=BACK, Strip=(172, 118, 66), Jaw=SHELL, Brow=SHELL, Pod=SHELL, Tab=SHELL, Mount=(125, 128, 128), Rail=(80, 80, 84), Arm_Base=(90, 140, 200), Arm_Upper=(240, 200, 70), Arm_Lower=(120, 200, 130), Knee_Rear=(225, 130, 85), Knee_Strip=(150, 110, 190), Stud_Arm=(90, 140, 200), Lock_Body=(110, 115, 120), Lock_Cover=(160, 165, 170), Lock_Slide=(215, 40, 35), Chin=(110, 185, 125), Nape_Shelf=(110, 185, 125), Face_Spacer=(120, 90, 160), Glasses=(140, 170, 190), Fan=(140, 170, 190))
def colour(k, plain=False): return SHELL if plain and not k.startswith(('Rail', 'Mount', 'Lock_Slide')) else next(c for q, c in COL.items() if k.startswith(q))
def tris(m): q = m.to_mesh(); return np.asarray(q.vert_properties)[:, :3].astype(float), np.asarray(q.tri_verts).astype(np.int64)
def scene(P, pose=(0, 0, 0), plain=False, only=None, clip=None, skip=()):
    out = []
    for k, m in P.items():
        if (only and not k.startswith(only)) or (skip and k.startswith(skip)): continue
        m = V.placed(k, m, *pose)
        if clip is not None: m = m ^ clip
        if not m.is_empty(): out.append((*tris(m), colour(k, plain)))
    return out
def pic(sc, az, el, size=(800, 800), scale=2.0, centre=(0, 0, 40), title='', ss=2):
    im = view.render(sc, az, el, size, scale, centre, ss=ss)
    if title: ImageDraw.Draw(im).rectangle([0, 0, size[0], 50], fill=(244, 243, 240)); ImageDraw.Draw(im).text((16, 12), title, fill=(50, 50, 50), font=view.font(26))
    return im
def paste(ims, cols, path):
    w, h = ims[0].size; s = Image.new('RGB', (w * cols, h * -(-len(ims) // cols)), 'white'); [s.paste(m, ((i % cols) * w, (i // cols) * h)) for i, m in enumerate(ims)]; s.save(path)
SHUT = (0, 0, 0); PULL = (0, 0, V.LOCK['TRAVEL']); FLARED = (0, V.KNEE['FLARE'], 0); UP = (V.ARM['OPEN'], V.KNEE['FLARE'], 0)          # (tip, strips swung out, tabs pulled)
