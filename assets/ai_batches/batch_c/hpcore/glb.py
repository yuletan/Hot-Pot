"""Minimal glTF 2.0 binary writer / reader (used for the no-Blender build and the audit)."""
import json
import struct
import numpy as np
from . import palette as PL
from .registry import STUD, corner_normals


def srgb_to_lin(c):
    return tuple(((v / 255) / 12.92 if v / 255 <= .04045 else (((v / 255) + .055) / 1.055) ** 2.4) for v in c)


def write_glb(path, meshes, asset_name):
    bin_ = bytearray()
    g = dict(asset=dict(version="2.0", generator="hotpot_batch_c"), scene=0,
             scenes=[dict(name=asset_name, nodes=[])], nodes=[], meshes=[], materials=[], accessors=[],
             bufferViews=[], buffers=[])
    used_ext = set()

    def view(data, target=None):
        while len(bin_) % 4:
            bin_.append(0)
        bv = dict(buffer=0, byteOffset=len(bin_), byteLength=len(data))
        if target:
            bv["target"] = target
        bin_.extend(data)
        g["bufferViews"].append(bv)
        return len(g["bufferViews"]) - 1

    def accessor(arr, ctype, atype, target, minmax=False):
        a = dict(bufferView=view(arr.tobytes(), target), componentType=ctype, count=int(len(arr)), type=atype)
        if minmax:
            a["min"], a["max"] = arr.min(0).tolist(), arr.max(0).tolist()
        g["accessors"].append(a)
        return len(g["accessors"]) - 1

    palette_mat = None

    def material(mesh):
        nonlocal palette_mat
        if mesh["key"] == "Body":
            if palette_mat is None:
                base, mr = PL.atlases()
                g["images"] = [dict(bufferView=view(base), mimeType="image/png", name="HP_Palette_Color"),
                               dict(bufferView=view(mr), mimeType="image/png", name="HP_Palette_MR")]
                g["samplers"] = [dict(magFilter=9728, minFilter=9728, wrapS=33071, wrapT=33071)]
                g["textures"] = [dict(source=0, sampler=0), dict(source=1, sampler=0)]
                g["materials"].append(dict(name="HP_Palette", pbrMetallicRoughness=dict(
                    baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=1))))
                palette_mat = len(g["materials"]) - 1
            return palette_mat
        key = mesh["colors"][0]
        hexs, strength = PL.GLOW[key]
        lin = list(srgb_to_lin(PL.rgb(hexs)))
        m = dict(name="HP_" + mesh["key"], emissiveFactor=[c * min(1.0, strength) for c in lin],
                 pbrMetallicRoughness=dict(baseColorFactor=lin + [1.0], metallicFactor=0.0,
                                           roughnessFactor=0.15 if key == "mala_glow" else 0.4))
        if strength > 1:
            m["extensions"] = dict(KHR_materials_emissive_strength=dict(emissiveStrength=strength))
            used_ext.add("KHR_materials_emissive_strength")
        g["materials"].append(m)
        return len(g["materials"]) - 1

    for mesh in meshes:
        V, T = mesh["verts"], mesh["tris"]
        N = corner_normals(V, T)
        body = mesh["key"] == "Body"
        uvs = {c: PL.uv_of(c) for c in set(mesh["colors"]) if c in PL.PAL}
        index, pos, nrm, uv, idx = {}, [], [], [], []
        nk = np.round(N, 3)
        for f, tri in enumerate(T.tolist()):
            c = mesh["colors"][f]
            for k in range(3):
                key = (tri[k], tuple(nk[f, k].tolist()), c)
                j = index.get(key)
                if j is None:
                    j = index[key] = len(pos)
                    pos.append(V[tri[k]])
                    nrm.append(N[f, k])
                    if body:
                        u, v = uvs[c]
                        uv.append((u, 1.0 - v))
                idx.append(j)

        def yup(a):
            a = np.asarray(a)
            return np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1).astype(np.float32)

        attrs = dict(POSITION=accessor(yup(pos) * np.float32(STUD), 5126, "VEC3", 34962, True),
                     NORMAL=accessor(yup(nrm), 5126, "VEC3", 34962))
        if body:
            attrs["TEXCOORD_0"] = accessor(np.asarray(uv, np.float32), 5126, "VEC2", 34962)
        big = len(pos) > 65535
        ia = accessor(np.asarray(idx, np.uint32 if big else np.uint16), 5125 if big else 5123, "SCALAR", 34963)
        mi = material(mesh)
        g["meshes"].append(dict(name=mesh["name"], primitives=[dict(attributes=attrs, indices=ia, material=mi)]))
        g["nodes"].append(dict(name=mesh["name"], mesh=len(g["meshes"]) - 1))
        g["scenes"][0]["nodes"].append(len(g["nodes"]) - 1)
    if used_ext:
        g["extensionsUsed"] = sorted(used_ext)
    while len(bin_) % 4:
        bin_.append(0)
    g["buffers"] = [dict(byteLength=len(bin_))]
    js = json.dumps(g, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    with open(path, "wb") as fh:
        fh.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(bin_)))
        fh.write(struct.pack("<I4s", len(js), b"JSON") + js)
        fh.write(struct.pack("<I4s", len(bin_), b"BIN\x00") + bytes(bin_))


