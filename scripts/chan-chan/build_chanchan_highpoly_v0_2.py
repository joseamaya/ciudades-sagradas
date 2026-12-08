"""Genera el preview v0.2 de Nik An (Chan Chan) como escena Blender.

Uso:
  blender --background --python scripts/chan-chan/build_chanchan_highpoly_v0_2.py

Cambios respecto a la v0.1 (scripts/chan-chan/build_chanchan_highpoly.py):
- Doble muralla perimetral a nivel del suelo (la v0.1 la dejaba flotando a
  120-140 m), con talud, coronamiento erosionado y un único acceso norte.
- Frisos en relieve con atlas procedural propio: red con peces, peces, aves
  marinas y olas, sin color (estado actual del barro).
- Altarcillo fuera del corredor, más depósitos, conjuntos vecinos erosionados
  como contexto esquemático y litoral al suroeste.

La planta sigue siendo una lectura de conjunto; no se copian planos ni
imágenes oficiales.
"""

import json
import math
import os
import random
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts", "aypate"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "huacas-de-moche"))
import build_aypate_blockout as base  # noqa: E402
import build_moche_highpoly as moche  # noqa: E402

OUT_BLEND = os.path.join(ROOT, "blender", "chan-chan", "chanchan_highpoly_v0.2.blend")
HERO = os.path.join(ROOT, "public", "cities", "chan-chan", "hero.jpg")
PREVIEW = os.environ.get("CHANCHAN_PREVIEW", "/tmp/chanchan_highpoly_v0.2.jpg")
SEED = 4217
TERRAIN_SIZE = 1600
TERRAIN_N = 180
REG_NET, REG_FISH, REG_BIRD, REG_WAVE = range(4)
INNER = (-92.0, 92.0, -140.0, 140.0)  # x0, x1, y0, y1 de la muralla interior
OUTER = (-100.0, 100.0, -148.0, 148.0)
rng = random.Random(SEED)


def scene_collections(scene):
    for name in ("City", "Terrain", "Props", "Reference"):
        col = bpy.data.collections.new(f"COL-ChanChan_{name}")
        scene.collection.children.link(col)
    base.bucket = lambda name: bpy.data.collections[f"COL-ChanChan_{name}"]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def terrain_height(x, y):
    z = -1.2
    z += 0.55 * math.sin(x * 0.018) * math.cos(y * 0.015)
    z += 0.25 * math.sin((x + y) * 0.035)
    d = math.hypot(x, y)
    if d > 260:
        z += 0.9 * math.sin(x * 0.011 + 1.3) * math.cos(y * 0.009) * smooth((d - 260) / 200)
    # Litoral al suroeste (esquemático): la llanura baja hacia el mar.
    coast = (-x - y) / math.sqrt(2) - 560
    z -= 6.0 * smooth(coast / 120)
    return z


def terrain(mats):
    n = TERRAIN_N
    size = TERRAIN_SIZE
    verts = []
    faces = []
    for j in range(n + 1):
        for i in range(n + 1):
            x = -size / 2 + size * i / n
            y = -size / 2 + size * j / n
            verts.append((x, y, terrain_height(x, y)))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            faces.append((a, a + 1, a + n + 2, a + n + 1))
    mesh = bpy.data.meshes.new("MESH-ChanChan_Terrain")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("GEO-ChanChan_Terrain", mesh)
    base.bucket("Terrain").objects.link(obj)
    obj.data.materials.append(mats["sand"])
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv = ((co.x + size / 2) / 22.0, (co.y + size / 2) / 22.0)
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj["layer"] = "terrain"
    return obj


def make_materials():
    adobe = base.texture_set("Adobe", SEED, (0.43, 0.27, 0.17), (0.68, 0.48, 0.30), "stone", 2048)
    adobe_dark = base.texture_set("AdobeDark", SEED + 7, (0.38, 0.24, 0.15), (0.58, 0.40, 0.25), "stone", 1024)
    sand = base.texture_set("Sand", SEED + 20, (0.50, 0.39, 0.25), (0.72, 0.58, 0.39), "stone", 2048)
    stone = base.texture_set("Stone", SEED + 40, (0.30, 0.27, 0.22), (0.52, 0.47, 0.39), "stone", 2048)
    water = base.material("MAT-ChanChan_Water", color=(0.08, 0.13, 0.11, 1.0), roughness_value=0.35)
    wood = base.material("MAT-ChanChan_Wood", color=(0.16, 0.10, 0.055, 1.0), roughness_value=0.9)
    leaf = base.material("MAT-ChanChan_Leaf", color=(0.11, 0.20, 0.07, 1.0), roughness_value=0.92)
    leaf_dark = base.material("MAT-ChanChan_LeafDark", color=(0.055, 0.12, 0.04, 1.0), roughness_value=0.94)
    fr_d, fr_n = frieze_atlas()
    return {
        "frieze": base.material("MAT-ChanChan_Frieze", fr_d, None, fr_n, roughness_value=0.92),
        "sea": base.material("MAT-ChanChan_Sea", color=(0.10, 0.25, 0.30, 1.0), roughness_value=0.18),
        "clay": base.material("MAT-ChanChan_Clay", color=(0.42, 0.26, 0.16, 1.0), roughness_value=0.8),
        "adobe": base.material("MAT-ChanChan_Adobe", *adobe),
        "adobe_dark": base.material("MAT-ChanChan_AdobeDark", *adobe_dark),
        "sand": base.material("MAT-ChanChan_Sand", *sand),
        "stone": base.material("MAT-ChanChan_Stone", *stone),
        "water": water,
        "wood": wood,
        "leaf": leaf,
        "leaf_dark": leaf_dark,
    }


