"""Minimal GLB writer/reader (numpy only). Files are in metres, Y-up; the reader returns studs."""
import json
import struct
import numpy as np
from nm_core import STUD

MATS = {'atlas': 'M_NM_Atlas', 'glow': 'M_NM_Glow', 'water': 'M_NM_Water'}


def write_glb(path, meshes, atlas_png):
    blob = bytearray()
    views, accs, gmeshes, nodes = [], [], [], []

    def view(data, target=None):
        while len(blob) % 4:
            blob.append(0)
        v = {'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(data)}
        if target:
            v['target'] = target
        blob.extend(data)
        views.append(v)
        return len(views) - 1

    def acc(arr, ctype, atype, target, minmax=False):
        a = {'bufferView': view(arr.tobytes(), target), 'componentType': ctype, 'count': len(arr), 'type': atype}
        if minmax:
            a['min'], a['max'] = arr.min(0).tolist(), arr.max(0).tolist()
        accs.append(a)
        return len(accs) - 1

    mat_ids = {'atlas': 0, 'glow': 1, 'water': 2}
    for m in meshes:
        V, F, UV = m.arrays()
        P = (V * STUD).astype(np.float32)
        tri = P[F]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20)
        corner = np.hstack([tri.reshape(-1, 3), np.repeat(n, 3, axis=0), UV.reshape(-1, 2)]).astype(np.float32)
        uniq, inv = np.unique(corner, axis=0, return_inverse=True)
        idx = inv.astype(np.uint32).reshape(-1)
        prim = {'attributes': {
            'POSITION': acc(uniq[:, 0:3].copy(), 5126, 'VEC3', 34962, True),
            'NORMAL': acc(uniq[:, 3:6].copy(), 5126, 'VEC3', 34962),
            'TEXCOORD_0': acc(uniq[:, 6:8].copy(), 5126, 'VEC2', 34962)},
            'indices': acc(idx, 5125, 'SCALAR', 34963), 'material': mat_ids[m.material]}
        gmeshes.append({'name': m.name, 'primitives': [prim]})
        nodes.append({'name': m.name, 'mesh': len(gmeshes) - 1})
    img = view(atlas_png)
    tex = {'index': 0}
    materials = [
        {'name': MATS['atlas'], 'pbrMetallicRoughness': {'baseColorTexture': tex, 'metallicFactor': 0, 'roughnessFactor': 0.85}},
        {'name': MATS['glow'], 'pbrMetallicRoughness': {'baseColorTexture': tex, 'metallicFactor': 0, 'roughnessFactor': 1},
         'emissiveTexture': tex, 'emissiveFactor': [1, 1, 1]},
        {'name': MATS['water'], 'pbrMetallicRoughness': {'baseColorTexture': tex, 'metallicFactor': 0, 'roughnessFactor': 0.15}}]
    while len(blob) % 4:
        blob.append(0)
    doc = {'asset': {'version': '2.0', 'generator': 'nm_glb.py'}, 'scene': 0,
           'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes, 'meshes': gmeshes,
           'materials': materials, 'textures': [{'source': 0, 'sampler': 0}],
           'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}],
           'images': [{'bufferView': img, 'mimeType': 'image/png', 'name': 'nm_atlas'}],
           'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
    js = json.dumps(doc, separators=(',', ':')).encode()
    js += b' ' * (-len(js) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(blob)))
        f.write(struct.pack('<I4s', len(js), b'JSON') + js)
        f.write(struct.pack('<I4s', len(blob), b'BIN\0') + bytes(blob))


def read_glb(path):
    data = open(path, 'rb').read()
    magic, ver, total = struct.unpack_from('<4sII', data, 0)
    assert magic == b'glTF' and ver == 2 and total == len(data), 'bad GLB header'
    jl = struct.unpack_from('<I', data, 12)[0]
    doc = json.loads(data[20:20 + jl])
    bin0 = 20 + jl + 8
    dt = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
    nc = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}

    def arr(i):
        a = doc['accessors'][i]
        v = doc['bufferViews'][a['bufferView']]
        t, c = dt[a['componentType']], nc[a['type']]
        off = bin0 + v.get('byteOffset', 0) + a.get('byteOffset', 0)
        stride = v.get('byteStride') or t().itemsize * c
        raw = np.frombuffer(data, np.uint8, (a['count'] - 1) * stride + t().itemsize * c, off)
        take = np.arange(a['count'])[:, None] * stride + np.arange(t().itemsize * c)
        return raw[take].copy().view(t).reshape(a['count'], c)

    def local(n):
        if 'matrix' in n:
            return np.array(n['matrix'], float).reshape(4, 4).T
        M = np.eye(4)
        x, y, z, w = n.get('rotation', [0, 0, 0, 1])
        R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        M[:3, :3] = R * np.array(n.get('scale', [1, 1, 1]))
        M[:3, 3] = n.get('translation', [0, 0, 0])
        return M

    out = []

    def walk(i, parent):
        n = doc['nodes'][i]
        M = parent @ local(n)
        if 'mesh' in n:
            for p in doc['meshes'][n['mesh']]['primitives']:
                P = arr(p['attributes']['POSITION']) @ M[:3, :3].T + M[:3, 3]
                N = arr(p['attributes']['NORMAL']) @ np.linalg.inv(M[:3, :3])
                I = arr(p['indices']).reshape(-1, 3).astype(np.int64)
                out.append({'name': n['name'], 'P': P / STUD, 'N': N, 'UV': arr(p['attributes']['TEXCOORD_0']),
                            'I': I, 'material': doc['materials'][p['material']]['name']})
        for c in n.get('children', []):
            walk(c, M)

    for root in doc['scenes'][doc.get('scene', 0)]['nodes']:
        walk(root, np.eye(4))
    return out
