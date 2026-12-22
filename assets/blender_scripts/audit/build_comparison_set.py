"""Independent comparison set for Imperial Hot Pot Tycoon.

Authored in studs, exported in metres (1 stud = 0.28 m). Each asset is one mesh,
centred on X/Y, resting on Z=0 (Y=0 after glTF export). Front faces Blender -Y.

Usage: python build_comparison_set.py OUT_DIR   (needs the `bpy` module)
"""
import json
import math
import os
import sys
from contextlib import contextmanager

import bpy  # must come before bmesh/mathutils when run as a module
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

STUD = 0.28
TRI_LIMIT = 20000
TAU = math.tau

PALETTE = {
    "red": "#8B1E14", "cream": "#FFF8EE", "gold": "#F5B841", "green": "#4EE44E", "ink": "#1E1514",
    "wood": "#7A4A26", "wood_l": "#C08A4E", "steel": "#AEB6C0", "velvet": "#B02A1F", "pink": "#F29BB0",
    "mala": "#C3240C", "tomato": "#F06A2A", "bone": "#F0DFAE", "mushroom": "#94703F", "chicken": "#EFC13F",
    "leaf": "#4F8F3A", "brown": "#5A3420", "fur": "#C99763", "tallow": "#FFD98A", "meat": "#D9606A",
}
METALS = {"gold", "steel"}

PARTS = []          # (bmesh, material name)
XFORM = [Matrix.Identity(4)]


@contextmanager
def at(x=0.0, y=0.0, z=0.0, turn=0.0):
    XFORM.append(XFORM[-1] @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z"))
    try:
        yield
    finally:
        XFORM.pop()


def _commit(bm, mat):
    bm.transform(XFORM[-1])
    bm.normal_update()  # fresh face normals first, or recalc can flip parts inside-out
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) != 2 or e.calc_face_angle(0.0) > math.radians(38):
            e.smooth = False
    PARTS.append((bm, mat))


