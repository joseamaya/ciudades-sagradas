"""Genera el preview v0.2 de Pachacamac como escena Blender.

Uso:
  blender --background --python scripts/pachacamac/build_pachacamac_highpoly_v0_2.py

Cambios frente a la v0.1 (scripts/pachacamac/build_pachacamac_highpoly.py, que se
conserva):
- Posiciones de los monumentos, línea de costa, curso del Lurín y contorno de la
  zona arqueológica tomados de OpenStreetMap (ODbL, consulta del 8 de diciembre de
  2026). Son marcadores aproximados, no una planimetría. Origen en el Templo del
  Sol; x al este, y al norte, en metros.
- El Acllawasi pasa al noroeste del santuario, como en OSM; la v0.1 lo situaba al
  este. El Templo Pintado queda al norte del Templo del Sol y el Templo Viejo al
  noreste; se añaden la segunda pirámide con rampa y el Conjunto de Adobitos.
- Promontorio del Templo del Sol más marcado, con zócalo de piedra; el templo ya no
  se lee como una pila de cajas rojas sobre un llano.
- Un solo material de terreno pintado a escala de sitio: arenal, chacras del valle
  del Lurín, playa y cascajo dentro de la zona arqueológica.
- Colores del Templo del Sol y del Templo Pintado atenuados (enlucidos erosionados).

Medidas publicadas: ver la v0.1. La Plaza de los Peregrinos, las murallas, las
calles y las plantas de detalle siguen siendo inferidas. Los murales son motivos
propios.
"""

import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts", "aypate"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "huacas-de-moche"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "pachacamac"))
import build_aypate_blockout as base  # noqa: E402
import build_moche_highpoly as moche  # noqa: E402
import build_pachacamac_highpoly as p1  # noqa: E402

OUT_BLEND = os.path.join(ROOT, "blender", "pachacamac", "pachacamac_highpoly_v0.2.blend")
PREVIEW = os.environ.get("PACHA_PREVIEW", "/tmp/pachacamac_highpoly_v0.2.jpg")
SEED = 6211
rng = random.Random(SEED)
noise = moche.noise

TERRAIN_X = (-1600.0, 1600.0)
TERRAIN_Y = (-1400.0, 1800.0)
TERRAIN_N = 200

# --- OpenStreetMap (ODbL), marcadores aproximados, metros desde el Templo del Sol ---
SOL = (0.0, 0.0)
PINTADO = (40.0, 266.0)
VIEJO = (205.0, 357.0)
ACLLA = (-401.0, 666.0)
PCR1 = (-67.0, 623.0)
PCR2 = (260.0, 744.0)
ADOBITOS = (-517.0, 805.0)
COAST = [(-2600, 640), (-2147, 276), (-1721, -24), (-1520, -187), (-1160, -449), (-889, -663),
         (-395, -1038), (-249, -1167), (86, -1407), (519, -1816), (980, -2190)]
RIVER = [(1600, 2900), (1297, 2197), (1115, 1952), (980, 1762), (888, 1538), (865, 1369), (853, 1228),
         (758, 1083), (847, 945), (969, 757), (904, 646), (852, 529), (731, 30), (642, -132), (453, -312),
         (356, -470), (201, -742), (110, -839), (-106, -1033), (-249, -1167), (-420, -1330)]
SITE = [(316, 1077), (606, 1007), (769, 963), (756, 854), (685, 799), (737, 622), (584, -77), (469, -33),
        (448, 50), (250, 22), (241, -67), (134, -169), (33, -348), (-150, -274), (-393, -121), (-414, 268),
        (-526, 357), (-650, 638), (-902, 729), (-1094, 661), (-1214, 769), (-943, 795)]

# Promontorio: cima plana elíptica y laderas; el templo se apoya en un zócalo.
HILL_RX, HILL_RY, HILL_H = 175.0, 215.0, 26.0

# Inferidos.
PLAZA = (160.0, 320.0, 105.0, 215.0)
STREET_NS_X = 27.0
STREET_EO_Y = 820.0

REG_FIGURES, REG_FISH, REG_PLANTS, REG_WAVES = range(4)


# --------------------------------------------------------------------------
# Geometría auxiliar
# --------------------------------------------------------------------------


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    cx, cy = ax + t * dx, ay + t * dy
    return math.hypot(px - cx, py - cy), (dx * (py - ay) - dy * (px - ax))


def poly_dist(px, py, pts):
    best, side = 1e9, 0.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        d, s = seg_dist(px, py, ax, ay, bx, by)
        if d < best:
            best, side = d, s
    return best, side


def coast_dist(x, y):
    """Distancia a la costa; positiva en tierra (al noreste de la línea)."""
    d, side = poly_dist(x, y, COAST)
    return d if side > 0 else -d


def river_dist(x, y):
    return poly_dist(x, y, RIVER)[0]


def hill_e(x, y):
    return math.hypot((x - SOL[0]) / HILL_RX, (y - SOL[1]) / HILL_RY)


def hill_height(x, y):
    e = hill_e(x, y)
    h = HILL_H * smooth((1.0 - e) / 0.48)
    if 0.5 < e < 1.0:  # afloramientos en las laderas
        h += max(0.0, 1.6 * noise(x * 1.7, y * 1.7, 0.05)) * smooth((0.25 - abs(e - 0.75)) / 0.25)
    return h


def plateau(x, y):
    z = 11.0 + 0.006 * y + 0.9 * noise(x, y, 0.006) + 0.25 * noise(x + 40, y - 70, 0.04)
    z += 0.09 * max(0.0, y - 1250)  # lomas al norte
    return z


