"""Genera el preview v0.1 de Pachacamac como escena Blender.

Uso:
  blender --background --python scripts/pachacamac/build_pachacamac_highpoly.py

Alcance: núcleo monumental del santuario. Templo del Sol sobre su promontorio
frente al mar, Templo Viejo, Templo Pintado, Plaza de los Peregrinos,
Acllawasi, primera muralla, un tramo de la calle Norte-Sur y una pirámide con
rampa con su patio, más pirámides esquemáticas. No se modelan las ~500 ha.

Medidas publicadas: Templo del Sol ~20 m sobre el promontorio, cinco
plataformas, frente oeste con hornacinas (Mincul, Wikipedia); Templo Viejo
150 x 123 x 20 m con patio de 60 x 50 m (Franco y Paredes 2005); Templo
Pintado ~100 x 50 m con terrazas de ~1 m y murales en el frente noroeste;
rampa de la pirámide III de 10 x 3,4 m (Eeckhout 1999). Las posiciones
relativas, la Plaza de los Peregrinos, el Acllawasi y las murallas son
lecturas de conjunto inferidas. Los murales son motivos propios.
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

OUT_BLEND = os.path.join(ROOT, "blender", "pachacamac", "pachacamac_highpoly_v0.1.blend")
PREVIEW = os.environ.get("PACHA_PREVIEW", "/tmp/pachacamac_highpoly_v0.1.jpg")
SEED = 6107
TERRAIN_SIZE = 2000.0
TERRAIN_C = (100.0, 250.0)
TERRAIN_N = 170
rng = random.Random(SEED)
noise = moche.noise

# Templo del Sol sobre el promontorio más alto, al suroeste del santuario.
SOL = (0.0, 0.0)
HILL_TOP = 20.0
COAST_X = -560.0
RIVER_Y = -540.0

# Atlas de murales (cuatro registros, de abajo arriba).
REG_FIGURES, REG_FISH, REG_PLANTS, REG_WAVES = range(4)


def scene_collections(scene):
    for name in ("City", "Terrain", "Props", "Reference"):
        col = bpy.data.collections.new(f"COL-Pachacamac_{name}")
        scene.collection.children.link(col)
    base.bucket = lambda name: bpy.data.collections[f"COL-Pachacamac_{name}"]


# --------------------------------------------------------------------------
# Terreno
# --------------------------------------------------------------------------


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def river_center(x):
    return RIVER_Y + 28 * math.sin(x * 0.005 + 0.4) + 12 * math.sin(x * 0.017)


def hill_height(x, y):
    # Promontorio alargado norte-sur con cima aplanada.
    d = math.hypot((x - SOL[0]) / 1.0, (y - SOL[1]) / 1.25)
    h = HILL_TOP * smooth((235 - d) / 120) * (1 + 0.12 * noise(x, y, 0.035))
    # Lomas bajas del sector noreste (donde se asientan pirámides).
    for cx, cy, r, hh in ((640, 880, 170, 6.0), (300, 650, 140, 3.0), (820, 520, 160, 4.0)):
        h += hh * smooth((r - math.hypot(x - cx, y - cy)) / r)
    return h


def terrain_height(x, y):
    z = -0.6 + 0.4 * noise(x, y, 0.01) + 0.15 * noise(x + 70, y - 20, 0.05)
    z += hill_height(x, y) * (1 + 0.05 * noise(x, y, 0.04))
    if x < COAST_X:
        z -= (COAST_X - x) * 0.035
    dr = abs(y - river_center(x))
    if dr < 40:
        z -= 2.6 * (1 - (dr / 40) ** 2)
    edge = max(abs(x - TERRAIN_C[0]), abs(y - TERRAIN_C[1]))
    if edge > 820 and x > COAST_X:
        z += 0.06 * (edge - 820)
    return z


def terrain(mats):
    n = TERRAIN_N
    size = TERRAIN_SIZE
    cx, cy = TERRAIN_C
    verts, faces = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x = cx - size / 2 + size * i / n
            y = cy - size / 2 + size * j / n
            verts.append((x, y, terrain_height(x, y)))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            faces.append((a, a + 1, a + n + 2, a + n + 1))
    mesh = bpy.data.meshes.new("MESH-Pachacamac_Terrain")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("GEO-Pachacamac_Terrain", mesh)
    base.bucket("Terrain").objects.link(obj)
    for key in ("sand", "field"):
        obj.data.materials.append(mats[key])
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        poly.use_smooth = True
        c = poly.center
        if c.y < river_center(c.x) + 150 and c.x > COAST_X + 40 and noise(c.x * 2, c.y * 2, 0.03) > -0.5:
            poly.material_index = 1
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv = ((co.x - cx + size / 2) / 24.0, (co.y - cy + size / 2) / 24.0)
    obj["layer"] = "terrain"
    obj["lod1_exclude"] = False
    # El promontorio va en una malla fina propia: se quitan aquí sus caras.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    drop = [f for f in bm.faces if promontory_d(f.calc_center_median().x, f.calc_center_median().y) < 212]
    bmesh.ops.delete(bm, geom=drop, context="FACES")
    bm.to_mesh(mesh)
    bm.free()
    return obj


def promontory_d(x, y):
    return math.hypot(x - SOL[0], (y - SOL[1]) / 1.25)


def promontory(mats):
    """Promontorio rocoso del Templo del Sol, con malla más fina que el valle."""
    step = 4.0
    rx, ry = 236.0, 236.0 * 1.25
    nx, ny = int(2 * rx / step), int(2 * ry / step)
    verts, faces, idx = [], [], {}
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = SOL[0] - rx + i * step, SOL[1] - ry + j * step
            idx[(i, j)] = len(verts)
            rough = 0.35 * noise(x * 3, y * 3, 0.12) * min(1.0, hill_height(x, y) / 4)
            verts.append((x, y, terrain_height(x, y) + rough + 0.04))
    mats_idx = []
    for j in range(ny):
        for i in range(nx):
            cx, cy = SOL[0] - rx + (i + 0.5) * step, SOL[1] - ry + (j + 0.5) * step
            if promontory_d(cx, cy) > 226:
                continue
            faces.append((idx[(i, j)], idx[(i + 1, j)], idx[(i + 1, j + 1)], idx[(i, j + 1)]))
            h = hill_height(cx, cy)
            mats_idx.append(1 if 3.0 < h < HILL_TOP - 0.9 else 0)
    mesh = bpy.data.meshes.new("MESH-Pachacamac_Promontory")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("GEO-Pachacamac_Promontory", mesh)
    base.bucket("Terrain").objects.link(obj)
    obj.data.materials.append(mats["sand"])
    obj.data.materials.append(mats["rock"])
    uv = mesh.uv_layers.new(name="UVMap")
    for poly, m in zip(mesh.polygons, mats_idx):
        poly.use_smooth = True
        poly.material_index = m
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv = ((co.x + 1000) / 24.0, (co.y + 1000) / 24.0)
    obj["layer"] = "terrain"
    obj["lod1_exclude"] = False
    return obj


def sea_and_river(mats):
    base.box("GEO-Pachacamac_Sea", (2600.0, 3200.0, 0.1), (COAST_X - 1300.0 + 40, TERRAIN_C[1], -1.6), mats["sea"], "terrain", 40.0, 0.0)
    verts, faces = [], []
    xs = [COAST_X - 60 + i * 15 for i in range(int((TERRAIN_C[0] + 1000 - COAST_X + 60) / 15))]
    for j, x in enumerate(xs):
        c = river_center(x)
        verts.extend([(x, c - 12, -2.2), (x, c + 12, -2.2)])
        if j:
            a = (j - 1) * 2
            faces.append((a, a + 2, a + 3, a + 1))
    mesh = bpy.data.meshes.new("MESH-Pachacamac_River")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("GEO-Pachacamac_River", mesh)
    base.bucket("Props").objects.link(obj)
    obj.data.materials.append(mats["water"])
    obj["layer"] = "props"
    obj["lod1_exclude"] = False
    base.uv_cube(obj, 20.0)


# --------------------------------------------------------------------------
# Materiales
# --------------------------------------------------------------------------


def mural_atlas(size=2048):
    """Atlas de murales propios: figuras, peces, plantas y olas."""
    w, h = size, size // 4
    u = (np.arange(w, dtype=np.float32) + 0.5) / w * 4.0
    v = (np.arange(h, dtype=np.float32) + 0.5) / h
    X, Y = np.meshgrid(u, v)
    cx = X - np.floor(X)
    cy = Y
    red = np.array((0.58, 0.14, 0.09), np.float32)
    ochre = np.array((0.84, 0.64, 0.24), np.float32)
    white = np.array((0.88, 0.84, 0.74), np.float32)
    black = np.array((0.10, 0.08, 0.07), np.float32)
    grey = np.array((0.42, 0.46, 0.46), np.float32)
    regs = []

    def new(bg):
        rgb = np.empty((h, w, 3), np.float32)
        rgb[:] = bg
        return rgb, np.zeros((h, w), np.float32)

    # 0: figuras de perfil sobre fondo rojo (silueta geométrica propia).
    rgb, hg = new(red)
    body = (np.abs(cx - 0.5) < 0.12) & (cy > 0.24) & (cy < 0.62)
    head = ((cx - 0.53) ** 2 + (cy - 0.72) ** 2) < 0.08 ** 2
    eye = ((cx - 0.57) ** 2 + (cy - 0.73) ** 2) < 0.018 ** 2
    staff = (np.abs(cx - 0.72) < 0.02) & (cy > 0.16) & (cy < 0.8)
    arm = (cy > 0.5) & (cy < 0.55) & (cx > 0.5) & (cx < 0.72)
    legs = (np.abs(np.abs(cx - 0.5) - 0.07) < 0.035) & (cy > 0.12) & (cy <= 0.24)
    for m, c, l in ((staff, black, 0.6), (arm, ochre, 0.8), (body | legs, ochre, 0.9), (body & (cy > 0.4) & (cy < 0.46), black, 0.9), (head, ochre, 1.0), (eye, black, 1.0)):
        rgb[m] = c
        hg[m] = l
    regs.append((rgb, hg))

    # 1: peces en hilera.
    rgb, hg = new(ochre)
    fish = ((cx - 0.45) / 0.26) ** 2 + ((cy - 0.5) / 0.16) ** 2 < 1
    tail = (cx > 0.68) & (cx < 0.86) & (np.abs(cy - 0.5) < (cx - 0.68) * 1.3)
    feye = ((cx - 0.3) ** 2 + (cy - 0.54) ** 2) < 0.025 ** 2
    stripe = fish & (np.abs(cx - 0.47) < 0.03)
    for m, c, l in ((fish | tail, red, 0.8), (stripe, white, 0.9), (feye, black, 1.0)):
        rgb[m] = c
        hg[m] = l
    regs.append((rgb, hg))

    # 2: plantas (tallo y hojas alternas).
    rgb, hg = new(white)
    stem = (np.abs(cx - 0.5) < 0.025) & (cy > 0.12) & (cy < 0.86)
    leaves = np.zeros_like(stem)
    for k, yy in enumerate((0.3, 0.45, 0.6, 0.75)):
        side = 1 if k % 2 == 0 else -1
        lx = 0.5 + side * 0.13
        leaves |= ((cx - lx) / 0.13) ** 2 + ((cy - yy) / 0.05) ** 2 < 1
    bud = ((cx - 0.5) ** 2 + (cy - 0.88) ** 2) < 0.05 ** 2
    for m, c, l in ((stem, black, 0.7), (leaves, grey, 0.8), (bud, red, 1.0)):
        rgb[m] = c
        hg[m] = l
    regs.append((rgb, hg))

    # 3: olas escalonadas.
    rgb, hg = new(red)
    line = 0.5 + 0.2 * np.sign(np.sin(cx * math.tau)) * (np.abs(np.sin(cx * math.tau)) ** 0.3)
    m = cy < line
    rgb[m] = white
    hg[m] = 0.7
    m = cy < 0.15
    rgb[m] = black
    hg[m] = 0.4
    regs.append((rgb, hg))

    for rgb, hg in regs:
        rgb[(cy < 0.07) | (cy > 0.93)] = white
        hg[(cy < 0.07) | (cy > 0.93)] = 1.0
    rgb = np.concatenate([r for r, _ in regs], axis=0)
    hg = np.concatenate([g for _, g in regs], axis=0)
    wear = base.fbm(size, 6, SEED + 90, 4).T
    grain = base.fbm(size, 48, SEED + 91, 2).T
    adobe = np.stack([0.50 + 0.12 * grain, 0.40 + 0.10 * grain, 0.30 + 0.07 * grain], axis=-1)
    lost = np.clip((wear - 0.55) * 4.0, 0, 1)[:, :, None]
    rgb = rgb * (0.85 + 0.15 * grain[:, :, None])
    rgb = rgb * (1 - lost) + adobe * lost
    hg = hg * (1 - lost[:, :, 0] * 0.8) + 0.15 * grain
    diffuse = base.image("IMG-Pachacamac_Mural_diffuse", rgb)
    gy, gx = np.gradient(hg)
    nx, ny, nz = -gx * 9.0, -gy * 9.0, np.ones_like(hg)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    normal = np.stack([(nx / length) * 0.5 + 0.5, (ny / length) * 0.5 + 0.5, (nz / length) * 0.5 + 0.5], axis=-1)
    return diffuse, base.image("IMG-Pachacamac_Mural_normal", normal, True)


def make_materials():
    adobe = base.texture_set("Adobe", SEED, (0.46, 0.36, 0.26), (0.68, 0.56, 0.42), "stone", 2048)
    eroded = base.texture_set("AdobeEroded", SEED + 7, (0.44, 0.36, 0.27), (0.64, 0.55, 0.43), "stone", 2048)
    red = base.texture_set("RedPlaster", SEED + 11, (0.42, 0.13, 0.08), (0.62, 0.24, 0.14), "stone", 1024)
    sand = base.texture_set("Sand", SEED + 20, (0.52, 0.45, 0.33), (0.72, 0.64, 0.49), "stone", 2048)
    rock = base.texture_set("Rock", SEED + 30, (0.32, 0.29, 0.25), (0.56, 0.50, 0.42), "stone", 1024)
    field = base.texture_set("Field", SEED + 40, (0.20, 0.26, 0.11), (0.38, 0.42, 0.20), "ground", 1024)
    sillar = base.texture_set("Sillar", SEED + 50, (0.58, 0.44, 0.40), (0.76, 0.62, 0.56), "stone", 1024)
    mural_d, mural_n = mural_atlas()
    mats = {
        "adobe": base.material("MAT-Pachacamac_Adobe", *adobe),
        "eroded": base.material("MAT-Pachacamac_AdobeEroded", *eroded),
        "red": base.material("MAT-Pachacamac_RedPlaster", *red),
        "sand": base.material("MAT-Pachacamac_Sand", *sand),
        "rock": base.material("MAT-Pachacamac_Rock", *rock),
        "field": base.material("MAT-Pachacamac_Field", *field),
        "sillar": base.material("MAT-Pachacamac_Sillar", *sillar),
        "mural": base.material("MAT-Pachacamac_Mural", mural_d, None, mural_n, roughness_value=0.84),
        "niche": base.material("MAT-Pachacamac_Niche", color=(0.12, 0.06, 0.04, 1.0), roughness_value=0.95),
        "plaster": base.material("MAT-Pachacamac_Plaster", color=(0.44, 0.37, 0.29, 1.0), roughness_value=0.9),
        "sea": base.material("MAT-Pachacamac_Sea", color=(0.05, 0.16, 0.22, 1.0), roughness_value=0.15),
        "water": base.material("MAT-Pachacamac_Water", color=(0.07, 0.18, 0.18, 1.0), roughness_value=0.2),
        "wood": base.material("MAT-Pachacamac_Wood", color=(0.18, 0.11, 0.06, 1.0), roughness_value=0.9),
        "leaf": base.material("MAT-Pachacamac_Leaf", color=(0.13, 0.22, 0.08, 1.0), roughness_value=0.92),
        "leaf_dark": base.material("MAT-Pachacamac_LeafDark", color=(0.06, 0.13, 0.04, 1.0), roughness_value=0.94),
        "clay": base.material("MAT-Pachacamac_Clay", color=(0.45, 0.26, 0.15, 1.0), roughness_value=0.8),
        "reference": base.material("MAT-Pachacamac_Reference", color=(0.62, 0.80, 0.86, 1.0), roughness_value=0.6),
    }
    mats["stone"] = mats["rock"]
    for img in bpy.data.images:
        img.name = img.name.replace("IMG-Aypate_", "IMG-Pachacamac_")
    return mats


# --------------------------------------------------------------------------
# Primitivas
# --------------------------------------------------------------------------


def frustum(name, cx, cy, w, d, z0, h, mat, batter=0.5, layer="city", bevel=0.05):
    b, t = (w / 2, d / 2), (w / 2 - batter, d / 2 - batter)
    verts = [
        (cx - b[0], cy - b[1], z0), (cx + b[0], cy - b[1], z0), (cx + b[0], cy + b[1], z0), (cx - b[0], cy + b[1], z0),
        (cx - t[0], cy - t[1], z0 + h), (cx + t[0], cy - t[1], z0 + h), (cx + t[0], cy + t[1], z0 + h), (cx - t[0], cy + t[1], z0 + h),
    ]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return moche.mesh_obj(name, verts, faces, mat, layer, bevel, 5.0)


def wall_segment(name, p0, p1, h, t, mat, piece=40.0, layer="city"):
    """Muro recto entre dos puntos que sigue el terreno por tramos."""
    (x0, y0), (x1, y1) = p0, p1
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(math.ceil(length / piece)))
    dx, dy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = -dy * t / 2, dx * t / 2
    for i in range(n):
        ax, ay = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
        bx, by = x0 + (x1 - x0) * (i + 1) / n, y0 + (y1 - y0) * (i + 1) / n
        ax -= dx * 0.4
        ay -= dy * 0.4
        za, zb = terrain_height(ax, ay), terrain_height(bx, by)
        zlo = min(za, zb) - 0.8
        top = max(za, zb) + h
        verts = [
            (ax - nx, ay - ny, zlo), (bx - nx, by - ny, zlo), (bx + nx, by + ny, zlo), (ax + nx, ay + ny, zlo),
            (ax - nx * 0.7, ay - ny * 0.7, top), (bx - nx * 0.7, by - ny * 0.7, top), (bx + nx * 0.7, by + ny * 0.7, top), (ax + nx * 0.7, ay + ny * 0.7, top),
        ]
        faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        moche.mesh_obj(f"{name}_{i}", verts, faces, mat, layer, 0.04, 3.0)


def ramp_x(name, y, x_low, x_high, z_low, z_high, width, mat):
    hw = width / 2
    verts = [
        (x_low, y - hw, z_low), (x_low, y + hw, z_low), (x_high, y + hw, z_low), (x_high, y - hw, z_low),
        (x_high, y + hw, z_high), (x_high, y - hw, z_high),
    ]
    faces = [(0, 3, 2, 1), (0, 1, 4, 5), (1, 2, 4), (0, 5, 3), (3, 5, 4, 2)]
    return moche.mesh_obj(name, verts, faces, mat, "city", 0.02, 3.0)


def niche(name, x, y, z, w_bottom, w_top, h, mat, axis="y", facing=-1):
    """Hornacina trapezoidal como panel oscuro sobre una cara vertical."""
    off = 0.06 * facing
    if axis == "y":
        verts = [(x + off, y - w_bottom / 2, z), (x + off, y + w_bottom / 2, z), (x + off, y + w_top / 2, z + h), (x + off, y - w_top / 2, z + h)]
        face = (0, 1, 2, 3) if facing > 0 else (3, 2, 1, 0)
    else:
        verts = [(x - w_bottom / 2, y + off, z), (x + w_bottom / 2, y + off, z), (x + w_top / 2, y + off, z + h), (x - w_top / 2, y + off, z + h)]
        face = (3, 2, 1, 0) if facing > 0 else (0, 1, 2, 3)
    mesh = bpy.data.meshes.new(f"MESH-{name}")
    mesh.from_pydata(verts, [], [face])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    base.bucket("Props").objects.link(obj)
    obj.data.materials.append(mat)
    obj["layer"] = "props"
    obj["lod1_exclude"] = False
    base.uv_cube(obj, 2.0)
    return obj


def human(name, x, y, z, mats):
    moche.human(name, x, y, z, mats)


# --------------------------------------------------------------------------
# Monumentos
# --------------------------------------------------------------------------


def templo_del_sol(mats):
    sx, sy = SOL
    base_z = HILL_TOP - 6.0
    levels = [  # (ancho E-O, largo N-S, altura visible)
        (150.0, 200.0, 6.0 + 5.0),
        (126.0, 172.0, 4.0),
        (102.0, 144.0, 4.0),
        (80.0, 116.0, 4.0),
        (58.0, 86.0, 3.0),
    ]
    z = base_z
    tops = []
    for i, (w, d, h) in enumerate(levels):
        cx = sx + i * 2.5  # el conjunto se recuesta hacia el este; el frente oeste da al mar
        mat = mats["red"]
        frustum(f"GEO-Sol_Platform_{i}", cx, sy, w, d, z, h, mat, 0.6)
        if i == 0:
            frustum("GEO-Sol_StoneBase", cx, sy, w + 1.2, d + 1.2, z, 6.6, mats["rock"], 0.3)
        # Hornacinas trapezoidales en el frente oeste.
        face_x = cx - w / 2 + 0.3
        zn = z + h - 3.0 if i == 0 else z + 0.7
        count = int((d - 16) / 5.5)
        for k in range(count):
            y = sy - (d - 16) / 2 + (k + 0.5) * (d - 16) / count
            niche(f"GEO-Sol_Niche_{i}_{k}", face_x, y, zn, 1.7, 1.15, 2.2, mats["niche"], "y", -1)
        z += h
        tops.append((cx, w, d, z))
    cx, w, d, top = tops[-1]
    base.box("GEO-Sol_Top_Floor", (w - 4, d - 4, 0.25), (cx, sy, top + 0.12), mats["sand"], "city", 5.0, 0.01)
    # Recintos superiores (planta inferida).
    base.wall_x("GEO-Sol_Shrine_N", cx - 22, cx + 22, sy + 24, top, 3.0, 1.1, mats["red"], [(cx + 8, 3.0)], "city")
    base.wall_x("GEO-Sol_Shrine_S", cx - 22, cx + 22, sy - 24, top, 3.0, 1.1, mats["red"], [], "city")
    base.wall_y("GEO-Sol_Shrine_W", cx - 22, sy - 24, sy + 24, top, 3.0, 1.1, mats["red"], [], "city")
    base.wall_y("GEO-Sol_Shrine_E", cx + 22, sy - 24, sy + 24, top, 3.0, 1.1, mats["red"], [(sy, 4.0)], "city")
    base.wall_x("GEO-Sol_Shrine_Inner", cx - 22, cx + 6, sy + 6, top, 2.6, 0.9, mats["red"], [(cx - 8, 2.0)], "city", True)
    for i in range(4):
        base.box(f"GEO-Sol_Shrine_Room_{i}", (10.0, 0.9, 2.6), (cx - 16 + i * 11, sy - 12, top + 1.3), mats["red"], "city", 3.0, 0.02, True)
    # Escalinata este (consolidada en 1963): sube sobre los cuerpos hasta la cima.
    x_start, x_end, steps = 116.0, tops[-1][0] + tops[-1][1] / 2 - 0.5, 38
    run = (x_start - x_end) / steps
    ground = terrain_height(x_start, sy) - 0.5
    for i in range(steps):
        zt = ground + (top - ground) * (i + 1) / steps
        x = x_start - run * (i + 0.5)
        base.box(f"GEO-Sol_Stair_East_{i}", (run, 6.0, zt - base_z), (x, sy, (zt + base_z) / 2), mats["sillar"], "city", 2.0, 0.01)
    return top


def templo_viejo(mats):
    x0, x1, y0, y1 = 185.0, 335.0, 168.0, 291.0
    px0, px1, py0, py1 = 232.0, 292.0, 205.0, 255.0

    def height(x, y):
        d = moche.rect_depth(x, y, x0, x1, y0, y1)
        if d < -4:
            return terrain_height(x, y) - 3.0
        h = moche.stepped(min(20.0, max(d, 0) * 0.55), 4.0)
        h += 0.8 * noise(x * 1.4, y * 1.4, 0.1)
        h -= 2.2 * abs(noise(x * 0.6 + 40, y * 2.2, 0.09)) * min(1.0, max(d, 0) / 10)
        if px0 < x < px1 and py0 < y < py1:
            h = min(h, 12.0 + 0.3 * noise(x, y, 0.2))
        if 222 < y < 234 and x > 300:
            h = min(h, max(0.0, (342 - x) * 0.32))
        if d < 0:
            h = d * 1.0 - 0.8
        return h + terrain_height(x, y) - 0.6

    moche.heightfield("GEO-Viejo_Mound", x0 - 6, x1 + 6, y0 - 6, y1 + 6, 1.5, height, mats["eroded"])
    # Banquetas del patio principal (6 m x 1 m en los lados sur, oeste y noroeste).
    z = 12.0 + terrain_height(262, 230) - 0.6
    base.box("GEO-Viejo_Bench_S", (56.0, 6.0, 1.0), (262, py0 + 3, z + 0.5), mats["adobe"], "city", 3.0, 0.02)
    base.box("GEO-Viejo_Bench_W", (6.0, 44.0, 1.0), (px0 + 3, 230, z + 0.5), mats["adobe"], "city", 3.0, 0.02)


def templo_pintado(mats):
    x0, x1, y0, y1 = 380.0, 480.0, 300.0, 350.0
    zb = min(terrain_height(x, y) for x in (x0, x1) for y in (y0, y1)) - 0.4
    terraces = 10
    for i in range(terraces):
        ax0 = x0 + i * 1.7
        ax1 = x1 - i * 1.7
        ay0 = y0 + i * 0.6
        ay1 = y1 - i * 1.7
        z = zb + i * 1.0
        base.box(f"GEO-Pintado_Terrace_{i}", (ax1 - ax0, ay1 - ay0, 1.0 + (0.6 if i == 0 else 0)), ((ax0 + ax1) / 2, (ay0 + ay1) / 2, z + 0.5 - (0.3 if i == 0 else 0)), mats["red"] if i % 3 == 0 else mats["adobe"], "city", 4.0, 0.03)
        if i < 7:
            reg = (REG_FIGURES, REG_FISH, REG_PLANTS, REG_WAVES)[i % 4]
            moche.frieze(f"GEO-Pintado_Mural_N_{i}", ax0 + 1.0, ax1 - 1.0, ay1, z + 0.12, z + 0.9, reg, mats["mural"], 1)
            moche.frieze(f"GEO-Pintado_Mural_W_{i}", ay0 + 1.0, ay1 - 1.0, ax0, z + 0.12, z + 0.9, reg, mats["mural"], -1, "y")
    top = zb + terraces
    tx0, tx1 = x0 + terraces * 1.7, x1 - terraces * 1.7
    ty0, ty1 = y0 + terraces * 0.6, y1 - terraces * 1.7
    base.box("GEO-Pintado_Top", (tx1 - tx0, ty1 - ty0, 0.3), ((tx0 + tx1) / 2, (ty0 + ty1) / 2, top + 0.15), mats["sand"], "city", 4.0, 0.01)
    # Dos patios en la cima y pedestales circulares.
    mid = (tx0 + tx1) / 2
    for side, (a, b) in (("W", (tx0 + 2, mid - 2)), ("E", (mid + 2, tx1 - 2))):
        base.wall_x(f"GEO-Pintado_Patio_{side}_N", a, b, ty1 - 2, top, 1.6, 0.8, mats["adobe"], [((a + b) / 2, 2.0)], "city")
        base.wall_x(f"GEO-Pintado_Patio_{side}_S", a, b, ty0 + 2, top, 1.6, 0.8, mats["adobe"], [], "city")
        base.wall_y(f"GEO-Pintado_Patio_{side}_W", a, ty0 + 2, ty1 - 2, top, 1.6, 0.8, mats["adobe"], [], "city")
        base.wall_y(f"GEO-Pintado_Patio_{side}_E", b, ty0 + 2, ty1 - 2, top, 1.6, 0.8, mats["adobe"], [], "city")
    for i in range(3):
        base.cylinder(f"GEO-Pintado_Pedestal_{i}", 0.9, 1.1, (mid - 10 + i * 10, (ty0 + ty1) / 2, top + 0.55), mats["plaster"], "props", 14)
    # Rampas en zigzag por el frente sur, con descansos.
    ramp_x("GEO-Pintado_Ramp_0", y0 - 1.8, x0 + 8, x0 + 40, zb, zb + 5.0, 3.2, mats["eroded"])
    base.box("GEO-Pintado_Landing_0", (7.0, 7.0, 5.0), (x0 + 43.5, y0 - 3.5, zb + 2.5), mats["eroded"], "city", 3.0, 0.02)
    ramp_x("GEO-Pintado_Ramp_1", y0 - 5.2, x0 + 47, x0 + 80, zb + 5.0, zb + 10.0, 3.2, mats["eroded"])
    base.box("GEO-Pintado_Landing_1", (7.0, 14.0, 10.0), (x0 + 83.5, y0 + 0.0, zb + 5.0), mats["eroded"], "city", 3.0, 0.02)


def plaza_peregrinos(mats):
    x0, x1, y0, y1 = -80.0, 160.0, 240.0, 320.0
    zs = sorted(terrain_height(x, y) for x in (x0, x1, (x0 + x1) / 2) for y in (y0, (y0 + y1) / 2, y1))
    zf = zs[len(zs) // 2] + 0.15
    base.box("GEO-Plaza_Floor", (x1 - x0, y1 - y0, 3.0), ((x0 + x1) / 2, (y0 + y1) / 2, zf - 1.5), mats["sand"], "city", 6.0, 0.01)
    base.wall_x("GEO-Plaza_N", x0, x1, y1, zf, 2.2, 1.2, mats["adobe"], [(40, 6.0)], "city")
    base.wall_x("GEO-Plaza_S", x0, x1, y0, zf, 2.2, 1.2, mats["adobe"], [(-20, 6.0), (100, 6.0)], "city")
    base.wall_y("GEO-Plaza_W", x0, y0, y1, zf, 2.2, 1.2, mats["adobe"], [(280, 5.0)], "city")
    yc = (y0 + y1) / 2
    for row, yy in enumerate((yc - 5.0, yc + 5.0)):
        for i in range(22):
            x = -50 + i * 8.0
            base.cylinder(f"GEO-Plaza_Column_{row}_{i}", 0.45, 3.4, (x, yy, zf + 1.7), mats["adobe"], "props", 8, i % 2 == 1)
            base.box(f"GEO-Plaza_ColumnBase_{row}_{i}", (1.4, 1.4, 0.4), (x, yy, zf + 0.2), mats["rock"], "props", 1.0, 0.01, True)
    # Ushnu: plataforma escalonada al extremo este (posición inferida).
    for i, s in enumerate((14.0, 10.0, 6.0)):
        base.box(f"GEO-Plaza_Ushnu_{i}", (s, s, 1.2), (x1 - 18, yc, zf + 0.6 + i * 1.2), mats["sillar"], "city", 3.0, 0.02)
    return zf


def acllawasi(mats):
    cx, cy = 330.0, -60.0
    w, d = 110.0, 80.0
    zf = max(terrain_height(cx + a * w / 2, cy + b * d / 2) for a in (-1, 0, 1) for b in (-1, 0, 1)) + 0.1
    base.box("GEO-Aclla_Floor", (w, d, 2.5), (cx, cy, zf - 1.25), mats["sand"], "city", 6.0, 0.01)
    # Muros con base de sillar rosado y cuerpo de adobe.
    for name, x0, x1, y, opening in (("N", cx - w / 2, cx + w / 2, cy + d / 2, [(cx, 4.0)]), ("S", cx - w / 2, cx + w / 2, cy - d / 2, [])):
        base.wall_x(f"GEO-Aclla_Base_{name}", x0, x1, y, zf, 1.4, 1.6, mats["sillar"], opening, "city")
        base.wall_x(f"GEO-Aclla_Wall_{name}", x0, x1, y, zf + 1.4, 3.2, 1.3, mats["adobe"], opening, "city")
    for name, x in (("W", cx - w / 2), ("E", cx + w / 2)):
        base.wall_y(f"GEO-Aclla_Base_{name}", x, cy - d / 2, cy + d / 2, zf, 1.4, 1.6, mats["sillar"], [], "city")
        base.wall_y(f"GEO-Aclla_Wall_{name}", x, cy - d / 2, cy + d / 2, zf + 1.4, 3.2, 1.3, mats["adobe"], [], "city")
    # Patio central, graderías al norte y alas de recintos.
    base.box("GEO-Aclla_Patio", (52.0, 36.0, 0.2), (cx, cy - 4, zf + 0.1), mats["plaster"], "city", 5.0, 0.0)
    for i in range(3):
        base.box(f"GEO-Aclla_Grada_{i}", (52.0 - i * 4, 3.0, 0.8 * (i + 1)), (cx, cy + 16 + i * 3.0, zf + 0.4 * (i + 1)), mats["adobe"], "city", 3.0, 0.02)
    for side, x in (("W", cx - 40), ("E", cx + 40)):
        base.wall_y(f"GEO-Aclla_Wing_{side}", x, cy - d / 2, cy + d / 2, zf, 3.2, 0.8, mats["adobe"], [(cy - 10, 2.0), (cy + 14, 2.0)], "city", True)
        for k in range(5):
            y = cy - d / 2 + (k + 1) * d / 6
            x0, x1 = (cx - w / 2, x) if side == "W" else (x, cx + w / 2)
            base.wall_x(f"GEO-Aclla_Room_{side}_{k}", x0, x1, y, zf, 2.8, 0.6, mats["adobe"], [((x0 + x1) / 2, 1.4)], "city", True)
    base.box("GEO-Aclla_Puquio", (6.0, 6.0, 0.15), (cx + 12, cy - 12, zf + 0.05), mats["water"], "props", 2.0, 0.0)
    # Cisternas al sur (Tello).
    for i in range(3):
        x = cx - 30 + i * 30
        y = cy - d / 2 - 22
        z = terrain_height(x, y)
        base.box(f"GEO-Aclla_Cistern_Water_{i}", (20.0, 12.0, 0.1), (x, y, z - 0.6), mats["water"], "props", 4.0, 0.0)
        base.wall_x(f"GEO-Aclla_Cistern_N_{i}", x - 10, x + 10, y + 6, z - 0.8, 1.6, 0.8, mats["sillar"], [], "city", True)
        base.wall_x(f"GEO-Aclla_Cistern_S_{i}", x - 10, x + 10, y - 6, z - 0.8, 1.6, 0.8, mats["sillar"], [], "city", True)
    return zf


def ramp_pyramid(mats):
    """Pirámide con rampa con patio y plataforma (planta tipo, inferida)."""
    cx, cy = 640.0, 860.0
    zb = terrain_height(cx, cy) - 0.3
    w, d = 92.0, 112.0
    base.box("GEO-PCR_Floor", (w, d, 2.0), (cx, cy, zb - 0.9), mats["sand"], "city", 6.0, 0.01)
    base.wall_x("GEO-PCR_Wall_N", cx - w / 2, cx + w / 2, cy + d / 2, zb, 3.6, 1.6, mats["adobe"], [(cx - 20, 3.0)], "city")
    base.wall_x("GEO-PCR_Wall_S", cx - w / 2, cx + w / 2, cy - d / 2, zb, 3.6, 1.6, mats["adobe"], [], "city")
    base.wall_y("GEO-PCR_Wall_W", cx - w / 2, cy - d / 2, cy + d / 2, zb, 3.6, 1.6, mats["adobe"], [], "city")
    base.wall_y("GEO-PCR_Wall_E", cx + w / 2, cy - d / 2, cy + d / 2, zb, 3.6, 1.6, mats["adobe"], [], "city")
    # Patio principal al norte con banqueta y bases de postes.
    patio_y = cy + d / 2 - 28
    base.box("GEO-PCR_Patio", (w - 6, 50.0, 0.2), (cx, patio_y, zb + 0.1), mats["plaster"], "city", 5.0, 0.0)
    base.box("GEO-PCR_Bench", (40.0, 2.4, 0.6), (cx, cy + 4, zb + 0.3), mats["adobe"], "props", 2.0, 0.01, True)
    for i in range(6):
        base.cylinder(f"GEO-PCR_Post_{i}", 0.25, 2.4, (cx - 17.5 + i * 7, cy + 5, zb + 1.2), mats["wood"], "props", 8, True)
    # Plataforma de dos cuerpos al sur y rampa central de 10 x 3,4 m.
    py = cy - 22
    frustum("GEO-PCR_Platform_0", cx, py, 70.0, 45.0, zb, 3.2, mats["adobe"], 0.3)
    frustum("GEO-PCR_Platform_1", cx, py - 6, 50.0, 30.0, zb + 3.2, 3.5, mats["adobe"], 0.3)
    moche.ramp("GEO-PCR_Ramp", cx, py + 22.5 + 10.0, py + 22.5, zb, zb + 3.2, 3.4, mats["eroded"])
    top = zb + 6.7
    for i in range(3):
        x = cx - 16 + i * 16
        base.wall_x(f"GEO-PCR_Room_N_{i}", x - 6, x + 6, py + 4, top, 2.2, 0.6, mats["adobe"], [(x, 1.4)], "city", True)
        base.wall_x(f"GEO-PCR_Room_S_{i}", x - 6, x + 6, py - 16, top, 2.2, 0.6, mats["adobe"], [], "city", True)
        base.wall_y(f"GEO-PCR_Room_W_{i}", x - 6, py - 16, py + 4, top, 2.2, 0.6, mats["adobe"], [], "city", True)
    # Ala de depósitos al este.
    for k in range(6):
        y = cy - d / 2 + 6 + k * 8
        base.wall_x(f"GEO-PCR_Store_{k}", cx + w / 2 - 14, cx + w / 2, y, zb, 2.4, 0.6, mats["adobe"], [], "city", True)
    return zb


def schematic_pyramids(mats):
    sites = ((300.0, 640.0, 0.0), (760.0, 540.0, 0.4), (300.0, 960.0, 0.0), (860.0, 1010.0, 0.0), (520.0, 600.0, 0.0))
    for k, (cx, cy, _) in enumerate(sites):
        w, d, hmax = 64.0, 84.0, 6.5

        def height(x, y, cx=cx, cy=cy, w=w, d=d, hmax=hmax):
            dd = moche.rect_depth(x, y, cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2)
            if dd < -3:
                return terrain_height(x, y) - 3.0
            h = min(hmax, max(dd, 0) * 0.45)
            if y > cy + 6:  # patio delantero rebajado
                h = min(h, 1.4)
            if abs(x - cx) < 3 and cy - 6 < y < cy + 8:  # huella de la rampa
                h = min(h, max(0.8, (cy + 8 - y) * 0.45))
            h += 0.4 * noise(x * 2, y * 2, 0.15)
            if dd < 0:
                h = dd * 1.0 - 0.6
            return h + terrain_height(x, y) - 0.4

        moche.heightfield(f"GEO-PCR_Schematic_{k}", cx - w / 2 - 4, cx + w / 2 + 4, cy - d / 2 - 4, cy + d / 2 + 4, 2.0, height, mats["eroded"])


def walls_and_streets(mats):
    first = [(-190, -170), (-190, 170), (-90, 420), (520, 420), (540, 160), (250, 30), (150, -170), (-190, -170)]
    for i in range(len(first) - 1):
        wall_segment(f"GEO-Muralla1_{i}", first[i], first[i + 1], 4.0, 2.6, mats["adobe"])
    second = [(60, 430), (60, 1100), (980, 1100), (980, -200), (620, -200)]
    for i in range(len(second) - 1):
        wall_segment(f"GEO-Muralla2_{i}", second[i], second[i + 1], 3.2, 2.2, mats["eroded"])
    # Calle Norte-Sur con muros laterales y calle Este-Oeste.
    for side in (-1, 1):
        wall_segment(f"GEO-Calle_NS_{side}", (480 + side * 5, 430), (480 + side * 5, 1090), 2.6, 1.0, mats["adobe"], 50.0)
        wall_segment(f"GEO-Calle_EO_W_{side}", (70, 760 + side * 4.5), (474, 760 + side * 4.5), 2.2, 0.9, mats["adobe"], 50.0)
        wall_segment(f"GEO-Calle_EO_E_{side}", (486, 760 + side * 4.5), (970, 760 + side * 4.5), 2.2, 0.9, mats["adobe"], 50.0)


def vegetation(mats):
    count = 0
    while count < 60:
        x = rng.uniform(COAST_X + 60, 1050)
        y = river_center(x) + rng.uniform(-110, 140)
        base.tree(f"GEO-Pachacamac_Tree_{count}", x, y, terrain_height(x, y), rng.uniform(0.8, 1.3), mats, lod1_exclude=(count % 2 == 1))
        count += 1
    for i in range(50):
        a = rng.uniform(0, math.tau)
        r = rng.uniform(90, 300)
        x, y = SOL[0] + math.cos(a) * r, SOL[1] + math.sin(a) * r * 1.2
        if -100 < x < 120 and -120 < y < 120:
            continue
        moche.rock_mesh(f"GEO-Pachacamac_Rock_{i}", x, y, terrain_height(x, y) - 0.2, rng.uniform(1.0, 3.0), rng.uniform(0.5, 1.5), mats["rock"], "props", 1)


def lights_and_cameras(scene):
    sun_data = bpy.data.lights.new("LGT-Pachacamac_Sun", "SUN")
    sun_data.energy = 4.2
    sun_data.angle = math.radians(4)
    sun_data.color = (1.0, 0.86, 0.70)
    sun = bpy.data.objects.new("LGT-Pachacamac_Sun", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(44), math.radians(8), math.radians(-120))
    fill_data = bpy.data.lights.new("LGT-Pachacamac_Fill", "AREA")
    fill_data.energy = 1500
    fill_data.shape = "DISK"
    fill_data.size = 500
    fill_data.color = (0.60, 0.72, 0.90)
    fill = bpy.data.objects.new("LGT-Pachacamac_Fill", fill_data)
    scene.collection.objects.link(fill)
    fill.location = (300, 900, 260)
    fill.rotation_euler = (Vector((200, 300, 0)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    camera_defs = {
        "Hero": ((820, 1080, 330), (170, 210, 8), 30),
        "Tour1": ((-1000, 520, 190), (160, 230, 12), 34),
        "Tour2": ((-300, 70, 62), (0, 0, 32), 36),
        "Tour3": ((-110, 345, 16), (60, 275, 5), 36),
        "Tour4": ((340, 500, 52), (380, 300, 8), 36),
        "Tour5": ((300, 70, 46), (330, -60, 3), 36),
        "Tour6": ((690, 1000, 32), (640, 860, 4), 38),
    }
    for name, (pos, target, lens) in camera_defs.items():
        cam_data = bpy.data.cameras.new(f"CAM-Pachacamac_{name}")
        cam_data.lens = lens
        cam_data.clip_end = 6000
        cam = bpy.data.objects.new(f"CAM-Pachacamac_{name}", cam_data)
        scene.collection.objects.link(cam)
        cam.location = pos
        cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = bpy.data.objects["CAM-Pachacamac_Hero"]
    return camera_defs


def main():
    scene = base.clean_scene()
    scene.world.name = "WORLD-Pachacamac"
    scene_collections(scene)
    mats = make_materials()
    terrain(mats)
    promontory(mats)
    sea_and_river(mats)
    sol_top = templo_del_sol(mats)
    templo_viejo(mats)
    templo_pintado(mats)
    plaza_z = plaza_peregrinos(mats)
    aclla_z = acllawasi(mats)
    pcr_z = ramp_pyramid(mats)
    schematic_pyramids(mats)
    walls_and_streets(mats)
    vegetation(mats)
    for i, (x, y, z) in enumerate(((10, 270, plaza_z), (40, 282, plaza_z), (325, -50, aclla_z), (640, 880, pcr_z), (636, 870, pcr_z), (5, 0, sol_top), (-160, 60, terrain_height(-160, 60)))):
        human(f"GEO-Pachacamac_Human_{i}", x, y, z + 0.05, mats)
    for obj in list(bpy.data.objects):
        if "_lintel_" in obj.name:
            bpy.data.objects.remove(obj, do_unlink=True)
    for obj in list(bpy.data.objects):
        if obj.type == "MESH" and obj.get("layer") == "city" and any(k in obj.name for k in ("Aclla_Wall", "PCR_Wall", "Plaza_N", "Plaza_S")):
            moche.adobe_courses(obj, mats, 200)
    camera_defs = lights_and_cameras(scene)
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.46, 0.55, 0.64, 1.0)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90
    scene.render.filepath = PREVIEW
    if os.environ.get("PACHA_SKIP_RENDER") != "1":
        bpy.ops.render.render(write_still=True)
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    tris = 0
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            tris += len(obj.data.loop_triangles)
    print("PACHA_HIGHPOLY_OK", OUT_BLEND, "tris", tris)
    print("PACHA_CAMERAS", json.dumps({k: {"position": v[0], "target": v[1], "lens": v[2]} for k, v in camera_defs.items()}))


if __name__ == "__main__":
    main()
