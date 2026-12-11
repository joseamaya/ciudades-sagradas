"""Genera el preview v0.1 de Áspero como escena Blender.

Uso:
  blender --background --python scripts/aspero/build_aspero_highpoly.py

Alcance: el centro urbano monumental de Áspero (componente AS-01, 18,75 ha),
con las tres huacas mayores (Alta, Ídolos y Sacrificios), la plaza central, los
almacenes y los sectores residenciales inmediatos, sobre el litoral de Supe
Puerto: playa, humedal y desembocadura del Supe.

Documentado (monografía de Shady y Cáceda, 2008; ZAC; Scientific Reports 2023):
- Ubicación WGS84 10°48′52″ S, 77°44′31″ O, ~30 m s. n. m., a 500 m del mar.
- UTM central (PSAD56, zona 18): 8 804 117,86 N; 200 758,21 E.
- Componente AS-01: 18,75 ha; poligonal del complejo: 513,08 ha.
- Huaca Alta (sector A): 39,7 m N-S × 50,28 m E-O, 15 m de alto.
- Huaca de los Ídolos (sector B): 40 m N-S × 45 m E-O, 13,5 m de alto;
  plaza circular de 16 m de diámetro con monolitos de 1,80 m.
- Huaca de los Sacrificios (sector L): 40,09 m N-S × 34,54 m E-O, 10,50 m.
- Almacenes (sector I): 814,39 m2. Conjunto residencial (sector R): 28 946,83 m2;
  unidades R1 (250 m2) y R2 (200 m2).
- Plaza circular de Huaca Alta: muro perimetral de 2,60 m.

Inferido: la forma exacta de la poligonal, la planta interna de cada huaca, las
alturas por plataforma, el número y la posición de las casas menores y de los
recintos residenciales, y la vegetación. La monografía no publica plantas
métricas por edificio: solo el plano general con escala y las medidas totales.
No se reconstruyen techos ni alturas originales no conservadas.
"""

import json
import math
import os
import random
import sys

import bpy
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts", "aypate"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "huacas-de-moche"))
import build_aypate_blockout as base  # noqa: E402
import build_moche_highpoly as moche  # noqa: E402

OUT_BLEND = os.path.join(ROOT, "blender", "aspero", "aspero_highpoly_v0.1.blend")
PREVIEW = os.environ.get("ASPERO_PREVIEW", "/tmp/opencode/aspero_highpoly_v0.1.jpg")
HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 5501
rng = random.Random(SEED)
noise = moche.noise

# Nivel de referencia: z = 0 en el centro del sitio (SRTM ~27 m s. n. m.).
DATUM = 27.0
TERRAIN_HALF = 3000.0

# Poligonal del componente AS-01 leída del plano general (esquemático):
# óvalo irregular alargado E-O, ~18,75 ha.
SITE_A = 340.0  # semieje E-O
SITE_B = 176.0  # semieje N-S


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def scene_collections(scene):
    for name in ("City", "Terrain", "Props", "Reference"):
        col = bpy.data.collections.new(f"COL-Aspero_{name}")
        scene.collection.children.link(col)
    base.bucket = lambda name: bpy.data.collections[f"COL-Aspero_{name}"]


# --------------------------------------------------------------------------
# Terreno: SRTM 30 m real, aplanado bajo el sitio
# --------------------------------------------------------------------------

with open(os.path.join(HERE, "srtm_aspero.json"), encoding="utf-8") as fh:
    GEO = json.load(fh)


def _grid(key):
    g = GEO["srtm"][key]
    n = g["n"]
    return n, float(g["half"]), float(g.get("cy", 0.0)), np.array(g["elev"], dtype=float).reshape(n, n)


FINE = _grid("fine")
COARSE = _grid("coarse")


def _cubic(p0, p1, p2, p3, t):
    return p1 + 0.5 * t * (p2 - p0 + t * (2 * p0 - 5 * p1 + 4 * p2 - p3 + t * (3 * (p1 - p2) + p3 - p0)))