def fr(name, x0, x1, y, z0, z1, register, mats, facing, axis="x", skip=()):
    """Friso a lo largo de una cara, saltando vanos (centro, ancho)."""
    cuts = [x0]
    for c, w in sorted(skip):
        cuts += [c - w / 2 - 0.3, c + w / 2 + 0.3]
    cuts.append(x1)
    for i in range(0, len(cuts), 2):
        a, b = cuts[i], cuts[i + 1]
        if b - a > 1.0:
            moche.frieze(f"{name}_{i // 2}", a, b, y, z0, z1, register, mats["frieze"], facing, axis)


def mesh_obj(name, verts, faces, mat, layer="city"):
    mesh = bpy.data.meshes.new(f"MESH-{name}")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    base.bucket(layer.title()).objects.link(obj)
    obj.data.materials.append(mat)
    obj["layer"] = layer
    obj["lod1_exclude"] = False
    base.uv_cube(obj, 3.0)
    base.bevel(obj, 0.03)
    return obj


def frieze_atlas(size=2048):
    """Relieves de barro sin pintar: red con peces, peces, aves marinas y olas.

    Motivos documentados en Nik An; el dibujo es propio y esquemático.
    """
    w, h = size, size // 4
    u = (np.arange(w, dtype=np.float32) + 0.5) / w * 4.0
    v = (np.arange(h, dtype=np.float32) + 0.5) / h
    X, Y = np.meshgrid(u, v)
    cx = X - np.floor(X)
    cy = Y
    regs = []

    def fish(px, py, scale, flip=False):
        fx = (px - 0.5) / scale
        fx = -fx if flip else fx
        fy = (py - 0.5) / scale
        body = (fx / 0.30) ** 2 + (fy / 0.14) ** 2 < 1.0
        tail = (fx > 0.24) & (fx < 0.42) & (np.abs(fy) < (fx - 0.24) * 0.9)
        eye = ((fx + 0.17) ** 2 + (fy - 0.03) ** 2) < 0.025 ** 2
        return (body | tail) & ~eye

    # 0: red de pesca en diagonal con un pez en cada rombo.
    a = np.abs(((cx + cy) * 2.0) % 1.0 - 0.5)
    b = np.abs(((cx - cy) * 2.0) % 1.0 - 0.5)
    net = (a > 0.43) | (b > 0.43)
    gx = ((cx + cy) * 2.0) % 1.0
    gy = ((cx - cy) * 2.0) % 1.0
    small = fish((gx + gy) / 2 + 0.0, (gx - gy) / 2 + 0.5, 0.42)
    regs.append(net * 1.0 + (small & ~net) * 0.8)
    # 1: hilera de peces alternados.
    regs.append(np.maximum(fish(cx, cy, 0.95) * 1.0, ((cy < 0.1) | (cy > 0.9)) * 0.9))
    # 2: aves marinas de pico largo (silueta propia).
    bx, by = cx - 0.5, cy - 0.45
    body = (bx / 0.26) ** 2 + (by / 0.15) ** 2 < 1.0
    neck = (np.abs(bx + 0.22 - (by - 0.05) * 0.2) < 0.045) & (by > 0.0) & (by < 0.32)
    head = ((bx + 0.26) ** 2 + (by - 0.34) ** 2) < 0.07 ** 2
    beak = (by > 0.27) & (by < 0.34) & (bx < -0.26) & (bx > -0.46) & (np.abs(by - 0.33 + (bx + 0.26) * 0.25) < 0.035)
    wing = (bx > -0.05) & (bx < 0.3) & (by > 0.02) & (by < 0.14) & ((by - 0.02) < (0.3 - bx) * 0.5)
    legs = (np.abs(np.abs(bx) - 0.07) < 0.02) & (by < -0.13) & (by > -0.33)
    regs.append(np.maximum((body | neck | head | beak | legs) * 1.0 - wing * 0.35, ((cy < 0.08) | (cy > 0.92)) * 0.9))
    # 3: ola escalonada con voluta.
    crest = 0.42 + 0.26 * np.floor(np.clip(np.sin(cx * math.tau) * 0.5 + 0.5, 0, 0.999) * 4) / 4
    curl = np.abs(np.hypot(cx - 0.78, cy - 0.62) - 0.12) < 0.045
    regs.append(np.maximum((cy < crest) * 0.9, curl * 1.0))

    hgt = np.concatenate(regs, axis=0).astype(np.float32)
    grain = base.fbm(size, 40, SEED + 71, 3).T
    wear = base.fbm(size, 7, SEED + 72, 4).T
    lost = np.clip((wear - 0.6) * 3.5, 0, 0.85)
    hgt = 0.25 + 0.75 * hgt * (1 - lost) + 0.12 * grain
    clay_lo = np.array((0.38, 0.27, 0.18), np.float32)
    clay_hi = np.array((0.60, 0.46, 0.32), np.float32)
    t = np.clip(hgt, 0, 1)[:, :, None]
    rgb = clay_lo * (1 - t) + clay_hi * t
    rgb *= (0.86 + 0.24 * grain)[:, :, None]
    diffuse = base.image("IMG-ChanChan_Frieze_diffuse", rgb)
    gy2, gx2 = np.gradient(hgt)
    nx, ny, nz = -gx2 * 9.0, -gy2 * 9.0, np.ones_like(hgt)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    normal = np.stack([(nx / length) * 0.5 + 0.5, (ny / length) * 0.5 + 0.5, (nz / length) * 0.5 + 0.5], axis=-1)
    return diffuse, base.image("IMG-ChanChan_Frieze_normal", normal, True)