def terrain_height(x, y):
    z = plateau(x, y) + hill_height(x, y)
    # Valle del Lurín: fondo agrícola y talud hacia el tablazo.
    dr = river_dist(x, y)
    valley = 3.0 + 0.0025 * y + 0.4 * noise(x, y, 0.02)
    z = min(z, valley + 60.0 * smooth((dr - 230) / 260))
    if dr < 20:
        z -= 1.6 * (1 - (dr / 20) ** 2)
    # Cerros al este del valle.
    if dr > 420 and x > 700:
        z += 0.10 * (dr - 420)
    # Acantilado bajo y playa.
    dc = coast_dist(x, y)
    shore = 1.2 + 13.0 * smooth((dc - 50) / 170)
    if dc < 0:
        shore = 1.2 + dc * 0.05
    return min(z, shore) if dc < 220 else z


# --------------------------------------------------------------------------
# Texturas
# --------------------------------------------------------------------------


def point_in_poly(px, py, poly):
    inside = np.zeros(px.shape, bool)
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        cond = ((y0 > py) != (y1 > py)) & (px < (x1 - x0) * (py - y0) / ((y1 - y0) + 1e-9) + x0)
        inside ^= cond
    return inside


def np_poly_dist(px, py, pts):
    best = np.full(px.shape, 1e9, np.float32)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0, 1)
        d = np.hypot(px - (ax + t * dx), py - (ay + t * dy))
        best = np.minimum(best, d)
    return best


def site_texture(size=2048):
    """Textura única de terreno pintada en coordenadas de mundo (1,6 m/px)."""
    x0, x1 = TERRAIN_X
    y0, y1 = TERRAIN_Y
    xs = np.linspace(x0, x1, size, dtype=np.float32)
    ys = np.linspace(y0, y1, size, dtype=np.float32)
    px, py = np.meshgrid(xs, ys)
    big = base.fbm(size, 6, SEED)
    mid = base.fbm(size, 40, SEED + 3, 3)
    fine = base.fbm(size, 160, SEED + 5, 2)
    sand_lo = np.array((0.50, 0.42, 0.31), np.float32)
    sand_hi = np.array((0.70, 0.61, 0.46), np.float32)
    h = np.clip(0.15 + 0.55 * big + 0.2 * mid + 0.15 * fine, 0, 1)[:, :, None]
    rgb = sand_lo * (1 - h) + sand_hi * h
    # Cascajo y adobe disgregado dentro de la zona arqueológica.
    site = point_in_poly(px, py, SITE).astype(np.float32)
    rubble = np.clip((mid - 0.42) * 2.5, 0, 1) * site
    rgb = rgb * (1 - 0.18 * rubble[:, :, None]) + np.array((0.46, 0.38, 0.30), np.float32) * 0.18 * rubble[:, :, None]
    # Chacras del valle del Lurín: parcelas alineadas con el río.
    dr = np_poly_dist(px, py, RIVER)
    valley = np.clip((300 - dr) / 70, 0, 1)
    ang = math.radians(28)
    u = px * math.cos(ang) + py * math.sin(ang)
    v = -px * math.sin(ang) + py * math.cos(ang)
    cell_u, cell_v = np.floor(u / 46), np.floor(v / 30)
    hsh = np.mod(np.sin(cell_u * 12.9898 + cell_v * 78.233) * 43758.5453, 1.0)
    crop = np.stack([0.25 + 0.08 * hsh, 0.30 + 0.08 * hsh, 0.15 + 0.04 * hsh], -1)
    fallow = np.array((0.46, 0.40, 0.29), np.float32)
    is_fallow = (hsh > 0.78)[:, :, None]
    field = np.where(is_fallow, fallow, crop)
    border = ((np.mod(u, 46) < 1.6) | (np.mod(v, 30) < 1.6))[:, :, None]
    field = np.where(border, field * 0.72, field)
    field = field * (0.85 + 0.3 * fine[:, :, None])
    rgb = rgb * (1 - valley[:, :, None]) + field * valley[:, :, None]
    # Orillas del río: monte ribereño más oscuro.
    bank = np.clip((45 - dr) / 25, 0, 1)[:, :, None]
    rgb = rgb * (1 - bank) + np.array((0.16, 0.22, 0.10), np.float32) * bank
    # Playa y arena húmeda.
    dc = np_poly_dist(px, py, COAST)
    beach = np.clip((70 - dc) / 30, 0, 1)[:, :, None]
    wet = np.clip((22 - dc) / 14, 0, 1)[:, :, None]
    rgb = rgb * (1 - beach) + np.array((0.74, 0.68, 0.56), np.float32) * beach
    rgb = rgb * (1 - wet) + np.array((0.48, 0.44, 0.38), np.float32) * wet
    # Roca en las laderas del promontorio.
    e = np.hypot(px / HILL_RX, py / HILL_RY)
    rock = np.clip(1 - np.abs(e - 0.78) / 0.2, 0, 1) * np.clip((mid - 0.35) * 3, 0, 1)
    rgb = rgb * (1 - 0.55 * rock[:, :, None]) + np.array((0.36, 0.32, 0.27), np.float32) * 0.55 * rock[:, :, None]
    rgb = np.clip(rgb, 0, 1)
    diffuse = base.image("IMG-Pachacamac_Ground_diffuse", rgb)
    rough = base.image("IMG-Pachacamac_Ground_roughness", np.clip(0.8 + 0.15 * fine, 0, 1)[:, :, None].repeat(3, 2), True)
    hgt = big * 0.3 + mid * 0.4 + fine * 0.3
    gy, gx = np.gradient(hgt)
    nx, ny, nz = -gx * 14.0, -gy * 14.0, np.ones_like(hgt)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    normal = np.stack([(nx / length) * 0.5 + 0.5, (ny / length) * 0.5 + 0.5, (nz / length) * 0.5 + 0.5], -1)
    return diffuse, rough, base.image("IMG-Pachacamac_Ground_normal", normal, True)


