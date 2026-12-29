"""Is the front face still the same?  Lays the new helmet over the old one: the face parts one by one, then the whole helmet seen from the front."""
from look import *
import view
from PIL import Image, ImageDraw
os.environ['PARTS_DIR'] = os.path.join(OLD, 'rebuild', 'print_parts'); import common
from scipy.spatial import cKDTree
if __name__ == '__main__':
    new = load(); old = {}
    for k, q in common.load_parts().items():
        m = common.man(q[0], q[1]); old[k] = m
        if q[3] == 2: old[k + '_2'] = m.mirror([1, 0, 0])
    print('old parts:', sorted(old))
    for k in ('Jaw', 'Brow', 'Pod_Left', 'Pod_Right', 'Tab_Left', 'Tab_Right', 'Mount_Left', 'Mount_Right'):
        a, b = [tris(m.refine_to_length(2.0)) for m in (old[k], new[k])]; f = lambda p, q: cKDTree(p[0]).query(q[0], workers=2)[0]; away = f(b, a), f(a, b); hit = np.concatenate([a[0][away[0] > 1.6], b[0][away[1] > 1.6]])          # points further than the point spacing explains
        print('%-12s old %.1f cm3, new %.1f cm3; %.2f %% of the surface points moved%s' % (k, old[k].volume() / 1000, new[k].volume() / 1000, 100 * len(hit) / (len(a[0]) + len(b[0])), '' if not len(hit) else ': x %.0f..%.0f F %.0f..%.0f z %.0f..%.0f' % tuple(np.stack([hit.min(0), hit.max(0)], 1).ravel())), flush=True)
    keep = lambda P: {k: m for k, m in P.items() if not k.startswith(('Test', 'Pin', 'Cable', 'Pocket', 'Head', 'Glasses_Guide_Wide'))}; A, B = keep(old), keep(new); shots = {n: [view.render([(*tris(m), (150, 153, 150)) for m in P.values()], az, 2, (900, 1000), 2.6, (0, 0 if az != 90 else 20, 20), ss=1) for P in (A, B)] for n, az in (('front', 0), ('side', 90), ('back', 180))}; ims = shots['front']
    d = np.abs(np.asarray(ims[0]).astype(int) - np.asarray(ims[1])).max(2); own = (np.asarray(ims[0]).astype(int) != np.asarray(ims[0])[0, 0]).any(2); print('front view: %.2f %% of the helmet looks different (more than 12 of 255 grey steps)' % (100 * (d > 12).sum() / own.sum())); y, x = np.where(d > 12)
    if len(x): print('  where: across %.0f..%.0f mm, height %.0f..%.0f mm' % ((x.min() - 450) / 2.6, (x.max() - 450) / 2.6, 20 - (y.max() - 500) / 2.6, 20 - (y.min() - 500) / 2.6))
    for v, (p, q) in shots.items():
        p, q = [np.asarray(i).astype(int) for i in (p, q)]; bg = p[0, 0]; a, b = [(np.abs(i - bg).max(2) > 6) for i in (p, q)]; e = (a != b).sum(); print('outline from the %s: %.3f %% of the silhouette differs' % (v, 100 * e / a.sum()))
    ims.append(Image.fromarray(np.where(d > 12, 0, 235).astype(np.uint8)).convert('RGB'))
    for q, n in zip(ims, ('before', 'after', 'black: looks different')): ImageDraw.Draw(q).text((16, 12), n, fill=(50, 50, 50), font=view.font(26))
    s = Image.new('RGB', (2700, 1000), 'white'); [s.paste(i, (900 * n, 0)) for n, i in enumerate(ims)]; os.makedirs(os.path.join(ROOT, 'pictures'), exist_ok=True); s.save(os.path.join(ROOT, 'pictures', 'front_before_after.png'))
    for n, P in (('old', A), ('new', B)): b = np.array([m.bounding_box() for m in P.values()]); print(n, 'outside size %.1f x %.1f x %.1f mm' % tuple(b[:, 3:].max(0) - b[:, :3].min(0)))