def eroded_wall(name, p0, p1, height, bt, tt, z0, mat, gaps=(), step=2.0, talus=2.6, seed=0):
    """Muralla con talud de derrumbe al pie y coronamiento erosionado."""
    (x0, y0), (x1, y1) = p0, p1
    length = math.hypot(x1 - x0, y1 - y0)
    dx, dy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = -dy, dx
    cuts = [0.0]
    for c, wdt in sorted(gaps):
        cuts += [c - wdt / 2, c + wdt / 2]
    cuts.append(length)
    runs = [(cuts[i], cuts[i + 1]) for i in range(0, len(cuts), 2)]
    objs = []
    for r, (t0, t1) in enumerate(runs):
        n = max(1, int((t1 - t0) / step))
        verts, faces = [], []
        prof = None
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            px, py = x0 + dx * t, y0 + dy * t
            e = moche.noise(px * 1.7 + seed, py * 1.7, 0.05)
            edge = min(t - t0, t1 - t) if gaps else 99
            top = z0 + height * (0.86 + 0.1 * e) - (0.0 if edge > 3 else 0.8)
            tl = z0 + 1.2 + 0.7 * moche.noise(px, py + seed, 0.11) + 0.5
            prof = [(-(bt / 2 + talus), z0 - 0.4), (-bt / 2, tl), (-tt / 2, top), (tt / 2, top - 0.15 * e), (bt / 2, tl), (bt / 2 + talus, z0 - 0.4)]
            for o, z in prof:
                verts.append((px + nx * o, py + ny * o, z))
        m = len(prof)
        for i in range(n):
            for k in range(m - 1):
                a = i * m + k
                faces.append((a, a + 1, a + m + 1, a + m))
        faces.append(tuple(range(m - 1, -1, -1)))
        faces.append(tuple(n * m + k for k in range(m)))
        obj = moche.mesh_obj(f"{name}_{r}", verts, faces, mat, "city", 0.0, 3.0)
        objs.append(obj)
    return objs


def neighbours(mats):
    """Conjuntos vecinos como lomas de adobe erosionado (esquemático, no topográfico)."""
    rects = ((-420, -130, 230, 170), (310, -60, 190, 260), (-60, 380, 260, 150), (250, 330, 160, 130), (-330, 260, 150, 120))

    def height(x, y):
        best = -99.0
        for k, (cx, cy, w, d) in enumerate(rects):
            dist = moche.rect_depth(x, y, cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2)
            ring = max(0.0, 1.0 - abs(dist - 3.0) / 3.5)
            inner = 0.0
            if dist > 6:
                lane = (x - cx + 7 * k) % 26.0
                inner = 0.6 * max(0.0, 1.0 - abs(lane - 13.0) / 1.6)
            z = terrain_height(x, y) - 0.6 + ring * (3.6 + 1.6 * moche.noise(x, y, 0.07)) + inner
            if dist > -6:
                best = max(best, z)
        return best

    for k, (cx, cy, w, d) in enumerate(rects):
        moche.heightfield(f"GEO-ChanChan_Neighbour_{k}", cx - w / 2 - 8, cx + w / 2 + 8, cy - d / 2 - 8, cy + d / 2 + 8, 3.0,
                          height, mats["adobe_dark"], "terrain", -50.0)


