"""Genera el preview v0.2 del núcleo monumental de Wari.

Uso:
  blender --background --python scripts/wari/build_wari_highpoly_v0_2.py

Cambios respecto a la v0.1 (scripts/wari/build_wari_highpoly.py):
- Meseta serrana con quebradas y cerros en lugar de un llano desértico; pasto,
  tierra y roca según la pendiente.
- Muros de pirca (piedra con mortero de barro) con base que sigue el terreno,
  coronamiento erosionado y talud de derrumbe. Capillapata ya no se hunde.
- Plaza central asentada en el terreno (la v0.1 flotaba ~3 m) y terrazas
  meridionales que sí se elevan, con muros de contención.
- Bloque de grupos de patio (patio central rodeado de galerías), tipología
  documentada de Wari; el trazado concreto es inferido.
- Templo en D con nichos y revoque, Monqachayoc hundido y Cheqo Huasi con
  galerías de dos niveles; vegetación serrana (molles, cactus columnares).

La planta sigue siendo una lectura de conjunto; no se copian planos ni
imágenes oficiales.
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
sys.path.insert(0, os.path.join(ROOT, "scripts", "wari"))
import build_aypate_blockout as base  # noqa: E402
import build_moche_highpoly as moche  # noqa: E402
import build_wari_highpoly as w1  # noqa: E402

OUT_BLEND = os.path.join(ROOT, "blender", "wari", "wari_highpoly_v0.2.blend")
PREVIEW = os.environ.get("WARI_PREVIEW", "/tmp/wari_highpoly_v0.2.jpg")
SEED = 7419
TERRAIN_SIZE = 2000.0
TERRAIN_N = 230
rng = random.Random(SEED)
noise = moche.noise

TERRACE_Y0 = -62.0  # borde superior de las terrazas meridionales
TERRACE_STEP = 2.2
TERRACE_RUN = 17.0
TERRACE_N = 4
PATIO = (-39.0, 30.0, 3, 2, 26.0)  # x0, y0, columnas, filas, lado de celda
MONQ = (104.0, -40.0)


def scene_collections(scene):
    for name in ("City", "Terrain", "Props", "Reference"):
        col = bpy.data.collections.new(f"COL-Wari_{name}")
        scene.collection.children.link(col)
    base.bucket = lambda name: bpy.data.collections[f"COL-Wari_{name}"]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# --------------------------------------------------------------------------
# Terreno: meseta con quebradas
# --------------------------------------------------------------------------


def terrain_height(x, y):
    z = -0.02 * y
    z -= 0.13 * max(0.0, -y + TERRACE_Y0)  # ladera sur, donde van las terrazas
    for side in (-1, 1):
        d = abs(x - side * (290 + 25 * math.sin(y * 0.008 + side)))
        z -= 48.0 * math.exp(-((d / 55.0) ** 2))
    z -= 55.0 * smooth((-y - 260) / 260)
    z += 150.0 * smooth((abs(x) - 420) / 420) + 110.0 * smooth((y - 330) / 380)
    z += 1.2 * noise(x, y, 0.012) + 0.4 * noise(x * 2.3, y * 2.3, 0.04)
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
    mesh = bpy.data.meshes.new("MESH-Wari_Terrain")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("GEO-Wari_Terrain", mesh)
    base.bucket("Terrain").objects.link(obj)
    obj.data.materials.append(mats["grass"])
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        poly.use_smooth = True
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv = ((co.x + size / 2) / 22.0, (co.y + size / 2) / 22.0)
    obj["layer"] = "terrain"
    obj["lod1_exclude"] = False
    # Hueco bajo el patio hundido de Monqachayoc; lo cubre su propia malla de 1 m.
    mcx, mcy = MONQ
    for v in mesh.vertices:
        if max(abs(v.co.x - mcx), abs(v.co.y - mcy)) < 13.5:
            v.co.z = terrain_height(mcx, mcy) - 6.0
    mesh.update()
    return obj


# --------------------------------------------------------------------------
# Materiales
# --------------------------------------------------------------------------


def pirca_texture(name, seed, size=2048, cells=22, tone=(0.47, 0.42, 0.35)):
    """Pirca: piedras irregulares asentadas en barro (Voronoi aplanado, procedural)."""
    r = np.random.default_rng(seed)
    gx = cells
    gy = int(cells * 1.6)
    pts = r.random((gy, gx, 2)).astype(np.float32)
    tint = r.uniform(0.78, 1.12, (gy, gx)).astype(np.float32)
    u = (np.arange(size, dtype=np.float32) + 0.5) / size
    U, V = np.meshgrid(u * gx, u * gy)
    cu, cv = np.floor(U).astype(np.int32), np.floor(V).astype(np.int32)
    f1 = np.full((size, size), 9.0, np.float32)
    f2 = np.full((size, size), 9.0, np.float32)
    best = np.zeros((size, size), np.float32)
    for dv in (-1, 0, 1):
        for du in (-1, 0, 1):
            iu = (cu + du) % gx
            iv = (cv + dv) % gy
            px = cu + du + pts[iv, iu, 0]
            py = cv + dv + pts[iv, iu, 1]
            d = np.hypot((U - px) * 1.0, (V - py) * 1.6)
            closer = d < f1
            f2 = np.where(closer, f1, np.minimum(f2, d))
            best = np.where(closer, tint[iv, iu], best)
            f1 = np.where(closer, d, f1)
    edge = f2 - f1
    stone = np.clip(edge / 0.16, 0, 1)
    grain = base.fbm(size, 36, seed + 3, 3).T
    base_rgb = np.array(tone, np.float32)
    mortar = np.array((0.34, 0.28, 0.21), np.float32)
    rgb = (base_rgb * best[:, :, None]) * stone[:, :, None] + mortar * (1 - stone[:, :, None])
    rgb *= (0.84 + 0.3 * grain)[:, :, None]
    hgt = stone * (0.7 + 0.3 * np.sqrt(np.clip(edge, 0, 1)))
    diffuse = base.image(f"IMG-Wari_{name}_diffuse", rgb)
    gy2, gx2 = np.gradient(hgt)
    nx, ny, nz = -gx2 * 7.0, -gy2 * 7.0, np.ones_like(hgt)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    normal = np.stack([(nx / length) * 0.5 + 0.5, (ny / length) * 0.5 + 0.5, (nz / length) * 0.5 + 0.5], axis=-1)
    return diffuse, base.image(f"IMG-Wari_{name}_normal", normal, True)


def ground_texture(name, seed, lo, hi, green=0.0, size=2048):
    """Suelo seco serrano: mezcla de tierra y pasto ralo con matas verdes dispersas."""
    height = base.fbm(size, 5, seed)
    detail = base.fbm(size, 28, seed + 11, 3)
    h = np.clip(0.2 + 0.6 * height + 0.25 * detail, 0, 1)[:, :, None]
    rgb = np.array(lo, np.float32) * (1 - h) + np.array(hi, np.float32) * h
    if green:
        tuft = np.clip((base.fbm(size, 60, seed + 21, 2) - 0.62) * 4.0, 0, 1)[:, :, None] * green
        rgb = rgb * (1 - tuft) + np.array((0.22, 0.26, 0.12), np.float32) * tuft
    diffuse = base.image(f"IMG-Wari_{name}_diffuse", rgb)
    rough = base.image(f"IMG-Wari_{name}_roughness", np.clip(0.75 + 0.2 * detail, 0, 1)[:, :, None].repeat(3, axis=2), True)
    gy, gx = np.gradient(height * 0.6 + detail * 0.4)
    nx, ny, nz = -gx * 6.0, -gy * 6.0, np.ones_like(height)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    normal = np.stack([(nx / length) * 0.5 + 0.5, (ny / length) * 0.5 + 0.5, (nz / length) * 0.5 + 0.5], axis=-1)
    return diffuse, rough, base.image(f"IMG-Wari_{name}_normal", normal, True)


def make_materials():
    pirca_d, pirca_n = pirca_texture("Pirca", SEED)
    pirca2_d, pirca2_n = pirca_texture("PircaDark", SEED + 5, 1024, 14, (0.38, 0.34, 0.28))
    grass = ground_texture("Grass", SEED + 51, (0.30, 0.27, 0.16), (0.55, 0.49, 0.32), 0.7)
    earth = ground_texture("Earth", SEED + 20, (0.36, 0.29, 0.21), (0.56, 0.47, 0.35), 0.15, 1024)
    rock = base.texture_set("WariRock", SEED + 33, (0.33, 0.30, 0.27), (0.52, 0.48, 0.42), "stone", 1024)
    plaster = base.texture_set("WariPlaster", SEED + 31, (0.52, 0.48, 0.41), (0.66, 0.61, 0.52), "stone", 1024)
    red = base.texture_set("WariRed", SEED + 37, (0.36, 0.12, 0.08), (0.56, 0.21, 0.14), "stone", 1024)
    mats = {
        "stone": base.material("MAT-Wari_Pirca", pirca_d, None, pirca_n, roughness_value=0.92),
        "stone_dark": base.material("MAT-Wari_PircaDark", pirca2_d, None, pirca2_n, roughness_value=0.92),
        "grass": base.material("MAT-Wari_Grass", *grass),
        "earth": base.material("MAT-Wari_Earth", *earth),
        "rock": base.material("MAT-Wari_Rock", *rock),
        "plaster": base.material("MAT-Wari_Plaster", *plaster),
        "red": base.material("MAT-Wari_Red", *red),
        "water": base.material("MAT-Wari_Water", color=(0.08, 0.15, 0.15, 1.0), roughness_value=0.3),
        "wood": base.material("MAT-Wari_Wood", color=(0.16, 0.10, 0.06, 1.0), roughness_value=0.9),
        "leaf": base.material("MAT-Wari_Leaf", color=(0.16, 0.22, 0.09, 1.0), roughness_value=0.92),
        "leaf_dark": base.material("MAT-Wari_LeafDark", color=(0.09, 0.15, 0.06, 1.0), roughness_value=0.94),
        "cactus": base.material("MAT-Wari_Cactus", color=(0.17, 0.25, 0.14, 1.0), roughness_value=0.8),
        "clay": base.material("MAT-Wari_Clay", color=(0.42, 0.26, 0.16, 1.0), roughness_value=0.8),
    }
    for img in bpy.data.images:
        img.name = img.name.replace("IMG-Aypate_", "IMG-Wari_")
    return mats


# --------------------------------------------------------------------------
# Muros de pirca
# --------------------------------------------------------------------------


def pirca(name, p0, p1, height, bt, tt, mat, gaps=(), step=2.0, talus=1.4, seed=0, base_z=None, ruin=0.12, layer="city"):
    """Muro de pirca que sigue el terreno, con talud de derrumbe y coronamiento erosionado."""
    (x0, y0), (x1, y1) = p0, p1
    length = math.hypot(x1 - x0, y1 - y0)
    dx, dy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = -dy, dx
    cuts = [0.0]
    for c, wdt in sorted(gaps):
        cuts += [c - wdt / 2, c + wdt / 2]
    cuts.append(length)
    objs = []
    for r in range(0, len(cuts), 2):
        t0, t1 = cuts[r], cuts[r + 1]
        if t1 - t0 < 0.5:
            continue
        n = max(1, int((t1 - t0) / step))
        verts, faces = [], []
        m = 6
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            px, py = x0 + dx * t, y0 + dy * t
            z0 = base_z if base_z is not None else terrain_height(px, py)
            e = noise(px * 1.9 + seed, py * 1.9, 0.06)
            top = z0 + height * (1 - ruin + ruin * 0.6 * e)
            tl = z0 + 0.55 + 0.35 * noise(px, py + seed, 0.13)
            prof = [(-(bt / 2 + talus), z0 - 0.5), (-bt / 2, tl), (-tt / 2, top), (tt / 2, top - 0.1 * e), (bt / 2, tl), (bt / 2 + talus, z0 - 0.5)]
            for o, z in prof:
                verts.append((px + nx * o, py + ny * o, z))
        for i in range(n):
            for k in range(m - 1):
                a = i * m + k
                faces.append((a, a + 1, a + m + 1, a + m))
        faces.append(tuple(range(m - 1, -1, -1)))
        faces.append(tuple(n * m + k for k in range(m)))
        obj = moche.mesh_obj(f"{name}_{r // 2}", verts, faces, mat, layer, 0.0, 2.5)
        objs.append(obj)
    return objs


def niches_along(name, p0, p1, z, count, mat, inset, depth=0.35):
    (x0, y0), (x1, y1) = p0, p1
    for i in range(count):
        t = (i + 0.5) / count
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        axis_x = abs(x1 - x0) > abs(y1 - y0)
        size = (0.9, depth, 1.2) if axis_x else (depth, 0.9, 1.2)
        base.box(f"{name}_{i}", size, (x + (0 if axis_x else inset), y + (inset if axis_x else 0), z), mat, "props", 1.2, 0.01, True)


# --------------------------------------------------------------------------
# Sectores
# --------------------------------------------------------------------------


def capillapata(mats):
    """Doble muro de 8–12 m (segmento de 360 m) con galerías transversales inferidas."""
    yn, ys = 150.0, 139.0
    pirca("GEO-Wari_Capillapata_N", (-180, yn), (180, yn), 11.0, 3.0, 1.0, mats["stone"], step=3.0, talus=2.4, seed=1, ruin=0.22)
    pirca("GEO-Wari_Capillapata_S", (-180, ys), (180, ys), 9.0, 2.8, 0.95, mats["stone"], [(180.0, 4.0), (60.0, 3.0), (300.0, 3.0)], step=3.0, talus=2.2, seed=2, ruin=0.25)
    for i, x in enumerate(range(-165, 180, 30)):
        pirca(f"GEO-Wari_Capillapata_Cross_{i:02d}", (x, ys + 1.2), (x, yn - 1.3), 6.5, 1.0, 0.8, mats["stone_dark"], step=2.0, talus=0.6, seed=10 + i, ruin=0.35)
    for i in range(9):
        x = -160 + i * 40
        base.box(f"GEO-Wari_Capillapata_Niche_{i}", (1.4, 0.4, 1.8), (x, ys - 1.25, terrain_height(x, ys) + 2.6), mats["stone_dark"], "props", 1.2, 0.01, True)


def plaza(mats):
    """Plaza central (inferida) con muros revocados de blanco y nichos."""
    cx, cy, w, d = 0.0, 0.0, 46.0, 38.0
    z = terrain_height(cx, cy) + 0.2

    def floor(x, y):
        return z if abs(x - cx) < w / 2 - 0.5 and abs(y - cy) < d / 2 - 0.5 else terrain_height(x, y) - 0.6

    moche.heightfield("GEO-Wari_Plaza_Floor", cx - w / 2 - 4, cx + w / 2 + 4, cy - d / 2 - 4, cy + d / 2 + 4, 1.5, floor, mats["earth"], "city", -60.0)
    walls = (
        ("N", (cx - w / 2, cy + d / 2), (cx + w / 2, cy + d / 2), [(w / 2 - 8, 3.0), (w / 2 + 8, 3.0)]),
        ("S", (cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), [(w / 2, 3.5)]),
        ("W", (cx - w / 2, cy - d / 2 - 0.6), (cx - w / 2, cy + d / 2 + 0.6), [(d / 2 + 0.6, 3.0)]),
        ("E", (cx + w / 2, cy - d / 2 - 0.6), (cx + w / 2, cy + d / 2 + 0.6), [(d / 2 + 0.6, 3.0)]),
    )
    for tag, p0, p1, gaps in walls:
        pirca(f"GEO-Wari_Plaza_{tag}", p0, p1, 3.2, 1.2, 0.9, mats["stone"], gaps, base_z=z - 0.3, talus=0.5, seed=ord(tag), ruin=0.15)
    # Restos de revoque blanco en las caras interiores (técnica documentada; extensión inferida).
    for i, (x0, x1) in enumerate(((-w / 2 + 1, -10.5), (-5.5, 5.5), (10.5, w / 2 - 1))):
        base.box(f"GEO-Wari_Plaza_Plaster_N{i}", (x1 - x0, 0.12, 2.3), (cx + (x0 + x1) / 2, cy + d / 2 - 0.5, z + 1.25), mats["plaster"], "props", 2.0, 0.01, True)
    for i, (x0, x1) in enumerate(((-w / 2 + 1, -2.0), (2.0, w / 2 - 1))):
        base.box(f"GEO-Wari_Plaza_Plaster_S{i}", (x1 - x0, 0.12, 2.0), (cx + (x0 + x1) / 2, cy - d / 2 + 0.5, z + 1.1), mats["plaster"], "props", 2.0, 0.01, True)
    niches_along("GEO-Wari_Plaza_Niche_N", (cx - 20, cy + d / 2), (cx - 10, cy + d / 2), z + 1.4, 3, mats["stone_dark"], -0.55)
    niches_along("GEO-Wari_Plaza_Niche_N2", (cx + 10, cy + d / 2), (cx + 20, cy + d / 2), z + 1.4, 3, mats["stone_dark"], -0.55)
    # Banda roja sobre el revoque blanco (documentada como técnica; posición inferida).
    base.box("GEO-Wari_Plaza_RedBand", (w - 2, 0.15, 0.4), (cx, cy + d / 2 - 0.6, z + 2.2), mats["red"], "props", 2.0, 0.01, True)
    # Patio hundido al centro.
    pz = z - 1.1
    base.box("GEO-Wari_Plaza_SunkenFloor", (14, 14, 0.25), (cx, cy, pz), mats["earth"], "city", 3.0, 0.01)
    for tag, (sx, sy, ln, ax) in (("N", (0, 7, 14.8, "x")), ("S", (0, -7, 14.8, "x")), ("W", (-7, 0, 14, "y")), ("E", (7, 0, 14, "y"))):
        size = (ln, 0.8, 1.35) if ax == "x" else (0.8, ln, 1.35)
        base.box(f"GEO-Wari_Plaza_Sunken_{tag}", size, (cx + sx, cy + sy, pz + 0.55), mats["stone"], "city", 2.0, 0.02)
    base.stairs("GEO-Wari_Plaza_SunkenStairs", (cx, cy - 6.6, pz), 2.4, 0.5, 0.22, 4, "y", mats["stone"])
    return z


def patio_groups(mats):
    """Grupos de patio: patio central rodeado de galerías estrechas (tipología documentada; trazado inferido)."""
    x0, y0, cols, rows, c = PATIO
    zc = terrain_height(x0 + cols * c / 2, y0 + rows * c / 2)
    x1, y1 = x0 + cols * c, y0 + rows * c
    # Muro exterior del bloque.
    for tag, p0, p1, gaps in (
        ("S", (x0, y0), (x1, y0), [(c * 1.5, 2.2)]),
        ("N", (x0, y1), (x1, y1), []),
        ("W", (x0, y0 - 0.7), (x0, y1 + 0.7), []),
        ("E", (x1, y0 - 0.7), (x1, y1 + 0.7), [(c * 0.5 + 0.7, 2.0)]),
    ):
        pirca(f"GEO-Wari_PatioBlock_{tag}", p0, p1, 7.0, 1.4, 1.0, mats["stone"], gaps, talus=1.2, seed=20 + ord(tag), ruin=0.25)
    # Divisiones entre celdas.
    for i in range(1, cols):
        x = x0 + i * c
        pirca(f"GEO-Wari_PatioBlock_DivX_{i}", (x, y0 + 0.7), (x, y1 - 0.7), 6.0, 1.1, 0.8, mats["stone"], [(c * 0.5, 1.6)], talus=0.8, seed=40 + i, ruin=0.3)
    for j in range(1, rows):
        y = y0 + j * c
        pirca(f"GEO-Wari_PatioBlock_DivY_{j}", (x0 + 0.7, y), (x1 - 0.7, y), 6.0, 1.1, 0.8, mats["stone"], [(c * 1.5, 1.6)], talus=0.8, seed=50 + j, ruin=0.3)
    # Cada celda: galerías de ~4 m de ancho alrededor de un patio.
    k = 0
    for i in range(cols):
        for j in range(rows):
            cx, cy = x0 + (i + 0.5) * c, y0 + (j + 0.5) * c
            g = c / 2 - 4.6  # semilado del patio
            z = terrain_height(cx, cy)
            for tag, p0, p1, gaps in (
                ("S", (cx - g, cy - g), (cx + g, cy - g), [(g, 1.4)]),
                ("N", (cx - g, cy + g), (cx + g, cy + g), [(g, 1.4)]),
                ("W", (cx - g, cy - g - 0.4), (cx - g, cy + g + 0.4), [(g + 0.4, 1.4)]),
                ("E", (cx + g, cy - g - 0.4), (cx + g, cy + g + 0.4), [(g + 0.4, 1.4)]),
            ):
                pirca(f"GEO-Wari_Patio_{k}_{tag}", p0, p1, 4.2 + 0.8 * rng.random(), 0.8, 0.6, mats["stone"], gaps, talus=0.6, seed=60 + k * 4 + ord(tag), ruin=0.35)
            base.box(f"GEO-Wari_Patio_{k}_Floor", (2 * g - 0.8, 2 * g - 0.8, 0.2), (cx, cy, z + 0.05), mats["earth"], "city", 3.0, 0.01)
            niches_along(f"GEO-Wari_Patio_{k}_Niche", (cx - g + 2, cy + g), (cx + g - 2, cy + g), z + 1.3, 4, mats["stone_dark"], -0.42)
            # Ménsulas de piedra: indicio de un segundo piso (documentado en galerías Wari; altura inferida).
            for s in (-1, 1):
                base.box(f"GEO-Wari_Patio_{k}_Corbel_{s + 1}", (2 * g - 1, 0.35, 0.18), (cx, cy + s * (g + 0.45), z + 2.9), mats["stone_dark"], "props", 1.5, 0.01, True)
            k += 1
    return zc


def vegachayoc(mats):
    """Vegachayoc Moqo: plataforma con templo en D (diámetro inferido)."""
    px, py, pw, pd = -128.0, 42.0, 62.0, 50.0
    ztop = max(terrain_height(px + sx * pw / 2, py + sy * pd / 2) for sx in (-1, 1) for sy in (-1, 1)) + 2.6

    def plat(x, y):
        if abs(x - px) < pw / 2 and abs(y - py) < pd / 2:
            return ztop + 0.15 * noise(x * 3, y * 3, 0.1)
        return terrain_height(x, y) - 1.0

    moche.heightfield("GEO-Wari_Vegachayoc_Platform", px - pw / 2 - 4, px + pw / 2 + 4, py - pd / 2 - 4, py + pd / 2 + 4, 2.0, plat, mats["earth"], "city", -60.0)
    for tag, p0, p1 in (("S", (px - pw / 2, py - pd / 2), (px + pw / 2, py - pd / 2)), ("N", (px - pw / 2, py + pd / 2), (px + pw / 2, py + pd / 2)),
                         ("W", (px - pw / 2, py - pd / 2 - 0.8), (px - pw / 2, py + pd / 2 + 0.8)), ("E", (px + pw / 2, py - pd / 2 - 0.8), (px + pw / 2, py + pd / 2 + 0.8))):
        gaps = [(pd / 2 + 0.8, 4.4)] if tag == "E" else []
        pirca(f"GEO-Wari_Vegachayoc_Retain_{tag}", p0, p1, ztop + 0.6, 1.6, 1.2, mats["stone"], gaps, base_z=0.0, talus=1.0, seed=70 + ord(tag), ruin=0.05)
    # Los muros de contención usan base_z=0 y altura absoluta; se bajan a la cota del terreno con el talud.
    for obj in [o for o in bpy.data.objects if o.name.startswith("GEO-Wari_Vegachayoc_Retain_")]:
        for v in obj.data.vertices:
            if v.co.z < 1.0:
                v.co.z = terrain_height(v.co.x, v.co.y) - 0.6
    sz = terrain_height(px + pw / 2 + 9, py)
    steps = 10
    for i in range(steps):
        h = sz + (ztop - sz) * (i + 1) / steps
        base.box(f"GEO-Wari_Vegachayoc_Stairs_{i}", (0.9, 4.0, h - sz + 0.6), (px + pw / 2 + 9 - (i + 0.5) * 0.9, py, (h + sz - 0.6) / 2), mats["stone"], "city", 2.0, 0.01)
    # Templo en D: muro curvo al oeste y muro recto al este con vano.
    tcx, tcy, tr = px + 6, py, 11.0
    w1.d_wall("GEO-Wari_D_Temple", tcx, tcy, tr, 1.2, 4.2, ztop - 0.1, math.radians(90), math.radians(270), mats["stone"], 28)
    w1.d_wall("GEO-Wari_D_Temple_Plaster", tcx, tcy, tr - 0.08, 0.08, 3.4, ztop + 0.1, math.radians(90), math.radians(270), mats["plaster"], 28)
    pirca("GEO-Wari_D_Temple_Flat", (tcx, tcy - tr - 1.2), (tcx, tcy + tr + 1.2), 4.2, 1.2, 1.0, mats["stone"], [(tr + 1.2, 2.2)], base_z=ztop - 0.1, talus=0.3, seed=81, ruin=0.12)
    base.box("GEO-Wari_D_Temple_Floor", (tr, tr * 2, 0.2), (tcx - tr / 2, tcy, ztop + 0.1), mats["earth"], "city", 3.0, 0.01)
    for i in range(9):
        a = math.radians(105 + i * 18.75)
        base.box(f"GEO-Wari_D_Temple_Niche_{i}", (0.4, 0.9, 1.3), (tcx + math.cos(a) * (tr - 0.15), tcy + math.sin(a) * (tr - 0.15), ztop + 1.6), mats["stone_dark"], "props", 1.0, 0.01, True)
        bpy.data.objects[f"GEO-Wari_D_Temple_Niche_{i}"].rotation_euler.z = a
    base.box("GEO-Wari_D_Temple_Altar", (2.0, 2.4, 0.8), (tcx - 5.0, tcy, ztop + 0.5), mats["red"], "city", 1.5, 0.02)
    return (tcx, tcy, ztop)


def monqachayoc(mats):
    """Patio hundido con mausoleo y galerías subterráneas (corte interpretativo)."""
    mcx, mcy = MONQ
    mz = terrain_height(mcx, mcy) - 4.4

    def pit(x, y):
        dd = max(abs(x - mcx), abs(y - mcy))
        if dd < 13:
            return mz
        return terrain_height(x, y) - 0.4 * smooth((17 - dd) / 4)

    moche.heightfield("GEO-Wari_Monqachayoc_Pit", mcx - 30, mcx + 30, mcy - 30, mcy + 30, 1.0, pit, mats["earth"], "city", -60.0)
    for tag, size, off in (("N", (27.4, 1.2, 4.2), (0, 13.2)), ("S", (27.4, 1.2, 4.2), (0, -13.2)), ("W", (1.2, 27.4, 4.2), (-13.2, 0)), ("E", (1.2, 27.4, 4.2), (13.2, 0))):
        base.box(f"GEO-Wari_Monqachayoc_Wall_{tag}", size, (mcx + off[0], mcy + off[1], mz + 1.9), mats["stone"], "city", 2.5, 0.02)
    niches_along("GEO-Wari_Monqachayoc_Niche", (mcx - 10, mcy + 12.6), (mcx + 10, mcy + 12.6), mz + 1.5, 5, mats["stone_dark"], 0.0)
    base.box("GEO-Wari_Monqachayoc_Mausoleum", (11, 9, 2.4), (mcx, mcy + 2, mz + 1.2), mats["stone"], "city", 2.5, 0.02)
    base.box("GEO-Wari_Monqachayoc_Slab", (12.4, 10.4, 0.5), (mcx, mcy + 2, mz + 2.6), mats["stone_dark"], "city", 2.0, 0.02)
    base.box("GEO-Wari_Monqachayoc_Door", (1.4, 0.3, 1.6), (mcx, mcy - 2.6, mz + 0.8), mats["clay"], "props", 1.0, 0.01, True)
    steps = 8
    for i in range(steps):
        zt = mz + (terrain_height(mcx, mcy - 21) - mz) * (i + 1) / steps
        base.box(f"GEO-Wari_Monqachayoc_Stairs_{i}", (2.6, 1.0, zt - mz + 0.3), (mcx, mcy - 12.0 - (i + 0.5) * 1.0, (zt + mz - 0.3) / 2), mats["stone"], "city", 2.0, 0.01)
    return (mcx, mcy, mz)


def cheqo_huasi(mats):
    """Galerías rectangulares de piedra de dos niveles (altura del segundo nivel inferida)."""
    ccx, ccy = 120.0, 48.0
    k = 0
    for row in range(2):
        for i in range(5):
            x = ccx - 24 + i * 12
            y = ccy - 6 + row * 16
            z = terrain_height(x, y)
            w, d = 9.0, 11.0
            h = 6.8 - 1.8 * rng.random() if (i + row) % 3 else 3.2
            for tag, p0, p1, gaps in (
                ("S", (x - w / 2, y - d / 2), (x + w / 2, y - d / 2), [(w / 2, 1.2)]),
                ("N", (x - w / 2, y + d / 2), (x + w / 2, y + d / 2), []),
                ("W", (x - w / 2, y - d / 2 - 0.4), (x - w / 2, y + d / 2 + 0.4), []),
                ("E", (x + w / 2, y - d / 2 - 0.4), (x + w / 2, y + d / 2 + 0.4), []),
            ):
                pirca(f"GEO-Wari_CheqoHuasi_{k}_{tag}", p0, p1, h, 1.0, 0.8, mats["stone"], gaps, talus=0.8, seed=90 + k * 4 + ord(tag), ruin=0.3)
            if h > 4:
                for s in (-1, 1):
                    base.box(f"GEO-Wari_CheqoHuasi_{k}_Corbel_{s + 1}", (0.35, d - 1.2, 0.2), (x + s * (w / 2 - 0.65), y, z + 3.1), mats["stone_dark"], "props", 1.5, 0.01, True)
                niches_along(f"GEO-Wari_CheqoHuasi_{k}_Niche", (x - w / 2 + 1.5, y + d / 2), (x + w / 2 - 1.5, y + d / 2), z + 1.4, 3, mats["stone_dark"], -0.55)
                niches_along(f"GEO-Wari_CheqoHuasi_{k}_Niche2", (x - w / 2 + 1.5, y + d / 2), (x + w / 2 - 1.5, y + d / 2), z + 4.4, 3, mats["stone_dark"], -0.55)
            k += 1
    pirca("GEO-Wari_CheqoHuasi_Enclosure_S", (ccx - 32, ccy - 16), (ccx + 32, ccy - 16), 3.0, 1.1, 0.8, mats["stone"], [(32, 3.0)], talus=0.8, seed=130, ruin=0.4)
    return (ccx, ccy)


def terraces(mats):
    """Terrazas meridionales con muros de contención (trazado inferido)."""
    xh = 150.0

    def level(x, y):
        if abs(x) > xh or y > TERRACE_Y0 or y < TERRACE_Y0 - TERRACE_N * TERRACE_RUN:
            return terrain_height(x, y) - 2.0
        k = int((TERRACE_Y0 - y) // TERRACE_RUN)
        y_top = TERRACE_Y0 - k * TERRACE_RUN
        return terrain_height(x, y_top) + 0.25 + 0.08 * noise(x * 2, y * 2, 0.1)

    moche.heightfield("GEO-Wari_Terraces", -xh - 4, xh + 4, TERRACE_Y0 - TERRACE_N * TERRACE_RUN - 4, TERRACE_Y0 + 2, 2.0, level, mats["grass"], "city", -80.0)
    for k in range(TERRACE_N):
        y = TERRACE_Y0 - (k + 1) * TERRACE_RUN
        pts = []
        verts, faces = [], []
        n = 60
        for i in range(n + 1):
            x = -xh + 2 * xh * i / n
            zt = level(x, y + 0.6) + 0.35
            zb = terrain_height(x, y - 1.5) - 0.8
            verts.extend([(x, y - 0.7, zb), (x, y - 0.25, zt), (x, y + 0.8, zt), (x, y + 0.8, zb)])
            pts.append(x)
        for i in range(n):
            a, b = i * 4, (i + 1) * 4
            faces.extend([(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 2, b + 2, b + 3, a + 3)])
        faces.extend([(0, 1, 2, 3), (n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4)])
        moche.mesh_obj(f"GEO-Wari_Terrace_Wall_{k}", verts, faces, mats["stone"], "city", 0.0, 2.5)
    # Canal en el borde superior, revestido de piedra.
    verts, faces = [], []
    n = 90
    for i in range(n + 1):
        x = -140 + 280 * i / n
        z = terrain_height(x, TERRACE_Y0 + 3)
        verts.extend([(x, TERRACE_Y0 + 2.3, z + 0.25), (x, TERRACE_Y0 + 2.6, z - 0.35), (x, TERRACE_Y0 + 3.4, z - 0.35), (x, TERRACE_Y0 + 3.7, z + 0.25)])
    for i in range(n):
        a, b = i * 4, (i + 1) * 4
        faces.extend([(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 2, b + 2, b + 3, a + 3)])
    moche.mesh_obj("GEO-Wari_Canal", verts, faces, mats["stone_dark"], "props", 0.0, 2.0)
    verts = [(-140, TERRACE_Y0 + 2.55, 0), (140, TERRACE_Y0 + 2.55, 0), (140, TERRACE_Y0 + 3.45, 0), (-140, TERRACE_Y0 + 3.45, 0)]
    water = moche.mesh_obj("GEO-Wari_Canal_Water", verts, [(0, 1, 2, 3)], mats["water"], "props", 0.0, 3.0)
    for v in water.data.vertices:
        v.co.z = terrain_height(v.co.x, TERRACE_Y0 + 3) - 0.2


def barrios(mats):
    """Recintos de pirca dispersos (inferidos) que dan densidad al núcleo."""
    sites = []
    tries = 0
    while len(sites) < 34 and tries < 3000:
        tries += 1
        x, y = rng.uniform(-210, 210), rng.uniform(-55, 130)
        w, d = rng.uniform(10, 20), rng.uniform(9, 16)
        boxes = ((-29, -24, 29, 24), (PATIO[0] - 4, PATIO[1] - 4, PATIO[0] + PATIO[2] * PATIO[4] + 4, PATIO[1] + PATIO[3] * PATIO[4] + 4),
                 (-164, 12, -92, 72), (86, -66, 122, -14), (88, 30, 156, 70))
        if any(bx0 - w / 2 - 4 < x < bx1 + w / 2 + 4 and by0 - d / 2 - 4 < y < by1 + d / 2 + 4 for bx0, by0, bx1, by1 in boxes):
            continue
        if any(abs(x - sx) < (w + sw) / 2 + 5 and abs(y - sy) < (d + sd) / 2 + 5 for sx, sy, sw, sd in sites):
            continue
        sites.append((x, y, w, d))
    for k, (x, y, w, d) in enumerate(sites):
        h = rng.uniform(1.2, 3.2)
        door = rng.choice(("S", "E", "W"))
        for tag, p0, p1, size in (("S", (x - w / 2, y - d / 2), (x + w / 2, y - d / 2), w), ("N", (x - w / 2, y + d / 2), (x + w / 2, y + d / 2), w),
                                  ("W", (x - w / 2, y - d / 2 - 0.4), (x - w / 2, y + d / 2 + 0.4), d), ("E", (x + w / 2, y - d / 2 - 0.4), (x + w / 2, y + d / 2 + 0.4), d)):
            gaps = [(size / 2, 1.4)] if tag == door else []
            pirca(f"GEO-Wari_Barrio_{k:02d}_{tag}", p0, p1, h, 0.9, 0.7, mats["stone_dark"], gaps, step=2.5, talus=0.9, seed=200 + k * 4 + ord(tag), ruin=0.45)
        if rng.random() < 0.6:
            pirca(f"GEO-Wari_Barrio_{k:02d}_Div", (x - w / 2 + 0.5, y + d * 0.1), (x + w / 2 - 0.5, y + d * 0.1), h * 0.8, 0.7, 0.6, mats["stone_dark"], [(w / 2, 1.2)], step=2.5, talus=0.6, seed=400 + k, ruin=0.5)
    return len(sites)


def cactus(name, x, y, z, s, mats, lod1_exclude=False):
    parts = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.22 * s, depth=3.4 * s, location=(x, y, z + 1.7 * s))
    parts.append(bpy.context.object)
    for k, (dx, h) in enumerate(((0.55, 1.6), (-0.5, 2.0))):
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.16 * s, depth=1.5 * s, location=(x + dx * s, y, z + (h + 0.75) * s))
        parts.append(bpy.context.object)
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.14 * s, depth=0.6 * s, location=(x + dx * s * 0.5, y, z + h * s), rotation=(0, math.radians(90), 0))
        parts.append(bpy.context.object)
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.data.materials.append(mats["cactus"])
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = name
    obj.data.name = f"MESH-{name}"
    obj["layer"] = "props"
    obj["lod1_exclude"] = lod1_exclude
    base.add_to(obj, base.bucket("Props"))


def vegetation(mats):
    k = 0
    tries = 0
    while k < 70 and tries < 4000:
        tries += 1
        x, y = rng.uniform(-600, 600), rng.uniform(-500, 500)
        if abs(x) < 220 and -150 < y < 175:
            continue
        z = terrain_height(x, y)
        base.tree(f"GEO-Wari_Molle_{k:02d}", x, y, z - 0.2, rng.uniform(0.6, 1.0), mats, lod1_exclude=(k % 2 == 1))
        k += 1
    k = 0
    tries = 0
    while k < 60 and tries < 4000:
        tries += 1
        x, y = rng.uniform(-330, 330), rng.uniform(-230, 260)
        if abs(x) < 200 and -140 < y < 160 and rng.random() < 0.8:
            continue
        cactus(f"GEO-Wari_Cactus_{k:02d}", x, y, terrain_height(x, y) - 0.1, rng.uniform(0.7, 1.3), mats, lod1_exclude=(k % 3 != 0))
        k += 1
    for i in range(40):
        x, y = rng.uniform(-400, 400), rng.uniform(-350, 350)
        moche.rock_mesh(f"GEO-Wari_Rock_{i:02d}", x, y, terrain_height(x, y) - 0.2, rng.uniform(0.6, 1.8), rng.uniform(0.4, 1.0), mats["rock"], "props", 1)


def lights_and_cameras(scene, temple, monq, cheqo, plaza_z):
    sun_data = bpy.data.lights.new("LGT-Wari_Sun", "SUN")
    sun_data.energy = 3.8
    sun_data.angle = math.radians(5)
    sun_data.color = (1.0, 0.9, 0.76)
    sun = bpy.data.objects.new("LGT-Wari_Sun", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(38), math.radians(-14), math.radians(-52))
    fill_data = bpy.data.lights.new("LGT-Wari_Fill", "AREA")
    fill_data.energy = 1200
    fill_data.shape = "DISK"
    fill_data.size = 400
    fill_data.color = (0.62, 0.74, 0.92)
    fill = bpy.data.objects.new("LGT-Wari_Fill", fill_data)
    scene.collection.objects.link(fill)
    fill.location = (-300, -260, 220)
    fill.rotation_euler = (Vector((0, 0, 0)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    tcx, tcy, tz = temple
    mcx, mcy, mz = monq
    ccx, ccy = cheqo
    th = terrain_height
    camera_defs = {
        "Hero": ((235, -235, 92), (-30, 70, 18), 30),
        "Tour1": ((200, -230, 120), (-10, 30, 0), 32),
        "Tour2": ((tcx + 36, tcy - 26, tz + 14), (tcx - 3, tcy, tz + 1.5), 34),
        "Tour3": ((16, -36, plaza_z + 15), (0, 4, plaza_z - 0.5), 30),
        "Tour4": ((40, 112, th(40, 112) + 16), (-30, 148, th(-30, 148) + 5), 34),
        "Tour5": ((mcx + 9, mcy - 20, th(mcx + 9, mcy - 20) + 6), (mcx - 1, mcy + 3, mz + 1.2), 34),
        "Tour6": ((ccx + 46, ccy - 40, th(ccx + 46, ccy - 40) + 22), (ccx - 4, ccy + 4, th(ccx, ccy) + 2), 34),
    }
    for name, (pos, target, lens) in camera_defs.items():
        cam_data = bpy.data.cameras.new(f"CAM-Wari_{name}")
        cam_data.lens = lens
        cam_data.clip_end = 6000
        cam = bpy.data.objects.new(f"CAM-Wari_{name}", cam_data)
        scene.collection.objects.link(cam)
        cam.location = pos
        cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = bpy.data.objects["CAM-Wari_Hero"]
    return camera_defs


def main():
    scene = base.clean_scene()
    scene.world.name = "WORLD-Wari"
    scene_collections(scene)
    mats = make_materials()
    terrain(mats)
    capillapata(mats)
    plaza_z = plaza(mats)
    patio_groups(mats)
    temple = vegachayoc(mats)
    monq = monqachayoc(mats)
    cheqo = cheqo_huasi(mats)
    terraces(mats)
    n_barrios = barrios(mats)
    vegetation(mats)
    for i, (x, y) in enumerate(((-6, 8), (10, -4), (temple[0] - 4, temple[1] + 2), (monq[0] + 4, monq[1] - 4), (cheqo[0] - 2, cheqo[1] - 14), (-20, TERRACE_Y0 - 8), (-60, 135))):
        z = plaza_z if i < 2 else (temple[2] if i == 2 else (monq[2] if i == 3 else terrain_height(x, y)))
        moche.human(f"GEO-Wari_Human_{i}", x, y, z + 0.1, mats)
    for obj in [o for o in bpy.data.objects if "_lintel_" in o.name]:
        bpy.data.objects.remove(obj, do_unlink=True)
    camera_defs = lights_and_cameras(scene, temple, monq, cheqo, plaza_z)
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.52, 0.62, 0.74, 1.0)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90
    scene.render.filepath = PREVIEW
    if os.environ.get("WARI_SKIP_RENDER") != "1":
        bpy.ops.render.render(write_still=True)
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    tris = 0
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            tris += len(obj.data.loop_triangles)
    print("WARI_HIGHPOLY_OK", OUT_BLEND, "barrios", n_barrios, "tris", tris)
    print("WARI_CAMERAS", json.dumps({k: {"position": [round(c, 2) for c in v[0]], "target": [round(c, 2) for c in v[1]], "lens": v[2]} for k, v in camera_defs.items()}))


if __name__ == "__main__":
    main()