def _sample(grid, x, y):
    n, half, cy, elev = grid
    fx = min(max((x + half) / (2.0 * half) * (n - 1), 0.0), n - 1.0001)
    fy = min(max((y - cy + half) / (2.0 * half) * (n - 1), 0.0), n - 1.0001)
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    rows = []
    for dj in (-1, 0, 1, 2):
        jj = min(max(j + dj, 0), n - 1)
        r = [elev[jj, min(max(i + di, 0), n - 1)] for di in (-1, 0, 1, 2)]
        rows.append(_cubic(*r, tx))
    return _cubic(*rows, ty)


def srtm(x, y):
    edge = max(abs(x), abs(y))
    if edge >= FINE[1]:
        return _sample(COARSE, x, y)
    w = smooth((edge - (FINE[1] - 150.0)) / 150.0)
    return _sample(FINE, x, y) * (1.0 - w) + _sample(COARSE, x, y) * w


def site_radius(x, y):
    return math.hypot(x / SITE_A, y / SITE_B)


def terrain_height(x, y):
    real = srtm(x, y) - DATUM
    # Bajo el sitio, una terraza suave y continua; fuera, el SRTM.
    r = site_radius(x, y)
    w = 1.0 - smooth((r - 0.72) / 0.5)
    flat = 1.2 - 0.004 * x + 0.0015 * y + 0.6 * noise(x, y, 0.03)
    return real * (1.0 - w) + flat * w


# --------------------------------------------------------------------------
# Materiales
# --------------------------------------------------------------------------


