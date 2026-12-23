"""Re-imports the exported GLBs, verifies the world contract and writes world_manifest.json."""
import json
import os
import numpy as np
from nm_core import HEX
from nm_glb import read_glb

TIERS = ['VL', 'L', 'M', 'H']
TOTAL_RANGE = {'VL': (4000, 10000), 'L': (12000, 25000), 'M': (30000, 65000), 'H': (75000, 140000)}
MESH_CAP = {'VL': 3000, 'L': 6000, 'M': 12000, 'H': 20000}
PLOTS = [(1, -41, -64, 180), (2, -41, 0, 180), (3, -41, 64, 180), (4, 41, -64, 0), (5, 41, 0, 0), (6, 41, 64, 0)]
SPAWN = (0, 0, -18)


def topology(P, I, N):
    keys, inv = np.unique(np.round(P, 3), axis=0, return_inverse=True)
    T = inv.reshape(-1)[I]
    E = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    lo, hi = E.min(1), E.max(1)
    code = lo.astype(np.int64) * len(keys) + hi
    u, back = np.unique(code, return_inverse=True)
    uses = np.bincount(back)
    balance = np.bincount(back, weights=np.where(E[:, 0] == lo, 1.0, -1.0))
    tri = P[I]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = np.linalg.norm(fn, axis=1)
    degenerate = int((area < 1e-7).sum())
    against = int(((fn * N[I].mean(1)).sum(1) <= 0).sum())
    # signed volume of every connected component
    parent = np.arange(len(keys))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b, c in T.tolist():
        ra, rb, rc = find(a), find(b), find(c)
        parent[rb] = ra
        parent[find(rc)] = ra
    roots = np.array([find(a) for a in T[:, 0].tolist()])
    _, comp = np.unique(roots, return_inverse=True)
    ref = keys[roots]
    a, b, c = tri[:, 0] - ref, tri[:, 1] - ref, tri[:, 2] - ref
    vol = np.bincount(comp, weights=(a * np.cross(b, c)).sum(1) / 6)
    return {'open_edges': int((uses == 1).sum()), 'unbalanced_edges': int((balance != 0).sum()),
            'degenerate_tris': degenerate, 'normals_against_winding': against,
            'inverted_components': int((vol <= 0).sum())}


def ground_gaps(meshes, step=0.5):
    xs = np.arange(-160 + step / 2, 160, step)
    zs = np.arange(-115 + step / 2, 115, step)
    hit = np.zeros((len(zs), len(xs)), bool)
    for m in meshes:
        if m['material'] != 'M_NM_Atlas':
            continue
        tri = m['P'][m['I']]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        up = tri[n[:, 1] > 0.3 * np.linalg.norm(n, axis=1)]
        for t in up[:, :, [0, 2]]:
            i0, i1 = np.searchsorted(xs, [t[:, 0].min() - 1e-3, t[:, 0].max() + 1e-3])
            j0, j1 = np.searchsorted(zs, [t[:, 1].min() - 1e-3, t[:, 1].max() + 1e-3])
            if i1 <= i0 or j1 <= j0 or hit[j0:j1, i0:i1].all():
                continue
            X, Z = np.meshgrid(xs[i0:i1], zs[j0:j1])
            a, b, c = t
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(d) < 1e-9:
                continue
            l0 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Z - c[1])) / d
            l1 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Z - c[1])) / d
            hit[j0:j1, i0:i1] |= (l0 >= -1e-4) & (l1 >= -1e-4) & (1 - l0 - l1 >= -1e-4)
    return int((~hit).sum()), hit.size