def read_glb(path):
    """Return list of (mesh_name, positions[m, Z-up], triangles). Handles the plain layouts glTF exporters emit."""
    data = open(path, "rb").read()
    magic, ver, total = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and ver == 2 and total == len(data), "bad GLB header"
    jlen = struct.unpack_from("<I", data, 12)[0]
    g = json.loads(data[20:20 + jlen])
    off = 20 + jlen
    blen = struct.unpack_from("<I", data, off)[0]
    bin_ = data[off + 8:off + 8 + blen]

    def arr(i):
        a = g["accessors"][i]
        bv = g["bufferViews"][a["bufferView"]]
        dt = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a["componentType"]]
        n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = bv.get("byteStride", 0)
        item = np.dtype(dt).itemsize * n
        if stride and stride != item:
            raw = np.frombuffer(bin_, np.uint8, stride * (a["count"] - 1) + item, start)
            rows = np.stack([raw[k * stride:k * stride + item] for k in range(a["count"])])
            return rows.view(dt).reshape(a["count"], n)
        return np.frombuffer(bin_, dt, a["count"] * n, start).reshape(a["count"], n)

    out = []
    for node in g["nodes"]:
        if "mesh" not in node:
            continue
        assert not any(k in node for k in ("matrix", "translation", "rotation", "scale")), "unbaked transform"
        V, T, off = [], [], 0
        for pr in g["meshes"][node["mesh"]]["primitives"]:
            p = arr(pr["attributes"]["POSITION"]).astype(float)
            V.append(p)
            T.append(arr(pr["indices"]).reshape(-1, 3).astype(np.int64) + off)
            off += len(p)
        p = np.vstack(V)
        out.append((node["name"], np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1), np.vstack(T)))
    return out


def read_glb_shaded(path):
    """Triangles (studs, Z-up), corner normals and per-triangle material for the preview renderer."""
    data = open(path, "rb").read()
    jlen = struct.unpack_from("<I", data, 12)[0]
    g = json.loads(data[20:20 + jlen])
    bin_ = data[28 + jlen:]

    def arr(i):
        a = g["accessors"][i]
        bv = g["bufferViews"][a["bufferView"]]
        dt = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a["componentType"]]
        n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
        return np.frombuffer(bin_, dt, a["count"] * n, bv["byteOffset"]).reshape(a["count"], n)

    def zup(p):
        return np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1).astype(np.float32)

    tris, nrms, mats = [], [], []
    for node in g["nodes"]:
        pr = g["meshes"][node["mesh"]]["primitives"][0]
        T = arr(pr["indices"]).reshape(-1, 3).astype(np.int64)
        P = zup(arr(pr["attributes"]["POSITION"])) / np.float32(STUD)
        N = zup(arr(pr["attributes"]["NORMAL"]))
        tris.append(P[T])
        nrms.append(N[T])
        m = np.zeros((len(T), 8), np.float32)
        mat = g["materials"][pr["material"]]
        if "TEXCOORD_0" in pr["attributes"]:
            uv = arr(pr["attributes"]["TEXCOORD_0"])[T[:, 0]]
            idx = (uv[:, 1] * PL.GRID).astype(int) * PL.GRID + (uv[:, 0] * PL.GRID).astype(int)
            for i in np.unique(idx):
                hexs, rough, metal = PL.PAL[PL.KEYS[i]]
                m[idx == i, :5] = [*srgb_to_lin(PL.rgb(hexs)), rough, metal]
        else:
            lin = mat["pbrMetallicRoughness"]["baseColorFactor"][:3]
            k = mat.get("extensions", {}).get("KHR_materials_emissive_strength", {}).get("emissiveStrength", 1.0)
            soft = max(mat["emissiveFactor"]) < max(lin) * .99      # gentle glow (broth)
            m[:, :3] = np.array(lin) * (.85 if soft else .25)
            m[:, 3] = mat["pbrMetallicRoughness"]["roughnessFactor"]
            m[:, 5:8] = np.array(mat["emissiveFactor"]) * (.45 if soft else .55 + .2 * min(k, 2.5))
        mats.append(m)
    return np.concatenate(tris), np.concatenate(nrms), np.concatenate(mats)
