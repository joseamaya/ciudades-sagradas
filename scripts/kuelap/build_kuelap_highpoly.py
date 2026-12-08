"""Genera el preview v0.1 de Kuélap como escena Blender.

Uso:
  blender --background --python scripts/kuelap/build_kuelap_highpoly.py

Alcance: la llaqta sobre la cresta caliza. Muralla perimétrica (~600 x 110 m,
10-20 m de alto), tres accesos en embudo (dos al este y uno al oeste), Pueblo
Bajo, Pueblo Alto al norte con su muro propio, Torreón (~7 m), Tintero (cono
truncado invertido de ~5,5 m y ~13,5 m de diámetro superior) y casas
circulares, algunas con frisos de rombos y zigzag.

Documentado: medidas de la muralla, accesos, Tintero, Torreón, casas
circulares y frisos (Ministerio de Cultura, Andina, fuentes secundarias).
Inferido: contorno exacto, trazado de los accesos, diámetro y posición de cada
casa, límite del Pueblo Alto y forma de la cresta. Se representa la muralla
completa, sin el colapso del muro sur de 2022 ni los apuntalamientos de 2026.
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
import build_aypate_blockout as base  # noqa: E402
import build_moche_highpoly as moche  # noqa: E402

OUT_BLEND = os.path.join(ROOT, "blender", "kuelap", "kuelap_highpoly_v0.1.blend")
PREVIEW = os.environ.get("KUELAP_PREVIEW", "/tmp/kuelap_highpoly_v0.1.jpg")
SEED = 3301
TERRAIN_SIZE = 2400.0
TERRAIN_N = 200
rng = random.Random(SEED)
noise = moche.noise

HALF_LEN = 292.0  # ~584 m de largo
HALF_W = 55.0  # ~110 m de ancho
P_LOW = 8.0  # nivel del Pueblo Bajo
P_HIGH = 17.0  # nivel del Pueblo Alto
ALTO_Y = 170.0
ACCESSES = ((1, -72.0), (1, 60.0), (-1, -152.0))  # múltiplos de 4: alinean el vano con los tramos  # (lado, y): dos al este y uno al oeste
CORRIDOR_LEN = 46.0
WALL_T = 4.5

REG_RHOMB, REG_ZIGZAG, REG_CHAIN, REG_DOUBLE = range(4)
FEATURE_Y = -30.0
FEATURE = ((14.0, FEATURE_Y, 3.9, 0), (4.0, FEATURE_Y + 9.0, 3.4, 1))  # (dx desde el eje, y, radio, registro)


def scene_collections(scene):
    for name in ("City", "Terrain", "Props", "Reference"):
        col = bpy.data.collections.new(f"COL-Kuelap_{name}")
        scene.collection.children.link(col)
    base.bucket = lambda name: bpy.data.collections[f"COL-Kuelap_{name}"]


# --------------------------------------------------------------------------
# Planta y terreno
# --------------------------------------------------------------------------


def center_x(y):
    return 6.0 * math.sin(y * 0.009) + 3.0 * math.sin(y * 0.031)


def half_width(y):
    t = min(1.0, abs(y) / HALF_LEN)
    return HALF_W * (1 - t * t) ** 0.35 * (1 + 0.04 * math.sin(y * 0.03 + 0.7))


def level(y):
    return P_HIGH if y > ALTO_Y else P_LOW


def inside(x, y, margin=0.0):
    return abs(y) < HALF_LEN and abs(x - center_x(y)) < half_width(y) - margin


def corridor(side, ya, y):
    """Devuelve (x_exterior, x_interior) del corredor de acceso en y, o None."""
    if not (ya - 4.0 <= y <= ya + CORRIDOR_LEN):
        return None
    t = min(1.0, max(0.0, (y - ya) / CORRIDOR_LEN))
    width = 3.2 - 2.4 * t
    edge = center_x(y) + side * (half_width(y) - WALL_T)
    return edge, edge - side * width


def in_corridor(x, y, pad=0.0):
    for side, ya in ACCESSES:
        c = corridor(side, ya, y)
        if c and min(c) - pad <= x <= max(c) + pad:
            return True
    return False


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def terrain_height(x, y):
    crest = -3.0 - 0.18 * max(0.0, abs(y) - 250) - 0.0004 * max(0.0, abs(y) - 250) ** 2
    d = abs(x - center_x(y))
    z = crest - (0.0022 * d * d + 0.05 * d)
    z = max(z, -420.0 + 30 * noise(x, y, 0.004))
    # Cerros que cierran el valle.
    z += 300.0 * smooth((abs(x) - 650) / 450) + 120.0 * smooth((abs(y) - 800) / 400)
    z += 3.0 * noise(x, y, 0.02) * min(1.0, d / 40) + 1.0 * noise(x * 3, y * 3, 0.05)
    return z


def terrain(mats):
    n, size = TERRAIN_N, TERRAIN_SIZE
    verts, faces = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x = -size / 2 + size * i / n
            y = -size / 2 + size * j / n
            verts.append((x, y, terrain_height(x, y)))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            faces.append((a, a + 1, a + n + 2, a + n + 1))
    mesh = bpy.data.meshes.new("MESH-Kuelap_Terrain")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("GEO-Kuelap_Terrain", mesh)
    base.bucket("Terrain").objects.link(obj)
    obj.data.materials.append(mats["grass"])
    obj.data.materials.append(mats["rock"])
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        poly.use_smooth = True
        if poly.normal.z < 0.5 + 0.06 * noise(poly.center.x, poly.center.y, 0.03):
            poly.material_index = 1
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv = ((co.x + size / 2) / 20.0, (co.y + size / 2) / 20.0)
    obj["layer"] = "terrain"
    obj["lod1_exclude"] = False
    return obj


# --------------------------------------------------------------------------
# Materiales
# --------------------------------------------------------------------------


def masonry_texture(name, seed, size=2048, rows=14, tone=(0.62, 0.58, 0.50)):
    """Aparejo de bloques calizos en hiladas irregulares (procedural)."""
    r = np.random.default_rng(seed)
    rgb = np.zeros((size, size, 3), np.float32)
    hgt = np.ones((size, size), np.float32)
    row_h = size // rows
    grain = base.fbm(size, 32, seed + 1, 3).T
    for row in range(rows):
        y0 = row * row_h
        x = int(r.integers(0, size // 6))
        widths = []
        while sum(widths) < size + size // 3:
            widths.append(int(r.integers(size // 12, size // 5)))
        xs = -x
        for wdt in widths:
            tint = np.array(tone, np.float32) * float(r.uniform(0.82, 1.08))
            tint[2] *= float(r.uniform(0.92, 1.04))
            a, b = max(0, xs), min(size, xs + wdt)
            if a < b:
                rgb[y0:y0 + row_h, a:b] = tint
                hgt[y0:y0 + row_h, a:b] = float(r.uniform(0.75, 1.0))
                rgb[y0:y0 + row_h, a:min(b, a + 6)] = (0.20, 0.19, 0.16)
                hgt[y0:y0 + row_h, a:min(b, a + 6)] = 0.0
            xs += wdt
        rgb[y0:y0 + 7] = (0.20, 0.19, 0.16)
        hgt[y0:y0 + 7] = 0.0
    rgb *= (0.82 + 0.3 * grain)[:, :, None]
    moss = np.clip((base.fbm(size, 5, seed + 9, 3).T - 0.62) * 3.0, 0, 1)[:, :, None]
    rgb = rgb * (1 - moss * 0.6) + np.array((0.22, 0.27, 0.13), np.float32) * moss * 0.6
    diffuse = base.image(f"IMG-Kuelap_{name}_diffuse", rgb)
    gy, gx = np.gradient(hgt)
    nx, ny, nz = -gx * 6.0, -gy * 6.0, np.ones_like(hgt)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    normal = np.stack([(nx / length) * 0.5 + 0.5, (ny / length) * 0.5 + 0.5, (nz / length) * 0.5 + 0.5], axis=-1)
    return diffuse, base.image(f"IMG-Kuelap_{name}_normal", normal, True)


def frieze_atlas(size=2048):
    """Frisos de piedra en relieve: rombos y zigzag (motivos documentados, dibujo propio)."""
    w, h = size, size // 4
    u = (np.arange(w, dtype=np.float32) + 0.5) / w * 4.0
    v = (np.arange(h, dtype=np.float32) + 0.5) / h
    X, Y = np.meshgrid(u, v)
    cx = X - np.floor(X)
    cy = Y
    regs = []
    dist = np.abs(cx - 0.5) + np.abs(cy - 0.5)
    regs.append(((dist < 0.42) & (dist > 0.26)) | (dist < 0.1))
    zig = np.abs(cy - (0.5 + 0.32 * (2 * np.abs(2 * cx - 1) - 1)))
    regs.append(zig < 0.12)
    d1 = np.abs(cx - 0.5) * 1.6 + np.abs(cy - 0.5)
    regs.append((d1 < 0.5) & (d1 > 0.32))
    z2 = np.abs(cy - (0.5 + 0.22 * (2 * np.abs(2 * ((cx * 2) % 1) - 1) - 1)))
    regs.append((z2 < 0.08) | (np.abs(cy - 0.5) > 0.4))
    grain = base.fbm(size, 40, SEED + 5, 3).T
    rgb_rows, h_rows = [], []
    for k, mask in enumerate(regs):
        g = grain[k * h:(k + 1) * h]
        hg = np.where(mask, 1.0, 0.25).astype(np.float32)
        tone = np.where(mask[:, :, None], np.array((0.66, 0.62, 0.53), np.float32), np.array((0.47, 0.43, 0.36), np.float32))
        rgb_rows.append(tone * (0.85 + 0.25 * g[:, :, None]))
        h_rows.append(hg)
    rgb = np.concatenate(rgb_rows, axis=0)
    hgt = np.concatenate(h_rows, axis=0)
    diffuse = base.image("IMG-Kuelap_Frieze_diffuse", rgb)
    gy, gx = np.gradient(hgt)
    nx, ny, nz = -gx * 10.0, -gy * 10.0, np.ones_like(hgt)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    normal = np.stack([(nx / length) * 0.5 + 0.5, (ny / length) * 0.5 + 0.5, (nz / length) * 0.5 + 0.5], axis=-1)
    return diffuse, base.image("IMG-Kuelap_Frieze_normal", normal, True)


def make_materials():
    wall_d, wall_n = masonry_texture("Masonry", SEED)
    house_d, house_n = masonry_texture("HouseMasonry", SEED + 3, 1024, 10, (0.58, 0.54, 0.47))
    fr_d, fr_n = frieze_atlas()
    grass = base.texture_set("Grass", SEED + 20, (0.17, 0.24, 0.10), (0.34, 0.40, 0.18), "ground", 2048)
    rock = base.texture_set("Rock", SEED + 30, (0.36, 0.34, 0.30), (0.58, 0.55, 0.48), "stone", 1024)
    soil = base.texture_set("Soil", SEED + 40, (0.30, 0.27, 0.18), (0.46, 0.42, 0.28), "ground", 1024)
    mats = {
        "wall": base.material("MAT-Kuelap_Masonry", wall_d, None, wall_n, roughness_value=0.9),
        "house": base.material("MAT-Kuelap_HouseMasonry", house_d, None, house_n, roughness_value=0.9),
        "frieze": base.material("MAT-Kuelap_Frieze", fr_d, None, fr_n, roughness_value=0.88),
        "grass": base.material("MAT-Kuelap_Grass", *grass),
        "rock": base.material("MAT-Kuelap_Rock", *rock),
        "soil": base.material("MAT-Kuelap_Soil", *soil),
        "thatch": base.material("MAT-Kuelap_Thatch", color=(0.33, 0.25, 0.13, 1.0), roughness_value=0.95),
        "wood": base.material("MAT-Kuelap_Wood", color=(0.17, 0.11, 0.06, 1.0), roughness_value=0.9),
        "leaf": base.material("MAT-Kuelap_Leaf", color=(0.09, 0.19, 0.07, 1.0), roughness_value=0.92),
        "leaf_dark": base.material("MAT-Kuelap_LeafDark", color=(0.05, 0.11, 0.04, 1.0), roughness_value=0.94),
        "clay": base.material("MAT-Kuelap_Clay", color=(0.42, 0.26, 0.16, 1.0), roughness_value=0.8),
    }
    mats["stone"] = mats["rock"]
    mats["adobe"] = mats["house"]
    mats["eroded"] = mats["wall"]
    for img in bpy.data.images:
        img.name = img.name.replace("IMG-Aypate_", "IMG-Kuelap_")
    return mats


# --------------------------------------------------------------------------
# Muralla, plataformas y accesos
# --------------------------------------------------------------------------


def prism(name, quad_bottom, quad_top, mat, layer="city", uv=6.0, bevel=0.04):
    verts = list(quad_bottom) + list(quad_top)
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return moche.mesh_obj(name, verts, faces, mat, layer, bevel, uv)


def outline(step=4.0):
    n = int(2 * HALF_LEN / step)
    ys = [-HALF_LEN + 2 * HALF_LEN * i / n for i in range(n + 1)]
    east = [(center_x(y) + half_width(y), y, 1) for y in ys]
    west = [(center_x(y) - half_width(y), y, -1) for y in reversed(ys)]
    return east + west[1:-1]


def in_gap(side, y):
    for s, ya in ACCESSES:
        if s == side and ya - 3.0 < y < ya - 1.0:
            return True
    return False


def perimeter_wall(mats):
    pts = outline()
    count = 0
    for i in range(len(pts)):
        (x0, y0, s0), (x1, y1, s1) = pts[i], pts[(i + 1) % len(pts)]
        ym = (y0 + y1) / 2
        side = s0 if s0 == s1 else (1 if (x0 + x1) / 2 > center_x(ym) else -1)
        if in_gap(side, ym):
            continue
        # Normal hacia afuera (2D) del tramo.
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = dy / ln, -dx / ln
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        if (mx - center_x(my)) * nx < 0:
            nx, ny = -nx, -ny
        top = max(level(y0), level(y1)) + 1.4
        zb = min(terrain_height(x0 + nx * 2, y0 + ny * 2), terrain_height(x1 + nx * 2, y1 + ny * 2)) - 1.5
        batter = (top - zb) * 0.06
        t = WALL_T
        bottom = [
            (x0 + nx * batter, y0 + ny * batter, zb), (x1 + nx * batter, y1 + ny * batter, zb),
            (x1 - nx * t, y1 - ny * t, zb), (x0 - nx * t, y0 - ny * t, zb),
        ]
        topq = [(x0, y0, top), (x1, y1, top), (x1 - nx * t, y1 - ny * t, top), (x0 - nx * t, y0 - ny * t, top)]
        prism(f"GEO-Kuelap_Wall_{count:03d}", bottom, topq, mats["wall"], "city", 9.0)
        count += 1
    return count


def platform_fill(mats):
    def height(x, y):
        if inside(x, y, 1.0) and not in_corridor(x, y, 1.0):
            return level(y) + 0.25 * noise(x * 2, y * 2, 0.1) - 0.1
        return terrain_height(x, y) - 3.0

    obj = moche.heightfield("GEO-Kuelap_Platform", -HALF_W - 25, HALF_W + 25, -HALF_LEN - 4, HALF_LEN + 4, 2.5, height, mats["soil"], "city", -60.0)
    return obj


def pueblo_alto_wall(mats):
    y = ALTO_Y
    xw, xe = center_x(y) - half_width(y) + 2, center_x(y) + half_width(y) - 2
    prism("GEO-Kuelap_PuebloAlto_Wall", [(xw, y - 2.0, P_LOW - 0.5), (xe, y - 2.0, P_LOW - 0.5), (xe, y + 2.0, P_LOW - 0.5), (xw, y + 2.0, P_LOW - 0.5)],
          [(xw, y - 1.4, P_HIGH + 1.2), (xe, y - 1.4, P_HIGH + 1.2), (xe, y + 1.4, P_HIGH + 1.2), (xw, y + 1.4, P_HIGH + 1.2)], mats["wall"])
    # Escalinata interior al Pueblo Alto (posición inferida).
    sx = center_x(y) - 8
    steps = 14
    for i in range(steps):
        zt = P_LOW + (P_HIGH - P_LOW) * (i + 1) / steps
        yy = y - 2.0 - (steps - i) * 0.9
        base.box(f"GEO-Kuelap_PuebloAlto_Stair_{i}", (3.0, 0.9, zt - P_LOW + 0.5), (sx, yy + 0.45, (zt + P_LOW - 0.5) / 2), mats["wall"], "city", 2.0, 0.01)


def access(mats, k, side, ya):
    """Acceso en embudo: corredor abierto dentro del relleno, paralelo a la muralla,
    que sube y se estrecha hasta el paso de una persona (trazado inferido)."""
    n = 20
    g0 = terrain_height(center_x(ya - 2) + side * (half_width(ya - 2) + 3), ya - 2) + 0.4
    top = level(ya)
    for i in range(n):
        y0 = ya - 4.0 + (CORRIDOR_LEN + 4.0) * i / n
        y1 = ya - 4.0 + (CORRIDOR_LEN + 4.0) * (i + 1) / n
        c0, c1 = corridor(side, ya, y0), corridor(side, ya, y1)
        floor = g0 + (top - g0) * min(1.0, (i + 1) / (n - 2))
        out0, out1 = c0[0] + side * 0.3, c1[0] + side * 0.3
        in0, in1 = c0[1] - side * 0.2, c1[1] - side * 0.2
        prism(f"GEO-Kuelap_Access{k}_Step_{i:02d}",
              [(out0, y0, g0 - 3), (in0, y0, g0 - 3), (in1, y1, g0 - 3), (out1, y1, g0 - 3)],
              [(out0, y0, floor), (in0, y0, floor), (in1, y1, floor), (out1, y1, floor)],
              mats["house"], "city", 2.0, 0.01)
        # Muro interior que contiene el relleno de la plataforma.
        w0, w1 = c0[1], c1[1]
        prism(f"GEO-Kuelap_Access{k}_Inner_{i:02d}",
              [(w0, y0, g0 - 3), (w1, y1, g0 - 3), (w1 - side * 4.2, y1, g0 - 3), (w0 - side * 4.2, y0, g0 - 3)],
              [(w0, y0, top + 0.7), (w1, y1, top + 0.7), (w1 - side * 4.2, y1, top + 0.7), (w0 - side * 4.2, y0, top + 0.7)],
              mats["wall"])
    # Jambas de la portada exterior.
    for j, yy in enumerate((ya - 4.6, ya + 0.6)):
        xe = center_x(yy) + side * half_width(yy)
        base.box(f"GEO-Kuelap_Access{k}_Jamb_{j}", (WALL_T + 1.6, 1.2, top + 1.6 - g0 + 2), (xe - side * (WALL_T / 2 - 0.4), yy, (top + 1.6 + g0 - 2) / 2), mats["wall"], "city", 6.0, 0.03)


# --------------------------------------------------------------------------
# Casas, Tintero y Torreón
# --------------------------------------------------------------------------


def ring(name, cx, cy, z0, r, h, t, mat, segs=16, gap=0.5, layer="city", lod1_exclude=False):
    """Muro circular con vano de acceso; UV envolvente."""
    a0 = gap / 2
    angles = [a0 + (math.tau - gap) * i / segs for i in range(segs + 1)]
    verts, faces = [], []
    for a in angles:
        c, s = math.cos(a), math.sin(a)
        verts.extend([
            (cx + c * r, cy + s * r, z0), (cx + c * r, cy + s * r, z0 + h),
            (cx + c * (r - t), cy + s * (r - t), z0 + h), (cx + c * (r - t), cy + s * (r - t), z0),
        ])
    for i in range(segs):
        a, b = i * 4, (i + 1) * 4
        faces.extend([(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 2, b + 2, b + 3, a + 3)])
    faces.extend([(0, 1, 2, 3), (segs * 4 + 3, segs * 4 + 2, segs * 4 + 1, segs * 4)])
    mesh = bpy.data.meshes.new(f"MESH-{name}")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    base.bucket(layer.title()).objects.link(obj)
    obj.data.materials.append(mat)
    obj["layer"] = layer
    obj["lod1_exclude"] = lod1_exclude
    base.uv_cube(obj, 3.0)
    return obj


def frieze_band(name, cx, cy, z0, z1, r, register, mat, segs=20, gap=0.5):
    a0 = gap / 2
    height = z1 - z0
    circ = (math.tau - gap) * r
    tile = 4.0 * height
    verts, faces, uvs = [], [], []
    v0, v1 = register / 4 + 0.002, (register + 1) / 4 - 0.002
    for i in range(segs + 1):
        a = a0 + (math.tau - gap) * i / segs
        c, s = math.cos(a), math.sin(a)
        verts.extend([(cx + c * r, cy + s * r, z0), (cx + c * r, cy + s * r, z1)])
        u = circ * i / segs / tile
        uvs.append(((u, v0), (u, v1)))
    for i in range(segs):
        a = i * 2
        faces.append((a, a + 2, a + 3, a + 1))
    mesh = bpy.data.meshes.new(f"MESH-{name}")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        for loop in poly.loop_indices:
            vi = mesh.loops[loop].vertex_index
            uv.data[loop].uv = uvs[vi // 2][vi % 2]
    obj = bpy.data.objects.new(name, mesh)
    base.bucket("Props").objects.link(obj)
    obj.data.materials.append(mat)
    obj["layer"] = "props"
    obj["lod1_exclude"] = False
    return obj


def houses(mats):
    placed = []
    regs = (REG_RHOMB, REG_ZIGZAG, REG_CHAIN, REG_DOUBLE)
    attempts = 0
    while len(placed) < 210 and attempts < 9000:
        attempts += 1
        y = rng.uniform(-HALF_LEN + 30, HALF_LEN - 30)
        x = center_x(y) + rng.uniform(-1, 1) * (half_width(y) - 9)
        r = rng.uniform(2.5, 4.0)
        if not inside(x, y, r + 7):
            continue
        if abs(y - ALTO_Y) < r + 5 or math.hypot(x - center_x(-235), y + 235) < r + 14 or (y > 245 and abs(x - center_x(262)) < 14):
            continue
        if any(ya - 10 < y < ya + CORRIDOR_LEN + 8 and side * (x - center_x(y)) > half_width(y) - WALL_T - 3.2 - 6 - r for side, ya in ACCESSES):
            continue
        if any(math.hypot(x - px, y - py) < r + pr + 1.6 for px, py, pr in placed):
            continue
        if math.hypot(x - center_x(FEATURE_Y) - 14, y - FEATURE_Y + 4) < r + 16:
            continue
        placed.append((x, y, r))
    featured = [(center_x(y) + dx, y, r) for dx, y, r, _ in FEATURE]
    placed = featured + placed
    frieze_count = 0
    for k, (x, y, r) in enumerate(placed):
        z0 = level(y) - 0.2
        h = rng.uniform(1.3, 2.6) if k >= len(featured) else 2.9
        gap = rng.uniform(0.35, 0.55)
        rot = rng.uniform(0, math.tau) if k >= len(featured) else math.pi * 0.75
        name = f"GEO-Kuelap_House_{k:03d}"
        obj = ring(name, 0, 0, 0, r, h, 0.55, mats["house"], 24, gap, "city", False)
        obj.location = (x, y, z0)
        obj.rotation_euler = (0, 0, rot)
        if k < len(featured) or (rng.random() < 0.3 and h > 1.8):
            reg = FEATURE[k][3] if k < len(featured) else regs[k % 4]
            band = frieze_band(f"{name}_Frieze", 0, 0, h - 0.95, h - 0.25, r + 0.04, reg, mats["frieze"], 24, gap)
            band.location = (x, y, z0)
            band.rotation_euler = (0, 0, rot)
            frieze_count += 1
        if rng.random() < 0.25:
            base.box(f"{name}_Mortar", (1.0, 0.7, 0.5), (x + r * 0.35, y, z0 + 0.25), mats["rock"], "props", 1.0, 0.01, True)
    return placed, frieze_count


def replica_house(mats, x, y):
    """Casa con techo cónico: hipótesis basada en las réplicas del sitio."""
    z0 = level(y) - 0.2
    ring("GEO-Kuelap_Replica_Wall", x, y, z0, 4.0, 3.0, 0.55, mats["house"], 20, 0.45, "reference")
    frieze_band("GEO-Kuelap_Replica_Frieze", x, y, z0 + 2.0, z0 + 2.8, 4.04, REG_RHOMB, mats["frieze"], 24, 0.45)
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=4.9, radius2=0.15, depth=6.5, location=(x, y, z0 + 3.0 + 3.25))
    roof = bpy.context.object
    roof.name = "GEO-Kuelap_Replica_Roof"
    roof.data.name = "MESH-Kuelap_Replica_Roof"
    roof.data.materials.append(mats["thatch"])
    roof["layer"] = "reference"
    roof["lod1_exclude"] = False
    base.add_to(roof, base.bucket("Reference"))
    base.uv_cube(roof, 3.0)


def tintero(mats):
    x, y = center_x(-235), -235.0
    z0 = level(y) - 0.3
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=4.6, radius2=6.8, depth=5.5, location=(x, y, z0 + 2.75))
    cone = bpy.context.object
    cone.name = "GEO-Kuelap_Tintero"
    cone.data.name = "MESH-Kuelap_Tintero"
    cone.data.materials.append(mats["wall"])
    cone["layer"] = "city"
    cone["lod1_exclude"] = False
    base.add_to(cone, base.bucket("City"))
    base.uv_cube(cone, 4.0)
    ring("GEO-Kuelap_Tintero_Parapet", x, y, z0 + 5.5, 6.8, 0.7, 0.6, mats["wall"], 40, 0.02, "city")
    return x, y, z0


def torreon(mats):
    y = 262.0
    x = center_x(y)
    z0 = level(y) - 0.3
    frustum = [(x - 3.5, y - 4.5, z0), (x + 3.5, y - 4.5, z0), (x + 3.5, y + 4.5, z0), (x - 3.5, y + 4.5, z0)]
    top = [(x - 3.1, y - 4.1, z0 + 7.0), (x + 3.1, y - 4.1, z0 + 7.0), (x + 3.1, y + 4.1, z0 + 7.0), (x - 3.1, y + 4.1, z0 + 7.0)]
    prism("GEO-Kuelap_Torreon", frustum, top, mats["wall"], "city", 4.0, 0.03)
    return x, y, z0


def vegetation(mats):
    count = 0
    tries = 0
    while count < 150 and tries < 4000:
        tries += 1
        y = rng.uniform(-700, 700)
        x = center_x(y) + rng.choice((-1, 1)) * rng.uniform(62, 480)
        z = terrain_height(x, y)
        if z < -300:
            continue
        base.tree(f"GEO-Kuelap_Tree_{count:03d}", x, y, z, rng.uniform(0.9, 1.6), mats, lod1_exclude=(count % 2 == 1))
        count += 1
    k = 0
    while k < 14:
        y = rng.uniform(-240, 240)
        x = center_x(y) + rng.uniform(-1, 1) * (half_width(y) - 12)
        if inside(x, y, 10) and math.hypot(x - center_x(-235), y + 235) > 40:
            base.tree(f"GEO-Kuelap_Tree_In_{k:02d}", x, y, level(y) - 0.2, rng.uniform(0.8, 1.1), mats, lod1_exclude=(k % 2 == 1))
            k += 1
    for i in range(50):
        y = rng.uniform(-500, 500)
        x = center_x(y) + rng.choice((-1, 1)) * rng.uniform(70, 300)
        moche.rock_mesh(f"GEO-Kuelap_Rock_{i:02d}", x, y, terrain_height(x, y) - 0.5, rng.uniform(1.5, 4.0), rng.uniform(0.8, 2.2), mats["rock"], "props", 1)


def lights_and_cameras(scene, frieze_house, tint, tower):
    sun_data = bpy.data.lights.new("LGT-Kuelap_Sun", "SUN")
    sun_data.energy = 3.6
    sun_data.angle = math.radians(6)
    sun_data.color = (1.0, 0.9, 0.78)
    sun = bpy.data.objects.new("LGT-Kuelap_Sun", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(40), math.radians(12), math.radians(-60))
    fill_data = bpy.data.lights.new("LGT-Kuelap_Fill", "AREA")
    fill_data.energy = 1400
    fill_data.shape = "DISK"
    fill_data.size = 500
    fill_data.color = (0.66, 0.76, 0.90)
    fill = bpy.data.objects.new("LGT-Kuelap_Fill", fill_data)
    scene.collection.objects.link(fill)
    fill.location = (-400, -300, 300)
    fill.rotation_euler = (Vector((0, 0, 0)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    fx, fy, fr = frieze_house
    access_y = ACCESSES[0][1]
    ax = center_x(access_y) + half_width(access_y)
    camera_defs = {
        "Hero": ((360, -300, 95), (0, -30, -8), 30),
        "Tour1": ((170, -170, terrain_height(170, -170) + 40), (30, -40, -6), 30),
        "Tour2": ((ax + 26, access_y - 30, terrain_height(ax + 26, access_y - 30) + 4), (ax, access_y - 2, terrain_height(ax + 3, access_y - 2) + 7), 34),
        "Tour3": ((center_x(-160) - 10, -170, P_LOW + 14), (center_x(-80), -80, P_LOW), 36),
        "Tour4": ((fx + 5.0, fy - 12.5, level(fy) + 2.2), (fx - 3.0, fy + 2.0, level(fy) + 1.6), 34),
        "Tour5": ((center_x(110) + 30, 110, P_HIGH + 26), (tower[0], tower[1] - 30, P_HIGH + 2), 36),
        "Tour6": ((tint[0] + 22, tint[1] + 20, tint[2] + 10), (tint[0], tint[1], tint[2] + 3), 38),
    }
    for name, (pos, target, lens) in camera_defs.items():
        cam_data = bpy.data.cameras.new(f"CAM-Kuelap_{name}")
        cam_data.lens = lens
        cam_data.clip_end = 6000
        cam = bpy.data.objects.new(f"CAM-Kuelap_{name}", cam_data)
        scene.collection.objects.link(cam)
        cam.location = pos
        cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = bpy.data.objects["CAM-Kuelap_Hero"]
    return camera_defs


def main():
    scene = base.clean_scene()
    scene.world.name = "WORLD-Kuelap"
    scene_collections(scene)
    mats = make_materials()
    terrain(mats)
    platform_fill(mats)
    segments = perimeter_wall(mats)
    for k, (side, ya) in enumerate(ACCESSES):
        access(mats, k, side, ya)
    pueblo_alto_wall(mats)
    placed, friezes = houses(mats)
    tint = tintero(mats)
    tower = torreon(mats)
    rx, ry = center_x(-120) + 14, -120.0
    replica_house(mats, rx, ry)
    vegetation(mats)
    frieze_house = placed[0]
    for i, (x, y) in enumerate(((center_x(-80) + 6, -80), (center_x(-160), -150), (tint[0] + 9, tint[1] + 2), (tower[0] - 6, tower[1] - 10), (rx + 6, ry - 2))):
        moche.human(f"GEO-Kuelap_Human_{i}", x, y, level(y) - 0.15, mats)
    camera_defs = lights_and_cameras(scene, frieze_house, tint, tower)
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.58, 0.64, 0.70, 1.0)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90
    scene.render.filepath = PREVIEW
    if os.environ.get("KUELAP_SKIP_RENDER") != "1":
        bpy.ops.render.render(write_still=True)
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    tris = 0
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            tris += len(obj.data.loop_triangles)
    print("KUELAP_HIGHPOLY_OK", OUT_BLEND, "segments", segments, "houses", len(placed), "friezes", friezes, "tris", tris)
    print("KUELAP_CAMERAS", json.dumps({k: {"position": [round(c, 2) for c in v[0]], "target": [round(c, 2) for c in v[1]], "lens": v[2]} for k, v in camera_defs.items()}))


if __name__ == "__main__":
    main()
