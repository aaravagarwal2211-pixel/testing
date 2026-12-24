"""Stores meshes in little space without losing a single bit (points once, then compressed). Used for the print files and the approved shape."""
import io, json, lzma, os
import numpy as np
STL = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
_z = lambda a: np.ascontiguousarray(a).view(np.uint8).reshape(-1, 4).T.tobytes()
def _enc(u, i): x = u.astype('<f4').view(np.uint32).reshape(-1, 3); return _z(np.diff(x, axis=0, prepend=np.zeros((1, 3), np.uint32)).T.reshape(-1)) + _z(np.diff(i.astype(np.int32), prepend=np.int32(0)).astype(np.int32))
def _dec(b, nu, ni):
    f = lambda q, n: np.frombuffer(q, np.uint8).reshape(4, n).T.reshape(-1)
    x = np.cumsum(np.frombuffer(f(b[:nu * 12], nu * 3).tobytes(), '<u4').reshape(3, nu).T, axis=0, dtype=np.uint32); i = np.cumsum(np.frombuffer(f(b[nu * 12:], ni).tobytes(), '<i4'), dtype=np.int64)
    return x.astype('<u4').tobytes(), i
def save(path, items):
    """items: name -> (points float32, flat index, extra)"""
    head, body = [], io.BytesIO()
    for k, (u, i, extra) in items.items(): b = _enc(u, i); head.append(dict(name=k, points=len(u), index=len(i), extra=extra)); body.write(b)
    h = json.dumps(head).encode(); open(path, 'wb').write(lzma.compress(len(h).to_bytes(4, 'little') + h + body.getvalue(), preset=6))
def load(path):
    raw = lzma.decompress(open(path, 'rb').read()); n = int.from_bytes(raw[:4], 'little'); p = 4 + n
    for d in json.loads(raw[4:p]):
        m = d['points'] * 12 + d['index'] * 4; u, i = _dec(raw[p:p + m], d['points'], d['index']); p += m; yield d['name'], np.frombuffer(u, '<f4').reshape(-1, 3), i, d['extra']
def load_shape(path): return [(k, u.astype(float), i.reshape(-1, 3)) for k, u, i, _ in load(path)]
def pack_stls(folder, path):
    items = {}
    for a, _, fs in sorted(os.walk(folder)):
        for f in sorted(fs):
            if not f.endswith('.stl'): continue
            raw = open(os.path.join(a, f), 'rb').read(); v = np.frombuffer(raw, STL, offset=84)['v'].reshape(-1, 3); u, i = np.unique(v, axis=0, return_inverse=True); i = i.ravel()
            first = np.unique(i, return_index=True)[1]; o = np.argsort(first); r = np.empty(len(u), int); r[o] = np.arange(len(u)); u, i = u[o], r[i]
            assert stl_bytes(raw[:80], u, i) == raw, f + ' would not come back exactly'; items[os.path.relpath(os.path.join(a, f), folder).replace(os.sep, '/')] = (u, i, raw[:80].decode('latin1'))
    save(path, items); return len(items)
def stl_bytes(head, u, i):
    t = u[i].reshape(-1, 3, 3).astype('<f4')
    with np.errstate(all='ignore'): n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20)
    d = np.zeros(len(t), STL); d['n'], d['v'] = n, t; return head + np.uint32(len(t)).tobytes() + d.tobytes()
def unpack_stls(path, folder):
    out = []
    for k, u, i, head in load(path):
        p = os.path.join(folder, *k.split('/')); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(stl_bytes(head.encode('latin1'), u, i)); out.append(k)
    return out