def make_materials():
    mats = p1.make_materials()
    ground = site_texture()
    mats["ground"] = base.material("MAT-Pachacamac_Ground", *ground)
    red = base.texture_set("RedOchre", SEED + 11, (0.38, 0.19, 0.13), (0.55, 0.32, 0.22), "stone", 1024)
    mats["red"] = base.material("MAT-Pachacamac_RedOchre", *red)
    cream = base.texture_set("Cream", SEED + 13, (0.56, 0.48, 0.36), (0.72, 0.64, 0.50), "stone", 1024)
    mats["cream"] = base.material("MAT-Pachacamac_Cream", *cream)
    socle = base.texture_set("Socle", SEED + 17, (0.34, 0.31, 0.27), (0.54, 0.49, 0.41), "stone", 1024)
    mats["socle"] = base.material("MAT-Pachacamac_Socle", *socle)
    for img in bpy.data.images:
        img.name = img.name.replace("IMG-Aypate_", "IMG-Pachacamac_")
    return mats


# --------------------------------------------------------------------------
# Terreno, mar y río
# --------------------------------------------------------------------------


def terrain(mats):
    n = TERRAIN_N
    (x0, x1), (y0, y1) = TERRAIN_X, TERRAIN_Y
    verts, faces = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            y = y0 + (y1 - y0) * j / n
            verts.append((x, y, terrain_height(x, y)))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            cx = x0 + (x1 - x0) * (i + 0.5) / n
            cy = y0 + (y1 - y0) * (j + 0.5) / n
            if hill_e(cx, cy) < 1.05:  # el promontorio va en una malla fina propia
                continue
            faces.append((a, a + 1, a + n + 2, a + n + 1))
    return planar_mesh("GEO-Pachacamac_Terrain", verts, faces, mats["ground"])


def planar_mesh(name, verts, faces, mat, layer="terrain"):
    used = sorted({k for f in faces for k in f})
    remap = {old: new for new, old in enumerate(used)}
    mesh = bpy.data.meshes.new(f"MESH-{name}")
    mesh.from_pydata([verts[k] for k in used], [], [tuple(remap[k] for k in f) for f in faces])
    mesh.update()
    uv = mesh.uv_layers.new(name="UVMap")
    (x0, x1), (y0, y1) = TERRAIN_X, TERRAIN_Y
    for poly in mesh.polygons:
        poly.use_smooth = True
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv = ((co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0))
    obj = bpy.data.objects.new(name, mesh)
    base.bucket(layer.title()).objects.link(obj)
    obj.data.materials.append(mat)
    obj["layer"] = layer
    obj["lod1_exclude"] = False
    return obj


def promontory(mats):
    step = 4.0
    rx, ry = HILL_RX * 1.12, HILL_RY * 1.12
    nx, ny = int(2 * rx / step), int(2 * ry / step)
    verts, faces, idx = [], [], {}
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = SOL[0] - rx + i * step, SOL[1] - ry + j * step
            idx[(i, j)] = len(verts)
            verts.append((x, y, terrain_height(x, y) + 0.03))
    for j in range(ny):
        for i in range(nx):
            cx, cy = SOL[0] - rx + (i + 0.5) * step, SOL[1] - ry + (j + 0.5) * step
            if hill_e(cx, cy) > 1.06:
                continue
            faces.append((idx[(i, j)], idx[(i + 1, j)], idx[(i + 1, j + 1)], idx[(i, j + 1)]))
    return planar_mesh("GEO-Pachacamac_Promontory", verts, faces, mats["ground"])


