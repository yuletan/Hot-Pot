"""Geometry checks on exported GLBs: watertightness, winding, floating parts, size, origin."""
import numpy as np
from .registry import STUD

TOL = 0.01  # studs


def weld(V, T, eps=2e-5):
    """glTF splits vertices at hard edges / UV seams, so weld by position before topology tests."""
    key = np.round(V / eps).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return V[first], inv.reshape(-1)[T]


def topology(V, T):
    degen = (T[:, 0] == T[:, 1]) | (T[:, 1] == T[:, 2]) | (T[:, 0] == T[:, 2])
    T = T[~degen]
    d = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    und = np.sort(d, axis=1)
    _, cnt = np.unique(und, axis=0, return_counts=True)
    _, dcnt = np.unique(d, axis=0, return_counts=True)
    parent = list(range(len(V)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b, c in T.tolist():
        ra = find(a)
        for x in (b, c):
            rx = find(x)
            if rx != ra:
                parent[rx] = ra
    comp = np.array([find(t[0]) for t in T.tolist()])
    shells = [T[comp == c] for c in np.unique(comp)]
    inverted = 0
    for s in shells:
        p = V[s]
        p = p - p[0, 0]
        if np.einsum("ij,ij->i", p[:, 0], np.cross(p[:, 1], p[:, 2])).sum() <= 0:
            inverted += 1
    return dict(open_edges=int((cnt == 1).sum()), non_manifold_edges=int((cnt > 2).sum()),
                winding_errors=int((dcnt > 1).sum()), degenerate=int(degen.sum()), inverted=inverted), shells


def _seg_hits(P, Q, tri):
    """True if any segment P[i]->Q[i] crosses any triangle."""
    for s in range(0, len(P), 256):
        o = P[s:s + 256][:, None, :]
        d = Q[s:s + 256][:, None, :] - o
        e1 = (tri[:, 1] - tri[:, 0])[None]
        e2 = (tri[:, 2] - tri[:, 0])[None]
        h = np.cross(d, e2)
        a = (e1 * h).sum(-1)
        ok = np.abs(a) > 1e-12
        f = np.where(ok, 1.0 / np.where(ok, a, 1), 0)
        sv = o - tri[None, :, 0]
        u = f * (sv * h).sum(-1)
        q = np.cross(sv, e1)
        v = f * (d * q).sum(-1)
        t = f * (e2 * q).sum(-1)
        if (ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t >= -1e-6) & (t <= 1 + 1e-6)).any():
            return True
    return False


def _near(pts, tri, tol):
    for s in range(0, len(pts), 256):
        p = pts[s:s + 256][:, None, :]
        a, b, c = tri[None, :, 0], tri[None, :, 1], tri[None, :, 2]
        ab, ac = b - a, c - a
        n = np.cross(ab, ac)
        nn = (n * n).sum(-1) + 1e-20
        ap = p - a
        dist = (ap * n).sum(-1) / np.sqrt(nn)
        g = (np.cross(ab, ap) * n).sum(-1) / nn
        bta = (np.cross(ap, ac) * n).sum(-1) / nn
        inside = (g >= 0) & (bta >= 0) & (g + bta <= 1)
        if (inside & (np.abs(dist) <= tol)).any():
            return True
        for x, y in ((a, b), (b, c), (c, a)):
            d = y - x
            t = np.clip(((p - x) * d).sum(-1) / ((d * d).sum(-1) + 1e-20), 0, 1)
            if (((p - x - t[..., None] * d) ** 2).sum(-1) <= tol * tol).any():
                return True
    return False


def floating_groups(shell_tris, tol):
    """Number of disconnected clusters when touching / intersecting shells are merged (1 = nothing floats)."""
    n = len(shell_tris)
    lo = np.array([s.reshape(-1, 3).min(0) for s in shell_tris]) - tol
    hi = np.array([s.reshape(-1, 3).max(0) for s in shell_tris]) + tol
    par = list(range(n))

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i

    def clip(tri, a, b):
        keep = np.all((tri.max(1) >= a) & (tri.min(1) <= b), axis=1)
        return tri[keep]

    order = sorted(range(n), key=lambda i: -len(shell_tris[i]))
    for ii, i in enumerate(order):
        for j in order[ii + 1:]:
            if find(i) == find(j) or np.any(lo[i] > hi[j]) or np.any(lo[j] > hi[i]):
                continue
            a, b = np.maximum(lo[i], lo[j]), np.minimum(hi[i], hi[j])
            A, B = clip(shell_tris[i], a, b), clip(shell_tris[j], a, b)
            hit = False
            if len(A) and len(B):
                for X, Y in ((A, B), (B, A)):
                    P = X.reshape(-1, 3)
                    Q = X[:, [1, 2, 0]].reshape(-1, 3)
                    if _seg_hits(P, Q, Y) or _near(np.unique(P, axis=0), Y, tol):
                        hit = True
                        break
            if not hit:  # fully enclosed shell: ray-parity test
                for s, o in ((i, j), (j, i)):
                    p0 = shell_tris[s][0, 0]
                    tri = shell_tris[o]
                    d = np.array([.5313, .6127, .5851]) * 100
                    cnt = sum(_seg_hits(p0[None], (p0 + d)[None], tri[k:k + 1]) for k in range(len(tri))) \
                        if np.all(p0 > lo[o]) and np.all(p0 < hi[o]) else 0
                    if cnt % 2:
                        hit = True
                        break
            if hit:
                par[find(i)] = find(j)
    return len({find(i) for i in range(n)})


def audit_meshes(meshes_m, target, check_floating=True):
    """meshes_m: [(name, verts[m, Z-up], tris)]. Returns a report dict (sizes in studs)."""
    rep = dict(triangles=0, vertices=0, mesh_count=len(meshes_m), max_mesh_triangles=0, open_edges=0,
               non_manifold_edges=0, winding_errors=0, degenerate=0, inverted=0, meshes=[])
    allv, shells = [], []
    for name, V, T in meshes_m:
        Vw, Tw = weld(V / STUD, T, 2e-4)
        topo, sh = topology(Vw, Tw)
        for k, v in topo.items():
            rep[k] += v
        rep["triangles"] += len(T)
        rep["vertices"] += len(Vw)
        rep["max_mesh_triangles"] = max(rep["max_mesh_triangles"], len(T))
        rep["meshes"].append(dict(name=name, triangles=int(len(T))))
        allv.append(Vw)
        shells += [Vw[s] for s in sh]
    V = np.vstack(allv)
    mn, mx = V.min(0), V.max(0)
    rep["size_studs"] = [round(float(x), 4) for x in (mx - mn)]
    off = np.array([(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2]])
    rep["origin_offset_studs"] = round(float(np.linalg.norm(off)), 5)
    rep["size_error_studs"] = round(float(np.abs((mx - mn) - np.array(target)).max()), 5)
    rep["shells"] = len(shells)
    if check_floating:
        rep["floating_groups"] = floating_groups(shells, TOL)
    rep["passes_roblox_20k_cap"] = rep["max_mesh_triangles"] < 20000
    return rep
