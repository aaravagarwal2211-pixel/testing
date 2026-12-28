"""Whole helmet as coloured 3D models, ../model/helmet_shut.glb and helmet_open.glb (open them in any 3D viewer).  Metres, y up, as the format wants."""
import json, struct
from look import *
P = load(); D = os.path.join(ROOT, 'model'); os.makedirs(D, exist_ok=True)
for name, a in (('shut', SHUT), ('open', (V.ARM['OPEN'], 0, 0))):
    blob, view_, acc, mesh, node, mat = b'', [], [], [], [], []
    for i, (k, m) in enumerate(P.items()):
        v, t = tris(V.placed(k, m, *a).simplify(.05)); v = (np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) / 1000).astype('<f4'); t = t.astype('<u4')
        for d, target, c, typ, comp in ((v, 34962, len(v), 'VEC3', 5126), (t, 34963, t.size, 'SCALAR', 5125)):
            view_.append(dict(buffer=0, byteOffset=len(blob), byteLength=d.nbytes, target=target)); acc.append(dict(bufferView=len(view_) - 1, componentType=comp, count=c, type=typ, **(dict(min=v.min(0).tolist(), max=v.max(0).tolist()) if typ == 'VEC3' else {}))); blob += d.tobytes()
        mat.append(dict(name=k, pbrMetallicRoughness=dict(baseColorFactor=[*((np.array(colour(k)) / 255) ** 2.2).round(4).tolist(), 1], metallicFactor=0, roughnessFactor=.7))); mesh.append(dict(name=k, primitives=[dict(attributes=dict(POSITION=2 * i), indices=2 * i + 1, material=i)])); node.append(dict(name=k, mesh=i))
    js = json.dumps(dict(asset=dict(version='2.0', copyright='Outer surface: Devtac Ronin Respirator Helmet by Just/SDA, CC-BY-4.0, changed'), scene=0, scenes=[dict(nodes=list(range(len(node))))], nodes=node, meshes=mesh, materials=mat, accessors=acc, bufferViews=view_, buffers=[dict(byteLength=len(blob))])).encode(); js += b' ' * (-len(js) % 4)
    open(os.path.join(D, 'helmet_%s.glb' % name), 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print(name, len(P), 'parts, %.1f MB' % (len(blob) / 1e6))