def sea_and_river(mats):
    # Mar solo al suroeste de la costa (polígono costa + esquinas lejanas).
    sea = [(x, y, 0.0) for x, y in COAST] + [(COAST[-1][0] + 3000, COAST[-1][1] - 3000, 0.0), (-6500, -6500, 0.0), (COAST[0][0] - 3000, COAST[0][1] + 3000, 0.0)]
    obj = p1.moche.mesh_obj("GEO-Pachacamac_Sea", sea, [tuple(range(len(sea)))[::-1]], mats["sea"], "terrain", 0.0, 40.0)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    bm.to_mesh(obj.data)
    bm.free()
    verts, faces = [], []
    pts = []
    for (ax, ay), (bx, by) in zip(RIVER, RIVER[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 20))
        for k in range(n):
            pts.append((ax + (bx - ax) * k / n, ay + (by - ay) * k / n))
    pts.append(RIVER[-1])
    for j, (x, y) in enumerate(pts):
        a = pts[max(0, j - 1)]
        b = pts[min(len(pts) - 1, j + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        w = 13.0
        z = min(terrain_height(x + nx * w, y + ny * w), terrain_height(x - nx * w, y - ny * w), terrain_height(x, y) + 1.0) + 0.25
        z = max(z, 0.15)
        verts.extend([(x - nx * w, y - ny * w, z), (x + nx * w, y + ny * w, z)])
        if j:
            k = (j - 1) * 2
            faces.append((k, k + 2, k + 3, k + 1))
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
# Monumentos
# --------------------------------------------------------------------------


def hill_top_z():
    return plateau(0, 0) + HILL_H


def templo_del_sol(mats):
    sx, sy = SOL
    base_z = hill_top_z() - 1.5
    levels = [  # (ancho E-O, largo N-S, altura visible)
        (150.0, 196.0, 5.0),
        (128.0, 170.0, 4.0),
        (106.0, 142.0, 4.0),
        (84.0, 114.0, 4.0),
        (60.0, 84.0, 3.0),
    ]
    # Zócalo de piedra que asienta la primera plataforma en las laderas.
    w0, d0 = levels[0][0], levels[0][1]
    corners = [terrain_height(sx + a * w0 / 2, sy + b * d0 / 2) for a in (-1, 1) for b in (-1, 1)]
    low = min(corners) - 1.0
    p1.frustum("GEO-Sol_Socle", sx, sy, w0 + 3.0, d0 + 3.0, low, base_z - low + 0.6, mats["socle"], 1.2)
    z = base_z
    tops = []
    for i, (w, d, h) in enumerate(levels):
        cx = sx + i * 2.5  # se recuesta hacia el este; el frente oeste mira al mar
        mat = mats["eroded"] if i < 2 else mats["red"]
        p1.frustum(f"GEO-Sol_Platform_{i}", cx, sy, w, d, z, h, mat, 0.6)
        face_x = cx - w / 2 + 0.3
        zn = z + 0.8
        count = int((d - 16) / 5.5)
        for k in range(count):
            y = sy - (d - 16) / 2 + (k + 0.5) * (d - 16) / count
            if i == 0 and abs(y) < 10:
                continue
            p1.niche(f"GEO-Sol_Niche_{i}_{k}", face_x, y, zn, 1.7, 1.15, 2.2, mats["niche"], "y", -1)
        z += h
        tops.append((cx, w, d, z))
    cx, w, d, top = tops[-1]
    base.box("GEO-Sol_Top_Floor", (w - 4, d - 4, 0.25), (cx, sy, top + 0.12), mats["sand"], "city", 5.0, 0.01)
    base.wall_x("GEO-Sol_Shrine_N", cx - 22, cx + 22, sy + 24, top, 3.0, 1.1, mats["red"], [(cx + 8, 3.0)], "city")
    base.wall_x("GEO-Sol_Shrine_S", cx - 22, cx + 22, sy - 24, top, 3.0, 1.1, mats["red"], [], "city")
    base.wall_y("GEO-Sol_Shrine_W", cx - 22, sy - 24, sy + 24, top, 3.0, 1.1, mats["red"], [], "city")
    base.wall_y("GEO-Sol_Shrine_E", cx + 22, sy - 24, sy + 24, top, 3.0, 1.1, mats["red"], [(sy, 4.0)], "city")
    base.wall_x("GEO-Sol_Shrine_Inner", cx - 22, cx + 6, sy + 6, top, 2.6, 0.9, mats["red"], [(cx - 8, 2.0)], "city", True)
    for i in range(4):
        base.box(f"GEO-Sol_Shrine_Room_{i}", (10.0, 0.9, 2.6), (cx - 16 + i * 11, sy - 12, top + 1.3), mats["red"], "city", 3.0, 0.02, True)
    # Escalinata este: desde el pie del promontorio hasta la cima.
    x_start, x_end, steps = 150.0, tops[-1][0] + tops[-1][1] / 2 - 0.5, 44
    run = (x_start - x_end) / steps
    ground = terrain_height(x_start, sy) - 0.3
    for i in range(steps):
        zt = ground + (top - ground) * (i + 1) / steps
        x = x_start - run * (i + 0.5)
        zb = min(terrain_height(x, sy - 3), terrain_height(x, sy + 3)) - 0.6
        base.box(f"GEO-Sol_Stair_East_{i}", (run, 6.0, zt - zb), (x, sy, (zt + zb) / 2), mats["sillar"], "city", 2.0, 0.01)
    # Derrumbes de adobe al pie del zócalo.
    for k in range(26):
        a = rng.uniform(0, math.tau)
        x = sx + math.cos(a) * (w0 / 2 + rng.uniform(3, 14))
        y = sy + math.sin(a) * (d0 / 2 + rng.uniform(3, 14))
        moche.rock_mesh(f"GEO-Sol_Debris_{k}", x, y, terrain_height(x, y) - 0.3, rng.uniform(1.2, 2.6), rng.uniform(0.5, 1.2), mats["eroded"], "props", 1)
    return top


def templo_viejo(mats):
    cx, cy = VIEJO
    x0, x1, y0, y1 = cx - 75, cx + 75, cy - 61.5, cy + 61.5
    px0, px1, py0, py1 = cx - 30, cx + 30, cy - 25, cy + 25

    def height(x, y):
        d = moche.rect_depth(x, y, x0, x1, y0, y1)
        if d < -4:
            return terrain_height(x, y) - 3.0
        h = moche.stepped(min(20.0, max(d, 0) * 0.55), 4.0)
        h += 0.8 * noise(x * 1.4, y * 1.4, 0.1)
        h -= 2.2 * abs(noise(x * 0.6 + 40, y * 2.2, 0.09)) * min(1.0, max(d, 0) / 10)
        if px0 < x < px1 and py0 < y < py1:
            h = min(h, 12.0 + 0.3 * noise(x, y, 0.2))
        if cy - 8 < y < cy + 4 and x > x1 - 40:
            h = min(h, max(0.0, (x1 + 7 - x) * 0.32))
        if d < 0:
            h = d * 1.0 - 0.8
        return h + terrain_height(x, y) - 0.6

    moche.heightfield("GEO-Viejo_Mound", x0 - 6, x1 + 6, y0 - 6, y1 + 6, 1.5, height, mats["eroded"])
    z = 12.0 + terrain_height(cx, cy) - 0.6
    base.box("GEO-Viejo_Bench_S", (56.0, 6.0, 1.0), (cx, py0 + 3, z + 0.5), mats["adobe"], "city", 3.0, 0.02)
    base.box("GEO-Viejo_Bench_W", (6.0, 44.0, 1.0), (px0 + 3, cy, z + 0.5), mats["adobe"], "city", 3.0, 0.02)


def templo_pintado(mats):
    cx, cy = PINTADO
    x0, x1, y0, y1 = cx - 50, cx + 50, cy - 25, cy + 25
    zb = min(terrain_height(x, y) for x in (x0, cx, x1) for y in (y0, y1)) - 0.4
    terraces = 10
    for i in range(terraces):
        ax0, ax1 = x0 + i * 1.7, x1 - i * 1.7
        ay0, ay1 = y0 + i * 0.6, y1 - i * 1.7
        z = zb + i * 1.0
        hz = 1.0 + (2.0 if i == 0 else 0)
        base.box(f"GEO-Pintado_Terrace_{i}", (ax1 - ax0, ay1 - ay0, hz), ((ax0 + ax1) / 2, (ay0 + ay1) / 2, z + 1.0 - hz / 2), mats["cream"], "city", 4.0, 0.03)
        if i < 6:
            reg = (REG_FIGURES, REG_FISH, REG_PLANTS, REG_WAVES)[i % 4]
            moche.frieze(f"GEO-Pintado_Mural_N_{i}", ax0 + 1.0, ax1 - 1.0, ay1, z + 0.12, z + 0.9, reg, mats["mural"], 1)
            moche.frieze(f"GEO-Pintado_Mural_W_{i}", ay0 + 1.0, ay1 - 1.0, ax0, z + 0.12, z + 0.9, reg, mats["mural"], -1, "y")
    top = zb + terraces
    tx0, tx1 = x0 + terraces * 1.7, x1 - terraces * 1.7
    ty0, ty1 = y0 + terraces * 0.6, y1 - terraces * 1.7
    base.box("GEO-Pintado_Top", (tx1 - tx0, ty1 - ty0, 0.3), ((tx0 + tx1) / 2, (ty0 + ty1) / 2, top + 0.15), mats["sand"], "city", 4.0, 0.01)
    mid = (tx0 + tx1) / 2
    for side, (a, b) in (("W", (tx0 + 2, mid - 2)), ("E", (mid + 2, tx1 - 2))):
        base.wall_x(f"GEO-Pintado_Patio_{side}_N", a, b, ty1 - 2, top, 1.6, 0.8, mats["red"], [((a + b) / 2, 2.0)], "city")
        base.wall_x(f"GEO-Pintado_Patio_{side}_S", a, b, ty0 + 2, top, 1.6, 0.8, mats["red"], [], "city")
        base.wall_y(f"GEO-Pintado_Patio_{side}_W", a, ty0 + 2, ty1 - 2, top, 1.6, 0.8, mats["red"], [], "city")
        base.wall_y(f"GEO-Pintado_Patio_{side}_E", b, ty0 + 2, ty1 - 2, top, 1.6, 0.8, mats["red"], [], "city")
    for i in range(3):
        base.cylinder(f"GEO-Pintado_Pedestal_{i}", 0.9, 1.1, (mid - 10 + i * 10, (ty0 + ty1) / 2, top + 0.55), mats["plaster"], "props", 14)
    # Rampas en zigzag por el frente sur, con descansos.
    p1.ramp_x("GEO-Pintado_Ramp_0", y0 - 1.8, x0 + 8, x0 + 40, zb, zb + 5.0, 3.2, mats["eroded"])
    base.box("GEO-Pintado_Landing_0", (7.0, 7.0, 5.0), (x0 + 43.5, y0 - 3.5, zb + 2.5), mats["eroded"], "city", 3.0, 0.02)
    p1.ramp_x("GEO-Pintado_Ramp_1", y0 - 5.2, x0 + 47, x0 + 80, zb + 5.0, zb + 10.0, 3.2, mats["eroded"])
    base.box("GEO-Pintado_Landing_1", (7.0, 14.0, 10.0), (x0 + 83.5, y0 + 0.0, zb + 5.0), mats["eroded"], "city", 3.0, 0.02)
    return zb


def plaza_peregrinos(mats):
    x0, x1, y0, y1 = PLAZA
    # Plaza nivelada: el piso queda a la cota más alta y se apoya en un zócalo bajo.
    zf = max(terrain_height(x0 + (x1 - x0) * i / 10, y0 + (y1 - y0) * j / 8) for i in range(11) for j in range(9)) + 0.15

    def floor(x, y):
        if moche.rect_depth(x, y, x0, x1, y0, y1) < 0:
            return terrain_height(x, y) - 2.0
        return zf

    moche.heightfield("GEO-Plaza_Floor", x0 - 2, x1 + 2, y0 - 2, y1 + 2, 4.0, floor, mats["sand"])
    base.wall_x("GEO-Plaza_N", x0, x1, y1, zf, 2.2, 1.2, mats["adobe"], [((x0 + x1) / 2, 6.0)], "city")
    base.wall_x("GEO-Plaza_S", x0, x1, y0, zf, 2.2, 1.2, mats["adobe"], [(x0 + 40, 6.0), (x1 - 40, 6.0)], "city")
    base.wall_y("GEO-Plaza_W", x0, y0, y1, zf, 2.2, 1.2, mats["adobe"], [(0.5 * (y0 + y1), 5.0)], "city")
    base.wall_y("GEO-Plaza_E", x1, y0, y1, zf, 2.2, 1.2, mats["adobe"], [], "city")
    yc = (y0 + y1) / 2
    for row, xx in enumerate((x0 + 40.0, x0 + 50.0)):
        for i in range(12):
            y = y0 + 10 + i * 8.0
            base.cylinder(f"GEO-Plaza_Column_{row}_{i}", 0.45, 3.4, (xx, y, zf + 1.7), mats["adobe"], "props", 8, i % 2 == 1)
            base.box(f"GEO-Plaza_ColumnBase_{row}_{i}", (1.4, 1.4, 0.4), (xx, y, zf + 0.2), mats["rock"], "props", 1.0, 0.01, True)
    for i, s in enumerate((14.0, 10.0, 6.0)):
        base.box(f"GEO-Plaza_Ushnu_{i}", (s, s, 1.2), (x1 - 18, yc, zf + 0.6 + i * 1.2), mats["sillar"], "city", 3.0, 0.02)
    return zf


def acllawasi(mats):
    cx, cy = ACLLA
    w, d = 110.0, 80.0
    zf = max(terrain_height(cx + a * w / 2, cy + b * d / 2) for a in (-1, 0, 1) for b in (-1, 0, 1)) + 0.1
    base.box("GEO-Aclla_Floor", (w, d, 3.5), (cx, cy, zf - 1.75), mats["sand"], "city", 6.0, 0.01)
    for name, x0, x1, y, opening in (("N", cx - w / 2, cx + w / 2, cy + d / 2, []), ("S", cx - w / 2, cx + w / 2, cy - d / 2, [(cx, 4.0)])):
        base.wall_x(f"GEO-Aclla_Base_{name}", x0, x1, y, zf - 1.2, 2.6, 1.6, mats["sillar"], opening, "city")
        base.wall_x(f"GEO-Aclla_Wall_{name}", x0, x1, y, zf + 1.4, 3.2, 1.3, mats["adobe"], opening, "city")
    for name, x in (("W", cx - w / 2), ("E", cx + w / 2)):
        base.wall_y(f"GEO-Aclla_Base_{name}", x, cy - d / 2, cy + d / 2, zf - 1.2, 2.6, 1.6, mats["sillar"], [], "city")
        base.wall_y(f"GEO-Aclla_Wall_{name}", x, cy - d / 2, cy + d / 2, zf + 1.4, 3.2, 1.3, mats["adobe"], [], "city")
    base.box("GEO-Aclla_Patio", (52.0, 36.0, 0.2), (cx, cy + 4, zf + 0.1), mats["plaster"], "city", 5.0, 0.0)
    for i in range(3):
        base.box(f"GEO-Aclla_Grada_{i}", (52.0 - i * 4, 3.0, 0.8 * (i + 1)), (cx, cy - 16 - i * 3.0, zf + 0.4 * (i + 1)), mats["adobe"], "city", 3.0, 0.02)
    for side, x in (("W", cx - 40), ("E", cx + 40)):
        base.wall_y(f"GEO-Aclla_Wing_{side}", x, cy - d / 2, cy + d / 2, zf, 3.2, 0.8, mats["adobe"], [(cy - 10, 2.0), (cy + 14, 2.0)], "city", True)
        for k in range(5):
            y = cy - d / 2 + (k + 1) * d / 6
            x0, x1 = (cx - w / 2, x) if side == "W" else (x, cx + w / 2)
            base.wall_x(f"GEO-Aclla_Room_{side}_{k}", x0, x1, y, zf, 2.8, 0.6, mats["adobe"], [((x0 + x1) / 2, 1.4)], "city", True)
    base.box("GEO-Aclla_Puquio", (6.0, 6.0, 0.15), (cx + 12, cy + 12, zf + 0.05), mats["water"], "props", 2.0, 0.0)
    for i in range(3):
        x = cx - 30 + i * 30
        y = cy - d / 2 - 22
        z = terrain_height(x, y)
        base.box(f"GEO-Aclla_Cistern_Water_{i}", (19.0, 11.0, 0.1), (x, y, z + 0.1), mats["water"], "props", 4.0, 0.0)
        base.wall_x(f"GEO-Aclla_Cistern_N_{i}", x - 10, x + 10, y + 6, z - 0.8, 1.4, 0.8, mats["sillar"], [], "city", True)
        base.wall_x(f"GEO-Aclla_Cistern_S_{i}", x - 10, x + 10, y - 6, z - 0.8, 1.4, 0.8, mats["sillar"], [], "city", True)
        base.wall_y(f"GEO-Aclla_Cistern_W_{i}", x - 10, y - 6, y + 6, z - 0.8, 1.4, 0.8, mats["sillar"], [], "city", True)
        base.wall_y(f"GEO-Aclla_Cistern_E_{i}", x + 10, y - 6, y + 6, z - 0.8, 1.4, 0.8, mats["sillar"], [], "city", True)
    return zf


def ramp_pyramid(mats, tag, cx, cy):
    """Pirámide con rampa: patio al norte, rampa central y plataforma con recintos."""
    w, d = 92.0, 112.0
    zb = max(terrain_height(cx + a * w / 2, cy + b * d / 2) for a in (-1, 1) for b in (-1, 1)) - 0.2
    base.box(f"GEO-{tag}_Floor", (w, d, 3.0), (cx, cy, zb - 1.4), mats["sand"], "city", 6.0, 0.01)
    base.wall_x(f"GEO-{tag}_Wall_N", cx - w / 2, cx + w / 2, cy + d / 2, zb, 3.6, 1.6, mats["adobe"], [(cx - 20, 3.0)], "city")
    base.wall_x(f"GEO-{tag}_Wall_S", cx - w / 2, cx + w / 2, cy - d / 2, zb, 3.6, 1.6, mats["adobe"], [], "city")
    base.wall_y(f"GEO-{tag}_Wall_W", cx - w / 2, cy - d / 2, cy + d / 2, zb, 3.6, 1.6, mats["adobe"], [], "city")
    base.wall_y(f"GEO-{tag}_Wall_E", cx + w / 2, cy - d / 2, cy + d / 2, zb, 3.6, 1.6, mats["adobe"], [], "city")
    patio_y = cy + d / 2 - 28
    base.box(f"GEO-{tag}_Patio", (w - 6, 50.0, 0.2), (cx, patio_y, zb + 0.1), mats["plaster"], "city", 5.0, 0.0)
    base.box(f"GEO-{tag}_Bench", (40.0, 2.4, 0.6), (cx, cy + 4, zb + 0.3), mats["adobe"], "props", 2.0, 0.01, True)
    for i in range(6):
        base.cylinder(f"GEO-{tag}_Post_{i}", 0.25, 2.4, (cx - 17.5 + i * 7, cy + 5, zb + 1.2), mats["wood"], "props", 8, True)
    py = cy - 22
    p1.frustum(f"GEO-{tag}_Platform_0", cx, py, 70.0, 45.0, zb, 3.2, mats["eroded"], 0.3)
    p1.frustum(f"GEO-{tag}_Platform_1", cx, py - 6, 50.0, 30.0, zb + 3.2, 3.5, mats["eroded"], 0.3)
    moche.ramp(f"GEO-{tag}_Ramp", cx, py + 22.5 + 10.0, py + 22.5, zb, zb + 3.2, 3.4, mats["eroded"])
    top = zb + 6.7
    for i in range(3):
        x = cx - 16 + i * 16
        base.wall_x(f"GEO-{tag}_Room_N_{i}", x - 6, x + 6, py + 4, top, 2.2, 0.6, mats["adobe"], [(x, 1.4)], "city", True)
        base.wall_x(f"GEO-{tag}_Room_S_{i}", x - 6, x + 6, py - 16, top, 2.2, 0.6, mats["adobe"], [], "city", True)
        base.wall_y(f"GEO-{tag}_Room_W_{i}", x - 6, py - 16, py + 4, top, 2.2, 0.6, mats["adobe"], [], "city", True)
    for k in range(6):
        y = cy - d / 2 + 6 + k * 8
        base.wall_x(f"GEO-{tag}_Store_{k}", cx + w / 2 - 14, cx + w / 2, y, zb, 2.4, 0.6, mats["adobe"], [], "city", True)
    return zb


def eroded_mound(name, cx, cy, w, d, hmax, mats, ramp=True):
    def height(x, y):
        dd = moche.rect_depth(x, y, cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2)
        if dd < -3:
            return terrain_height(x, y) - 3.0
        h = min(hmax, max(dd, 0) * 0.45)
        if ramp:
            if y > cy + 6:
                h = min(h, 1.4)
            if abs(x - cx) < 3 and cy - 6 < y < cy + 8:
                h = min(h, max(0.8, (cy + 8 - y) * 0.45))
        h += 0.4 * noise(x * 2, y * 2, 0.15)
        if dd < 0:
            h = dd * 1.0 - 0.6
        return h + terrain_height(x, y) - 0.4

    moche.heightfield(name, cx - w / 2 - 4, cx + w / 2 + 4, cy - d / 2 - 4, cy + d / 2 + 4, 2.0, height, mats["eroded"])


def schematic_pyramids(mats):
    for k, (cx, cy) in enumerate(((-260.0, 880.0), (150.0, 930.0), (440.0, 890.0), (480.0, 560.0))):
        eroded_mound(f"GEO-PCR_Schematic_{k}", cx, cy, 64.0, 84.0, 6.5, mats)
    eroded_mound("GEO-Adobitos_Mound", ADOBITOS[0], ADOBITOS[1], 80.0, 60.0, 6.0, mats, ramp=False)


def wall_path(prefix, pts, h, t, mat, gaps=()):
    """Muro por tramos que sigue el terreno; gaps = [(x, y, radio)] para portadas."""
    k = 0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 24))
        for i in range(n):
            sx, sy = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
            ex, ey = ax + (bx - ax) * (i + 1) / n, ay + (by - ay) * (i + 1) / n
            mx, my = (sx + ex) / 2, (sy + ey) / 2
            if any(math.hypot(mx - gx, my - gy) < gr for gx, gy, gr in gaps):
                continue
            p1.wall_segment(f"{prefix}_{k}", (sx, sy), (ex, ey), h, t, mat, 30.0)
            k += 1