# ---------- primitives ----------
def box(sx, sy, sz, x, y, z, mat, bevel=0.0):
    """Box with its BASE at height z."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(x, y, z + sz / 2), verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, profile=0.5,
                        affect="EDGES", clamp_overlap=True)
    _commit(bm, mat)


def lathe(profile, mat, x=0.0, y=0.0, z=0.0, segs=24, loop=False, square=0):
    """Revolve (radius, height) points. square>0 gives a rounded-square outline."""
    bm = bmesh.new()
    rings = []
    for r, h in profile:
        if r <= 1e-6:
            rings.append([bm.verts.new((x, y, z + h))])
            continue
        ring = []
        for i in range(segs):
            a = TAU * i / segs
            k = 1.0
            if square:
                k = (abs(math.cos(a)) ** square + abs(math.sin(a)) ** square) ** (-1.0 / square)
            ring.append(bm.verts.new((x + r * k * math.cos(a), y + r * k * math.sin(a), z + h)))
        rings.append(ring)
    pairs = list(zip(rings, rings[1:]))
    if loop:
        pairs.append((rings[-1], rings[0]))
    for a, b in pairs:
        if len(a) == 1 and len(b) == 1:
            continue
        for i in range(segs):
            j = (i + 1) % segs
            if len(a) == 1:
                bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    _commit(bm, mat)


def cyl(r, h, x, y, z, mat, segs=20, top=None, square=0):
    top = r if top is None else top
    lathe([(0, 0), (r, 0), (top, h), (0, h)], mat, x, y, z, segs, square=square)


def torus(major, minor, x, y, z, mat, segs=28, sides=8, axis="Z"):
    prof = [(major + minor * math.cos(TAU * i / sides), minor * math.sin(TAU * i / sides)) for i in range(sides)]
    if axis == "Z":
        lathe(prof, mat, x, y, z, segs, loop=True)
        return
    lathe(prof, mat, 0, 0, 0, segs, loop=True)
    bm, _ = PARTS.pop()
    bm.transform(XFORM[-1].inverted())
    rot = Matrix.Rotation(math.pi / 2, 4, "Y" if axis == "X" else "X")
    bm.transform(Matrix.Translation((x, y, z)) @ rot)
    _commit(bm, mat)


def rod(p0, p1, r, mat, segs=10):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=d.length)
    bm.transform(Matrix.Translation((p0 + p1) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
    _commit(bm, mat)


def ball(r, x, y, z, mat, scale=(1, 1, 1), segs=16, rings=10):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    bmesh.ops.translate(bm, vec=(x, y, z), verts=bm.verts)
    _commit(bm, mat)


def prism(points, z0, z1, mat):
    bm = bmesh.new()
    base = bm.faces.new([bm.verts.new((px, py, z0)) for px, py in points])
    top = bmesh.ops.extrude_face_region(bm, geom=[base])["geom"]
    bmesh.ops.translate(bm, vec=(0, 0, z1 - z0), verts=[v for v in top if isinstance(v, bmesh.types.BMVert)])
    _commit(bm, mat)


def tube(points, radii, mat, sides=10):
    pts = [Vector(p) for p in points]
    bm = bmesh.new()
    rings, normal = [], None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if normal is None:
            normal = t.orthogonal().normalized()
        normal = (normal - t * normal.dot(t)).normalized()
        side = t.cross(normal)
        rings.append([bm.verts.new(p + (normal * math.cos(TAU * k / sides) + side * math.sin(TAU * k / sides)) * radii[i])
                      for k in range(sides)])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    _commit(bm, mat)


# ---------- shared pieces ----------
def plate(x, y, z, r=0.45, food="meat"):
    lathe([(0, 0), (r * 0.7, 0), (r, 0.12), (r * 0.85, 0.12), (r * 0.6, 0.06), (0, 0.06)], "cream", x, y, z, 16)
    for dx, dy in ((-0.3, 0), (0.25, 0.2), (0.15, -0.28)):
        ball(r * 0.32, x + dx * r, y + dy * r, z + 0.12, food, scale=(1, 1, 0.6), segs=10, rings=6)


def chair(seat_mat="velvet", high=4.0):
    """Faces +Y (toward the table); sits at the current origin."""
    for dx in (-0.6, 0.6):
        for dy in (-0.6, 0.6):
            box(0.2, 0.2, 1.4, dx, dy, 0, "wood")
    box(1.6, 1.6, 0.2, 0, 0, 1.4, "wood")
    box(1.45, 1.4, 0.3, 0, 0.05, 1.55, seat_mat, 0.1)
    box(1.6, 0.25, high - 1.4, 0, -0.72, 1.4, "wood")
    box(1.2, 0.15, high - 2.4, 0, -0.56, 2.1, seat_mat, 0.06)
    ball(0.16, -0.7, -0.72, high + 0.08, "gold", segs=10, rings=6)
    ball(0.16, 0.7, -0.72, high + 0.08, "gold", segs=10, rings=6)


# ---------- furniture ----------
def Furn_StarterTable():
    box(5, 5, 0.35, 0, 0, 2.45, "wood_l", 0.08)
    for s in (-1, 1):
        box(4.2, 0.2, 0.4, 0, s * 2.1, 2.05, "red")
        box(0.2, 4.2, 0.4, s * 2.1, 0, 2.05, "red")
        for t in (-1, 1):
            box(0.4, 0.4, 2.45, s * 2.1, t * 2.1, 0, "wood")
            box(0.52, 0.52, 0.18, s * 2.1, t * 2.1, 0, "gold")
    cyl(1.15, 0.08, 0, 0, 2.78, "ink")
    torus(1.2, 0.12, 0, 0, 2.86, "gold")


def Furn_DiningStool():
    cyl(0.9, 0.2, 0, 0, 1.35, "wood")
    lathe([(0, 0), (0.82, 0), (0.92, 0.14), (0.8, 0.3), (0, 0.36)], "velvet", z=1.5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            rod((sx * 0.45, sy * 0.45, 1.42), (sx * 0.65, sy * 0.65, 0.08), 0.11, "wood")
            cyl(0.15, 0.12, sx * 0.65, sy * 0.65, 0, "gold", 10)
    torus(0.808, 0.06, 0, 0, 0.6, "gold")


def Furn_RedVelvetBooth():
    box(7, 7, 0.2, 0, 0, 0, "wood")
    for s in (-1, 1):
        box(6.4, 1.8, 1.0, 0, s * 2.5, 0.2, "wood")
        box(6.2, 1.7, 0.5, 0, s * 2.45, 1.2, "velvet", 0.15)
        box(6.4, 0.5, 3.2, 0, s * 3.25, 1.2, "velvet", 0.15)
        box(6.6, 0.65, 0.22, 0, s * 3.25, 4.35, "gold", 0.06)
        for ix in range(-2, 3):
            for h in (2.5, 3.5):
                ball(0.11, ix * 1.2, s * 2.99, h, "gold", segs=10, rings=6)
    cyl(0.9, 0.15, 0, 0, 0.2, "gold")
    cyl(0.35, 2.3, 0, 0, 0.25, "ink")
    box(4.6, 2.4, 0.3, 0, 0, 2.5, "wood_l", 0.1)
    box(4.7, 2.5, 0.08, 0, 0, 2.56, "gold")
    cyl(0.6, 0.08, 0, 0, 2.78, "ink")


def Furn_CashierCounter():
    box(7, 2.2, 3.2, 0, 0, 0, "red", 0.08)
    box(7.1, 2.3, 0.3, 0, 0, 0, "ink")
    box(7.4, 2.6, 0.35, 0, 0, 3.2, "wood_l", 0.08)
    for ix in (-2.3, 2.3):
        box(1.7, 0.1, 2.0, ix, -1.12, 0.7, "gold", 0.03)
        box(1.35, 0.1, 1.65, ix, -1.16, 0.87, "red")
    rod((0, -1.0, 1.7), (0, -1.22, 1.7), 0.75, "gold", 24)
    box(0.45, 0.08, 0.45, 0, -1.24, 1.48, "red")
    box(1.5, 1.2, 0.5, -2.0, 0.1, 3.55, "ink", 0.08)
    box(0.2, 0.2, 0.5, -2.0, -0.1, 4.0, "steel")
    box(1.4, 0.18, 0.9, -2.0, -0.1, 4.4, "ink", 0.04)
    box(1.15, 0.05, 0.65, -2.0, 0.0, 4.53, "green")
    for i, (dx, n) in enumerate(((1.4, 3), (2.45, 2))):
        for k in range(n):
            box(0.9, 0.5, 0.14, dx, 0.2, 3.55 + k * 0.14, "green")
        box(0.2, 0.52, n * 0.14 + 0.02, dx, 0.2, 3.55, "cream")
    lathe([(0, 0), (0.38, 0), (0.3, 0.25), (0, 0.36)], "gold", 0.1, -0.5, 3.55, 16)
    ball(0.09, 0.1, -0.5, 3.94, "ink", segs=8, rings=6)


def Furn_KitchenPassRange():
    box(8, 2.6, 2.8, 0, 0, 0, "steel", 0.06)
    box(8.05, 2.65, 0.3, 0, 0, 0, "ink")
    box(8.2, 2.8, 0.2, 0, 0, 2.8, "steel", 0.04)
    for x in (-2.6, -0.8):
        torus(0.62, 0.09, x, 0, 3.05, "ink")
        lathe([(0, 0), (0.6, 0), (0.66, 0.9), (0.56, 0.9), (0.52, 0.15), (0, 0.15)], "steel", x, 0, 3.0, 20)
        cyl(0.56, 0.12, x, 0, 3.68, "mala" if x < -1 else "bone")
        for s in (-1, 1):
            box(0.3, 0.25, 0.12, x + s * 0.72, 0, 3.65, "ink")
    for x in (-2.7, -0.3, 2.1):
        box(2.0, 0.1, 1.6, x, -1.32, 0.6, "ink", 0.03)
        rod((x - 0.7, -1.43, 1.95), (x + 0.7, -1.43, 1.95), 0.07, "gold")
        for s in (-0.6, 0.6):
            box(0.12, 0.14, 0.12, x + s, -1.4, 1.89, "gold")
    for x in (1.0, 3.8):
        rod((x, 0.7, 2.95), (x, 0.7, 5.25), 0.1, "steel")
    box(3.4, 1.8, 0.15, 2.4, 0.2, 5.2, "steel")
    for x in (1.6, 3.2):
        cyl(0.08, 0.4, x, -0.2, 4.85, "ink", 8)
        lathe([(0, 0), (0.42, 0), (0.15, 0.3), (0, 0.3)], "gold", x, -0.2, 4.62, 16)
        plate(x, -0.2, 3.0, 0.55, "meat" if x < 2 else "leaf")


def Furn_DIYSauceBar():
    box(7, 2.4, 2.8, 0, 0, 0, "wood", 0.06)
    box(7.3, 2.7, 0.25, 0, 0, 2.8, "cream", 0.06)
    for x in (-2.3, 0, 2.3):
        box(1.9, 0.1, 1.9, x, -1.22, 0.45, "red", 0.03)
    sauces = ["mala", "tomato", "leaf", "brown", "chicken", "bone", "brown", "mala", "leaf", "tomato"]
    for i, sauce in enumerate(sauces):
        x, y = -2.6 + (i % 5) * 1.3, -0.55 if i < 5 else 0.55
        lathe([(0, 0), (0.34, 0), (0.48, 0.38), (0.4, 0.38), (0.3, 0.1), (0, 0.1)], "steel", x, y, 3.05, 16)
        cyl(0.4, 0.08, x, y, 3.33, sauce, 16)
    for x in (-3.45, 3.45):
        for y in (-1.15, 1.15):
            rod((x, y, 3.0), (x, y, 5.25), 0.11, "gold")
    box(7.8, 3.1, 0.3, 0, 0, 5.2, "red", 0.08)
    box(7.0, 2.2, 0.3, 0, 0, 5.48, "red", 0.08)
    box(7.2, 0.3, 0.2, 0, 0, 5.76, "gold", 0.05)


def Furn_NailSalonStation():
    box(5, 6, 0.1, 0, 0, 0, "pink", 0.03)
    for s in (-1, 1):
        box(0.2, 1.4, 2.15, s * 1.35, 0, 0.08, "cream")
    box(3.2, 1.7, 0.22, 0, 0, 2.2, "cream", 0.07)
    box(3.3, 1.8, 0.07, 0, 0, 2.26, "gold")
    box(1.0, 0.55, 0.25, 0, -0.45, 2.4, "pink", 0.1)
    for i, m in enumerate(("mala", "pink", "green", "gold")):
        x = -1.35 + i * 0.3
        cyl(0.11, 0.3, x, 0.45, 2.42, m, 10)
        cyl(0.06, 0.2, x, 0.45, 2.7, "ink", 8)
    cyl(0.3, 0.1, 1.2, 0.4, 2.42, "ink", 14)
    tube([(1.2, 0.4, 2.48), (1.2, 0.4, 3.5), (1.0, 0.2, 3.8), (0.6, -0.1, 3.75)], [0.07] * 4, "gold", 8)
    cyl(0.35, 0.35, 0.55, -0.12, 3.45, "cream", 16, top=0.15)
    with at(0, -1.95, 0.08):
        chair("pink", 3.6)
        for s in (-1, 1):
            box(0.25, 1.3, 0.2, s * 0.85, 0, 2.2, "wood", 0.05)
            box(0.18, 0.18, 0.8, s * 0.82, 0.35, 1.45, "wood")
    with at(0, 1.9, 0.08):
        cyl(0.6, 0.15, 0, 0, 0, "ink")
        cyl(0.14, 1.3, 0, 0, 0.1, "steel")
        cyl(0.65, 0.3, 0, 0, 1.35, "velvet")


def Furn_BianLianStage():
    box(12, 8, 1.4, 0, 0, 0, "wood", 0.08)
    box(12.1, 0.15, 1.0, 0, -4.0, 0.2, "red")
    box(12.2, 8.2, 0.18, 0, 0, 1.25, "gold", 0.04)
    box(3.4, 1.1, 0.5, 0, -4.5, 0, "wood_l", 0.04)
    box(3.4, 0.55, 1.0, 0, -4.25, 0, "wood_l", 0.04)
    cyl(1.4, 0.06, 0, -1.0, 1.42, "green", 32)
    box(11.4, 0.4, 6.0, 0, 3.7, 1.4, "red")
    for i in range(14):
        cyl(0.24, 5.9, -5.2 + i * 0.8, 3.52, 1.4, "velvet", 10)
    for s in (-1, 1):
        cyl(0.55, 0.3, s * 5.5, -3.4, 1.4, "gold")
        cyl(0.35, 6.1, s * 5.5, -3.4, 1.4, "red", 16)
        box(0.45, 7.2, 0.45, s * 5.5, 0.2, 7.0, "red")
    box(12.0, 0.6, 0.65, 0, -3.4, 7.35, "red", 0.06)
    box(11.6, 0.55, 0.55, 0, 3.7, 7.3, "gold", 0.06)
    box(13.0, 1.5, 0.3, 0, -3.4, 7.95, "ink", 0.08)
    box(11.6, 0.9, 0.35, 0, -3.4, 8.2, "ink", 0.08)
    box(9.6, 0.3, 0.3, 0, -3.4, 8.5, "gold", 0.06)
    for x in (-4.0, -2.2, 2.2, 4.0):
        rod((x, -3.4, 7.4), (x, -3.4, 6.75), 0.05, "gold", 6)
        ball(0.55, x, -3.4, 6.25, "velvet", scale=(1, 1, 0.9))
        cyl(0.28, 0.16, x, -3.4, 6.68, "gold", 14)
        cyl(0.28, 0.16, x, -3.4, 5.68, "gold", 14)
        cyl(0.08, 0.45, x, -3.4, 5.28, "gold", 8)
    for x, face, mark in ((-2.0, "cream", "mala"), (2.0, "gold", "ink")):
        ball(1.0, x, 3.34, 4.6, face, scale=(0.9, 0.35, 1.15), segs=20, rings=12)
        for s in (-1, 1):
            ball(0.22, x + s * 0.35, 3.03, 4.85, "ink", scale=(1.3, 0.5, 0.7), segs=10, rings=6)
            ball(0.2, x + s * 0.5, 3.07, 4.35, mark, scale=(1, 0.5, 1.6), segs=10, rings=6)
        ball(0.3, x, 3.03, 4.05, "mala", scale=(1.3, 0.4, 0.45), segs=10, rings=6)
        ball(0.18, x, 3.06, 5.4, mark, scale=(1, 0.5, 1.8), segs=10, rings=6)


def Furn_IntakeConveyor():
    for x in (-4.0, 0, 4.0):
        for y in (-1.25, 1.25):
            box(0.3, 0.3, 1.85, x, y, 0, "steel")
            box(0.55, 0.55, 0.12, x, y, 0, "ink")
        box(0.2, 2.5, 0.2, x, 0, 0.8, "steel")
    for y in (-1.25, 1.25):
        box(9, 0.25, 0.55, 0, y, 1.75, "steel", 0.05)
        box(9, 0.27, 0.1, 0, y, 1.95, "gold")
    box(8.8, 2.3, 0.25, 0, 0, 1.85, "ink")
    for x in (-4.45, 4.45):
        rod((x, -1.3, 1.97), (x, 1.3, 1.97), 0.22, "steel", 16)
    for x in (-0.6, 0.8, 2.2):
        prism([(x, -0.6), (x + 0.6, 0), (x, 0.6), (x + 0.15, 0)], 2.08, 2.15, "green")
    box(1.4, 1.4, 1.2, -2.7, 0, 2.1, "wood_l", 0.05)
    for z in (2.2, 3.05):
        box(1.46, 1.46, 0.14, -2.7, 0, z, "wood")
    box(0.3, 0.3, 0.05, -2.7, 0, 3.3, "red")
    for y in (-1.25, 1.25):
        box(0.6, 0.3, 2.2, 3.6, y, 2.25, "red", 0.05)
    box(0.8, 3.1, 0.55, 3.6, 0, 4.4, "red", 0.1)
    box(0.9, 3.2, 0.15, 3.6, 0, 4.92, "gold", 0.04)
    ball(0.22, 3.6, 0, 5.22, "green")


def Furn_PrivateVIPTable():
    cyl(5.0, 0.12, 0, 0, 0, "red", 48)
    torus(4.6, 0.08, 0, 0, 0.14, "gold", 48)
    cyl(1.1, 0.25, 0, 0, 0.1, "gold", 24)
    cyl(0.45, 2.4, 0, 0, 0.2, "gold", 20)
    lathe([(0, 0), (2.55, 0), (2.4, 1.0), (0, 1.0)], "velvet", z=1.6, segs=40)
    cyl(2.45, 0.25, 0, 0, 2.6, "cream", 40)
    torus(2.45, 0.1, 0, 0, 2.73, "gold", 48)
    cyl(0.75, 0.1, 0, 0, 2.83, "ink")
    torus(0.78, 0.08, 0, 0, 2.93, "gold")
    for i in range(4):
        a = TAU * i / 4
        plate(1.65 * math.cos(a + math.pi / 4), 1.65 * math.sin(a + math.pi / 4), 2.83, 0.4,
              "meat" if i % 2 else "leaf")
        with at(3.45 * math.cos(a), 3.45 * math.sin(a), 0.1, a + math.pi / 2):
            chair("velvet", 4.6)


def Furn_LazySusanBanquet():
    cyl(7.3, 0.12, 0, 0, 0, "red", 56)
    torus(7.0, 0.08, 0, 0, 0.14, "gold", 56)
    cyl(2.0, 0.3, 0, 0, 0.1, "wood", 32)
    cyl(0.9, 2.3, 0, 0, 0.3, "wood", 24)
    cyl(4.6, 0.3, 0, 0, 2.5, "velvet", 56)
    torus(4.6, 0.12, 0, 0, 2.65, "gold", 56)
    cyl(0.8, 0.25, 0, 0, 2.78, "ink", 24)
    cyl(2.7, 0.15, 0, 0, 3.0, "cream", 48)
    torus(2.7, 0.07, 0, 0, 3.08, "gold", 48)
    foods = ["meat", "leaf", "tallow", "mushroom", "tomato", "meat", "leaf", "tallow"]
    for i, food in enumerate(foods):
        a = TAU * i / len(foods)
        plate(1.9 * math.cos(a), 1.9 * math.sin(a), 3.13, 0.48, food)
    lathe([(0, 0), (0.75, 0), (0.95, 0.6), (0.82, 0.6), (0.6, 0.15), (0, 0.15)], "gold", z=3.12)
    cyl(0.82, 0.1, 0, 0, 3.55, "mala", 24)
    for i in range(10):
        a = TAU * i / 10
        with at(5.65 * math.cos(a), 5.65 * math.sin(a), 0.1, a + math.pi / 2):
            chair("velvet", 4.0)


def Furn_GoldElevatorCab():
    box(5.2, 5.2, 0.4, 0, 0, 0, "gold", 0.06)
    box(4.2, 4.6, 0.08, 0, -0.2, 0.38, "red")
    for x in (-2.35, 2.35):
        for y in (-2.35, 2.35):
            cyl(0.25, 6.7, x, y, 0.35, "gold", 14)
    box(4.7, 0.12, 6.6, 0, 2.38, 0.4, "cream")
    for s in (-1, 1):
        box(0.12, 4.7, 2.2, s * 2.38, 0, 0.4, "red")
    for i in range(-3, 4):
        box(0.1, 0.1, 6.6, i * 0.6, 2.29, 0.4, "gold")
        for s in (-1, 1):
            box(0.1, 0.1, 4.5, s * 2.38, i * 0.6, 2.55, "gold")
    for z in (2.6, 4.8):
        box(4.7, 0.14, 0.12, 0, 2.29, z, "gold")
        for s in (-1, 1):
            box(0.14, 4.7, 0.12, s * 2.38, 0, z, "gold")
    box(5.3, 5.3, 0.45, 0, 0, 6.95, "red", 0.08)
    box(5.0, 0.2, 0.9, 0, -2.45, 6.2, "red", 0.05)
    prism([(-0.5, -0.25), (0.5, -0.25), (0, 0.3)], -0.04, 0.04, "green")
    arrow, mat = PARTS.pop()
    arrow.transform(Matrix.Translation((0, -2.57, 6.65)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    _commit(arrow, mat)
    lathe([(0, 0), (3.0, 0), (3.0, 0.15), (1.7, 0.55), (0.55, 1.35), (0, 1.35)], "velvet", z=7.35, segs=4, square=0)
    torus(0.42, 0.14, 0, 0, 8.72, "gold", 16)
    ball(0.42, 0, 0, 9.05, "gold")
    rod((0, 0.4, 7.0), (0, 0.4, 6.4), 0.05, "gold", 6)
    ball(0.5, 0, 0.4, 5.95, "tallow", scale=(1, 1, 0.95))


# ---------- hot pots ----------
def _vessel(r, depth, mat, segs=32, square=0):
    cyl(r * 0.7, 0.35, 0, 0, 0, "ink", segs, square=square)
    z = 0.3
    lathe([(0, 0), (r * 0.78, 0), (r * 0.97, depth * 0.45), (r, depth), (r + 0.12, depth + 0.05),
           (r + 0.12, depth + 0.15), (r - 0.14, depth + 0.15), (r - 0.18, depth * 0.5),
           (r * 0.7, 0.18), (0, 0.18)], mat, z=z, segs=segs, square=square)
    for s in (-1, 1):
        torus(0.34, 0.09, s * (r + 0.22), 0, z + depth * 0.8, "gold", 16, axis="Z")
    return z + depth * 0.8  # broth surface height


def _sector(a0, a1, r, inner=0.0, n=16):
    arc = [(r * math.cos(a0 + (a1 - a0) * i / n), r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    if inner <= 0:
        return [(0, 0)] + arc
    back = [(inner * math.cos(a1 - (a1 - a0) * i / n), inner * math.sin(a1 - (a1 - a0) * i / n)) for i in range(n + 1)]
    return arc + back


def _bits(z, spots):
    for x, y, m in spots:
        ball(0.1, x, y, z, m, scale=(1.5, 1, 0.55), segs=8, rings=6)


def Pot_01_Single():
    r = 1.2
    z = _vessel(r, 0.9, "steel")
    cyl(r - 0.13, 0.2, 0, 0, z - 0.2, "bone", 32)
    _bits(z, [(0.4, 0.2, "mala"), (-0.3, 0.45, "leaf"), (-0.45, -0.25, "mala"), (0.2, -0.5, "leaf"), (0, 0.05, "cream")])


def Pot_02_YinYang():
    r = 1.45
    z = _vessel(r, 0.95, "steel")
    R, h, n = r - 0.13, r - 0.13, 16
    lower = [((R / 2) * math.sin(math.pi * i / n), -R / 2 - (R / 2) * math.cos(math.pi * i / n)) for i in range(n + 1)]
    upper = [(-(R / 2) * math.sin(math.pi * i / n), R / 2 - (R / 2) * math.cos(math.pi * i / n)) for i in range(1, n + 1)]
    seam = lower + upper  # (0,-R) -> (0,0) -> (0,R)
    for sign, mat, a0 in ((1, "mala", math.pi / 2), (-1, "tomato", -math.pi / 2)):
        arc = [(R * math.cos(a0 + math.pi * i / 32), R * math.sin(a0 + math.pi * i / 32)) for i in range(1, 32)]
        edge = seam if sign == 1 else list(reversed(seam))
        prism(arc + edge, z - 0.2, z, mat)
    tube([(x, y, z + 0.1) for x, y in seam], [0.08] * len(seam), "gold", 8)
    for x, y in (seam[0], seam[-1]):
        ball(0.14, x, y, z + 0.1, "gold", segs=10, rings=6)
    _bits(z, [(-0.8, 0.1, "leaf"), (-0.55, -0.5, "cream"), (0.8, -0.1, "leaf"), (0.5, 0.55, "cream")])


def Pot_03_QuadGrid():
    r = 1.65
    z = _vessel(r, 1.0, "steel", 40)
    for i, mat in enumerate(("mala", "tomato", "mushroom", "chicken")):
        a0 = TAU * i / 4
        prism(_sector(a0, a0 + TAU / 4, r - 0.13), z - 0.2, z, mat)
        mid = a0 + TAU / 8
        _bits(z, [(0.85 * math.cos(mid), 0.85 * math.sin(mid), "leaf")])
    box((r - 0.1) * 2, 0.14, 0.45, 0, 0, z - 0.2, "gold", 0.04)
    box(0.14, (r - 0.1) * 2, 0.45, 0, 0, z - 0.2, "gold", 0.04)
    ball(0.2, 0, 0, z + 0.3, "gold")


def Pot_04_NineGridButterBear():
    r, sq = 1.75, 8
    z = _vessel(r, 1.0, "steel", 64, sq)
    cell = 1.55 * 2 / 3
    for ix in (-1, 0, 1):
        for iy in (-1, 0, 1):
            box(cell, cell, 0.2, ix * cell, iy * cell, z - 0.2, "mala")
            if ix or iy:
                _bits(z, [(ix * cell + 0.15, iy * cell + 0.1, "tomato"), (ix * cell - 0.22, iy * cell - 0.18, "leaf")])
    for s in (-0.5, 0.5):
        box((r - 0.1) * 2, 0.11, 0.42, 0, s * cell, z - 0.2, "gold", 0.03)
        box(0.11, (r - 0.1) * 2, 0.42, s * cell, 0, z - 0.2, "gold", 0.03)
    for s in (-1, 1):
        for t in (-1, 1):
            box(0.22, 0.22, 0.2, s * 1.62, t * 1.62, z - 0.15, "gold", 0.05)
            rod((s * 1.62, t * 1.62, z - 0.05), (s * 1.45, t * 1.45, z - 0.05), 0.08, "gold", 8)
    ball(0.38, 0, 0, z + 0.12, "tallow", scale=(1, 0.95, 0.9))
    ball(0.3, 0, -0.03, z + 0.6, "tallow")
    for s in (-1, 1):
        ball(0.12, s * 0.22, 0, z + 0.85, "tallow", segs=10, rings=6)
        ball(0.14, s * 0.3, -0.18, z + 0.18, "tallow", segs=10, rings=6)
        ball(0.04, s * 0.1, -0.31, z + 0.66, "ink", segs=8, rings=6)
    ball(0.13, 0, -0.27, z + 0.53, "cream", segs=10, rings=6)
    ball(0.045, 0, -0.39, z + 0.56, "ink", segs=8, rings=6)


def Pot_05_RoyalDragonBanquet():
    r = 2.3
    z = _vessel(r, 1.15, "gold", 48)
    for i, mat in enumerate(("mala", "bone", "tomato", "mushroom")):
        a0 = TAU * i / 4
        prism(_sector(a0, a0 + TAU / 4, r - 0.13, 0.5), z - 0.2, z, mat)
        for k in (-0.35, 0.35):
            mid = a0 + TAU / 8 + k
            _bits(z, [(1.55 * math.cos(mid), 1.55 * math.sin(mid), "leaf")])
        with at(turn=a0):
            box(r - 0.6, 0.12, 0.4, (r + 0.4) / 2, 0, z - 0.2, "gold", 0.03)
    lathe([(0, 0), (0.62, 0), (0.45, 1.5), (0.6, 1.62), (0.6, 1.75), (0, 1.75)], "gold", z=z - 0.45)
    lathe([(0, 0), (0.42, 0), (0.3, 0.3), (0, 0.42)], "velvet", z=z + 1.28)
    n = 48
    path, radii = [], []
    for i in range(n + 1):
        t = i / n
        a = -math.pi / 2 + TAU * 1.75 * t - TAU * 1.75
        rad = 0.68 + 0.08 * t
        path.append((rad * math.cos(a), rad * math.sin(a), z + 0.05 + 1.35 * t))
        radii.append(0.07 + 0.15 * min(1.0, t * 1.6))
    tube(path, radii, "green")
    for i in range(6, n, 4):
        x, y, h = path[i]
        ball(radii[i] * 0.55, x, y, h + radii[i] * 0.85, "gold", scale=(0.7, 0.7, 1.4), segs=8, rings=6)
    hx, hy, hz = path[-1]
    ball(0.36, hx, hy - 0.05, hz + 0.12, "green", scale=(1, 1.15, 0.9))
    ball(0.24, hx, hy - 0.4, hz + 0.05, "green", scale=(1, 1.2, 0.75))
    for s in (-1, 1):
        ball(0.09, hx + s * 0.18, hy - 0.34, hz + 0.3, "cream", segs=10, rings=6)
        ball(0.045, hx + s * 0.19, hy - 0.42, hz + 0.31, "ink", segs=8, rings=6)
        rod((hx + s * 0.17, hy + 0.02, hz + 0.34), (hx + s * 0.38, hy + 0.3, hz + 0.78), 0.06, "gold", 8)
        tube([(hx + s * 0.12, hy - 0.6, hz), (hx + s * 0.45, hy - 0.68, hz + 0.05),
              (hx + s * 0.65, hy - 0.5, hz + 0.3)], [0.04, 0.03, 0.02], "gold", 6)


# ---------- props ----------
def _crate(core, frame):
    box(2.1, 2.1, 2.1, 0, 0, 0.1, core)
    for a in (-1, 1):
        for b in (-1, 1):
            box(0.31, 0.31, 2.34, a * 1.01, b * 1.01, 0, frame, 0.03)  # posts sit proud: no z-fighting
        for z in (0, 2.02):
            box(2.02, 0.27, 0.28, 0, a * 1.01, z, frame, 0.03)
            box(0.27, 2.02, 0.28, a * 1.01, 0, z, frame, 0.03)


def Prop_SupplyCrate_Std():
    _crate("wood_l", "wood")
    for s in (-1, 1):
        rod((-0.9, s * 1.05, 0.25), (0.9, s * 1.05, 2.05), 0.09, "wood", 8)
        rod((s * 1.05, -0.9, 0.25), (s * 1.05, 0.9, 2.05), 0.09, "wood", 8)
    rod((0, -1.0, 1.15), (0, -1.17, 1.15), 0.45, "red", 20)
    box(0.3, 0.05, 0.3, 0, -1.18, 1.0, "cream")
    for x in (-0.55, 0, 0.55):
        box(0.45, 1.9, 0.08, x, 0, 2.18, "wood_l", 0.02)


def Prop_SupplyCrate_Gold2x():
    _crate("gold", "ink")
    y = -1.09
    for x, z, w, h in ((-0.4, 1.6, 0.7, 0.18), (-0.14, 1.15, 0.18, 0.62), (-0.4, 1.07, 0.7, 0.18),
                       (-0.66, 0.6, 0.18, 0.62), (-0.4, 0.52, 0.7, 0.18)):
        box(w, 0.14 if w > h else 0.12, h, x, y, z, "red")  # unequal depth avoids z-fighting
    for s in (-1, 1):
        rod((0.2, y, 0.82 - s * 0.3 + 0.0), (0.75, y, 0.82 + s * 0.3), 0.09, "red", 8)
    box(0.4, 2.2, 0.08, 0, 0, 2.18, "green")
    box(2.2, 0.4, 0.09, 0, 0, 2.18, "green")
    for s in (-1, 1):
        torus(0.26, 0.08, s * 0.25, 0, 2.33, "green", 16)
    ball(0.17, 0, 0, 2.33, "green")


def Prop_DeliveryRobot():
    for x, y in ((-0.85, 0.2), (0.85, 0.2), (0, -0.8)):
        rod((x - 0.14, y, 0.32), (x + 0.14, y, 0.32), 0.32, "ink", 16)
    lathe([(0, 0), (1.05, 0), (1.2, 0.35), (1.1, 0.8), (0.8, 1.0), (0, 1.0)], "cream", z=0.35)
    torus(1.18, 0.07, 0, 0, 0.72, "green", 32)
    box(1.3, 0.35, 3.2, 0, 0.65, 1.2, "red", 0.1)
    for i, z in enumerate((1.7, 2.7, 3.6)):
        cyl(0.95, 0.13, 0, -0.05, z, "steel", 28)
        torus(0.95, 0.06, 0, -0.05, z + 0.1, "gold", 28)
        plate(-0.35, -0.3, z + 0.12, 0.4, ("meat", "leaf", "tallow")[i])
        plate(0.4, -0.1, z + 0.12, 0.36, ("leaf", "mushroom", "meat")[i])
    box(1.9, 1.3, 1.3, 0, 0.35, 4.3, "cream", 0.35)
    box(1.45, 0.14, 0.85, 0, -0.32, 4.52, "ink", 0.05)
    for s in (-1, 1):
        ball(0.17, s * 0.34, -0.4, 4.98, "green", scale=(1, 0.4, 1.2), segs=10, rings=8)
        cyl(0.3, 0.55, s * 0.6, 0.35, 5.52, "red", 4, top=0.02)
    rod((-0.2, -0.39, 4.7), (0.2, -0.39, 4.7), 0.045, "green", 6)


def Prop_RollingCart():
    for x in (-1.4, 1.4):
        for y in (-0.8, 0.8):
            rod((x - 0.1, y, 0.3), (x + 0.1, y, 0.3), 0.3, "ink", 16)
            box(0.3, 0.2, 0.35, x, y, 0.4, "steel")
            rod((x, y, 0.65), (x, y, 3.45), 0.09, "gold")
    for z in (0.85, 2.05, 3.25):
        box(3.1, 1.9, 0.14, 0, 0, z, "wood_l", 0.04)
        box(3.2, 0.12, 0.2, 0, -0.93, z, "gold")
        box(3.2, 0.12, 0.2, 0, 0.93, z, "gold")
    for y in (-0.8, 0.8):
        rod((1.4, y, 3.35), (1.95, y, 3.7), 0.09, "gold")
    rod((1.95, -0.9, 3.7), (1.95, 0.9, 3.7), 0.12, "red")
    plate(-0.8, -0.2, 3.39, 0.6, "meat")
    plate(0.5, 0.25, 3.39, 0.55, "leaf")
    plate(-0.6, 0, 2.19, 0.6, "tallow")
    plate(0.7, -0.1, 2.19, 0.6, "mushroom")
    lathe([(0, 0), (0.45, 0), (0.6, 0.4), (0.3, 0.85), (0, 0.85)], "steel", -0.5, 0, 0.99, 20)
    ball(0.13, -0.5, 0, 1.92, "ink", segs=10, rings=6)
    rod((-0.1, 0, 1.3), (0.35, 0, 1.8), 0.1, "steel")


def Prop_CompanionBearPlushie():
    ball(1.0, 0, 0, 1.2, "fur", scale=(1.05, 0.95, 1.2), segs=20, rings=14)
    ball(0.68, 0, -0.45, 1.1, "cream", scale=(1, 0.85, 1.15))
    ball(0.9, 0, -0.05, 2.85, "fur", segs=20, rings=14)
    ball(0.4, 0, -0.78, 2.65, "cream", scale=(1.1, 0.8, 0.8))
    ball(0.13, 0, -1.09, 2.77, "ink", scale=(1.3, 0.8, 0.9), segs=10, rings=8)
    for s in (-1, 1):
        ball(0.36, s * 0.65, 0, 3.55, "fur", scale=(1, 0.65, 1))
        ball(0.2, s * 0.65, -0.19, 3.55, "pink", scale=(1, 0.55, 1), segs=10, rings=8)
        ball(0.11, s * 0.32, -0.82, 3.02, "ink", segs=10, rings=8)
        ball(0.42, s * 1.05, -0.2, 1.55, "fur", scale=(0.85, 0.9, 1.7))
        ball(0.45, s * 0.72, -0.8, 0.45, "fur", scale=(1, 1.45, 1))
        ball(0.28, s * 0.72, -1.4, 0.48, "pink", scale=(1, 0.35, 1), segs=12, rings=8)
        ball(0.3, s * 0.33, -0.82, 2.05, "velvet", scale=(1.3, 0.55, 0.9))
    ball(0.17, 0, -0.95, 2.05, "gold")


def Prop_BirthdayCake():
    lathe([(0, 0), (1.0, 0), (0.35, 0.25), (0.3, 0.6), (1.9, 0.75), (1.95, 0.9), (0, 0.9)], "gold", segs=36)
    z = 0.88
    for r, h, mat, trim in ((1.6, 0.85, "cream", "velvet"), (1.15, 0.75, "pink", "cream"), (0.7, 0.65, "cream", "velvet")):
        cyl(r, h, 0, 0, z, mat, 36)
        torus(r, 0.1, 0, 0, z + h - 0.03, trim, 36)
        torus(r, 0.07, 0, 0, z + 0.07, "gold", 36)
        z += h - 0.02
    for i in range(8):
        a = TAU * i / 8
        ball(0.17, 1.35 * math.cos(a), 1.35 * math.sin(a), 1.83, "mala", scale=(1, 1, 1.2), segs=10, rings=8)
    for i in range(5):
        a = TAU * i / 5
        x, y = 0.4 * math.cos(a), 0.4 * math.sin(a)
        cyl(0.07, 0.6, x, y, z - 0.03, "green" if i % 2 else "velvet", 8)
        rod((x, y, z + 0.52), (x, y, z + 0.68), 0.015, "ink", 5)
        ball(0.09, x, y, z + 0.76, "tomato", scale=(1, 1, 1.7), segs=8, rings=8)


def Prop_CondimentSet():
    box(4.0, 2.4, 0.18, 0, 0, 0, "wood", 0.05)
    for y in (-1.15, 1.15):
        box(4.0, 0.14, 0.35, 0, y, 0, "gold", 0.03)
    for x, mat in ((-1.45, "ink"), (-0.65, "brown")):
        lathe([(0, 0), (0.33, 0), (0.33, 0.9), (0.12, 1.2), (0.12, 1.45), (0, 1.45)], mat, x, 0.5, 0.16, 16)
        cyl(0.16, 0.18, x, 0.5, 1.58, "velvet", 12)
        cyl(0.34, 0.4, x, 0.5, 0.45, "cream", 16)
    cyl(0.45, 0.75, 0.3, 0.5, 0.16, "mala", 20)
    cyl(0.49, 0.18, 0.3, 0.5, 0.88, "gold", 20)
    ball(0.11, 0.3, 0.5, 1.1, "ink", segs=8, rings=6)
    for x, mat in ((-1.2, "cream"), (-0.15, "leaf"), (0.9, "tallow")):
        lathe([(0, 0), (0.3, 0), (0.45, 0.3), (0.37, 0.3), (0.26, 0.08), (0, 0.08)], "cream", x, -0.5, 0.16, 18)
        cyl(0.35, 0.1, x, -0.5, 0.32, "steel" if mat == "cream" else mat, 16)
        for dx, dy in ((-0.12, 0), (0.12, 0.08), (0, -0.13)):
            ball(0.1, x + dx, -0.5 + dy, 0.43, mat, segs=8, rings=6)
    cyl(0.38, 0.8, 1.4, 0.5, 0.16, "velvet", 16)
    for i in range(5):
        a = TAU * i / 5
        rod((1.4 + 0.1 * math.cos(a), 0.5 + 0.1 * math.sin(a), 0.7),
            (1.4 + 0.27 * math.cos(a), 0.5 + 0.27 * math.sin(a), 2.0), 0.05, "wood_l", 6)


ASSETS = [
    Furn_StarterTable, Furn_DiningStool, Furn_RedVelvetBooth, Furn_CashierCounter, Furn_KitchenPassRange,
    Furn_DIYSauceBar, Furn_NailSalonStation, Furn_BianLianStage, Furn_IntakeConveyor, Furn_PrivateVIPTable,
    Furn_LazySusanBanquet, Furn_GoldElevatorCab, Pot_01_Single, Pot_02_YinYang, Pot_03_QuadGrid,
    Pot_04_NineGridButterBear, Pot_05_RoyalDragonBanquet, Prop_SupplyCrate_Std, Prop_SupplyCrate_Gold2x,
    Prop_DeliveryRobot, Prop_RollingCart, Prop_CompanionBearPlushie, Prop_BirthdayCake, Prop_CondimentSet,
]


# ---------- assembly, checks, export ----------
def material(name):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    hexv = PALETTE[name].lstrip("#")
    lin = [(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
           for c in (int(hexv[i:i + 2], 16) / 255 for i in (0, 2, 4))]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*lin, 1)
    bsdf.inputs["Metallic"].default_value = 0.6 if name in METALS else 0.0
    bsdf.inputs["Roughness"].default_value = 0.35 if name in METALS else 0.6
    if name == "green":
        bsdf.inputs["Emission Color"].default_value = (*lin, 1)
        bsdf.inputs["Emission Strength"].default_value = 0.25
    return mat


def connected_groups(bms):
    """Union parts whose surfaces intersect or touch. More than one group = a floating part."""
    trees = [BVHTree.FromBMesh(b) for b in bms]
    boxes = [([min(v.co[i] for v in b.verts) for i in range(3)], [max(v.co[i] for v in b.verts) for i in range(3)])
             for b in bms]
    parent = list(range(len(bms)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    eps = 0.02
    for i in range(len(bms)):
        for j in range(i + 1, len(bms)):
            if find(i) == find(j):
                continue
            if any(boxes[i][0][k] > boxes[j][1][k] + eps or boxes[j][0][k] > boxes[i][1][k] + eps for k in range(3)):
                continue
            touching = bool(trees[i].overlap(trees[j]))
            for a, b in ((i, j), (j, i)):
                if not touching:
                    touching = any((hit := trees[b].find_nearest(v.co))[0] is not None and hit[3] <= eps
                                   for v in bms[a].verts)
            if touching:
                parent[find(i)] = find(j)
    groups = {}
    for i in range(len(bms)):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values())


def build(fn):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PARTS.clear()
    fn()
    name = fn.__name__
    bad_volume = sum(1 for bm, _ in PARTS if bm.calc_volume(signed=True) <= 0)
    open_edges = sum(1 for bm, _ in PARTS for e in bm.edges if len(e.link_faces) != 2)
    groups = connected_groups([bm for bm, _ in PARTS])
    loose = []
    if len(groups) > 1:
        groups.sort(key=len, reverse=True)
        for g in groups[1:]:
            bm, m = PARTS[g[0]]
            loose.append((m, len(g), [round(sum(v.co[i] for v in bm.verts) / len(bm.verts), 2) for i in range(3)]))

    total = bmesh.new()
    mats = []
    for bm, mat_name in PARTS:
        if mat_name not in mats:
            mats.append(mat_name)
        for f in bm.faces:
            f.material_index = mats.index(mat_name)
        tmp = bpy.data.meshes.new("tmp")
        bm.to_mesh(tmp)
        total.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
        bm.free()

    lo = [min(v.co[i] for v in total.verts) for i in range(3)]
    hi = [max(v.co[i] for v in total.verts) for i in range(3)]
    total.transform(Matrix.Scale(STUD, 4) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))
    mesh = bpy.data.meshes.new(name)
    total.to_mesh(mesh)
    total.free()
    for m in mats:
        mesh.materials.append(material(m))
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.calc_loop_triangles()
    stats = {
        "tris": len(mesh.loop_triangles), "size_studs": [round(hi[i] - lo[i], 2) for i in range(3)],
        "floating_groups": len(groups) - 1, "loose": loose, "inverted_parts": bad_volume, "open_edges": open_edges,
    }
    return obj, stats


def main(out):
    os.makedirs(out, exist_ok=True)
    report = {}
    for fn in ASSETS:
        obj, stats = build(fn)
        assert stats["tris"] < TRI_LIMIT, (fn.__name__, stats["tris"])
        obj.select_set(True)
        bpy.ops.export_scene.gltf(filepath=os.path.join(out, fn.__name__ + ".glb"), export_format="GLB",
                                  use_selection=True, export_yup=True, export_apply=True)
        report[fn.__name__] = stats
    with open(os.path.join(out, "mesh_audit.json"), "w") as fh:
        json.dump(report, fh, indent=1)
    return report


if __name__ == "__main__":
    for key, s in main(sys.argv[1]).items():
        print(f"{key:30s} tris={s['tris']:6d} floating={s['floating_groups']} inverted={s['inverted_parts']} "
              f"open={s['open_edges']} {s['size_studs']}")
        for item in s["loose"]:
            print("    loose:", item)
