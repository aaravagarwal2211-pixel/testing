"""Loads the last build (parts.pkl, written by split_back.py).  Used by all other checks."""
import os, pickle, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); OLD = os.path.join(REPO, 'ronin_helmet_project'); sys.path[:0] = [ROOT, os.path.join(OLD, 'checks')]
import numpy as np, manifold3d as mf, split_back as V
W = V.W; PAIRS = ('Glasses_Guide', 'Face_Spacer')          # printed twice: the left one is stored
def load(soft=False, metal=False):
    out = {}
    for k, (v, t, up, n) in pickle.load(open(os.path.join(HERE, 'parts.pkl'), 'rb')).items():
        if k in ('Pin', 'Cable_Clip') or (k.startswith('Soft') and not soft) or (k.startswith('Metal') and not metal): continue
        m = mf.Manifold(mf.Mesh(v.astype(np.float32), t.astype(np.uint32))); out[k] = m
        if k in PAIRS: out[k + '_Right'] = m.mirror([1, 0, 0])
    return out
def tris(m): q = m.to_mesh(); return np.asarray(q.vert_properties)[:, :3].astype(float), np.asarray(q.tri_verts).astype(np.int64)
END, FL, TR = V.LINK['OPEN'], V.KNEE['FLARE'], V.LOCK['TRAVEL']; SHUT = (0, 0, 0); PULL = (0, 0, TR); OUT = (0, FL, 0); UP = (END, FL, 0)          # (back piece tipped, strips swung out, tabs pulled)