def walls_and_streets(mats):
    first = [(-250, -230), (-250, 170), (-90, 365), (120, 465), (340, 450), (350, 250), (340, 40), (210, -160), (30, -300), (-250, -230)]
    wall_path("GEO-Muralla1", first, 4.0, 2.6, mats["adobe"], [(STREET_NS_X, 300, 16), (345, 140, 14)])
    second = [(-600, 480), (-620, 960), (330, 1060), (720, 960), (700, 480), (-600, 480)]
    wall_path("GEO-Muralla2", second, 3.2, 2.2, mats["eroded"], [(STREET_NS_X, 480, 14), (STREET_NS_X, 1030, 16)])
    for side in (-1, 1):
        wall_path(f"GEO-Calle_NS_{side}", [(STREET_NS_X + side * 5, 335), (STREET_NS_X + side * 5, 1030)], 2.6, 1.0, mats["adobe"], [(STREET_NS_X, STREET_EO_Y, 12)])
        wall_path(f"GEO-Calle_EO_{side}", [(-560, STREET_EO_Y + side * 4.5), (690, STREET_EO_Y + side * 4.5)], 2.2, 0.9, mats["adobe"], [(STREET_NS_X, STREET_EO_Y, 12)])


def vegetation(mats):
    count = 0
    tries = 0
    while count < 90 and tries < 5000:
        tries += 1
        t = rng.random()
        seg = rng.randrange(len(RIVER) - 1)
        (ax, ay), (bx, by) = RIVER[seg], RIVER[seg + 1]
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        x += rng.uniform(-200, 200)
        y += rng.uniform(-200, 200)
        if not (TERRAIN_X[0] + 50 < x < TERRAIN_X[1] - 50 and TERRAIN_Y[0] + 50 < y < TERRAIN_Y[1] - 50):
            continue
        if river_dist(x, y) > 240 or river_dist(x, y) < 22 or coast_dist(x, y) < 80:
            continue
        base.tree(f"GEO-Pachacamac_Tree_{count}", x, y, terrain_height(x, y), rng.uniform(0.9, 1.4), mats, lod1_exclude=(count % 2 == 1))
        count += 1
    for i in range(40):
        a = rng.uniform(0, math.tau)
        e = rng.uniform(0.62, 0.98)
        x, y = SOL[0] + math.cos(a) * e * HILL_RX, SOL[1] + math.sin(a) * e * HILL_RY
        if abs(x) < 90 and abs(y) < 115:
            continue
        moche.rock_mesh(f"GEO-Pachacamac_Rock_{i}", x, y, terrain_height(x, y) - 0.2, rng.uniform(1.0, 2.8), rng.uniform(0.5, 1.4), mats["rock"], "props", 1)