def clearances(meshes):
    plot_bad = {p[0]: 0 for p in PLOTS}
    plaza_bad = entrance_bad = 0
    for m in meshes:
        tri = m['P'][m['I']]
        lo, hi = tri.min(1), tri.max(1)
        for num, cx, cz, _ in PLOTS:
            inside = ((hi[:, 0] > cx - 24 + .002) & (lo[:, 0] < cx + 24 - .002) &
                      (hi[:, 2] > cz - 26 + .002) & (lo[:, 2] < cz + 26 - .002))
            plot_bad[num] += int((inside & (hi[:, 1] > 0.0501)).sum())
            sx = 1 if cx > 0 else -1
            ax0, ax1 = np.minimum(sx * lo[:, 0], sx * hi[:, 0]), np.maximum(sx * lo[:, 0], sx * hi[:, 0])
            door = ((ax1 > 12) & (ax0 < 17) & (hi[:, 2] > cz - 20) & (lo[:, 2] < cz + 20) &
                    (hi[:, 1] > 0.55) & (lo[:, 1] < 12))
            entrance_bad += int(door.sum())
        dx = np.maximum(np.maximum(lo[:, 0] - SPAWN[0], SPAWN[0] - hi[:, 0]), 0)
        dz = np.maximum(np.maximum(lo[:, 2] - SPAWN[2], SPAWN[2] - hi[:, 2]), 0)
        near = np.hypot(dx, dz) < 9.99
        if m['name'].startswith('Street_CobblestoneBase'):
            near &= hi[:, 1] > 0.1
        plaza_bad += int((near & (hi[:, 1] > 0.1001) & (lo[:, 1] < 12)).sum())
    return plot_bad, plaza_bad, entrance_bad


def collision_boxes():
    boxes = []

    def add(name, x0, x1, y0, y1, z0, z1, optional=False):
        b = {'name': name, 'center_studs': [(x0 + x1) / 2, round((y0 + y1) / 2, 3), (z0 + z1) / 2],
             'size_studs': [round(x1 - x0, 3), round(y1 - y0, 3), round(z1 - z0, 3)]}
        if optional:
            b['optional_invisible_boundary'] = True
        boxes.append(b)

    add('Col_Avenue', -17, 17, -3, 0, -115, 115)
    for tag, s in (('W', -1), ('E', 1)):
        def sx(name, a, b, y0, y1, z0=-115, z1=115, optional=False):
            add('Col_%s_%s' % (name, tag), *sorted((s * a, s * b)), y0, y1, z0, z1, optional)
        sx('Sidewalk', 12, 17, -.2, .4, -110, 110)
        sx('PlotRow', 17, 65, -3, 0)
        sx('Road', 65, 83, -6, 0)
        sx('Quay', 83, 84.5, -6, 0)
        sx('CanalBed', 84.5, 109.5, -6, -4.2)
        sx('CanalWall', 109.5, 111.5, -6, -1.2)
        sx('CanalEndN', 84.5, 111.5, -6, 0, -115, -114)
        sx('CanalEndS', 84.5, 111.5, -6, 0, 114, 115)
        for i, pz in enumerate((-64, 0, 64)):
            sx('Pier%d' % (i + 1), 84.5, 102, -.7, 0, pz - 5, pz + 5)
        sx('Cliff1', 111.5, 113.9, -6, 1.75)
        sx('Cliff2', 113.9, 116.2, -6, 5.85)
        sx('Cliff3', 116.2, 119.5, -6, 10)
        sx('Runway', 119.5, 139.6, -6, 10)
        sx('OrbitalDeck', 139.6, 159, -6, 13.6)
        sx('Rim', 159, 160, -6, 15.6)
        sx('Boundary', 160, 161, -6, 60, optional=True)
    # solid props, so every map MeshPart can be CanCollide = false
    def prop(name, x, z, hx, hz, y0, y1):
        add(name, x - hx, x + hx, y0, y1, z - hz, z + hz)
    for tag, s in (('W', -1), ('E', 1)):
        n = 0
        for z0, z1 in ((-38, -26), (26, 38)):
            for wz in (z0 + .55, z1 - .55):
                n += 1
                prop('Col_AlleyWall%d_%s' % (n, tag), s * 41, wz, 19, .35, 0, 2.1)
        for i, z in enumerate((-92, -36, -28, 28, 36, 92)):
            prop('Col_LampPost%d_%s' % (i + 1, tag), s * 16.2, z, .4, .4, 0, 18.5)
        for i, z in enumerate((-87, -42, -22, 22, 42, 87)):
            prop('Col_Planter%d_%s' % (i + 1, tag), s * 14.9, z, 1.0, 1.0, .4, 1.9)
        prop('Col_Tower_%s' % tag, s * 138.3, s * 100, 1.6, 1.6, 10, 23.5)
        for i, pz in enumerate((-64, 0, 64)):
            prop('Col_OrbitalPad%d_%s' % (i + 1, tag), s * 149.6, pz, 6.5, 6.5, 13.6, 14.0)
        for zt, zc in (('N', -104), ('S', 104)):
            for i, (x, r, h) in enumerate(((6.8, 1.0, 17.8), (15.4, .85, 13.6))):
                prop('Col_Arch%s%d_%s' % (zt, i + 1, tag), s * x, zc, r, r, 0, h)
            prop('Col_FuLion%s_%s' % (zt, tag), s * 14.3, -99.3 if zc < 0 else 99.3, 1.45, 1.9, .4, 5.5)
    prop('Col_Kiosk_N', -24, -96, 3.2, 3.8, 0, 7)
    prop('Col_Kiosk_S', 24, 96, 3.2, 3.8, 0, 7)
    add('Col_Boundary_N', -161, 161, -6, 60, -116, -115, True)
    add('Col_Boundary_S', -161, 161, -6, 60, 115, 116, True)
    return boxes


