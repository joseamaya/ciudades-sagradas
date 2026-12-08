"""Genera el preview v0.1 de Huacas de Moche como escena Blender.

Uso:
  blender --background --python scripts/huacas-de-moche/build_moche_highpoly.py

Alcance: Huaca de la Luna (fachada norte escalonada del Templo Viejo, plaza,
patio superior, afloramiento rocoso y Templo Nuevo esquemático), un tramo del
núcleo urbano y la Huaca del Sol en su estado conservado, sin reconstruir el
volumen que destruyó el desvío del río a inicios del siglo XVII.

Medidas documentadas: fachada norte de ~95 m de base, ~24 m de altura y siete
plataformas; Huaca del Sol de ~345 x 160 m. La traza urbana, la posición de
la plaza y del afloramiento, el Templo Nuevo y el contorno erosionado del Sol
son lecturas de conjunto inferidas. Los frisos son geometrías y figuras propias
inspiradas en la paleta moche; no copian iconografía, planos ni fotografías.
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
import build_aypate_blockout as base  # noqa: E402

OUT_BLEND = os.path.join(ROOT, "blender", "huacas-de-moche", "moche_highpoly_v0.1.blend")
PREVIEW = os.environ.get("MOCHE_PREVIEW", "/tmp/moche_highpoly_v0.1.jpg")
SEED = 5813
TERRAIN_SIZE = 1500
TERRAIN_N = 180
rng = random.Random(SEED)

# Huaca de la Luna: fachada norte del Templo Viejo.
LUNA_X = 200.0
FACADE_Y = 50.0
FACADE_W = 95.0
FACADE_H = 24.0
TIERS = 7
TIER_H = FACADE_H / TIERS
SETBACK = 3.2
LUNA_BACK = -30.0

# Huaca del Sol: huella documentada de ~345 x 160 m (eje norte-sur).
SOL_X0, SOL_X1 = -360.0, -200.0
SOL_Y0, SOL_Y1 = -150.0, 195.0

# Cerro Blanco y río Moche.
HILL = (440.0, -260.0)
HILL_R = 300.0
HILL_H = 190.0
RIVER_X = -470.0

# Registros del friso en el atlas (de abajo arriba en v).
REG_FIGURES, REG_DIAMONDS, REG_STEPS, REG_WAVES = range(4)


def scene_collections(scene):
    for name in ("City", "Terrain", "Props", "Reference"):
        col = bpy.data.collections.new(f"COL-Moche_{name}")
        scene.collection.children.link(col)
    base.bucket = lambda name: bpy.data.collections[f"COL-Moche_{name}"]


# --------------------------------------------------------------------------
# Ruido y relieve
# --------------------------------------------------------------------------

_PHASES = [(rng.uniform(0, math.tau), rng.uniform(0, math.tau)) for _ in range(6)]


def noise(x, y, freq=0.02):
    total = 0.0
    amp = 1.0
    norm = 0.0
    for i, (px, py) in enumerate(_PHASES[:4]):
        f = freq * (2.03 ** i)
        total += amp * math.sin(x * f + px) * math.cos(y * f * 1.13 + py)
        norm += amp
        amp *= 0.5
    return total / norm


def river_center(y):
    return RIVER_X + 26 * math.sin(y * 0.006) + 10 * math.sin(y * 0.017 + 1.3)


def hill_height(x, y):
    """Cerro Blanco: macizo con dos cumbres y quebradas (forma esquemática)."""
    total = 0.0
    for cx, cy, r, h in ((HILL[0], HILL[1], HILL_R, HILL_H), (HILL[0] + 150, HILL[1] + 90, 230.0, 120.0), (HILL[0] - 120, HILL[1] - 110, 200.0, 85.0)):
        d = math.hypot(x - cx, y - cy)
        if d >= r:
            continue
        t = 1 - d / r
        s = t * t * (3 - 2 * t)
        total = max(total, h * s)
    if total <= 0:
        return 0.0
    angle = math.atan2(y - HILL[1], x - HILL[0])
    ridge = 1 + 0.18 * noise(x, y, 0.025) + 0.08 * math.sin(angle * 7 + noise(x, y, 0.01) * 3)
    gully = 0.06 * abs(noise(x * 1.7, y * 1.7, 0.04))
    return total * (ridge - gully)


def terrain_height(x, y):
    z = -1.0 + 0.45 * noise(x, y, 0.012) + 0.2 * noise(x + 50, y - 30, 0.05)
    d = math.hypot(x - HILL[0], y - HILL[1])
    z += hill_height(x, y)
    dr = abs(x - river_center(y))
    if dr < 45:
        z -= 3.2 * (1 - (dr / 45) ** 2)
    edge = max(abs(x), abs(y))
    if edge > 560:
        z += 0.05 * (edge - 560)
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
    mesh = bpy.data.meshes.new("MESH-Moche_Terrain")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj = bpy.data.objects.new("GEO-Moche_Terrain", mesh)
    base.bucket("Terrain").objects.link(obj)
    obj.data.materials.append(mats["sand"])
    obj.data.materials.append(mats["hill"])
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        c = poly.center
        if hill_height(c.x, c.y) + 6 * noise(c.x * 3, c.y * 3, 0.05) > 12:
            poly.material_index = 1
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv = ((co.x + size / 2) / 24.0, (co.y + size / 2) / 24.0)
    obj["layer"] = "terrain"
    obj["lod1_exclude"] = False
    return obj


def heightfield(name, x0, x1, y0, y1, step, func, mat, layer="city", floor=-1.6):
    nx = int(round((x1 - x0) / step))
    ny = int(round((y1 - y0) / step))
    heights = []
    verts = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            y = y0 + (y1 - y0) * j / ny
            z = func(x, y)
            heights.append(z)
            verts.append((x, y, max(z, floor)))
    faces = []
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            quad = (a, a + 1, a + nx + 2, a + nx + 1)
            if max(heights[k] for k in quad) > floor + 0.05:
                faces.append(quad)
    used = sorted({k for face in faces for k in face})
    remap = {old: new for new, old in enumerate(used)}
    mesh = bpy.data.meshes.new(f"MESH-{name}")
    mesh.from_pydata([verts[k] for k in used], [], [tuple(remap[k] for k in f) for f in faces])
    mesh.update()
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    base.bucket(layer.title()).objects.link(obj)
    obj.data.materials.append(mat)
    obj["layer"] = layer
    obj["lod1_exclude"] = False
    base.uv_cube(obj, 9.0)
    return obj


def rect_depth(x, y, x0, x1, y0, y1):
    return min(x - x0, x1 - x, y - y0, y1 - y)


def stepped(h, step):
    """Escalona una altura con bordes suavizados (plataformas superpuestas)."""
    k = h / step
    base_k = math.floor(k)
    frac = k - base_k
    soft = min(1.0, max(0.0, (frac - 0.55) / 0.45))
    return (base_k + soft * soft * (3 - 2 * soft)) * step


def sol_cut(y):
    """Borde oeste del volumen conservado (corte del río, inferido)."""
    return -300.0 + 16 * math.sin(y * 0.019 + 0.6) + 7 * math.sin(y * 0.071 + 2.0)


def sol_height(x, y):
    d = rect_depth(x, y, SOL_X0, SOL_X1, SOL_Y0, SOL_Y1)
    if d < -4:
        return -3.0
    south = min(1.0, max(0.0, (60 - y) / 200))
    hmax = 24 + 9 * south
    h = stepped(min(hmax, max(d, 0) * 0.62), 5.5)
    h += 1.3 * noise(x * 1.3, y * 1.3, 0.09) + 0.5 * noise(x * 4, y * 4, 0.2)
    gully = abs(noise(x * 0.4 + 300, y * 3.0, 0.08))
    h -= 2.8 * gully * min(1.0, max(d, 0) / 12)
    cut = (x - sol_cut(y) + 18) * 1.55 - 4.5 * abs(math.sin(y * 0.29 + 2 * noise(x, y, 0.05)))
    h = min(h, cut)
    if d < 0:
        h = min(h, d * 0.8)
    return h - 0.6


def luna_back_height(x, y):
    d = rect_depth(x, y, LUNA_X - 70, LUNA_X + 115, -105, LUNA_BACK + 6)
    if d < -4:
        return -3.0
    h = min(21.0 - 0.06 * max(0, LUNA_BACK - y), max(d, 0) * 0.7)
    h = stepped(h, 4.0) + 0.6 * noise(x, y, 0.11)
    h -= 1.2 * abs(noise(x * 2.2, y * 0.5 + 90, 0.09)) * min(1.0, max(d, 0) / 10)
    if d < 0:
        h = min(h, d * 0.8)
    return h - 0.4


# --------------------------------------------------------------------------
# Materiales
# --------------------------------------------------------------------------


def frieze_atlas(size=2048):
    """Atlas de cuatro registros de friso; motivos propios, no copiados."""
    w, h = size, size // 4
    u = (np.arange(w, dtype=np.float32) + 0.5) / w * 4.0
    v = (np.arange(h, dtype=np.float32) + 0.5) / h
    X, Y = np.meshgrid(u, v)
    cx = X - np.floor(X)
    cy = Y
    cell = np.floor(X).astype(np.int32)

    red = np.array((0.56, 0.13, 0.08), np.float32)
    ochre = np.array((0.80, 0.58, 0.20), np.float32)
    white = np.array((0.86, 0.81, 0.70), np.float32)
    black = np.array((0.09, 0.07, 0.07), np.float32)
    blue = np.array((0.24, 0.32, 0.37), np.float32)

    def paint(rgb, height, mask, color, lift):
        rgb[mask] = color
        height[mask] = lift

    registers = []
    # 0: hilera de figuras tomadas de la mano (silueta geométrica propia).
    rgb = np.empty((h, w, 3), np.float32); rgb[:] = ochre
    hgt = np.zeros((h, w), np.float32)
    body = (np.abs(cx - 0.5) < 0.11) & (cy > 0.22) & (cy < 0.62)
    legs = (np.abs(np.abs(cx - 0.5) - 0.09) < 0.035) & (cy > 0.12) & (cy <= 0.22)
    head = ((cx - 0.5) ** 2 + ((cy - 0.72) * 1.0) ** 2) < 0.075 ** 2
    crest = (np.abs(cx - 0.5) < 0.16) & (cy > 0.79) & (cy < 0.84)
    arms = (cy > 0.48) & (cy < 0.53)
    paint(rgb, hgt, arms, black, 0.6)
    paint(rgb, hgt, body | legs, black, 0.9)
    paint(rgb, hgt, body & (cy > 0.36) & (cy < 0.44), white, 0.9)
    paint(rgb, hgt, head, red, 1.0)
    paint(rgb, hgt, crest, white, 1.0)
    registers.append((rgb, hgt))

    # 1: retícula de rombos concéntricos.
    rgb = np.empty((h, w, 3), np.float32); rgb[:] = white
    hgt = np.zeros((h, w), np.float32)
    dist = np.abs(cx - 0.5) + np.abs(cy - 0.5)
    paint(rgb, hgt, dist < 0.46, red, 0.5)
    paint(rgb, hgt, dist < 0.33, ochre, 0.8)
    paint(rgb, hgt, dist < 0.20, black, 1.0)
    paint(rgb, hgt, dist < 0.08, white, 1.0)
    corner = (np.minimum(cx, 1 - cx) + np.minimum(cy, 1 - cy)) < 0.1
    paint(rgb, hgt, corner, blue, 0.6)
    registers.append((rgb, hgt))

    # 2: escalonado alterno (greca de gradas).
    rgb = np.empty((h, w, 3), np.float32); rgb[:] = white
    hgt = np.zeros((h, w), np.float32)
    flip = (cell % 2) == 1
    sx = np.where(flip, 1 - cx, cx)
    stair = (np.floor(sx * 5) / 5 + 0.1) > cy
    paint(rgb, hgt, stair & ~flip, red, 0.8)
    paint(rgb, hgt, stair & flip, black, 0.8)
    hook = (np.abs(sx - 0.78) < 0.06) & (cy > 0.55) & (cy < 0.9)
    paint(rgb, hgt, hook, ochre, 1.0)
    registers.append((rgb, hgt))

    # 3: ola continua con voluta.
    rgb = np.empty((h, w, 3), np.float32); rgb[:] = red
    hgt = np.zeros((h, w), np.float32)
    crest_line = 0.5 + 0.22 * np.sin(cx * math.tau)
    paint(rgb, hgt, cy < crest_line, white, 0.7)
    curl = ((cx - 0.25) ** 2 + (cy - 0.62) ** 2) < 0.11 ** 2
    paint(rgb, hgt, curl, blue, 1.0)
    paint(rgb, hgt, ((cx - 0.25) ** 2 + (cy - 0.62) ** 2) < 0.045 ** 2, white, 1.0)
    paint(rgb, hgt, cy < 0.16, black, 0.4)
    registers.append((rgb, hgt))

    for rgb, hgt in registers:
        rgb[(cy < 0.06) | (cy > 0.94)] = white
        rgb[((cy >= 0.06) & (cy < 0.09)) | ((cy > 0.91) & (cy <= 0.94))] = red
        hgt[(cy < 0.09) | (cy > 0.91)] = 1.0

    rgb = np.concatenate([r for r, _ in registers], axis=0)
    hgt = np.concatenate([g for _, g in registers], axis=0)
    wear = base.fbm(size, 6, SEED + 90, 4).T
    grain = base.fbm(size, 48, SEED + 91, 2).T
    adobe = np.stack([0.48 + 0.12 * grain, 0.33 + 0.10 * grain, 0.22 + 0.07 * grain], axis=-1)
    lost = np.clip((wear - 0.62) * 5.0, 0, 1)[:, :, None]
    rgb = rgb * (0.86 + 0.14 * grain[:, :, None])
    rgb = rgb * (1 - lost) + adobe * lost
    hgt = hgt * (1 - lost[:, :, 0] * 0.8) + 0.15 * grain
    diffuse = base.image("IMG-Moche_Frieze_diffuse", rgb)
    gy, gx = np.gradient(hgt)
    nx = -gx * 9.0
    ny = -gy * 9.0
    nz = np.ones_like(hgt)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    normal = np.stack([(nx / length) * 0.5 + 0.5, (ny / length) * 0.5 + 0.5, (nz / length) * 0.5 + 0.5], axis=-1)
    normal_img = base.image("IMG-Moche_Frieze_normal", normal, True)
    return diffuse, normal_img


def make_materials():
    adobe = base.texture_set("Adobe", SEED, (0.42, 0.28, 0.18), (0.66, 0.48, 0.32), "stone", 2048)
    eroded = base.texture_set("AdobeEroded", SEED + 7, (0.40, 0.29, 0.19), (0.62, 0.48, 0.33), "stone", 2048)
    sand = base.texture_set("Sand", SEED + 20, (0.50, 0.40, 0.27), (0.70, 0.58, 0.41), "stone", 2048)
    stone = base.texture_set("Stone", SEED + 40, (0.27, 0.25, 0.22), (0.50, 0.45, 0.38), "stone", 1024)
    hill = base.texture_set("Hill", SEED + 50, (0.30, 0.26, 0.21), (0.55, 0.46, 0.35), "stone", 2048)
    frieze_diffuse, frieze_normal = frieze_atlas()
    mats = {
        "adobe": base.material("MAT-Moche_Adobe", *adobe),
        "eroded": base.material("MAT-Moche_AdobeEroded", *eroded),
        "sand": base.material("MAT-Moche_Sand", *sand),
        "stone": base.material("MAT-Moche_Stone", *stone),
        "hill": base.material("MAT-Moche_Hill", *hill),
        "frieze": base.material("MAT-Moche_Frieze", frieze_diffuse, None, frieze_normal, roughness_value=0.82),
        "plaster": base.material("MAT-Moche_Plaster", color=(0.78, 0.72, 0.60, 1.0), roughness_value=0.9),
        "plaster_red": base.material("MAT-Moche_PlasterRed", color=(0.46, 0.14, 0.09, 1.0), roughness_value=0.88),
        "water": base.material("MAT-Moche_Water", color=(0.06, 0.17, 0.18, 1.0), roughness_value=0.2),
        "reference": base.material("MAT-Moche_Reference", color=(0.62, 0.80, 0.86, 1.0), roughness_value=0.6),
        "wood": base.material("MAT-Moche_Wood", color=(0.16, 0.10, 0.055, 1.0), roughness_value=0.9),
        "leaf": base.material("MAT-Moche_Leaf", color=(0.13, 0.21, 0.07, 1.0), roughness_value=0.92),
        "leaf_dark": base.material("MAT-Moche_LeafDark", color=(0.06, 0.12, 0.04, 1.0), roughness_value=0.94),
        "clay": base.material("MAT-Moche_Clay", color=(0.45, 0.24, 0.14, 1.0), roughness_value=0.8),
    }
    for img in bpy.data.images:
        img.name = img.name.replace("IMG-Aypate_", "IMG-Moche_")
    return mats


# --------------------------------------------------------------------------
# Geometría
# --------------------------------------------------------------------------


def mesh_obj(name, verts, faces, mat, layer="city", bevel=0.03, uv=3.0):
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
    if uv:
        base.uv_cube(obj, uv)
    base.bevel(obj, bevel)
    return obj


def frieze(name, x0, x1, y, z0, z1, register, mat, facing=1, axis="x"):
    """Panel de friso sobre una cara vertical; facing=+1 mira a +Y (o +X)."""
    height = z1 - z0
    tile = 4.0 * height
    off = 0.07 * facing
    if axis == "x":
        verts = [(x0, y + off, z0), (x1, y + off, z0), (x1, y + off, z1), (x0, y + off, z1)]
    else:
        verts = [(y + off, x0, z0), (y + off, x1, z0), (y + off, x1, z1), (y + off, x0, z1)]
    face = (0, 1, 2, 3) if facing * (1 if axis == "y" else -1) > 0 else (3, 2, 1, 0)
    mesh = bpy.data.meshes.new(f"MESH-{name}")
    mesh.from_pydata(verts, [], [face])
    mesh.update()
    uv = mesh.uv_layers.new(name="UVMap")
    v0 = register / 4 + 0.002
    v1 = (register + 1) / 4 - 0.002
    span = (x1 - x0) / tile
    coords = {0: (0.0, v0), 1: (span, v0), 2: (span, v1), 3: (0.0, v1)}
    for loop in mesh.polygons[0].loop_indices:
        uv.data[loop].uv = coords[mesh.loops[loop].vertex_index]
    obj = bpy.data.objects.new(name, mesh)
    base.bucket("Props").objects.link(obj)
    obj.data.materials.append(mat)
    obj["layer"] = "props"
    obj["lod1_exclude"] = False
    return obj


def ramp(name, x, y_low, y_high, z_low, z_high, width, mat):
    hw = width / 2
    verts = [
        (x - hw, y_low, z_low), (x + hw, y_low, z_low),
        (x + hw, y_high, z_low), (x - hw, y_high, z_low),
        (x - hw, y_high, z_high), (x + hw, y_high, z_high),
    ]
    faces = [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 5), (0, 4, 3), (3, 4, 5, 2)]
    obj = mesh_obj(name, verts, faces, mat, "city", 0.02, 3.0)
    return obj


def adobe_courses(obj, mats, max_blocks=220):
    """Hiladas de adobe en relieve leve sobre las caras largas de un muro."""
    dx, dy, dz = obj.dimensions
    loc = obj.location
    if dz < 1.8 or max(dx, dy) < 5:
        return 0
    verts, faces, indices = [], [], []
    blocks = 0
    along_x = dx >= dy
    length = dx if along_x else dy
    rows = max(1, int(dz / 0.45))
    cols = max(1, int(length / 1.6))
    start = (loc.x if along_x else loc.y) - length / 2
    for side in (-1, 1):
        face = (loc.y + side * dy / 2) if along_x else (loc.x + side * dx / 2)
        for row in range(rows):
            hh = dz / rows
            z = loc.z - dz / 2 + (row + 0.5) * hh
            offset = (row % 2) * (length / cols) * 0.5
            for col in range(cols):
                if blocks >= max_blocks:
                    break
                w = length / cols * rng.uniform(0.82, 0.96)
                c = start + offset + (col + 0.5) * (length / cols)
                if c - w / 2 < start or c + w / 2 > start + length:
                    continue
                n = len(verts)
                f = face + side * 0.05
                if along_x:
                    box = [(c - w / 2, f - 0.05, z - hh * 0.4), (c + w / 2, f + 0.05, z + hh * 0.4)]
                else:
                    box = [(f - 0.05, c - w / 2, z - hh * 0.4), (f + 0.05, c + w / 2, z + hh * 0.4)]
                (ax, ay, az), (bx, by, bz) = box
                verts.extend([(ax, ay, az), (bx, ay, az), (bx, by, az), (ax, by, az), (ax, ay, bz), (bx, ay, bz), (bx, by, bz), (ax, by, bz)])
                faces.extend([(n, n + 1, n + 5, n + 4), (n + 1, n + 2, n + 6, n + 5), (n + 2, n + 3, n + 7, n + 6), (n + 3, n, n + 4, n + 7), (n + 4, n + 5, n + 6, n + 7)])
                indices.extend([0 if rng.random() < 0.7 else 1] * 5)
                blocks += 1
    if not blocks:
        return 0
    mesh = bpy.data.meshes.new(f"MESH-{obj.name}_Courses")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(mats["adobe"])
    mesh.materials.append(mats["eroded"])
    for poly, index in zip(mesh.polygons, indices):
        poly.material_index = index
    courses = bpy.data.objects.new(f"{obj.name}_Courses", mesh)
    base.bucket("City").objects.link(courses)
    courses["layer"] = "city"
    courses["lod1_exclude"] = True
    base.uv_cube(courses, 2.2)
    return blocks


def rock_mesh(name, x, y, z, radius, height, mat, layer="props", subdiv=2, lod1_exclude=True):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=1.0, location=(0, 0, 0))
    obj = bpy.context.object
    obj.name = name
    obj.data.name = f"MESH-{name}"
    for v in obj.data.vertices:
        n = v.co.normalized()
        r = 1 + 0.28 * noise(n.x * 40 + x, n.y * 40 + y, 0.08) + 0.12 * noise(n.z * 60, n.x * 60, 0.15)
        v.co = Vector((n.x * radius * r, n.y * radius * r * 0.8, max(n.z, -0.25) * height * r))
    obj.location = (x, y, z)
    obj.data.materials.append(mat)
    obj["layer"] = layer
    obj["lod1_exclude"] = lod1_exclude
    base.add_to(obj, base.bucket(layer.title()))
    base.uv_cube(obj, 4.0)
    return obj


def human(name, x, y, z, mats):
    base.cylinder(f"{name}_body", 0.17, 1.1, (x, y, z + 0.55), mats["clay"], "reference", 8)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.12, location=(x, y, z + 1.24))
    head = bpy.context.object
    head.name = f"{name}_head"
    head.data.materials.append(mats["stone"])
    base.add_to(head, base.bucket("Reference"))
    head["layer"] = "reference"
    head["lod1_exclude"] = False


# --------------------------------------------------------------------------
# Huaca de la Luna
# --------------------------------------------------------------------------


def huaca_de_la_luna(mats):
    top_z = FACADE_H
    for i in range(TIERS):
        front = FACADE_Y - i * SETBACK
        width = FACADE_W - i * 2.0
        z0 = i * TIER_H
        depth = front - LUNA_BACK
        base.box(f"GEO-Luna_Tier_{i}", (width, depth, TIER_H), (LUNA_X, (front + LUNA_BACK) / 2, z0 + TIER_H / 2), mats["adobe"], "city", 4.0, 0.04)
        base.box(f"GEO-Luna_Cornice_{i}", (width + 0.2, 0.55, 0.32), (LUNA_X, front + 0.12, z0 + TIER_H - 0.16), mats["plaster"], "props", 2.0, 0.02)
        frieze(f"GEO-Luna_Frieze_{i}", LUNA_X - width / 2 + 1.2, LUNA_X + width / 2 - 1.2, front, z0 + 0.3, z0 + TIER_H - 0.4,
               (REG_FIGURES, REG_DIAMONDS, REG_STEPS, REG_WAVES)[i % 4], mats["frieze"], 1)
        # Flancos pintados en rojo, lectura interpretativa del acabado.
        for side in (-1, 1):
            frieze(f"GEO-Luna_FlankPaint_{i}_{side}", (front + LUNA_BACK) / 2 - 6, front - 0.4, LUNA_X + side * width / 2, z0 + 0.3, z0 + TIER_H - 0.4,
                   REG_STEPS if i % 2 else REG_DIAMONDS, mats["frieze"], side, "y")
    top_front = FACADE_Y - (TIERS - 1) * SETBACK
    base.box("GEO-Luna_Top_Floor", (FACADE_W - 14, top_front - LUNA_BACK - 2, 0.3), (LUNA_X, (top_front + LUNA_BACK) / 2, top_z + 0.15), mats["sand"], "city", 6.0, 0.01)

    # Rampa del flanco este: del pie de la plaza a la cima.
    ramp("GEO-Luna_Ramp_East", LUNA_X + FACADE_W / 2 + 4.5, FACADE_Y + 58, FACADE_Y - 22, 0.0, top_z, 7.0, mats["eroded"])
    base.box("GEO-Luna_Ramp_Parapet", (1.0, 80.0, 1.2), (LUNA_X + FACADE_W / 2 + 8.5, FACADE_Y + 18, 0.6), mats["adobe"], "city", 3.0, 0.02, True)

    # Patio superior con relieves interiores (rombos), sobre la cima.
    px, py, pw, pd = LUNA_X - 8, 0.0, 44.0, 34.0
    wz = top_z + 0.3
    base.box("GEO-Luna_Patio_Floor", (pw, pd, 0.25), (px, py, wz + 0.12), mats["sand"], "city", 4.0, 0.01)
    base.wall_x("GEO-Luna_Patio_N", px - pw / 2, px + pw / 2, py + pd / 2, wz, 3.4, 1.3, mats["adobe"], [(px, 5.0)], "city")
    base.wall_x("GEO-Luna_Patio_S", px - pw / 2, px + pw / 2, py - pd / 2, wz, 3.4, 1.3, mats["adobe"], [], "city")
    base.wall_y("GEO-Luna_Patio_W", px - pw / 2, py - pd / 2, py + pd / 2, wz, 3.4, 1.3, mats["adobe"], [], "city")
    base.wall_y("GEO-Luna_Patio_E", px + pw / 2, py - pd / 2, py + pd / 2, wz, 3.4, 1.3, mats["adobe"], [], "city")
    frieze("GEO-Luna_Patio_Relief_S", px - pw / 2 + 1.5, px + pw / 2 - 1.5, py - pd / 2 + 0.65, wz + 0.5, wz + 3.0, REG_DIAMONDS, mats["frieze"], 1)
    frieze("GEO-Luna_Patio_Relief_W", py - pd / 2 + 1.5, py + pd / 2 - 1.5, px - pw / 2 + 0.65, wz + 0.5, wz + 3.0, REG_DIAMONDS, mats["frieze"], 1, "y")
    frieze("GEO-Luna_Patio_Relief_E", py - pd / 2 + 1.5, py + pd / 2 - 1.5, px + pw / 2 - 0.65, wz + 0.5, wz + 3.0, REG_DIAMONDS, mats["frieze"], -1, "y")
    for i, x in enumerate((px - 12, px, px + 12)):
        base.box(f"GEO-Luna_Patio_Bench_{i}", (7.0, 1.6, 0.6), (x, py - pd / 2 + 2.2, wz + 0.3), mats["plaster_red"], "props", 2.0, 0.015, True)

    # Afloramiento rocoso en un recinto al sureste de la cima (posición aproximada).
    rx, ry = LUNA_X + 27, -12.0
    base.wall_x("GEO-Luna_Rock_Court_N", rx - 12, rx + 12, ry + 11, wz, 2.6, 1.0, mats["adobe"], [(rx - 4, 3.5)], "city")
    base.wall_x("GEO-Luna_Rock_Court_S", rx - 12, rx + 12, ry - 11, wz, 2.6, 1.0, mats["adobe"], [], "city")
    base.wall_y("GEO-Luna_Rock_Court_E", rx + 12, ry - 11, ry + 11, wz, 2.6, 1.0, mats["adobe"], [], "city")
    rock_mesh("GEO-Luna_Rock_Outcrop", rx + 2, ry - 1, wz - 0.5, 7.0, 8.5, mats["stone"], "city", 3, False)
    for i in range(6):
        a = i / 6 * math.tau
        rock_mesh(f"GEO-Luna_Rock_Small_{i}", rx + 2 + math.cos(a) * 8, ry - 1 + math.sin(a) * 6.5, wz, rng.uniform(0.7, 1.5), rng.uniform(0.5, 1.0), mats["stone"], "props", 1)

    # Masa posterior erosionada (fases tardías y ladera de Cerro Blanco).
    heightfield("GEO-Luna_Mound_Back", LUNA_X - 76, LUNA_X + 121, -112, LUNA_BACK + 10, 1.8, luna_back_height, mats["eroded"])

    # Templo Nuevo esquemático al este (volumen inferido).
    tx, ty = LUNA_X + 92, -6.0
    for i, (w, d) in enumerate(((58, 52), (48, 42), (36, 30))):
        base.box(f"GEO-Luna_TemploNuevo_Tier_{i}", (w, d, 4.0), (tx, ty, 2.0 + i * 4.0), mats["eroded"], "city", 5.0, 0.05)
    base.stairs("GEO-Luna_TemploNuevo_Stairs", (tx, ty + 26, 0.0), 6.0, 1.2, 0.5, 8, "y", mats["eroded"])

    # Plaza 1 al pie de la fachada norte.
    plaza_y0, plaza_y1 = FACADE_Y + 1, FACADE_Y + 80
    plaza_x0, plaza_x1 = LUNA_X - 56, LUNA_X + 56
    base.box("GEO-Luna_Plaza_Floor", (plaza_x1 - plaza_x0, plaza_y1 - plaza_y0, 0.12), (LUNA_X, (plaza_y0 + plaza_y1) / 2, -0.02), mats["sand"], "city", 5.0, 0.01)
    base.wall_x("GEO-Luna_Plaza_N", plaza_x0, plaza_x1, plaza_y1, 0.3, 3.0, 1.6, mats["adobe"], [(LUNA_X - 20, 6.0)], "city")
    base.wall_y("GEO-Luna_Plaza_W", plaza_x0, plaza_y0, plaza_y1, 0.3, 3.0, 1.6, mats["adobe"], [(plaza_y0 + 45, 5.0)], "city")
    base.wall_y("GEO-Luna_Plaza_E", plaza_x1 + 7, plaza_y0 + 10, plaza_y1, 0.3, 3.0, 1.6, mats["adobe"], [], "city")
    base.box("GEO-Luna_Plaza_Dais", (24.0, 9.0, 0.9), (LUNA_X, FACADE_Y + 6.5, 0.45), mats["plaster"], "city", 3.0, 0.02)
    for i in range(5):
        base.box(f"GEO-Luna_Plaza_Step_{i}", (14.0, 0.8, 0.18 * (i + 1)), (LUNA_X, FACADE_Y + 11.4 + (4 - i) * 0.8, 0.09 * (i + 1)), mats["plaster"], "props", 2.0, 0.01, True)
    return plaza_x0, plaza_x1, plaza_y0, plaza_y1


# --------------------------------------------------------------------------
# Huaca del Sol
# --------------------------------------------------------------------------


def huaca_del_sol(mats):
    heightfield("GEO-Sol_Conserved", SOL_X0 - 8, SOL_X1 + 8, SOL_Y0 - 8, SOL_Y1 + 8, 1.6, sol_height, mats["eroded"])
    # Huella original estimada (capa de referencia): no se reconstruye el volumen.
    t = 1.2
    strip = mats["reference"]
    cx, cy = (SOL_X0 + SOL_X1) / 2, (SOL_Y0 + SOL_Y1) / 2
    w, d = SOL_X1 - SOL_X0, SOL_Y1 - SOL_Y0
    for name, size, loc in (
        ("N", (w, t, 0.25), (cx, SOL_Y1, 0)),
        ("S", (w, t, 0.25), (cx, SOL_Y0, 0)),
        ("W", (t, d, 0.25), (SOL_X0, cy, 0)),
        ("E", (t, d, 0.25), (SOL_X1, cy, 0)),
    ):
        x, y, _ = loc
        base.box(f"GEO-Sol_Footprint_{name}", size, (x, y, terrain_height(x, y) + 0.5), strip, "reference", 4.0, 0.0)
    for i in range(14):
        y = SOL_Y0 + (i + 0.5) * d / 14
        base.box(f"GEO-Sol_Footprint_Post_{i}", (0.5, 0.5, 2.2), (SOL_X0, y, terrain_height(SOL_X0, y) + 1.1), strip, "reference", 1.0, 0.0)
    # Derrubios al pie del corte oeste.
    for i in range(28):
        y = rng.uniform(SOL_Y0 + 10, SOL_Y1 - 10)
        x = sol_cut(y) - rng.uniform(22, 40)
        rock_mesh(f"GEO-Sol_Debris_{i}", x, y, terrain_height(x, y), rng.uniform(1.0, 2.6), rng.uniform(0.5, 1.2), mats["eroded"], "props", 1)


# --------------------------------------------------------------------------
# Núcleo urbano
# --------------------------------------------------------------------------


def compound(name, x, y, w, d, mats, workshop=False):
    h = rng.uniform(1.3, 2.3)
    t = 0.75
    z = terrain_height(x, y) - 0.2
    base.box(f"{name}_Floor", (w, d, 0.2), (x, y, z + 0.3), mats["sand"], "city", 4.0, 0.0)
    door = rng.choice(("N", "S", "E", "W"))
    def openings(side, center):
        return [(center + rng.uniform(-w / 5, w / 5), 1.6)] if side == door else []
    base.wall_x(f"{name}_N", x - w / 2, x + w / 2, y + d / 2, z, h, t, mats["adobe"], openings("N", x), "city")
    base.wall_x(f"{name}_S", x - w / 2, x + w / 2, y - d / 2, z, h, t, mats["adobe"], openings("S", x), "city")
    base.wall_y(f"{name}_W", x - w / 2, y - d / 2, y + d / 2, z, h, t, mats["adobe"], openings("W", y), "city")
    base.wall_y(f"{name}_E", x + w / 2, y - d / 2, y + d / 2, z, h, t, mats["adobe"], openings("E", y), "city")
    split = rng.uniform(-0.2, 0.2) * w
    base.wall_y(f"{name}_Inner", x + split, y - d / 2, y + d / 2, z, h * 0.85, 0.55, mats["adobe"], [(y + rng.uniform(-d / 4, d / 4), 1.4)], "city", True)
    if rng.random() < 0.6:
        base.wall_x(f"{name}_Room", x + split, x + w / 2, y + rng.uniform(-d / 5, d / 5), z, h * 0.8, 0.5, mats["adobe"], [(x + split + (w / 2 - split) / 2, 1.2)], "city", True)
    base.box(f"{name}_Bench", (w * 0.35, 1.1, 0.45), (x - w / 4, y + d / 2 - 1.2, z + 0.42), mats["plaster"], "props", 2.0, 0.01, True)
    if workshop:
        for i in range(rng.randint(3, 6)):
            jx = x - w / 2 + 1.6 + i * 1.1
            jy = y - d / 2 + 1.5
            base.cylinder(f"{name}_Jar_{i}", 0.34, 0.75, (jx, jy, z + 0.6), mats["clay"], "props", 10, True)


def urban_core(mats):
    count = 0
    x = -178.0
    while x < 112:
        w = rng.uniform(15, 24)
        y = -64.0
        while y < 122:
            d = rng.uniform(13, 21)
            cx, cy = x + w / 2, y + d / 2
            avenue = abs(cy - 30) < 8 + d / 2
            if not avenue and rng.random() < 0.72:
                compound(f"GEO-Urban_Compound_{count}", cx, cy, w, d, mats, workshop=rng.random() < 0.3)
                count += 1
            y += d + rng.uniform(4.5, 6.5)
        x += w + rng.uniform(4.5, 6.5)
    # Calle principal entre ambas huacas.
    base.box("GEO-Urban_Avenue", (330.0, 9.0, 0.12), (-30.0, 30.0, terrain_height(-30, 30) + 0.06), mats["stone"], "props", 6.0, 0.0)
    # Canal de riego al norte (trazo inferido).
    y = 150.0
    base.box("GEO-Urban_Canal_Water", (520.0, 2.6, 0.1), (-150.0, y, terrain_height(-150, y) - 0.35), mats["water"], "props", 6.0, 0.0)
    for side in (-1, 1):
        base.box(f"GEO-Urban_Canal_Bank_{side}", (520.0, 1.0, 0.6), (-150.0, y + side * 1.9, terrain_height(-150, y) + 0.0), mats["eroded"], "props", 4.0, 0.02, True)
    return count


# --------------------------------------------------------------------------
# Escena
# --------------------------------------------------------------------------


def river(mats):
    verts, faces = [], []
    ys = [-750 + i * 15 for i in range(101)]
    for j, y in enumerate(ys):
        c = river_center(y)
        verts.append((c - 14, y, -2.6))
        verts.append((c + 14, y, -2.6))
        if j:
            a = (j - 1) * 2
            faces.append((a, a + 1, a + 3, a + 2))
    mesh = bpy.data.meshes.new("MESH-Moche_River")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("GEO-Moche_River", mesh)
    base.bucket("Props").objects.link(obj)
    obj.data.materials.append(mats["water"])
    obj["layer"] = "props"
    obj["lod1_exclude"] = False
    base.uv_cube(obj, 20.0)


def vegetation(mats):
    for i in range(46):
        y = rng.uniform(-680, 680)
        x = river_center(y) + rng.choice((-1, 1)) * rng.uniform(22, 70)
        base.tree(f"GEO-Moche_Tree_River_{i}", x, y, terrain_height(x, y), rng.uniform(0.8, 1.3), mats, lod1_exclude=(i % 2 == 1))
    placed = 0
    while placed < 26:
        x, y = rng.uniform(-650, 650), rng.uniform(-650, 650)
        if -380 < x < 340 and -130 < y < 200:
            continue
        if math.hypot(x - HILL[0], y - HILL[1]) < HILL_R * 0.8:
            continue
        base.tree(f"GEO-Moche_Tree_{placed}", x, y, terrain_height(x, y), rng.uniform(0.7, 1.1), mats, lod1_exclude=(placed % 2 == 1))
        placed += 1
    for i in range(70):
        a = rng.uniform(0, math.tau)
        r = rng.uniform(40, HILL_R * 0.92)
        x, y = HILL[0] + math.cos(a) * r, HILL[1] + math.sin(a) * r
        if y > -40 and x < 330:
            continue
        rock_mesh(f"GEO-Moche_HillRock_{i}", x, y, terrain_height(x, y) - 0.3, rng.uniform(1.2, 4.5), rng.uniform(0.6, 2.2), mats["stone"], "props", 1)


def lights_and_cameras(scene):
    sun_data = bpy.data.lights.new("LGT-Moche_Sun", "SUN")
    sun_data.energy = 4.2
    sun_data.angle = math.radians(4)
    sun_data.color = (1.0, 0.84, 0.66)
    sun = bpy.data.objects.new("LGT-Moche_Sun", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(42), math.radians(-10), math.radians(-150))
    fill_data = bpy.data.lights.new("LGT-Moche_Fill", "AREA")
    fill_data.energy = 1400
    fill_data.shape = "DISK"
    fill_data.size = 400
    fill_data.color = (0.58, 0.72, 0.92)
    fill = bpy.data.objects.new("LGT-Moche_Fill", fill_data)
    scene.collection.objects.link(fill)
    fill.location = (0, 320, 200)
    fill.rotation_euler = (Vector((0, 0, 10)) - fill.location).to_track_quat("-Z", "Y").to_euler()

    camera_defs = {
        "Hero": ((-150, 560, 230), (-40, 0, 4), 30),
        "Tour1": ((-60, 360, 120), (60, -40, 18), 36),
        "Tour2": ((-520, 150, 46), (-300, 10, 12), 38),
        "Tour3": ((-80, 120, 34), (-20, 30, 0), 38),
        "Tour4": ((214, 205, 30), (200, 62, 8), 40),
        "Tour5": ((168, 84, 5), (206, 48, 11), 46),
        "Tour6": ((268, 52, 50), (205, -6, 24), 40),
    }
    for name, (pos, target, lens) in camera_defs.items():
        cam_data = bpy.data.cameras.new(f"CAM-Moche_{name}")
        cam_data.lens = lens
        cam_data.clip_end = 4000
        cam = bpy.data.objects.new(f"CAM-Moche_{name}", cam_data)
        scene.collection.objects.link(cam)
        cam.location = pos
        cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = bpy.data.objects["CAM-Moche_Hero"]
    return camera_defs


def main():
    scene = base.clean_scene()
    scene.world.name = "WORLD-Moche"
    scene_collections(scene)
    mats = make_materials()
    terrain(mats)
    river(mats)
    huaca_de_la_luna(mats)
    huaca_del_sol(mats)
    compounds = urban_core(mats)
    vegetation(mats)

    for i, (x, y) in enumerate(((190, 72), (206, 66), (224, 96), (-20, 34), (-60, 28), (-250, 40), (-410, 120), (196, 4))):
        z = FACADE_H + 0.45 if (x, y) == (196, 4) else terrain_height(x, y) + 0.15
        if 144 < x < 256 and 51 < y < 130:
            z = 0.05
        human(f"GEO-Moche_Human_{i}", x, y, z, mats)

    # Los vanos de muros en ruina no llevan dintel.
    for obj in list(bpy.data.objects):
        if "_lintel_" in obj.name:
            bpy.data.objects.remove(obj, do_unlink=True)

    for obj in list(bpy.data.objects):
        if obj.type != "MESH" or obj.get("layer") != "city":
            continue
        if not any(key in obj.name for key in ("Plaza_N", "Plaza_W", "Plaza_E", "Patio_", "Rock_Court")):
            continue
        adobe_courses(obj, mats, 200)

    camera_defs = lights_and_cameras(scene)
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.42, 0.52, 0.62, 1.0)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90
    scene.render.filepath = PREVIEW
    if os.environ.get("MOCHE_SKIP_RENDER") != "1":
        bpy.ops.render.render(write_still=True)

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    tris = 0
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            tris += len(obj.data.loop_triangles)
    print("MOCHE_HIGHPOLY_OK", OUT_BLEND, PREVIEW, "compounds", compounds, "tris", tris)
    print("MOCHE_CAMERAS", json.dumps({k: {"position": v[0], "target": v[1], "lens": v[2]} for k, v in camera_defs.items()}))


if __name__ == "__main__":
    main()