def tapered_wall(name, cx, cy, length, height, base_t, top_t, axis, z0, mat, layer="city"):
    half = length / 2.0
    b2 = base_t / 2.0
    t2 = top_t / 2.0
    if axis == "x":
        verts = [
            (cx - half, cy - b2, z0), (cx + half, cy - b2, z0),
            (cx + half, cy + b2, z0), (cx - half, cy + b2, z0),
            (cx - half, cy - t2, z0 + height), (cx + half, cy - t2, z0 + height),
            (cx + half, cy + t2, z0 + height), (cx - half, cy + t2, z0 + height),
        ]
    else:
        verts = [
            (cx - b2, cy - half, z0), (cx + b2, cy - half, z0),
            (cx + b2, cy + half, z0), (cx - b2, cy + half, z0),
            (cx - t2, cy - half, z0 + height), (cx + t2, cy - half, z0 + height),
            (cx + t2, cy + half, z0 + height), (cx - t2, cy + half, z0 + height),
        ]
    faces = [
        (0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
        (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
    ]
    return mesh_obj(name, verts, faces, mat, layer)


def box_face(verts, faces, mats, center, size, material_index):
    x, y, z = center
    sx, sy, sz = (v / 2 for v in size)
    n = len(verts)
    verts.extend([
        (x - sx, y - sy, z - sz), (x + sx, y - sy, z - sz),
        (x + sx, y + sy, z - sz), (x - sx, y + sy, z - sz),
        (x - sx, y - sy, z + sz), (x + sx, y - sy, z + sz),
        (x + sx, y + sy, z + sz), (x - sx, y + sy, z + sz),
    ])
    faces.extend([
        (n, n + 1, n + 5, n + 4), (n + 1, n + 2, n + 6, n + 5),
        (n + 2, n + 3, n + 7, n + 6), (n + 3, n, n + 4, n + 7),
        (n + 4, n + 5, n + 6, n + 7), (n, n + 3, n + 2, n + 1),
    ])
    mats.extend([material_index] * 6)


def adobe_courses(obj, mat_a, mat_b, max_blocks=1200):
    if obj.type != "MESH":
        return 0
    dx, dy, dz = obj.dimensions
    loc = obj.location
    x0, x1 = loc.x - dx / 2, loc.x + dx / 2
    y0, y1 = loc.y - dy / 2, loc.y + dy / 2
    z0, z1 = loc.z - dz / 2, loc.z + dz / 2
    verts, faces, indices = [], [], []
    blocks = 0
    if dx >= dy:
        for y_face, sign in ((y0, -1), (y1, 1)):
            rows = max(1, int(dz / 0.42))
            cols = max(1, int(dx / 1.55))
            for row in range(rows):
                h = dz / rows
                z = z0 + (row + 0.5) * h
                offset = (row % 2) * (dx / cols) * 0.5
                for col in range(cols):
                    if blocks >= max_blocks:
                        break
                    w = dx / cols * rng.uniform(0.82, 0.98)
                    x = x0 + offset + (col + 0.5) * (dx / cols)
                    if x - w / 2 < x0 or x + w / 2 > x1:
                        continue
                    yy = y_face + sign * 0.055
                    box_face(verts, faces, indices, (x, yy, z), (w, 0.10, h * 0.80), 0 if rng.random() < 0.72 else 1)
                    blocks += 1
    else:
        for x_face, sign in ((x0, -1), (x1, 1)):
            rows = max(1, int(dz / 0.42))
            cols = max(1, int(dy / 1.55))
            for row in range(rows):
                h = dz / rows
                z = z0 + (row + 0.5) * h
                offset = (row % 2) * (dy / cols) * 0.5
                for col in range(cols):
                    if blocks >= max_blocks:
                        break
                    w = dy / cols * rng.uniform(0.82, 0.98)
                    y = y0 + offset + (col + 0.5) * (dy / cols)
                    if y - w / 2 < y0 or y + w / 2 > y1:
                        continue
                    xx = x_face + sign * 0.055
                    box_face(verts, faces, indices, (xx, y, z), (0.10, w, h * 0.80), 0 if rng.random() < 0.72 else 1)
                    blocks += 1
    if blocks:
        mesh = bpy.data.meshes.new(f"MESH-{obj.name}_Courses")
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        mesh.materials.append(mat_a)
        mesh.materials.append(mat_b)
        for poly, index in zip(mesh.polygons, indices):
            poly.material_index = index
        courses = bpy.data.objects.new(f"GEO-{obj.name}_Courses", mesh)
        base.bucket("City").objects.link(courses)
        courses["layer"] = "city"
        courses["lod1_exclude"] = True
        base.uv_cube(courses, 2.2)
    return blocks


def diamond_prism(name, x, y, z, width, height, depth, mat, axis="x", layer="props"):
    hw, hh, hd = width / 2, height / 2, depth / 2
    if axis == "x":
        verts = [
            (x - hw, y - hd, z), (x, y - hd, z + hh), (x + hw, y - hd, z), (x, y - hd, z - hh),
            (x - hw, y + hd, z), (x, y + hd, z + hh), (x + hw, y + hd, z), (x, y + hd, z - hh),
        ]
    else:
        verts = [
            (x - hd, y - hw, z), (x - hd, y, z + hh), (x - hd, y + hw, z), (x - hd, y, z - hh),
            (x + hd, y - hw, z), (x + hd, y, z + hh), (x + hd, y + hw, z), (x + hd, y, z - hh),
        ]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return mesh_obj(name, verts, faces, mat, layer)


def relief_panel(name, x0, x1, y, z0, mat, count=9, axis="x"):
    for i in range(count):
        x = x0 + (i + 0.5) * (x1 - x0) / count
        diamond_prism(f"{name}_Diamond_{i}", x, y, z0, 1.5, 2.1, 0.18, mat, axis, "props")
    for i in range(count - 1):
        x = x0 + (i + 1) * (x1 - x0) / count
        base.box(f"{name}_Step_{i}", (0.55, 0.22, 0.55), (x, y, z0), mat, "props", 1.5, 0.01, True)


def audiencia(name, x, y, z, scale=1.0, mats=None):
    w = 12.0 * scale
    d = 10.0 * scale
    h = 3.0 * scale
    t = 0.9 * scale
    base.box(f"{name}_Platform", (w, d, 0.55), (x, y, z + 0.27), mats["adobe_dark"], "city", 3.0, 0.02)
    base.box(f"{name}_Back", (w, t, h), (x, y + d / 2, z + 0.55 + h / 2), mats["adobe"], "city", 3.0, 0.02)
    base.box(f"{name}_Left", (t, d, h), (x - w / 2, y, z + 0.55 + h / 2), mats["adobe"], "city", 3.0, 0.02)
    base.box(f"{name}_Right", (t, d, h), (x + w / 2, y, z + 0.55 + h / 2), mats["adobe"], "city", 3.0, 0.02)
    for i in range(3):
        base.box(f"{name}_Niche_{i}", (0.9, 0.25, 1.2), (x - 3.4 + i * 3.4, y + d / 2 - 0.55, z + 1.6), mats["adobe_dark"], "props", 1.0, 0.01, True)
    base.box(f"{name}_Step", (2.4, 1.0, 0.5), (x, y - d / 2 - 0.5, z + 0.25), mats["adobe_dark"], "city", 2.0, 0.01)


def storeroom(name, x, y, z, mats, w=5.0, d=6.0):
    h = 2.6
    t = 0.55
    base.box(f"{name}_Floor", (w, d, 0.25), (x, y, z + 0.12), mats["adobe_dark"], "city", 2.0, 0.01)
    base.box(f"{name}_Back", (w, t, h), (x, y + d / 2, z + h / 2), mats["adobe"], "city", 2.0, 0.015)
    base.box(f"{name}_Left", (t, d, h), (x - w / 2, y, z + h / 2), mats["adobe"], "city", 2.0, 0.015)
    base.box(f"{name}_Right", (t, d, h), (x + w / 2, y, z + h / 2), mats["adobe"], "city", 2.0, 0.015)
    base.box(f"{name}_FrontL", (w / 2 - 0.8, t, h), (x - w / 4 - 0.4, y - d / 2, z + h / 2), mats["adobe"], "city", 2.0, 0.015)
    base.box(f"{name}_FrontR", (w / 2 - 0.8, t, h), (x + w / 4 + 0.4, y - d / 2, z + h / 2), mats["adobe"], "city", 2.0, 0.015)


def human(name, x, y, z, mats):
    base.cylinder(f"{name}_body", 0.16, 1.05, (x, y, z + 0.52), mats["adobe_dark"], "reference", 8)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.12, location=(x, y, z + 1.2))
    head = bpy.context.object
    head.name = f"{name}_head"
    head.data.materials.append(mats["stone"])
    base.add_to(head, base.bucket("Reference"))
    head["layer"] = "reference"


def main():
    scene = base.clean_scene()
    scene_collections(scene)
    mats = make_materials()
    terrain_obj = terrain(mats)

    # Doble muralla perimetral con un único acceso al norte (x = 0).
    for tag, (x0, x1, y0, y1), h, bt, tt in (("Outer", OUTER, 11.5, 5.0, 1.3), ("Inner", INNER, 9.0, 4.2, 1.2)):
        gz = -1.3
        eroded_wall(f"GEO-ChanChan_Muralla_{tag}_N", (x0, y1), (x1, y1), h, bt, tt, gz, mats["adobe"], [(-x0, 4.0)], seed=1)
        eroded_wall(f"GEO-ChanChan_Muralla_{tag}_S", (x0, y0), (x1, y0), h, bt, tt, gz, mats["adobe"], seed=2)
        eroded_wall(f"GEO-ChanChan_Muralla_{tag}_W", (x0, y0 - bt / 2), (x0, y1 + bt / 2), h, bt, tt, gz, mats["adobe"], seed=3)
        eroded_wall(f"GEO-ChanChan_Muralla_{tag}_E", (x1, y0 - bt / 2), (x1, y1 + bt / 2), h, bt, tt, gz, mats["adobe"], seed=4)
    base.box("GEO-ChanChan_Processional_Path", (6, 30, 0.18), (0, 134, 0.0), mats["stone"], "props", 3.0, 0.01)

    # Plaza principal de 65 x 75 m, con cuatro accesos.
    plaza_cx, plaza_cy = 0, 88
    pw, pd = 65, 75
    base.box("GEO-ChanChan_Plaza_Main_Floor", (pw, pd, 0.35), (plaza_cx, plaza_cy, 0.18), mats["sand"], "city", 4.0, 0.01)
    base.wall_x("GEO-ChanChan_Plaza_Main_N", -pw / 2, pw / 2, plaza_cy + pd / 2, 0.35, 4.2, 4.0, mats["adobe"], [(-10, 5.0), (10, 5.0)], "city")
    base.wall_x("GEO-ChanChan_Plaza_Main_S", -pw / 2, pw / 2, plaza_cy - pd / 2, 0.35, 4.2, 4.0, mats["adobe"], [(0, 5.0)], "city")
    base.wall_y("GEO-ChanChan_Plaza_Main_W", -pw / 2, plaza_cy - pd / 2, plaza_cy + pd / 2, 0.35, 4.2, 4.0, mats["adobe"], [(plaza_cy, 5.0)], "city")
    base.wall_y("GEO-ChanChan_Plaza_Main_E", pw / 2, plaza_cy - pd / 2, plaza_cy + pd / 2, 0.35, 4.2, 4.0, mats["adobe"], [(plaza_cy, 5.0)], "city")
    yn, ys = plaza_cy + pd / 2 - 2.0, plaza_cy - pd / 2 + 2.0
    xw, xe = -pw / 2 + 2.0, pw / 2 - 2.0
    for k, (z0, z1, reg) in enumerate(((0.75, 1.95, REG_WAVE), (2.15, 3.55, REG_BIRD))):
        fr(f"GEO-ChanChan_Plaza_Frieze_N{k}", xw, xe, yn, z0, z1, reg, mats, -1, "x", [(-10, 5.0), (10, 5.0)])
        fr(f"GEO-ChanChan_Plaza_Frieze_S{k}", xw, xe, ys, z0, z1, reg, mats, 1, "x", [(0, 5.0)])
        fr(f"GEO-ChanChan_Plaza_Frieze_W{k}", plaza_cy - pd / 2 + 2, plaza_cy + pd / 2 - 2, xw, z0, z1, reg, mats, 1, "y", [(plaza_cy, 5.0)])
        fr(f"GEO-ChanChan_Plaza_Frieze_E{k}", plaza_cy - pd / 2 + 2, plaza_cy + pd / 2 - 2, xe, z0, z1, reg, mats, -1, "y", [(plaza_cy, 5.0)])
    for i, x in enumerate((-22, -11, 11, 22)):
        base.box(f"GEO-ChanChan_Plaza_Bench_N_{i}", (3.8, 1.0, 0.55), (x, plaza_cy + pd / 2 - 3.0, 0.6), mats["adobe"], "props", 2.0, 0.01, True)

    # Rampa de acceso al lado norte.
    base.stairs("GEO-ChanChan_Plaza_Ramp", (0, plaza_cy + pd / 2 - 12, 0.2), 5.0, 1.1, 0.35, 9, "y", mats["adobe_dark"])

    # Corredor de peces y aves, con frisos en ambas caras interiores.
    corridor_y0, corridor_y1 = 18, plaza_cy - pd / 2
    base.box("GEO-ChanChan_Corridor_Floor", (6.0, corridor_y1 - corridor_y0, 0.24), (0, (corridor_y0 + corridor_y1) / 2, 0.12), mats["sand"], "city", 3.0, 0.01)
    base.wall_y("GEO-ChanChan_Corridor_W", -3.0, corridor_y0, corridor_y1, 0.24, 3.2, 0.9, mats["adobe"], [], "city")
    base.wall_y("GEO-ChanChan_Corridor_E", 3.0, corridor_y0, corridor_y1, 0.24, 3.2, 0.9, mats["adobe"], [], "city")
    for side, x, facing in (("W", -2.55, 1), ("E", 2.55, -1)):
        fr(f"GEO-ChanChan_Corridor_Frieze_{side}0", corridor_y0 + 0.5, corridor_y1 - 0.5, x, 0.5, 1.55, REG_FISH, mats, facing, "y")
        fr(f"GEO-ChanChan_Corridor_Frieze_{side}1", corridor_y0 + 0.5, corridor_y1 - 0.5, x, 1.7, 3.1, REG_BIRD, mats, facing, "y")

    # Altarcillo: patio hundido con muros de red y peces (posición inferida).
    alt_cx, alt_cy = 46, 36
    base.box("GEO-ChanChan_Altarcillo_Floor", (24, 20, 0.30), (alt_cx, alt_cy, -1.2), mats["sand"], "city", 3.0, 0.01)
    base.wall_x("GEO-ChanChan_Altarcillo_N", alt_cx - 12, alt_cx + 12, alt_cy + 10, -1.2, 3.0, 1.0, mats["adobe"], [], "city")
    base.wall_x("GEO-ChanChan_Altarcillo_S", alt_cx - 12, alt_cx + 12, alt_cy - 10, -1.2, 3.0, 1.0, mats["adobe"], [(alt_cx, 3.0)], "city")
    base.wall_y("GEO-ChanChan_Altarcillo_W", alt_cx - 12, alt_cy - 10, alt_cy + 10, -1.2, 3.0, 1.0, mats["adobe"], [], "city")
    base.wall_y("GEO-ChanChan_Altarcillo_E", alt_cx + 12, alt_cy - 10, alt_cy + 10, -1.2, 3.0, 1.0, mats["adobe"], [], "city")
    fr("GEO-ChanChan_Altarcillo_Frieze_N", alt_cx - 11.3, alt_cx + 11.3, alt_cy + 9.5, -0.6, 1.5, REG_NET, mats, -1, "x")
    fr("GEO-ChanChan_Altarcillo_Frieze_W", alt_cy - 9.3, alt_cy + 9.3, alt_cx - 11.5, -0.6, 1.5, REG_NET, mats, 1, "y")
    fr("GEO-ChanChan_Altarcillo_Frieze_E", alt_cy - 9.3, alt_cy + 9.3, alt_cx + 11.5, -0.6, 1.5, REG_NET, mats, -1, "y")
    base.stairs("GEO-ChanChan_Altarcillo_Stairs", (alt_cx, alt_cy - 15.5, -1.2), 3.0, 0.8, 0.22, 6, "y", mats["adobe_dark"])

    # Audiencias alrededor de un patio central, con friso de red en el muro del fondo.
    for i, (x, y) in enumerate(((-34, 8), (-34, -12), (34, 8), (34, -12), (-18, -22), (18, -22), (-18, 22), (18, 22))):
        audiencia(f"GEO-ChanChan_Audiencia_{i}", x, y, 0.0, 1.0, mats)
        fr(f"GEO-ChanChan_Audiencia_{i}_Frieze", x - 5.4, x + 5.4, y + 5.0 - 0.45, 2.3, 3.4, REG_NET, mats, -1, "x")

    # Segunda plaza.
    p2x, p2y = 0, -48
    base.box("GEO-ChanChan_Plaza_Second_Floor", (38, 34, 0.32), (p2x, p2y, 0.16), mats["sand"], "city", 3.0, 0.01)
    base.wall_x("GEO-ChanChan_Plaza_Second_N", -19, 19, p2y + 17, 0.3, 3.2, 1.8, mats["adobe"], [(-8, 4.0), (8, 4.0)], "city")
    base.wall_x("GEO-ChanChan_Plaza_Second_S", -19, 19, p2y - 17, 0.3, 3.2, 1.8, mats["adobe"], [(0, 4.0)], "city")
    base.wall_y("GEO-ChanChan_Plaza_Second_W", -19, p2y - 17, p2y + 17, 0.3, 3.2, 1.8, mats["adobe"], [], "city")
    base.wall_y("GEO-ChanChan_Plaza_Second_E", 19, p2y - 17, p2y + 17, 0.3, 3.2, 1.8, mats["adobe"], [], "city")
    fr("GEO-ChanChan_Plaza_Second_Frieze_S", -18, 18, p2y - 17 + 0.9, 1.2, 2.6, REG_WAVE, mats, 1, "x", [(0, 4.0)])

    # Depósitos en dos alas.
    for row in range(4):
        for col in range(5):
            storeroom(f"GEO-ChanChan_Store_W_{row}_{col}", -38.5 - col * 8.5, -72 + row * 13, 0, mats)
            storeroom(f"GEO-ChanChan_Store_E_{row}_{col}", 30 + col * 8.5, -72 + row * 13, 0, mats)

    # Recintos menores (inferidos): rellenan las zonas sin excavar de la lectura de conjunto.
    zones = ((-84, -42, 22, 46), (-84, -46, -24, 14), (70, 84, -84, 22), (-28, 28, -134, -72), (64, 84, 56, 132), (-84, -40, 56, 132))
    k = 0
    for x0, x1, y0, y1 in zones:
        y = y0 + 4
        while y + 4 <= y1:
            x = x0 + 3
            h = rng.uniform(5.5, 8.0)
            while x + 3 <= x1:
                w = rng.uniform(5.0, 8.5)
                if x + w > x1:
                    break
                if rng.random() < 0.85:
                    storeroom(f"GEO-ChanChan_Room_{k:03d}", x + w / 2, y + h / 2 - 1, 0, mats, w - 0.8, h - 1.0)
                    k += 1
                x += w
            y += h

    # Reservorio (huachaque) y plataforma funeraria.
    base.box("GEO-ChanChan_Reservoir_Water", (38, 30, 0.12), (-55, -112, -0.9), mats["water"], "props", 4.0, 0.0)
    base.wall_x("GEO-ChanChan_Reservoir_N", -74, -36, -97, -1.0, 2.0, 1.0, mats["adobe"], [], "city")
    base.wall_x("GEO-ChanChan_Reservoir_S", -74, -36, -127, -1.0, 2.0, 1.0, mats["adobe"], [], "city")
    base.wall_y("GEO-ChanChan_Reservoir_W", -74, -127, -97, -1.0, 2.0, 1.0, mats["adobe"], [], "city")
    base.wall_y("GEO-ChanChan_Reservoir_E", -36, -127, -97, -1.0, 2.0, 1.0, mats["adobe"], [], "city")

    for i, (size, h) in enumerate(((22, 1.4), (17, 1.4), (12, 1.4))):
        base.box(f"GEO-ChanChan_Burial_Tier_{i}", (size, size, h), (55, -105, h * (i + 0.5)), mats["adobe"], "city", 3.0, 0.03)
    base.stairs("GEO-ChanChan_Burial_Stairs", (55, -122, 0), 3.2, 0.9, 0.22, 7, "y", mats["adobe_dark"])

    # Contexto: conjuntos vecinos erosionados y mar al suroeste.
    neighbours(mats)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(-640, -640, -3.6))
    sea = bpy.context.object
    sea.name = "GEO-ChanChan_Sea"
    sea.data.name = "MESH-ChanChan_Sea"
    sea.scale = (1100, 1100, 1)
    sea.rotation_euler = (0, 0, math.radians(45))
    sea.data.materials.append(mats["sea"])
    sea["layer"] = "terrain"
    sea["lod1_exclude"] = False
    base.add_to(sea, base.bucket("Terrain"))

    # Vegetación (algarrobos y totorales dispersos) y rocas fuera del recinto.
    for i in range(36):
        angle = rng.uniform(0, math.tau)
        radius = rng.uniform(200, 520)
        x, y = math.cos(angle) * radius, math.sin(angle) * radius
        if (-x - y) / math.sqrt(2) > 480:
            continue
        z = terrain_height(x, y)
        base.tree(f"GEO-ChanChan_Tree_{i}", x, y, z, rng.uniform(0.7, 1.2), mats, lod1_exclude=(i % 2 == 1))
    for i in range(60):
        angle = rng.uniform(0, math.tau)
        radius = rng.uniform(170, 420)
        x, y = math.cos(angle) * radius, math.sin(angle) * radius
        z = terrain_height(x, y)
        moche.rock_mesh(f"GEO-ChanChan_Rock_{i}", x, y, z, rng.uniform(0.4, 1.1), rng.uniform(0.25, 0.6), mats["adobe_dark"] if i % 3 == 0 else mats["stone"], "props", 1)

    for i, (x, y) in enumerate(((-12, 66), (10, 62), (0.8, 44), (16, 4), (-44, -86), (40, -100), (2, 150))):
        human(f"GEO-ChanChan_Human_{i}", x, y, max(terrain_height(x, y), 0.0) + 0.2, mats)

    # v0.2: sin hiladas en relieve; cubrían los frisos y el barro enlucido no las muestra.
    for obj in [o for o in bpy.data.objects if "_lintel_" in o.name]:
        bpy.data.objects.remove(obj, do_unlink=True)

    sun_data = bpy.data.lights.new("LGT-ChanChan_Sun", "SUN")
    sun_data.energy = 4.0
    sun_data.angle = math.radians(4)
    sun_data.color = (1.0, 0.82, 0.62)
    sun = bpy.data.objects.new("LGT-ChanChan_Sun", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(24), math.radians(-18), math.radians(-38))
    fill_data = bpy.data.lights.new("LGT-ChanChan_Fill", "AREA")
    fill_data.energy = 900
    fill_data.shape = "DISK"
    fill_data.size = 260
    fill_data.color = (0.58, 0.72, 0.92)
    fill = bpy.data.objects.new("LGT-ChanChan_Fill", fill_data)
    scene.collection.objects.link(fill)
    fill.location = (0, -220, 120)
    fill.rotation_euler = (Vector((0, 0, 10)) - fill.location).to_track_quat("-Z", "Y").to_euler()

    camera_defs = {
        "Hero": ((210, 260, 120), (0, 10, 0), 40),
        "Tour1": ((22, 200, 12), (0, 146, 6), 40),
        "Tour2": ((14, 58, 6), (-4, 112, 2.6), 36),
        "Tour3": ((0.9, 21, 1.6), (0, 46, 1.9), 30),
        "Tour4": ((21.5, 6, 3.6), (18, 27, 2.6), 34),
        "Tour5": ((-22, -72, 22), (0, -38, 4), 42),
        "Tour6": ((-12, -180, 30), (-25, -100, 2), 45),
    }
    for name, (pos, target, lens) in camera_defs.items():
        cam_data = bpy.data.cameras.new(f"CAM-ChanChan_{name}")
        cam_data.lens = lens
        cam = bpy.data.objects.new(f"CAM-ChanChan_{name}", cam_data)
        scene.collection.objects.link(cam)
        cam.location = pos
        cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = bpy.data.objects["CAM-ChanChan_Hero"]

    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90
    scene.render.film_transparent = False
    scene.world.color = (0.36, 0.47, 0.60)
    scene.render.filepath = PREVIEW
    if os.environ.get("CHANCHAN_SKIP_RENDER") != "1":
        bpy.ops.render.render(write_still=True)

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    tris = 0
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            tris += len(obj.data.loop_triangles)
    print("CHANCHAN_HIGHPOLY_OK", OUT_BLEND, PREVIEW, "tris", tris)
    print("CHANCHAN_CAMERAS", json.dumps({k: {"position": v[0], "target": v[1], "fov": v[2]} for k, v in camera_defs.items()}))


if __name__ == "__main__":
    main()
