#!/usr/bin/env python3
"""Finds the way of a round foam cord that closes the seam between brow and sides from the inside.   python3 base/make_cord.py     (writes brow_cord.npz)

The cord lies in the hollow of that seam, pressed in a little, so that it touches both parts everywhere.  Needs base_parts.npz."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np; from PIL import Image, ImageDraw; from scipy import ndimage; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
import split_back as V
H, LO, HI = .4, np.array([-116, 58, 34.0]), np.array([116, 160, 100.0]); N = np.round((HI - LO) / H).astype(int)
END, R, IN = np.array([100.5, 83, 50.5]), 2.6, .2          # where the cord ends on the left; its radius; how far it is pressed in
def voxels(m):
    out = np.zeros((N[2], N[1], N[0]), bool); b = np.array(m.bounding_box())
    for k in range(N[2]):
        z = LO[2] + (k + .5) * H
        if b[2] <= z <= b[5]:
            n = np.zeros((N[1], N[0]), np.int16)
            for p in m.slice(z).to_polygons(): im = Image.new('1', (int(N[0]), int(N[1]))); ImageDraw.Draw(im).polygon([(float((x - LO[0]) / H - .5), float((y - LO[1]) / H - .5)) for x, y in p], fill=1); n += np.asarray(im).astype(np.int16) * (1 if np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) > 0 else -1)
            out[k] = n > 0
    return out
def way(a, b, smooth=2.0):
    """points that lie R away from both parts, joined to one line and smoothed"""
    v = (np.abs(a - R) < .36) & (np.abs(b - R) < .36); lab, n = ndimage.label(v, np.ones((3, 3, 3))); best = None
    for i in range(1, n + 1):
        p = LO + (np.argwhere(lab == i)[:, ::-1] + .5) * H
        if len(p) > 1000 and np.hypot(p[:, 0], p[:, 1]).max() < 143: best = p
    p = best[best[:, 0] >= -.3]; q = cKDTree(p).query_pairs(1.3, output_type='ndarray'); w = np.linalg.norm(p[q[:, 0]] - p[q[:, 1]], axis=1); G = coo_matrix((np.r_[w, w], (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 0]])), shape=(len(p),) * 2).tocsr(); s, e = int(np.argmin(np.abs(p[:, 0]))), int(np.argmin(np.linalg.norm(p - END, axis=1))); _, pre = dijkstra(G, indices=s, return_predecessors=True); c = [e]
    while c[-1] != s: c.append(pre[c[-1]])
    c = p[c[::-1]]; t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; g = np.arange(0, t[-1], .5); c = np.stack([np.interp(g, t, c[:, i]) for i in range(3)], 1); c = np.concatenate([(c * [-1, 1, 1])[:0:-1], c]); c = ndimage.gaussian_filter1d(c, smooth, axis=0, mode='nearest'); c[:, 1:] = (c[:, 1:] + c[::-1, 1:]) / 2; c[:, 0] = (c[:, 0] - c[::-1, 0]) / 2; return c
def press(c, a, b, t, steps=400, smooth=1.5):
    """pulls the line into the seam until it lies t away from both parts, as a finger presses a soft cord in"""
    at = lambda f, p: ndimage.map_coordinates(f, ((p - LO) / H - .5)[:, ::-1].T, order=1, mode='nearest'); slope = lambda f: [ndimage.gaussian_filter(np.gradient(f, H, axis=k), 1.0) for k in (2, 1, 0)]; ga, gb = slope(a), slope(b); ends = c[[0, -1], 0].copy()
    for i in range(steps):
        da, db = at(a, c) - t, at(b, c) - t; m = np.stack([da * at(x, c) + db * at(y, c) for x, y in zip(ga, gb)], 1); u = np.gradient(c, axis=0); u /= np.linalg.norm(u, axis=1, keepdims=True); c = c - .12 * (m - (m * u).sum(1, keepdims=True) * u)
        if i % 10 == 9: c = ndimage.gaussian_filter1d(c, smooth, axis=0, mode='nearest')
        c[:, 1:] = (c[:, 1:] + c[::-1, 1:]) / 2; c[:, 0] = (c[:, 0] - c[::-1, 0]) / 2; c[[0, -1], 0] = ends
    print('the cord\'s middle lies %.1f to %.1f mm from the parts beside it' % (min(at(a, c).min(), at(b, c).min()), max(at(a, c).max(), at(b, c).max()))); return c
if __name__ == '__main__':
    t0 = time.time(); O = V.base(); edt = lambda v: ndimage.distance_transform_edt(~v) * H; a = edt(voxels(O['Brow'][0].simplify(.02))); b = edt(voxels(O['Side_Left'][0].simplify(.02)) | voxels(O['Side_Right'][0].simplify(.02))); c = press(way(a, b), a, b, R - IN); t = np.linalg.norm(np.diff(c, axis=0), axis=1).sum(); np.savez(os.path.join(HERE, 'brow_cord.npz'), way=c.astype(np.float32)); print('cord %.0f mm long, %.0f s' % (t, time.time() - t0))