def lanes():
    out = []

    def lane(name, levels, y_note, ax, path, stops, extra=None):
        e = {'name': name, 'unlock_levels': levels, 'note': y_note}
        for tag, s in (('West', -1), ('East', 1)):
            e[tag] = {'waypoints_studs': [[s * ax, y, z] for y, z in path],
                      'stops_studs': [[s * sx, y, z] for sx, y, z in stops]}
        e.update(extra or {})
        out.append(e)

    pz = (-64, 0, 64)
    lane('Road', [1, 7], 'asphalt surface Y=0', 74, [(0, z) for z in (-112, -64, 0, 64, 112)], [(68, 0, z) for z in pz])
    lane('Canal', [8, 10], 'water line Y=-2.2', 104.5, [(-2.2, z) for z in (-112, -64, 0, 64, 112)],
         [(104.5, -2.2, z) for z in pz], {'clearance_under_crane_crate_studs': 3.8, 'max_beam_studs': 4})
    lane('Air', [11, 12], 'runway Y=10, climbs out toward +Z', 128.75,
         [(10, -108), (10, -20), (10, 40), (16, 80), (28, 112)], [(128.75, 10, z) for z in pz])
    lane('Orbital', [13], 'hover path Y=28, touchdown on pads Y=14.09', 149.6,
         [(32, -112), (28, -64), (28, 0), (28, 64), (32, 112)], [(149.6, 14.09, z) for z in pz])
    return out