def masonry_texture(name, seed, size=2048, rows=16, tone=(0.66, 0.60, 0.52)):
    """Aparejo de piedra irregular en hiladas (procedural)."""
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
            widths.append(int(r.integers(size // 14, size // 6)))
        xs = -x
        for wdt in widths:
            tint = np.array(tone, np.float32) * float(r.uniform(0.80, 1.10))
            a, b = max(0, xs), min(size, xs + wdt)
            if a < b:
                rgb[y0:y0 + row_h, a:b] = tint
                hgt[y0:y0 + row_h, a:b] = float(r.uniform(0.7, 1.0))
                rgb[y0:y0 + row_h, a:min(b, a + 5)] = (0.24, 0.22, 0.18)
                hgt[y0:y0 + row_h, a:min(b, a + 5)] = 0.0
            xs += wdt
        rgb[y0:y0 + 6] = (0.24, 0.22, 0.18)
        hgt[y0:y0 + 6] = 0.0
    rgb *= (0.82 + 0.30 * grain)[:, :, None]
    dust = np.clip((base.fbm(size, 4, seed + 7, 3).T - 0.55) * 2.5, 0, 1)[:, :, None]
    rgb = rgb * (1 - dust * 0.35) + np.array((0.52, 0.44, 0.32), np.float32) * dust * 0.35
    diffuse = base.image(f"IMG-Aspero_{name}_diffuse", rgb)
    gy, gx = np.gradient(hgt)
    nx, ny, nz = -gx * 6.0, -gy * 6.0, np.ones_like(hgt)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    normal = np.stack([(nx / length) * 0.5 + 0.5, (ny / length) * 0.5 + 0.5, (nz / length) * 0.5 + 0.5], axis=-1)
    return diffuse, base.image(f"IMG-Aspero_{name}_normal", normal, True)


def make_materials():
    wall_d, wall_n = masonry_texture("Masonry", SEED)
    house_d, house_n = masonry_texture("HouseMasonry", SEED + 3, 1024, 12, (0.60, 0.55, 0.47))
    sand = base.texture_set("Sand", SEED + 20, (0.62, 0.55, 0.42), (0.82, 0.74, 0.58), "ground", 1024)
    wetland = base.texture_set("Wetland", SEED + 30, (0.16, 0.22, 0.10), (0.38, 0.42, 0.20), "moss", 1024)
    rock = base.texture_set("Rock", SEED + 40, (0.34, 0.32, 0.28), (0.55, 0.51, 0.44), "stone", 1024)
    soil = base.texture_set("Soil", SEED + 50, (0.30, 0.26, 0.18), (0.47, 0.40, 0.27), "ground", 1024)
    shell = base.texture_set("Shell", SEED + 60, (0.55, 0.51, 0.44), (0.86, 0.82, 0.72), "stone", 512)
    mats = {
        "wall": base.material("MAT-Aspero_Masonry", wall_d, None, wall_n, roughness_value=0.92),
        "house": base.material("MAT-Aspero_HouseMasonry", house_d, None, house_n, roughness_value=0.93),
        "sand": base.material("MAT-Aspero_Sand", *sand),
        "wetland": base.material("MAT-Aspero_Wetland", *wetland),
        "rock": base.material("MAT-Aspero_Rock", *rock),
        "soil": base.material("MAT-Aspero_Soil", *soil),
        "shell": base.material("MAT-Aspero_Shell", *shell),
        "wood": base.material("MAT-Aspero_Wood", color=(0.16, 0.11, 0.06, 1.0), roughness_value=0.9),
        "leaf": base.material("MAT-Aspero_Leaf", color=(0.10, 0.20, 0.07, 1.0), roughness_value=0.92),
        "leaf_dark": base.material("MAT-Aspero_LeafDark", color=(0.05, 0.12, 0.04, 1.0), roughness_value=0.94),
        "reed": base.material("MAT-Aspero_Reed", color=(0.32, 0.34, 0.12, 1.0), roughness_value=0.9),
        "water": base.material("MAT-Aspero_Water", color=(0.10, 0.20, 0.22, 1.0), roughness_value=0.25),
        "ground": base.material("MAT-Aspero_Ground", color=(0.42, 0.36, 0.25, 1.0), roughness_value=0.95),
        "thatch": base.material("MAT-Aspero_Thatch", color=(0.38, 0.30, 0.16, 1.0), roughness_value=0.95),
        "stone": base.material("MAT-Aspero_Stone", color=(0.52, 0.48, 0.40, 1.0), roughness_value=0.9),
    }
    for img in bpy.data.images:
        img.name = img.name.replace("IMG-Aypate_", "IMG-Aspero_")
    return mats


# --------------------------------------------------------------------------
# Utilidades de geometría
# --------------------------------------------------------------------------


def rect(cx, cy, lx, ly, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    hl, hw = lx / 2.0, ly / 2.0
    pts = [(-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw)]
    return [(cx + c * u - s * v, cy + s * u + c * v) for u, v in pts]


def prism(name, quad_bottom, quad_top, mat, layer="city", uv=6.0, bevel=0.04):
    verts = list(quad_bottom) + list(quad_top)
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return moche.mesh_obj(name, verts, faces, mat, layer, bevel, uv)


def slab(name, cx, cy, lx, ly, z0, z1, mat, layer="city", rot=0.0, bevel=0.04):
    q = rect(cx, cy, lx, ly, rot)
    return prism(name, [(x, y, z0) for x, y in q], [(x, y, z1) for x, y in q], mat, layer, 4.0, bevel)


def wall_seg(name, a, b, z0, z1, thickness, mat, layer="city"):
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = dy / ln * thickness / 2.0, -dx / ln * thickness / 2.0
    q = [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)]
    return prism(name, [(x, y, z0) for x, y in q], [(x, y, z1) for x, y in q], mat, layer, 6.0)


def ring_wall(name, cx, cy, r_in, r_out, z0, z1, mat, seg=48, layer="city"):
    verts, faces = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        c, s = math.cos(a), math.sin(a)
        verts += [(cx + c * r_in, cy + s * r_in, z0), (cx + c * r_out, cy + s * r_out, z0),
                  (cx + c * r_out, cy + s * r_out, z1), (cx + c * r_in, cy + s * r_in, z1)]
    for i in range(seg):
        a, b = 4 * i, 4 * ((i + 1) % seg)
        for k in range(4):
            k2 = (k + 1) % 4
            faces.append((a + k, b + k, b + k2, a + k2))
    return moche.mesh_obj(name, verts, faces, mat, layer, 0.02, 8.0)


def room(name, cx, cy, lx, ly, z0, height, mat, doors=(), rot=0.0):
    """Recinto rectangular de muros de piedra con vanos en los lados largos."""
    t = 0.6
    q = rect(cx, cy, lx, ly, rot)
    edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
    for k, (i, j) in enumerate(edges):
        a, b = q[i], q[j]
        if k in doors:
            dx, dy = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(dx, dy)
            m0 = (a[0] + dx * 0.35, a[1] + dy * 0.35)
            m1 = (a[0] + dx * 0.65, a[1] + dy * 0.65)
            wall_seg(f"{name}_w{k}a", a, m0, z0, z0 + height, t, mat)
            wall_seg(f"{name}_w{k}b", m1, b, z0, z0 + height, t, mat)
            del ln
        else:
            wall_seg(f"{name}_w{k}", a, b, z0, z0 + height, t, mat)


def stairs(name, cx, cy, width, run, rise, steps, mat, direction=(0, 1)):
    dx, dy = direction
    ln = math.hypot(dx, dy) or 1.0
    dx, dy = dx / ln, dy / ln
    for i in range(steps):
        t0 = i * run
        x = cx + dx * (t0 + run / 2)
        y = cy + dy * (t0 + run / 2)
        slab(f"{name}_{i}", x, y, width if abs(dx) < 0.5 else run, run if abs(dx) < 0.5 else width,
             0.0, rise * (i + 1), mat, "city", bevel=0.02)


def huaca(name, cx, cy, lx, ly, height, mats, levels=3, stair_side=1, facing="s", evidence=""):
    """Edificio piramidal escalonado de plataformas superpuestas."""
    obj = None
    z = 0.0
    fracs = [0.44, 0.34, 0.22] if levels == 3 else [1.0 / levels] * levels
    for i in range(levels):
        h = height * fracs[i]
        inset = 3.2 * i
        obj = slab(f"GEO-Aspero_{name}_Plataforma{i}", cx, cy, lx - 2 * inset, ly - 2 * inset,
                   z - 0.6, z + h, mats["wall"], "city", bevel=0.06)
        z += h
    # Escalera central en la fachada que mira a la plaza (documentada para Alta e
    # Ídolos); el lado exacto es inferido.
    rise = height / 16.0
    if facing == "e":
        start, direction, width = (cx + lx / 2 + 1.0, cy), (-1, 0), ly * 0.18
    elif facing == "w":
        start, direction, width = (cx - lx / 2 - 1.0, cy), (1, 0), ly * 0.18
    elif facing == "n":
        start, direction, width = (cx, cy + ly / 2 + 1.0), (0, -1), lx * 0.18
    else:
        start, direction, width = (cx, cy - ly / 2 - 1.0), (0, 1), lx * 0.18
    stairs(f"GEO-Aspero_{name}_Escalera", start[0], start[1], max(2.6, width), 0.85, rise, 16,
           mats["wall"], direction=direction)
    # Recintos de la cima, en ruina.
    room(f"GEO-Aspero_{name}_Recinto", cx, cy, max(6.0, lx * 0.22), max(5.0, ly * 0.20),
         z - 0.2, 1.8, mats["house"], doors=(0, 2))
    if obj:
        obj["evidence"] = evidence
    return z


def plaza_circular(name, cx, cy, diameter, wall_h, mats, portals=0, evidence=""):
    slab(f"GEO-Aspero_{name}_Piso", cx, cy, diameter, diameter, -0.3, 0.08, mats["house"], "city", bevel=0.0)
    ring = ring_wall(f"GEO-Aspero_{name}_Muro", cx, cy, diameter / 2 - 0.7, diameter / 2, 0.0, wall_h,
                     mats["wall"], 40)
    ring["evidence"] = evidence
    if portals:
        for i in range(portals):
            a = math.pi * (0.5 + i)
            slab(f"GEO-Aspero_{name}_Monolito{i}", cx + math.cos(a) * (diameter / 2 + 0.5),
                 cy + math.sin(a) * (diameter / 2 + 0.5), 0.45, 0.45, 0.0, 1.8, mats["stone"], "city", bevel=0.02)
    return ring


# --------------------------------------------------------------------------
# Terreno
# --------------------------------------------------------------------------


def axis(c, inner_half, cells):
    inner = np.linspace(c - inner_half, c + inner_half, cells + 1)
    outer = inner_half + (TERRAIN_HALF - inner_half) * (np.arange(1, 14) / 13.0) ** 1.5
    return np.concatenate([c - outer[::-1], inner, c + outer])


def terrain(mats):
    xs = axis(0.0, 700.0, 240)
    ys = axis(0.0, 700.0, 240)
    nx = len(xs)
    verts = [(float(x), float(y), terrain_height(float(x), float(y))) for y in ys for x in xs]
    faces = []
    for j in range(len(ys) - 1):
        for i in range(nx - 1):
            a = j * nx + i
            faces.append((a, a + 1, a + nx + 1, a + nx))
    mesh = bpy.data.meshes.new("MESH-Aspero_Terrain")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("GEO-Aspero_Terrain", mesh)
    base.bucket("Terrain").objects.link(obj)
    for m in (mats["sand"], mats["wetland"], mats["rock"], mats["soil"]):
        obj.data.materials.append(m)
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        poly.use_smooth = True
        z = poly.center.z
        slope = 1.0 - poly.normal.z
        n = noise(poly.center.x, poly.center.y, 0.02)
        if z < -24.5:
            poly.material_index = 1
        elif z < -18.0 or (z < -8.0 and slope < 0.25 and n > 0.35):
            poly.material_index = 1
        elif slope > 0.35 or z > 14.0:
            poly.material_index = 2
        elif z < 6.0:
            poly.material_index = 0
        else:
            poly.material_index = 3
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv = ((co.x + TERRAIN_HALF) / 24.0, (co.y + TERRAIN_HALF) / 24.0)
    obj["layer"] = "terrain"
    obj["lod1_exclude"] = False
    obj["evidence"] = "SRTM 30 m (NASA/USGS) para el relieve; playa, humedal y terraza del sitio inferidos"
    # Mar: plano de agua por debajo de la cota de playa.
    slab("GEO-Aspero_Mar", -1400.0, -200.0, 4200.0, 4200.0, -27.2, -26.4, mats["water"], "terrain", bevel=0.0)
    return obj


# --------------------------------------------------------------------------
# Edificios
# --------------------------------------------------------------------------


def huaca_alta(mats):
    x, y = -40.0, -55.0
    top = huaca("HuacaAlta", x, y, 50.28, 39.7, 15.0, mats, 3, 1, facing="e",
                evidence="documentado: 39,7 m N-S x 50,28 m E-O y 15 m de alto (monografía 2008); planta interna inferida")
    plaza_circular("PlazaCircularAlta", x + 34.0, y + 22.0, 18.0, 2.6, mats, 1,
                   "documentado: plaza circular y muro de 2,60 m (monografía); diámetro inferido")
    return x, y, top


def huaca_idolos(mats):
    x, y = -80.0, 55.0
    top = huaca("HuacaIdolos", x, y, 45.0, 40.0, 13.5, mats, 3, 1, facing="e",
                evidence="documentado: 40 m N-S x 45 m E-O y 13,5 m de alto (monografía); planta interna inferida")
    plaza_circular("PlazaCircularIdolos", x + 34.0, y + 4.0, 16.0, 1.6, mats, 2,
                   "documentado: plaza circular de 16 m y monolitos de 1,80 m (monografía); muro inferido")
    return x, y, top


def huaca_sacrificios(mats):
    x, y = -185.0, -25.0
    top = huaca("HuacaSacrificios", x, y, 34.54, 40.09, 10.5, mats, 3, -1, facing="w",
                evidence="documentado: 40,09 m N-S x 34,54 m E-O y 10,50 m (monografía); planta interna inferida")
    # Salón ceremonial con fogón central (documentado como componente).
    room("GEO-Aspero_Sacrificios_Salon", x, y + 2.0, 12.0, 8.0, top - 1.2, 2.0, mats["house"], doors=(0, 2))
    slab("GEO-Aspero_Sacrificios_Fogon", x, y + 2.0, 1.4, 1.4, top - 1.2, top - 0.7, mats["stone"], "city", bevel=0.02)
    return x, y, top


def plaza_central(mats):
    x, y = 35.0, -65.0
    slab("GEO-Aspero_PlazaCentral", x, y, 70.0, 48.0, -0.4, 0.12, mats["ground"], "city", bevel=0.0)
    obj = bpy.data.objects.get("GEO-Aspero_PlazaCentral")
    if obj:
        obj["evidence"] = "documentado: sector U, plaza central (monografía); forma y medidas inferidas"
    return x, y


def almacenes(mats):
    x, y = 5.0, 30.0
    slab("GEO-Aspero_Almacenes_Plataforma", x, y, 30.0, 24.0, -0.5, 1.2, mats["wall"], "city")
    n = 0
    for i in range(3):
        for j in range(2):
            n += 1
            room(f"GEO-Aspero_Almacen{n}", x - 9.0 + i * 9.0, y - 5.0 + j * 9.0, 7.4, 6.6, 1.2, 2.0,
                 mats["house"], doors=(0,))
    obj = bpy.data.objects.get("GEO-Aspero_Almacenes_Plataforma")
    if obj:
        obj["evidence"] = "documentado: sector I, almacenes de 814,39 m2 (monografía); distribución inferida"
    return x, y


def residencial(mats):
    """Conjunto residencial R: montículos bajos con recintos de piedra."""
    cx, cy = 145.0, -5.0
    slab("GEO-Aspero_Residencial_Base", cx, cy, 120.0, 95.0, -1.0, 0.6, mats["soil"], "city", bevel=0.0)
    for k in range(7):
        a = 2 * math.pi * k / 7
        x = cx + math.cos(a) * 34.0
        y = cy + math.sin(a) * 26.0
        h = 1.0 + 0.5 * rng.random()
        slab(f"GEO-Aspero_Residencial_Monticulo{k}", x, y, 15.0, 12.0, -0.8, h, mats["house"], "city")
        room(f"GEO-Aspero_Residencial_Recinto{k}", x, y, 9.0, 7.0, h, 1.5, mats["house"], doors=(0, 2))
        # Conchal asociado.
        slab(f"GEO-Aspero_Conchal{k}", x + 8.5, y - 6.0, 5.0, 4.0, -0.8, 0.5, mats["shell"], "props", bevel=0.1)
    obj = bpy.data.objects.get("GEO-Aspero_Residencial_Base")
    if obj:
        obj["evidence"] = "documentado: sector R de 28 946,83 m2, R1 250 m2 y R2 200 m2 (monografía); montículos y recintos inferidos"
    return cx, cy


def sectores_menores(mats):
    """Plataformas menores y zonas de conchales repartidas por el sitio (inferidas)."""
    places = [
        ("W", -285.0, 90.0, 18.0, 14.0, 3.0),
        ("F", -20.0, 165.0, 16.0, 12.0, 2.5),
        ("O", 55.0, 175.0, 14.0, 11.0, 2.0),
        ("P", 120.0, 140.0, 18.0, 13.0, 3.0),
        ("Q", 115.0, -85.0, 20.0, 14.0, 3.5),
        ("T", 205.0, -55.0, 15.0, 12.0, 2.0),
    ]
    for tag, x, y, lx, ly, h in places:
        slab(f"GEO-Aspero_Sector{tag}_Plataforma", x, y, lx, ly, -0.8, h, mats["wall"], "city")
        room(f"GEO-Aspero_Sector{tag}_Recinto", x, y, lx * 0.55, ly * 0.55, h, 1.4, mats["house"], doors=(0,))
        slab(f"GEO-Aspero_Sector{tag}_Conchal", x + lx * 0.6, y - ly * 0.5, 6.0, 4.5, -0.8, 0.4, mats["shell"], "props", bevel=0.1)


def casas_menores(mats):
    """Casas circulares y rectangulares sueltas entre los sectores (inferidas)."""
    count = 0
    for k in range(110):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.15, 0.92)
        x = math.cos(a) * SITE_A * r
        y = math.sin(a) * SITE_B * r
        # Evita el núcleo de las huacas y la plaza.
        if min(math.hypot(x - hx, y - hy) for hx, hy in ((-40, -55), (-80, 55), (-185, -25), (35, -65))) < 45:
            continue
        count += 1
        rad = rng.uniform(2.2, 4.0)
        cyl = base.cylinder(f"GEO-Aspero_Casa{count}", rad, 1.2, (x, y, 0.4), mats["house"], "city", vertices=12)
        base.cylinder(f"GEO-Aspero_Casa{count}_Interior", rad - 0.5, 0.3, (x, y, 1.05), mats["soil"], "city", vertices=12)
        del cyl
    return count


# --------------------------------------------------------------------------
# Props: vegetación, conchales, referencia
# --------------------------------------------------------------------------


def vegetation(mats):
    reeds = 0
    for k in range(420):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.8, 2.8)
        x = math.cos(a) * 900.0 * r
        y = math.sin(a) * 900.0 * r
        z = terrain_height(x, y)
        if not (-26.0 < z < -19.0):
            continue
        reeds += 1
        for i in range(3):
            a2 = rng.uniform(0, math.pi)
            h = rng.uniform(1.0, 2.4)
            dx, dy = math.cos(a2) * 0.35, math.sin(a2) * 0.35
            verts = [(x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + h), (x - dx, y - dy, z + h)]
            mesh = bpy.data.meshes.new(f"MESH-Aspero_Junco{reeds}_{i}")
            mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
            mesh.update()
            obj = bpy.data.objects.new(f"GEO-Aspero_Junco{reeds}_{i}", mesh)
            base.bucket("Props").objects.link(obj)
            obj.data.materials.append(mats["reed"])
            obj["layer"] = "props"
            obj["lod1_exclude"] = True
    for k in range(36):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.5, 1.6)
        x = math.cos(a) * 700.0 * r
        y = math.sin(a) * 700.0 * r
        z = terrain_height(x, y)
        if z < -20.0 or z > 12.0:
            continue
        base.tree(f"GEO-Aspero_Algarrobo{k}", x, y, z, rng.uniform(0.8, 1.3), mats, lod1_exclude=True)
    return reeds