# --------------------------------------------------------------------------
# Luces y cámaras
# --------------------------------------------------------------------------


def th(x, y):
    return terrain_height(x, y)


def lights_and_cameras(scene, sol_top, plaza_z, aclla_z, pcr_z):
    sun_data = bpy.data.lights.new("LGT-Pachacamac_Sun", "SUN")
    sun_data.energy = 4.0
    sun_data.angle = math.radians(4)
    sun_data.color = (1.0, 0.88, 0.74)
    sun = bpy.data.objects.new("LGT-Pachacamac_Sun", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(46), math.radians(8), math.radians(-128))
    fill_data = bpy.data.lights.new("LGT-Pachacamac_Fill", "AREA")
    fill_data.energy = 1400
    fill_data.shape = "DISK"
    fill_data.size = 600
    fill_data.color = (0.62, 0.72, 0.88)
    fill = bpy.data.objects.new("LGT-Pachacamac_Fill", fill_data)
    scene.collection.objects.link(fill)
    fill.location = (300, 900, 300)
    fill.rotation_euler = (Vector((100, 300, 0)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    pz = th(*PINTADO)
    camera_defs = {
        "Hero": ((700, 250, 130), (-60, -120, 18), 30),
        "Tour1": ((950, 520, 300), (-120, -20, 0), 30),
        "Tour2": ((-210, -95, 52), (0, 5, sol_top - 6), 34),
        "Tour3": ((345, 70, plaza_z + 18), (215, 175, plaza_z + 1), 34),
        "Tour4": ((-45, 345, pz + 22), (70, 280, pz + 3), 34),
        "Tour5": ((ACLLA[0] + 95, ACLLA[1] - 105, aclla_z + 30), (ACLLA[0], ACLLA[1] + 4, aclla_z), 34),
        "Tour6": ((PCR1[0] + 70, PCR1[1] + 125, pcr_z + 26), (PCR1[0], PCR1[1] - 5, pcr_z + 2), 34),
    }
    for name, (pos, target, lens) in camera_defs.items():
        cam_data = bpy.data.cameras.new(f"CAM-Pachacamac_{name}")
        cam_data.lens = lens
        cam_data.clip_end = 8000
        cam = bpy.data.objects.new(f"CAM-Pachacamac_{name}", cam_data)
        scene.collection.objects.link(cam)
        cam.location = pos
        cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = bpy.data.objects["CAM-Pachacamac_Hero"]
    return camera_defs


def main():
    p1.terrain_height = terrain_height  # p1.wall_segment sigue este terreno
    scene = base.clean_scene()
    scene.world.name = "WORLD-Pachacamac"
    p1.scene_collections(scene)
    mats = make_materials()
    terrain(mats)
    promontory(mats)
    sea_and_river(mats)
    sol_top = templo_del_sol(mats)
    templo_viejo(mats)
    templo_pintado(mats)
    plaza_z = plaza_peregrinos(mats)
    aclla_z = acllawasi(mats)
    pcr_z = ramp_pyramid(mats, "PCR1", *PCR1)
    ramp_pyramid(mats, "PCR2", *PCR2)
    schematic_pyramids(mats)
    walls_and_streets(mats)
    vegetation(mats)
    people = ((200, 170, plaza_z), (230, 160, plaza_z), (ACLLA[0] + 5, ACLLA[1] + 10, aclla_z), (PCR1[0], PCR1[1] + 20, pcr_z), (PCR1[0] - 4, PCR1[1] + 12, pcr_z),
              (6, 0, sol_top), (STREET_NS_X, 600, th(STREET_NS_X, 600)), (STREET_NS_X + 1.5, 640, th(STREET_NS_X, 640)), (PINTADO[0] + 30, PINTADO[1] - 32, th(PINTADO[0] + 30, PINTADO[1] - 32)))
    for i, (x, y, z) in enumerate(people):
        p1.human(f"GEO-Pachacamac_Human_{i}", x, y, z + 0.05, mats)
    for obj in list(bpy.data.objects):
        if "_lintel_" in obj.name:
            bpy.data.objects.remove(obj, do_unlink=True)
    for obj in list(bpy.data.objects):
        if obj.type == "MESH" and obj.get("layer") == "city" and any(k in obj.name for k in ("Aclla_Wall", "PCR1_Wall", "PCR2_Wall", "Plaza_N", "Plaza_S")):
            moche.adobe_courses(obj, mats, 200)
    camera_defs = lights_and_cameras(scene, sol_top, plaza_z, aclla_z, pcr_z)
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.50, 0.58, 0.66, 1.0)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90
    scene.render.filepath = PREVIEW
    if os.environ.get("PACHA_SKIP_RENDER") != "1":
        bpy.ops.render.render(write_still=True)
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    tris = {}
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            tris[obj.get("layer", "?")] = tris.get(obj.get("layer", "?"), 0) + len(obj.data.loop_triangles)
    print("PACHA_HIGHPOLY_OK", OUT_BLEND, "tris", sum(tris.values()), tris)
    print("PACHA_CAMERAS", json.dumps({k: {"position": [round(c, 2) for c in v[0]], "target": [round(c, 2) for c in v[1]], "lens": v[2]} for k, v in camera_defs.items()}))


if __name__ == "__main__":
    main()
