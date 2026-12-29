"""How wide is every line on the shut helmet?   python3 gaps.py [picture.png]
The outside of the left half is rolled out flat at 10 dots per mm; every dot knows how deep the first plastic lies under the sculpted outside.
Dots deeper than a quarter (and, as a second measurement, half) of a millimetre belong to a line; the widest ball that fits between its two edges is its width.  Hard parts only, without foam tape or rubber trim."""
from look import *
import ctypes, math, view
from scipy import ndimage as nd
from scipy.spatial import cKDTree
C, R0, K = V.Y.C0, 140.0, 10.0; W_, H_ = int(math.pi * R0 * K), int(math.radians(100) * R0 * K); LOW = math.radians(22); GROOVE, CREASE = (120, 24, -17), (115, -36, 45)          # the old line between side and jaw of the face, and a shallow crease of the side
def flat(v):
    """across: angle round the front-back axis from the top; down: angle from the back; height: minus the depth under the outside"""
    q = v - C; d = np.linalg.norm(q, axis=1); n = q / d[:, None]; return np.stack([np.arctan2(n[:, 0], n[:, 2]) * R0 * K, (np.arccos(np.clip(-n[:, 1], -1, 1)) - LOW) * R0 * K, (d - V.Y.radius(n)) * K], 1)
def point(y, x):
    t, p = (x + .5) / R0 / K, (y + .5) / R0 / K + LOW; n = np.stack([np.sin(t) * np.sin(p), -np.cos(p), np.cos(t) * np.sin(p)], 1); return C + n * V.Y.radius(n)[:, None]
if __name__ == '__main__':
    P = {k: m for k, m in load(metal=True).items() if m.bounding_box()[3] > 0}; zb = np.full(W_ * H_, -1e9, np.float32); nb = np.zeros(W_ * H_ * 3, np.float32); cb = np.full(W_ * H_, -1, np.int32); p = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    for i, (k, m) in enumerate(P.items()):
        v, t = tris(m.trim_by_plane([1, 0, 0], -.5).refine_to_length(1.5)); q = flat(v); f = np.ascontiguousarray(q[t], np.float32); f = f[(np.ptp(f[..., 0], 1) < 200)]; n = np.zeros_like(f); c = np.full(len(f), i, np.int32); view.L.rast(p(f), p(n), p(c), ctypes.c_long(len(f)), W_, H_, p(zb), p(nb), p(cb))
    D = -zb.reshape(H_, W_) / K; print('width of the lines on the outside, mm (hard parts, left half; the right half is its mirror image)'); e = max(V.Y.BEHIND.to_polygons(), key=len); edge = cKDTree(np.concatenate([np.linspace(e[i - 1], e[i], 40, endpoint=False) for i in range(len(e))]))
    for deep, word in ((.25, 'a quarter of a millimetre under the surface'), (.5, 'half a millimetre under the surface')):
        d, (iy, ix) = nd.distance_transform_edt(D > deep, return_indices=True); top = (d == nd.maximum_filter(d, 5)) & (d > 0); y, x = np.where(top); a, b = point(y, x), point(iy[y, x], ix[y, x]); w = 2 * np.linalg.norm(a - b, axis=1) - 1 / K; print(word)
        q = (a - V.HA) @ np.stack([V.KS, V.KA], 1); s, h = q[:, 0] - V.LN, q[:, 1]; near = edge.query(a[:, 1:])[0] < 1.6; side = np.sign(np.median(s[near & (a[:, 2] > 120)])); groove = np.linalg.norm(a - GROOVE, axis=1) < 5; crease = np.linalg.norm(a - CREASE, axis=1) < 6; hinge = (np.abs(s) < 2.6) & (h > -50) & (h < 45) & ~near
        for n, m in (('back piece against the front shell (crown and side)', near & (s * side > 0) & ~crease), ('strip against the front shell', near & (s * side <= 0) & ~groove & ~crease), ('hinge line between back piece and strip', hinge), ("there the face's own old groove runs into the line", near & groove), ('there a shallow old crease (0.4 mm deep) does', near & crease)):
            j = np.where(m)[0][np.argmax(w[m])]; print('  %-52s mostly %.2f, nineteen of twenty places below %.2f, widest %.2f at %s' % (n, np.median(w[m]), np.percentile(w[m], 95), w[j], np.round(a[j]).astype(int).tolist()), flush=True)
    if len(sys.argv) > 1:
        from PIL import Image; g = np.clip(255 - D * 60, 0, 255).astype(np.uint8); Image.fromarray(g[::4, ::4]).save(sys.argv[1])