def reference(mats):
    # Línea de geoglifos junto a Sacrificios: existencia documentada, forma interpretativa.
    x, y = -215.0, -70.0
    for i in range(5):
        base.box(f"GEO-Aspero_Geoglifo{i}", (8.0, 0.12, 0.12), (x + 12, y - i * 2.2, 0.5), mats["stone"], "reference")
    base.human("GEO-Aspero_EscalaHumana", 40.0, -20.0, 0.2, mats)


# --------------------------------------------------------------------------
# Cámaras y luces
# --------------------------------------------------------------------------


def camera(name, pos, target, lens=30.0):
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    cam.clip_end = 5000.0
    obj = bpy.data.objects.new(name, cam)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = pos
    direction = (target[0] - pos[0], target[1] - pos[1], target[2] - pos[2])
    obj.rotation_euler = (math.atan2(math.hypot(direction[0], direction[1]), -direction[2]), 0.0,
                         math.atan2(direction[1], direction[0]) + math.pi / 2)
    return obj


def sun(name, direction, energy, angle=0.15):
    light = bpy.data.lights.new(name, "SUN")
    light.energy = energy
    light.angle = angle
    obj = bpy.data.objects.new(name, light)
    bpy.context.scene.collection.objects.link(obj)
    dx, dy, dz = direction
    obj.rotation_euler = (math.acos(dz / (math.hypot(dx, dy, dz) or 1.0)), 0.0, math.atan2(dy, dx) - math.pi / 2)
    return obj