def run(folder, glow, exporter):
    lods, problems, totals, plot_total = {}, [], [], {p[0]: 0 for p in PLOTS}
    bounds_lo, bounds_hi = np.full(3, 1e9), np.full(3, -1e9)
    for tier in TIERS:
        path = os.path.join(folder, 'Map_NightMarket_%s.glb' % tier)
        meshes = read_glb(path)
        rows, total = [], 0
        for m in meshes:
            used = m['P'][np.unique(m['I'])]
            topo = topology(m['P'], m['I'], m['N'])
            tris = len(m['I'])
            total += tris
            bounds_lo, bounds_hi = np.minimum(bounds_lo, used.min(0)), np.maximum(bounds_hi, used.max(0))
            row = {'name': m['name'], 'triangles': tris, 'vertices': len(m['P']),
                   'bbox_studs': {'min': np.round(used.min(0), 3).tolist(), 'max': np.round(used.max(0), 3).tolist()},
                   'material': m['material'], **topo, 'passes_20k_cap': tris < 20000}
            base = m['name'].split('.')[0]
            if base in glow:
                row['roblox_hint'] = {'Material': 'Neon', 'Color': HEX[glow[base]]}
            if base == 'Logistics_CanalWater':
                row['roblox_hint'] = {'CanCollide': False, 'Transparency': 0.2}
            rows.append(row)
            if any(topo.values()) or tris >= MESH_CAP[tier]:
                problems.append('%s %s: %s tris=%d' % (tier, m['name'], topo, tris))
        lo, hi = TOTAL_RANGE[tier]
        if not lo <= total <= hi:
            problems.append('%s total %d outside %d-%d' % (tier, total, lo, hi))
        plot_bad, plaza_bad, entrance_bad = clearances(meshes)
        gaps, samples = ground_gaps(meshes)
        for k, v in plot_bad.items():
            plot_total[k] += v
        if any(plot_bad.values()) or plaza_bad or entrance_bad or gaps:
            problems.append('%s plots=%s plaza=%d entrance=%d gaps=%d' % (tier, plot_bad, plaza_bad, entrance_bad, gaps))
        totals.append(total)
        lods[tier] = {'file': os.path.basename(path), 'file_bytes': os.path.getsize(path), 'total_triangles': total,
                      'max_mesh_triangles': max(r['triangles'] for r in rows), 'mesh_count': len(rows),
                      'open_edges': sum(r['open_edges'] for r in rows),
                      'ground_gap_samples': gaps, 'ground_samples': samples,
                      'plot_intrusions_above_0_05': sum(plot_bad.values()), 'spawn_plaza_intrusions': plaza_bad,
                      'plot_entrance_intrusions': entrance_bad, 'meshes': rows}
        print('%-2s total=%6d max=%5d meshes=%d open=%d gaps=%d plots=%d plaza=%d door=%d' % (
            tier, total, lods[tier]['max_mesh_triangles'], len(rows), lods[tier]['open_edges'], gaps,
            sum(plot_bad.values()), plaza_bad, entrance_bad))
    if not all(a < b for a, b in zip(totals, totals[1:])):
        problems.append('totals not strictly increasing: %s' % totals)

    plots = []
    for num, cx, cz, yaw in PLOTS:
        flip = -1 if yaw == 180 else 1
        anchors = {'cashier_anchor_local': [-18, 0, 8], 'dine_here_anchor_local': [-12, 0, -10],
                   'rear_dock_anchor_local': [24, 0, 0]}
        plots.append({'id': 'Plot_%d' % num, 'center_studs': [cx, 0, cz], 'size_studs': [48, 52], 'yaw_deg': yaw,
                      'street_facing_dir': [1 if cx < 0 else -1, 0, 0], **anchors,
                      'anchors_world_studs': {k.replace('_local', ''): [cx + flip * v[0], v[1], cz + flip * v[2]]
                                              for k, v in anchors.items()},
                      'verified_empty': plot_total[num] == 0})
    manifest = {
        'stud_meters': 0.28, 'glb_units': 'metres, Y-up (Roblox axes)', 'exporter': exporter,
        'world_bounds_studs': {'contract_x': [-160, 160], 'contract_z': [-115, 115],
                               'measured_min': np.round(bounds_lo, 3).tolist(), 'measured_max': np.round(bounds_hi, 3).tolist()},
        'spawn_position_studs': list(SPAWN),
        'plot_local_frame': 'world = center + CFrame.Angles(0, yaw, 0) * local; local -X faces the street, +X faces the rear lanes',
        'anchor_note': 'cashier and dine_here anchors are PROPOSED placeholders (not read from server code); rear_dock is the back-edge midpoint.',
        'plots': plots, 'logistics_lanes': lanes(), 'collision_boxes': collision_boxes(), 'lods': lods,
        'audit': {'passed': not problems, 'problems': problems}}
    with open(os.path.join(folder, 'world_manifest.json'), 'w') as f:
        json.dump(manifest, f, indent=1)
    print('AUDIT', 'PASSED' if not problems else 'FAILED')
    for p in problems[:40]:
        print('  ', p)
    return not problems


if __name__ == '__main__':
    import nm_world
    here = os.path.dirname(os.path.abspath(__file__))
    glow = {m.name: m.glow for L in range(4) for m in nm_world.build(L) if m.glow}
    raise SystemExit(0 if run(os.path.join(here, 'exports', 'batch_e'), glow, 'audit-only run') else 1)
