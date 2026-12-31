"""Measures the parts: box and middle of every part, size of the eye openings.  Writes cache/boxes.json (used by the sheets to put lines and labels on the right spots)."""
import json, os
import numpy as np
from scipy import ndimage as ndi
from models import *


def holes(parts, az, el, centre, size, k=4.0):
    """openings one can look through, seen from (az, el): width, height and middle in the picture, in real mm"""
    W, H = int(size[0] * k), int(size[1] * k); R = cam(az, el); z, n, c = buffers(parts, R, centre, k, W, H); free = c < 0; lab, m = ndi.label(free); edge = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1]); out = []
    for i, s in enumerate(ndi.find_objects(lab), 1):
        if i in edge: continue
        a = (lab[s] == i).sum() / k / k
        if a < 60: continue
        u0, u1 = (s[1].start - W / 2) / k + R[0] @ np.array(centre), (s[1].stop - W / 2) / k + R[0] @ np.array(centre); v1, v0 = (H / 2 - s[0].start) / k + R[1] @ np.array(centre), (H / 2 - s[0].stop) / k + R[1] @ np.array(centre); out.append(dict(u=[round(u0, 1), round(u1, 1)], v=[round(v0, 1), round(v1, 1)], area=round(a)))
    return out


if __name__ == '__main__':
    B = {}
    for name, D in (('old', old()), ('new', new()), ('wearer', wearer())): B[name] = {k: dict(lo=p[0].min(0).round(1).tolist(), hi=p[0].max(0).round(1).tolist(), mid=p[0][p[1]].reshape(-1, 3).mean(0).round(1).tolist()) for k, p in D.items()}
    for name, D in (('old', old()), ('new', new())):
        S = [p for k, p in D.items() if not k.startswith(('Soft', 'Metal', 'Xreal', 'Head'))]; v = np.concatenate([p[0] for p in S]); B[name + '_all'] = dict(lo=v.min(0).round(1).tolist(), hi=v.max(0).round(1).tolist())
        B[name + '_eyes'] = holes([p for k, p in D.items() if k.startswith(('Jaw', 'Brow'))], 0, 0, (0, 20, 22), (300, 340)); B[name + '_side_eyes'] = holes([p for k, p in D.items() if k.startswith(('Jaw', 'Brow')) and True], 90, 0, (0, 20, 22), (340, 340))
    json.dump(B, open(os.path.join(CACHE, 'boxes.json'), 'w'))
    for n in ('old', 'new'): print(n, B[n + '_all'], '\n  eyes', B[n + '_eyes'], '\n  side', B[n + '_side_eyes'])
    for n in ('old', 'new', 'wearer'): print('---', n); [print('%-28s %s %s mid %s' % (k, b['lo'], b['hi'], b['mid'])) for k, b in B[n].items()]