CAMS = {
    "Hero": ((140.0, -260.0, 90.0), (-30.0, -20.0, 10.0), 32.0),
    "Tour1": ((80.0, -330.0, 60.0), (-30.0, -40.0, 10.0), 30.0),
    "Tour2": ((-15.0, -105.0, 26.0), (-40.0, -50.0, 12.0), 30.0),
    "Tour3": ((-50.0, 18.0, 24.0), (-80.0, 50.0, 12.0), 30.0),
    "Tour4": ((-150.0, -70.0, 20.0), (-185.0, -25.0, 9.0), 30.0),
    "Tour5": ((85.0, -20.0, 16.0), (35.0, -60.0, 3.0), 30.0),
    "Tour6": ((120.0, -180.0, 55.0), (0.0, 20.0, 12.0), 30.0),
}


def cameras_and_lights():
    for name, (pos, target, lens) in CAMS.items():
        camera(f"CAM-Aspero_{name}", pos, target, lens)
    sun("LGT-Aspero_Amanecer", (-0.55, -0.35, 0.35), 3.2, 0.25)
    sun("LGT-Aspero_Mediodia", (0.0, -0.1, 0.95), 4.0, 0.12)
    sun("LGT-Aspero_Atardecer", (0.7, -0.1, 0.25), 3.0, 0.3)
    sun("LGT-Aspero_Noche", (0.2, 0.6, 0.4), 0.6, 0.4)
    for i, light in enumerate([o for o in bpy.data.objects if o.type == "LIGHT"]):
        light.hide_render = i != 1
    bpy.context.scene.world.use_nodes = True
    bg = bpy.context.scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.55, 0.62, 0.72, 1.0)
        bg.inputs[1].default_value = 0.8


def render_preview():
    scene = bpy.context.scene
    scene.camera = bpy.data.objects.get("CAM-Aspero_Hero")
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 86
    scene.render.filepath = PREVIEW
    try:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        pass
    os.makedirs(os.path.dirname(PREVIEW), exist_ok=True)
    bpy.ops.render.render(write_still=True)
    print(f"ASPERO_PREVIEW {PREVIEW}")


# --------------------------------------------------------------------------
# Escena
# --------------------------------------------------------------------------


def main():
    base.clean_scene()
    scene_collections(bpy.context.scene)
    mats = make_materials()
    terrain(mats)
    huaca_alta(mats)
    huaca_idolos(mats)
    huaca_sacrificios(mats)
    plaza_central(mats)
    almacenes(mats)
    residencial(mats)
    sectores_menores(mats)
    casas_menores(mats)
    vegetation(mats)
    reference(mats)
    cameras_and_lights()
    total = 0
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            total += len(obj.data.loop_triangles)
    print(f"ASPERO_TRIS {total}")
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"ASPERO_BLEND {OUT_BLEND}")
    if os.environ.get("ASPERO_RENDER", "1") != "0":
        render_preview()


if __name__ == "__main__":
    main()
