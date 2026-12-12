"""Genera el preview v0.1 de Chankillo como escena Blender.

Uso:
  blender --background --python scripts/chankillo/build_chankillo_highpoly.py

Alcance: el conjunto arqueoastronómico de Chankillo (valle de Casma, Áncash),
con las Trece Torres, el Edificio del Observatorio y su Punto de Observación
Oeste, el Punto de Observación Este, el Templo Fortificado y el Centro
Administrativo, sobre el relieve SRTM de 30 m del valle.

Documentado (expediente UNESCO 1624; Ghezzi y Ruggles 2007/2011; TS2):
- Ubicación: UTM 17S 803325 E, 8942566 N, ~300 m s. n. m.; valle de Casma.
- Trece Torres: 13 construcciones cúbicas; 75-125 m2 de planta y 2-6 m de
  alto; separación entre torres 4,7-5,1 m; escalinatas embutidas de 1,3-1,5 m
  en los lados norte y sur; torres 11-13 giradas al suroeste.
- Observatorio Oeste: 53,6 m x 36 m; corredor exterior de 40 m al sur; abertura
  sin puerta al sureste, a 235 m de las torres.
- Punto de Observación Este: recinto de 6 m de ancho, frente al oeste.
- Templo Fortificado: 55 134 m2, perímetro 851 m; tres murallas ovoides
  concéntricas; muros de 5,5-6,5 m de espesor y hasta 8 m de alto; nueve puertas
  con corredores de 7-9 m x 1,8 m y 2,7 m de alto; plataforma de 2915 m2;
  Templo de los Pilares de 51,6 x 38,7 m (1992,7 m2).
- Eje del sitio: azimut ~118,8/298,8 grados.

Inferido: la altura conservada de cada muro, la planta interna de los
edificios, la posición exacta de las puertas, el trazado de los sectores 2-3 y
del Centro Administrativo, y la vegetación. No se reconstruyen techos ni
alturas originales no conservadas.
"""

import json
import math
import os
import random
import sys

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts", "aypate"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "huacas-de-moche"))
import build_aypate_blockout as base  # noqa: E402
import build_moche_highpoly as moche  # noqa: E402

OUT_BLEND = os.path.join(ROOT, "blender", "chankillo", "chankillo_highpoly_v0.1.blend")
PREVIEW = os.environ.get("CHANKILLO_PREVIEW", "/tmp/opencode/chankillo_highpoly_v0.1.jpg")
HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 6601
rng = random.Random(SEED)
noise = moche.noise

TERRAIN_HALF = 3600.0
SITE_AXIS = math.radians(-29.0)  # eje del sitio 118,8/298,8 grados desde +x

# Posiciones de conjunto (metros). El origen es el centro de la hilera de torres.
OBS_W = (-205.6, 114.0)   # 235 m al 299 grados desde las torres (documentado)
OBS_E = (205.6, -114.0)   # espejo, 235 m (documentado)
FORT = (-600.0, 332.0)    # 450 m al WNW del observatorio, sobre el eje (inferido)
ADMIN = (289.0, -160.0)   # sobre el eje al ESE (posición inferida)
SECTOR3 = (135.0, -120.0)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def scene_collections(scene):
    for name in ("City", "Terrain", "Props", "Reference"):
        col = bpy.data.collections.new(f"COL-Chankillo_{name}")
        scene.collection.children.link(col)
    base.bucket = lambda name: bpy.data.collections[f"COL-Chankillo_{name}"]


# --------------------------------------------------------------------------
# Terreno: SRTM 30 m real
# --------------------------------------------------------------------------

with open(os.path.join(HERE, "srtm_chankillo.json"), encoding="utf-8") as fh:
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


DATUM = srtm(0.0, 0.0)


def terrain_height(x, y):
    """SRTM real; la cresta de las torres se perfila localmente (inferido)."""
    z = srtm(x, y) - DATUM
    ridge = math.exp(-((x / 28.0) ** 2 + (y / 150.0) ** 2))
    if ridge > 0.005:
        # Rampa suave sur-norte dentro de la cresta: el documento describe que
        # la colina desciende hacia el norte y que las torres del norte son más
        # altas para compensar. Perfil local inferido, acotado a 2-6 m de torre.
        ramp = -5.0 - 0.0175 * y
        z = z * (1.0 - ridge) + ramp * ridge
    return z


def ground(x, y):
    return terrain_height(x, y)


# --------------------------------------------------------------------------
# Materiales
# --------------------------------------------------------------------------


def masonry_texture(name, seed, size=2048, rows=18, tone=(0.56, 0.53, 0.48)):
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
            widths.append(int(r.integers(size // 16, size // 7)))
        xs = -x
        for wdt in widths:
            tint = np.array(tone, np.float32) * float(r.uniform(0.78, 1.12))
            a, b = max(0, xs), min(size, xs + wdt)
            if a < b:
                rgb[y0:y0 + row_h, a:b] = tint
                hgt[y0:y0 + row_h, a:b] = float(r.uniform(0.65, 1.0))
                rgb[y0:y0 + row_h, a:min(b, a + 5)] = (0.22, 0.20, 0.17)
                hgt[y0:y0 + row_h, a:min(b, a + 5)] = 0.0
            xs += wdt
        rgb[y0:y0 + 6] = (0.22, 0.20, 0.17)
        hgt[y0:y0 + 6] = 0.0
    rgb *= (0.84 + 0.28 * grain)[:, :, None]
    dust = np.clip((base.fbm(size, 4, seed + 7, 3).T - 0.55) * 2.5, 0, 1)[:, :, None]
    rgb = rgb * (1 - dust * 0.35) + np.array((0.50, 0.43, 0.32), np.float32) * dust * 0.35
    diffuse = base.image(f"IMG-Chankillo_{name}_diffuse", rgb)
    gy, gx = np.gradient(hgt)
    nx, ny, nz = -gx * 6.0, -gy * 6.0, np.ones_like(hgt)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    normal = np.stack([(nx / length) * 0.5 + 0.5, (ny / length) * 0.5 + 0.5, (nz / length) * 0.5 + 0.5], axis=-1)
    return diffuse, base.image(f"IMG-Chankillo_{name}_normal", normal, True)


def make_materials():
    wall_d, wall_n = masonry_texture("Masonry", SEED)
    plaza_d, plaza_n = masonry_texture("PlazaStone", SEED + 3, 1024, 14, (0.60, 0.57, 0.50))
    plaster = base.texture_set("Plaster", SEED + 10, (0.70, 0.66, 0.58), (0.94, 0.90, 0.82), "stone", 1024)
    sand = base.texture_set("Sand", SEED + 20, (0.64, 0.56, 0.40), (0.86, 0.77, 0.58), "ground", 1024)
    rock = base.texture_set("Rock", SEED + 40, (0.36, 0.33, 0.28), (0.58, 0.53, 0.45), "stone", 1024)
    soil = base.texture_set("Soil", SEED + 50, (0.34, 0.28, 0.19), (0.52, 0.43, 0.29), "ground", 1024)
    mats = {
        "wall": base.material("MAT-Chankillo_Masonry", wall_d, None, wall_n, roughness_value=0.92),
        "plaza": base.material("MAT-Chankillo_PlazaStone", plaza_d, None, plaza_n, roughness_value=0.93),
        "plaster": base.material("MAT-Chankillo_Plaster", *plaster),
        "sand": base.material("MAT-Chankillo_Sand", *sand),
        "rock": base.material("MAT-Chankillo_Rock", *rock),
        "soil": base.material("MAT-Chankillo_Soil", *soil),
        "wood": base.material("MAT-Chankillo_Wood", color=(0.20, 0.13, 0.07, 1.0), roughness_value=0.9),
        "leaf": base.material("MAT-Chankillo_Leaf", color=(0.13, 0.20, 0.08, 1.0), roughness_value=0.92),
        "leaf_dark": base.material("MAT-Chankillo_LeafDark", color=(0.07, 0.12, 0.05, 1.0), roughness_value=0.94),
        "ochre": base.material("MAT-Chankillo_Ochre", color=(0.55, 0.35, 0.16, 1.0), roughness_value=0.9),
    }
    mats["ground"] = mats["soil"]
    mats["stone"] = mats["rock"]
    for img in bpy.data.images:
        img.name = img.name.replace("IMG-Aypate_", "IMG-Chankillo_")
    return mats


# --------------------------------------------------------------------------
# Utilidades de geometría
# --------------------------------------------------------------------------


def rect(cx, cy, lx, ly, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    hl, hw = lx / 2.0, ly / 2.0
    pts = [(-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw)]
    return [(cx + c * u - s * v, cy + s * u + c * v) for u, v in pts]


def local(cx, cy, du, dv, rot):
    c, s = math.cos(rot), math.sin(rot)
    return (cx + c * du - s * dv, cy + s * du + c * dv)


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


def room(name, cx, cy, lx, ly, z0, height, mat, doors=(), rot=0.0):
    t = 0.6
    q = rect(cx, cy, lx, ly, rot)
    edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
    for k, (i, j) in enumerate(edges):
        a, b = q[i], q[j]
        if k in doors:
            dx, dy = b[0] - a[0], b[1] - a[1]
            m0 = (a[0] + dx * 0.35, a[1] + dy * 0.35)
            m1 = (a[0] + dx * 0.65, a[1] + dy * 0.65)
            wall_seg(f"{name}_w{k}a", a, m0, z0, z0 + height, t, mat)
            wall_seg(f"{name}_w{k}b", m1, b, z0, z0 + height, t, mat)
        else:
            wall_seg(f"{name}_w{k}", a, b, z0, z0 + height, t, mat)


def stairs(name, cx, cy, width, run, rise, steps, mat, direction=(0, 1), z0=None, rot=0.0):
    dx, dy = direction
    ln = math.hypot(dx, dy) or 1.0
    dx, dy = dx / ln, dy / ln
    for i in range(steps):
        t0 = i * run
        x = cx + dx * (t0 + run / 2)
        y = cy + dy * (t0 + run / 2)
        zbase = ground(x, y) if z0 is None else z0
        slab(f"{name}_{i}", x, y, width if abs(dx) < 0.5 else run, run if abs(dx) < 0.5 else width,
             zbase - 0.2, zbase + rise * (i + 1), mat, "city", rot=rot, bevel=0.02)


def ellipse_point(cx, cy, a, b, rot, theta):
    u, v = a * math.cos(theta), b * math.sin(theta)
    return local(cx, cy, u, v, rot)


def ellipse_dir(a, b, rot, theta, inward=True):
    u, v = -math.cos(theta) / a, -math.sin(theta) / b
    if not inward:
        u, v = -u, -v
    ln = math.hypot(u, v) or 1.0
    c, s = math.cos(rot), math.sin(rot)
    return (c * u / ln - s * v / ln, s * u / ln + c * v / ln)


def ellipse_wall(name, cx, cy, a, b, rot, thickness, z0, height, mat, gates=(), seg=96,
                 gate_half_deg=1.6, taper=0.62, zvar=0.0):
    """Muro elíptico de planta ovoide; deja huecos en las puertas."""
    gate_angles = [math.radians(g) for g in gates]
    for i in range(seg):
        t0 = 2 * math.pi * i / seg
        t1 = 2 * math.pi * (i + 1) / seg
        mid = (t0 + t1) / 2
        if any(abs((mid - g + math.pi) % (2 * math.pi) - math.pi) < math.radians(gate_half_deg) for g in gate_angles):
            continue
        p0o = ellipse_point(cx, cy, a, b, rot, t0)
        p1o = ellipse_point(cx, cy, a, b, rot, t1)
        p0i = ellipse_point(cx, cy, a - thickness, b - thickness, rot, t0)
        p1i = ellipse_point(cx, cy, a - thickness, b - thickness, rot, t1)
        h = height
        if zvar:
            h += zvar * math.sin(mid * 3.0 + 1.2)
        base_z = z0
        prism(f"{name}_{i}_baja", [(p0i[0], p0i[1], base_z), (p1i[0], p1i[1], base_z), (p1o[0], p1o[1], base_z), (p0o[0], p0o[1], base_z)],
              [(p0i[0], p0i[1], base_z + h * 0.62), (p1i[0], p1i[1], base_z + h * 0.62), (p1o[0], p1o[1], base_z + h * 0.62), (p0o[0], p0o[1], base_z + h * 0.62)],
              mat, "city", 5.0, 0.03)
        # Parapeto superior más estrecho: lectura de muro compuesto.
        c0 = (p0i[0] * 0.5 + p0o[0] * 0.5, p0i[1] * 0.5 + p0o[1] * 0.5)
        c1 = (p1i[0] * 0.5 + p1o[0] * 0.5, p1i[1] * 0.5 + p1o[1] * 0.5)
        prism(f"{name}_{i}_alta", [(c0[0], c0[1], base_z + h * 0.62), (c1[0], c1[1], base_z + h * 0.62),
                                  (p1o[0], p1o[1], base_z + h * 0.62), (p0o[0], p0o[1], base_z + h * 0.62)],
              [(c0[0], c0[1], base_z + h), (c1[0], c1[1], base_z + h),
               (p1o[0], p1o[1], base_z + h * 0.92), (p0o[0], p0o[1], base_z + h * 0.92)],
              mat, "city", 5.0, 0.02)


def gate(name, cx, cy, a, b, rot, theta_deg, thickness, mat, z0, wall_h, corridor_len=8.0,
         corridor_w=1.8, lintel_z=2.7, baffle=True):
    theta = math.radians(theta_deg)
    p = ellipse_point(cx, cy, a, b, rot, theta)
    inward = ellipse_dir(a, b, rot, theta, True)
    tangent = (-inward[1], inward[0])
    outer = (p[0] - inward[0] * 1.0, p[1] - inward[1] * 1.0)
    inner = (p[0] + inward[0] * (thickness + corridor_len), p[1] + inward[1] * (thickness + corridor_len))
    for side in (-1, 1):
        off = (tangent[0] * corridor_w / 2 * side, tangent[1] * corridor_w / 2 * side)
        a0 = (outer[0] + off[0], outer[1] + off[1])
        b0 = (inner[0] + off[0], inner[1] + off[1])
        wall_seg(f"{name}_corredor_{side}", a0, b0, z0, z0 + 2.4, 0.55, mat)
    # Dinteles de madera (documentados) en el tramo de acceso, sin techar.
    tang_rot = math.atan2(tangent[1], tangent[0])
    for k in range(3):
        d = thickness * 0.25 + k * 1.6
        c = (p[0] + inward[0] * d, p[1] + inward[1] * d)
        slab(f"{name}_dintel{k}", c[0], c[1], corridor_w + 0.7, 0.35, z0 + lintel_z, z0 + lintel_z + 0.28,
             MATS["wood"], "city", rot=tang_rot, bevel=0.01)
    if baffle:
        d = thickness + corridor_len * 0.55
        c = (p[0] + inward[0] * d, p[1] + inward[1] * d)
        # Muro de bloqueo que deja un paso lateral.
        off = (tangent[0] * 0.45, tangent[1] * 0.45)
        a0 = (c[0] + off[0] - tangent[0] * 0.05, c[1] + off[1] - tangent[1] * 0.05)
        b0 = (c[0] - tangent[0] * corridor_w, c[1] - tangent[1] * corridor_w)
        wall_seg(f"{name}_bloqueo", a0, b0, z0, z0 + 2.4, 0.5, mat)


def polyline_wall(name, pts, z0, z1, thickness, mat, layer="city"):
    for i in range(len(pts) - 1):
        wall_seg(f"{name}_{i}", pts[i], pts[i + 1], z0, z1, thickness, mat, layer)


# --------------------------------------------------------------------------
# Terreno
# --------------------------------------------------------------------------


def axis(c, inner_half, cells):
    inner = np.linspace(c - inner_half, c + inner_half, cells + 1)
    outer = inner_half + (TERRAIN_HALF - inner_half) * (np.arange(1, 12) / 11.0) ** 1.5
    return np.concatenate([c - outer[::-1], inner, c + outer])


def terrain(mats):
    xs = axis(0.0, 800.0, 170)
    ys = axis(0.0, 800.0, 170)
    nx = len(xs)
    verts = [(float(x), float(y), terrain_height(float(x), float(y))) for y in ys for x in xs]
    faces = []
    for j in range(len(ys) - 1):
        for i in range(nx - 1):
            a = j * nx + i
            faces.append((a, a + 1, a + nx + 1, a + nx))
    mesh = bpy.data.meshes.new("MESH-Chankillo_Terrain")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("GEO-Chankillo_Terrain", mesh)
    base.bucket("Terrain").objects.link(obj)
    for m in (mats["sand"], mats["rock"], mats["soil"]):
        obj.data.materials.append(m)
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        poly.use_smooth = True
        z = poly.center.z
        slope = 1.0 - poly.normal.z
        n = noise(poly.center.x, poly.center.y, 0.02)
        if slope > 0.28 or z > 30.0:
            poly.material_index = 1
        elif z < -40.0:
            poly.material_index = 0
        elif n > 0.25:
            poly.material_index = 2
        else:
            poly.material_index = 0
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv = ((co.x + TERRAIN_HALF) / 24.0, (co.y + TERRAIN_HALF) / 24.0)
    obj["layer"] = "terrain"
    obj["lod1_exclude"] = False
    obj["evidence"] = "SRTM 30 m (NASA/USGS) para el relieve; cresta de las torres inferida"
    return obj


# --------------------------------------------------------------------------
# Trece Torres
# --------------------------------------------------------------------------

TOWER_AREAS = [88, 90, 94, 96, 99, 102, 104, 108, 112, 116, 125, 125, 118]
TOWER_PLAN = []


def tower_plan():
    """Centros, cabecera y dimensiones de las 13 torres (datos documentados)."""
    global TOWER_PLAN
    if TOWER_PLAN:
        return TOWER_PLAN
    y = 0.0
    x = 0.0
    heading = 180.0
    plan = []
    for i in range(13):
        heading = 180.0 + 32.0 * (max(0, i - 7) / 5.0) ** 1.6
        length = 11.0 + 2.0 * (i % 3) / 2.0  # 11-13 m a lo largo de la hilera
        area = TOWER_AREAS[i]
        width = max(6.0, min(9.0, area / length))
        plan.append({"i": i, "x": x, "y": y, "heading": heading, "length": length, "width": width, "area": area})
        step = length / 2.0 + 4.9 + length / 2.0
        hx = math.sin(math.radians(heading))
        hy = math.cos(math.radians(heading))
        x += hx * step
        y += hy * step
    # Centrar la hilera en el origen.
    mx = sum(t["x"] for t in plan) / len(plan)
    my = sum(t["y"] for t in plan) / len(plan)
    for t in plan:
        t["x"] -= mx
        t["y"] -= my
    TOWER_PLAN = plan
    return plan


def tower(name, t, base_z, height, mats):
    rot = math.radians(180.0 - t["heading"])
    cx, cy = t["x"], t["y"]
    length, width = t["length"], t["width"]
    top = base_z + height
    # Dos mitades laterales dejan la ranura central de la escalinata (1,4 m).
    half = (width - 1.4) / 2.0
    for side in (-1, 1):
        dv = side * (1.4 / 2.0 + half / 2.0)
        px, py = local(cx, cy, 0.0, dv, rot)
        slab(f"GEO-Chankillo_Torre{t['i']+1}_Muro{side}", px, py, length * 0.98, half, base_z - 0.8, top,
             mats["wall"], "city", rot=rot, bevel=0.05)
    # Fondo de la ranura.
    slab(f"GEO-Chankillo_Torre{t['i']+1}_Fondo", cx, cy, length * 0.9, 1.4, base_z - 0.8, base_z + height * 0.35,
         mats["wall"], "city", rot=rot, bevel=0.03)
    # Escalinatas embutidas en los lados norte y sur (1,3-1,5 m de ancho).
    for end, sign in (("N", 1), ("S", -1)):
        steps = 8
        run = (length / 2.0) / steps
        for k in range(steps):
            du = sign * (length / 2.0 - run * (k + 0.5))
            px, py = local(cx, cy, du, 0.0, rot)
            slab(f"GEO-Chankillo_Torre{t['i']+1}_Escalera{end}_{k}", px, py, run, 1.4, base_z - 0.2,
                 base_z + height * (k + 1) / steps, mats["plaza"], "city", rot=rot, bevel=0.02)
    # Cumbre plana.
    slab(f"GEO-Chankillo_Torre{t['i']+1}_Cumbre", cx, cy, length * 0.9, width * 0.85, top - 0.25, top,
         mats["plaster"], "city", rot=rot, bevel=0.02)


def thirteen_towers(mats):
    plan = tower_plan()
    bases = [ground(t["x"], t["y"]) for t in plan]
    summit = bases[-1] + 2.2
    heights = []
    for b in bases:
        heights.append(max(2.0, min(6.0, summit - b)))
    for t, b, h in zip(plan, bases, heights):
        tower("Torre", t, b, h, mats)
        # Plataforma de cimentación.
        slab(f"GEO-Chankillo_Torre{t['i']+1}_Base", t["x"], t["y"], t["length"] + 1.6, t["width"] + 1.6,
             b - 1.0, b + 0.15, mats["wall"], "city", rot=math.radians(180.0 - t["heading"]), bevel=0.03)
    return plan, bases, heights


# --------------------------------------------------------------------------
# Observatorio Oeste y punto Este
# --------------------------------------------------------------------------


def observatory(mats, cx, cy):
    rot = SITE_AXIS
    z = ground(cx, cy)
    # Patio mayor: 53,6 x 36,5 m (documentado).
    slab("GEO-Chankillo_Observatorio_PatioMayor", cx, cy, 53.6, 36.5, z - 0.6, z + 0.3, mats["plaza"], "city", rot=rot, bevel=0.0)
    room("GEO-Chankillo_Observatorio_PatioMayor_Muro", cx, cy, 53.6, 36.5, z, 2.6, mats["wall"], doors=(0, 1, 2, 3), rot=rot)
    # Patio menor al noroeste (inferido).
    px, py = local(cx, cy, -53.6 / 2 - 16.0, 4.0, rot)
    slab("GEO-Chankillo_Observatorio_PatioMenor", px, py, 30.0, 25.0, z - 0.6, z + 0.3, mats["plaza"], "city", rot=rot, bevel=0.0)
    room("GEO-Chankillo_Observatorio_PatioMenor_Muro", px, py, 30.0, 25.0, z, 2.2, mats["wall"], doors=(0, 2), rot=rot)
    # Corredor exterior de 40 m y 2,5 m de ancho, enlucido blanco, lado sur.
    cy_corr = -36.5 / 2 - 1.6
    for k in (-1, 1):
        a = local(cx, cy, -20.0, cy_corr + k * 1.25, rot)
        b = local(cx, cy, 20.0, cy_corr + k * 1.25, rot)
        wall_seg(f"GEO-Chankillo_Observatorio_CorredorMuro{k}", a, b, z, z + 2.4, 0.5, mats["plaster"])
    a = local(cx, cy, -20.0, cy_corr - 1.25, rot)
    b = local(cx, cy, 20.0, cy_corr + 1.25, rot)
    slab("GEO-Chankillo_Observatorio_CorredorPiso", (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 40.0, 2.5, z - 0.3, z + 0.12,
         mats["plaster"], "city", rot=rot, bevel=0.0)
    # Acceso restringido al noroeste y abertura sin puerta al sureste.
    a = local(cx, cy, -20.0, cy_corr, rot)
    wall_seg("GEO-Chankillo_Observatorio_AccesoRestringido", a, (a[0] + 2.0 * math.cos(rot), a[1] + 2.0 * math.sin(rot)),
             z, z + 1.4, 1.0, mats["wall"])
    # Pequeños recintos al norte (inferidos).
    for k in range(4):
        rx, ry = local(cx, cy, -18.0 + k * 12.0, 12.0, rot)
        room(f"GEO-Chankillo_Observatorio_Recinto{k}", rx, ry, 9.0, 7.0, z, 2.0, mats["wall"], doors=(0,), rot=rot)
    obj = bpy.data.objects.get("GEO-Chankillo_Observatorio_PatioMayor_Muro_w0")
    if obj:
        obj["evidence"] = "documentado: patio mayor 53,6 x 36,5 m, corredor de 40 m y abertura sin puerta a 235 m de las torres; altura y recintos inferidos"


def east_point(mats, cx, cy):
    rot = SITE_AXIS
    z = ground(cx, cy)
    # Recinto de 6 m de ancho, solo contorno incompleto conservado.
    room("GEO-Chankillo_PuntoEste", cx, cy, 6.0, 4.5, z, 0.9, mats["wall"], doors=(2,), rot=rot)
    slab("GEO-Chankillo_PuntoEste_Piso", cx, cy, 6.0, 4.5, z - 0.4, z + 0.05, mats["soil"], "city", rot=rot, bevel=0.0)
    obj = bpy.data.objects.get("GEO-Chankillo_PuntoEste_w0")
    if obj:
        obj["evidence"] = "documentado: recinto aislado de 6 m de ancho, espejo del punto oeste; forma exacta no conservada"


# --------------------------------------------------------------------------
# Templo Fortificado
# --------------------------------------------------------------------------


def temple_of_pillars(mats, cx, cy, z):
    rot = SITE_AXIS
    # Cuerpo de 51,6 x 38,7 m (documentado), en ruina: muros conservados bajos.
    slab("GEO-Chankillo_TemploPilares_Piso", cx, cy, 51.6, 38.7, z - 0.4, z + 0.2, mats["plaza"], "city", rot=rot, bevel=0.0)
    room("GEO-Chankillo_TemploPilares_Perimetro", cx, cy, 51.6, 38.7, z, 2.2, mats["wall"], doors=(0, 1), rot=rot)
    # Atrio en el lado sureste, plataforma de dos niveles con escaleras dobles.
    for level in range(2):
        ax, ay = local(cx, cy, 51.6 / 2 + 6.0 - level * 3.0, 0.0, rot)
        slab(f"GEO-Chankillo_TemploPilares_Atrio{level}", ax, ay, 8.0 - level * 2.5, 30.0 - level * 5.0,
             z + level * 0.9, z + 1.1 + level * 0.9, mats["wall"], "city", rot=rot, bevel=0.03)
    for side in (-1, 1):
        sx, sy = local(cx, cy, 51.6 / 2 + 7.0, side * 5.0, rot)
        stairs(f"GEO-Chankillo_TemploPilares_Escalera{side}", sx, sy, 3.0, 0.8, 0.28, 4, mats["wall"],
               direction=(math.cos(rot), math.sin(rot)), z0=z)
    # Cuatro recintos interiores al noroeste (documentados como parte del edificio).
    for k in range(4):
        rx, ry = local(cx, cy, -8.0 - (k // 2) * 14.0, (-1 + 2 * (k % 2)) * 9.0, rot)
        room(f"GEO-Chankillo_TemploPilares_Recinto{k}", rx, ry, 11.0, 9.0, z + 0.2, 1.8, mats["wall"], doors=(0,), rot=rot)
    # Bases de pilares en el frente.
    for k in range(5):
        px, py = local(cx, cy, 51.6 / 2 - 2.0, -10.0 + k * 5.0, rot)
        slab(f"GEO-Chankillo_TemploPilares_Pilar{k}", px, py, 0.9, 0.9, z, z + 1.6, mats["wall"], "city", rot=rot, bevel=0.02)


def circular_keep(mats, cx, cy, z, name):
    # Dos muros circulares concéntricos y tres accesos restringidos.
    for r, h, t in ((9.0, 2.4, 0.8), (5.0, 1.8, 0.7)):
        seg = 40
        for i in range(seg):
            if i % 13 == 0:
                continue
            a0 = 2 * math.pi * i / seg
            a1 = 2 * math.pi * (i + 1) / seg
            p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0))
            p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1))
            wall_seg(f"{name}_m{r:.0f}_{i}", p0, p1, z, z + h, t, mats["wall"])
    slab(f"{name}_piso", cx, cy, 20.0, 20.0, z - 0.3, z + 0.1, mats["plaza"], "city", rot=SITE_AXIS, bevel=0.0)


def fortified_temple(mats):
    cx, cy = FORT
    rot = SITE_AXIS
    z = ground(cx, cy) - 2.0
    # Muralla 1 (exterior): elipse ovoide, perímetro ~851 m.
    ellipse_wall("GEO-Chankillo_Muralla1", cx, cy, 158.0, 111.5, rot, 6.0, z, 6.5, mats["wall"],
                 gates=(20, 80, 140, 250, 320), seg=360, gate_half_deg=0.75, zvar=0.9)
    # Muralla 2 (interior).
    ellipse_wall("GEO-Chankillo_Muralla2", cx, cy, 110.0, 78.0, rot, 6.0, z + 0.3, 5.6, mats["wall"],
                 gates=(60, 120, 200, 300), seg=240, gate_half_deg=0.9, zvar=0.7)
    # Muralla 3: retiene la plataforma de 2915 m2.
    ellipse_wall("GEO-Chankillo_Muralla3", cx, cy, 38.0, 27.0, rot, 2.5, z + 1.4, 3.0, mats["wall"], seg=120)
    slab("GEO-Chankillo_Plataforma", cx, cy, 68.0, 47.0, z + 0.2, z + 1.7, mats["plaza"], "city", rot=rot, bevel=0.0)
    temple_of_pillars(mats, cx + 2.0, cy - 1.0, z + 1.7)
    for k, side in enumerate((-1, 1)):
        kx, ky = local(cx, cy, -14.0, side * 20.0, rot)
        circular_keep(mats, kx, ky, z + 1.7, f"GEO-Chankillo_Keep{k}")
    # Nueve puertas documentadas: cinco en la muralla 1 y cuatro en la 2.
    for k, th in enumerate((20, 80, 140, 250, 320)):
        gate(f"GEO-Chankillo_Puerta1_{k}", cx, cy, 158.0, 111.5, rot, th, 6.0, mats["wall"], z, 6.5)
    for k, th in enumerate((60, 120, 200, 300)):
        gate(f"GEO-Chankillo_Puerta2_{k}", cx, cy, 110.0, 78.0, rot, th, 6.0, mats["wall"], z + 0.3, 5.6)
    # Escaleras de acceso a la coronación de los muros (documentadas en el perímetro).
    for k in range(6):
        th = math.radians(40 + k * 55)
        px, py = ellipse_point(cx, cy, 152.0, 106.0, rot, th)
        stairs(f"GEO-Chankillo_EscaleraMuro{k}", px, py, 2.0, 0.9, 0.55, 8, mats["wall"],
               direction=ellipse_dir(158.0, 111.5, rot, th, True), z0=z)


# --------------------------------------------------------------------------
# Sector 3 y Centro Administrativo
# --------------------------------------------------------------------------


def sector_three(mats):
    cx, cy = SECTOR3
    rot = SITE_AXIS
    z = ground(cx, cy)
    # Plaza pública al noroeste del conjunto.
    px, py = local(cx, cy, -35.0, 55.0, rot)
    slab("GEO-Chankillo_PlazaSector3", px, py, 80.0, 60.0, ground(px, py) - 0.5, ground(px, py) + 0.1, mats["plaza"], "city", rot=rot, bevel=0.0)
    # Plataforma en U con escalinatas embutidas.
    slab("GEO-Chankillo_U_Plataforma", cx, cy, 34.0, 26.0, z - 0.5, z + 1.3, mats["wall"], "city", rot=rot, bevel=0.03)
    for k in range(3):
        sx, sy = local(cx, cy, 17.0, -7.0 + k * 7.0, rot)
        stairs(f"GEO-Chankillo_U_Escalera{k}", sx, sy, 3.0, 0.8, 0.32, 4, mats["wall"],
               direction=(-math.cos(rot), -math.sin(rot)), z0=z + 0.2)
    # Recintos interconectados: más pequeños y elevados hacia el interior.
    for k in range(6):
        rx, ry = local(cx, cy, -10.0 + (k % 3) * 10.0, -4.0 + (k // 3) * 12.0, rot)
        room(f"GEO-Chankillo_S3_Recinto{k}", rx, ry, 8.5 - (k % 3), 7.0, z + 1.2, 1.7 + 0.2 * k, mats["wall"], doors=(0, 2), rot=rot)
    # Almacenes al sureste de las torres.
    for k in range(8):
        sx, sy = local(cx, cy, 26.0 + (k % 4) * 7.0, -18.0 - (k // 4) * 8.0, rot)
        room(f"GEO-Chankillo_S3_Almacen{k}", sx, sy, 5.5, 5.0, z, 1.8, mats["wall"], doors=(0,), rot=rot)
    obj = bpy.data.objects.get("GEO-Chankillo_U_Plataforma")
    if obj:
        obj["evidence"] = "documentado: complejo de recintos, patios y plataforma en U al sureste de las torres; planta inferida"


def admin_center(mats):
    cx, cy = ADMIN
    rot = SITE_AXIS
    z = ground(cx, cy)
    room("GEO-Chankillo_Admin_Perimetro", cx, cy, 90.0, 70.0, z, 2.4, mats["wall"], doors=(1, 2), rot=rot)
    slab("GEO-Chankillo_Admin_Patio", cx, cy, 80.0, 60.0, z - 0.4, z + 0.15, mats["plaza"], "city", rot=rot, bevel=0.0)
    for k in range(8):
        rx, ry = local(cx, cy, -28.0 + (k % 4) * 18.0, (-1 + 2 * (k // 4)) * 18.0, rot)
        room(f"GEO-Chankillo_Admin_Recinto{k}", rx, ry, 12.0, 10.0, z + 0.2, 2.0, mats["wall"], doors=(0,), rot=rot)
    # Acceso directo único al noroeste, sobre el eje del sitio.
    ax, ay = local(cx, cy, -45.0, 0.0, rot)
    slab("GEO-Chankillo_Admin_Acceso", ax, ay, 5.0, 3.0, z - 0.2, z + 1.4, mats["wall"], "city", rot=rot, bevel=0.02)
    obj = bpy.data.objects.get("GEO-Chankillo_Admin_Perimetro_w1a")
    if obj:
        obj["evidence"] = "documentado: Centro Administrativo sobre el eje del sitio; planta inferida"


# --------------------------------------------------------------------------
# Props y referencia
# --------------------------------------------------------------------------


def vegetation(mats):
    count = 0
    for k in range(190):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.35, 3.6)
        x = math.cos(a) * 1000.0 * r
        y = math.sin(a) * 1000.0 * r
        z = ground(x, y)
        if z < -90.0 or z > 40.0:
            continue
        if min(math.hypot(x - sx, y - sy) for sx, sy in (FORT, OBS_W, OBS_E, SECTOR3, ADMIN, (0, 0))) < 70:
            continue
        count += 1
        base.tree(f"GEO-Chankillo_Algarrobo{count}", x, y, z, rng.uniform(0.7, 1.2), mats, lod1_exclude=True)
    shrubs = 0
    for k in range(260):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.2, 1.2)
        x = math.cos(a) * 900.0 * r
        y = math.sin(a) * 900.0 * r
        z = ground(x, y)
        if min(math.hypot(x - sx, y - sy) for sx, sy in (FORT, OBS_W, OBS_E, SECTOR3, ADMIN, (0, 0))) < 40:
            continue
        shrubs += 1
        h = rng.uniform(0.4, 1.1)
        slab(f"GEO-Chankillo_Arbusto{shrubs}", x, y, 1.2, 0.8, z, z + h, mats["leaf"], "props", rot=rng.uniform(0, 3), bevel=0.0)
        slab(f"GEO-Chankillo_Arbusto{shrubs}_b", x + 0.4, y - 0.3, 0.9, 0.9, z, z + h * 0.8, mats["leaf_dark"], "props", rot=rng.uniform(0, 3), bevel=0.0)
    return count, shrubs


def reference(mats):
    ox, oy = OBS_W
    oz = ground(ox, oy)
    # Rayos solares calculados para la latitud del sitio (norte = 0 grados).
    for name, az, length in (("Junio", 66.2, 140.0), ("Equinoccio", 90.0, 140.0), ("Diciembre", 113.8, 140.0)):
        for k in range(14):
            d = length * (k + 0.5) / 14.0
            x = ox + math.sin(math.radians(az)) * d
            y = oy + math.cos(math.radians(az)) * d
            base.box(f"GEO-Chankillo_Sol_{name}_{k}", (5.0, 0.25, 0.25), (x, y, oz + 0.4), mats["ochre"], "reference", uv=2.0, bevel_width=0.0)
    ex, ey = OBS_E
    ez = ground(ex, ey)
    for name, az in (("Junio", 293.8), ("Equinoccio", 270.0), ("Diciembre", 246.2)):
        for k in range(14):
            d = 140.0 * (k + 0.5) / 14.0
            x = ex + math.sin(math.radians(az)) * d
            y = ey + math.cos(math.radians(az)) * d
            base.box(f"GEO-Chankillo_Ocaso_{name}_{k}", (5.0, 0.25, 0.25), (x, y, ez + 0.4), mats["ochre"], "reference", uv=2.0, bevel_width=0.0)
    base.human("GEO-Chankillo_EscalaHumana", 18.0, -18.0, ground(18.0, -18.0), mats)


# --------------------------------------------------------------------------
# Cámaras y luces
# --------------------------------------------------------------------------


def camera(name, pos, target, lens=30.0):
    from mathutils import Vector
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    cam.clip_end = 12000.0
    obj = bpy.data.objects.new(name, cam)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = pos
    direction = Vector(target) - Vector(pos)
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return obj


def sun(name, direction, energy, angle=0.15):
    from mathutils import Vector
    light = bpy.data.lights.new(name, "SUN")
    light.energy = energy
    light.angle = angle
    obj = bpy.data.objects.new(name, light)
    bpy.context.scene.collection.objects.link(obj)
    obj.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    return obj


CAMS = {}


def cameras_and_lights():
    gw = ground(*OBS_W)
    ge = ground(*OBS_E)
    gf = ground(*FORT)
    ga = ground(*ADMIN)
    gs = ground(*SECTOR3)
    gt = ground(0.0, 0.0)
    tp = tower_plan()
    cams = {
        "Hero": ((330.0, -520.0, gt + 240.0), (-120.0, 60.0, gt + 10.0), 34.0),
        "Tour1": ((250.0, -800.0, gt + 420.0), (-100.0, 50.0, gt - 35.0), 28.0),
        "Tour2": ((-48.0, 0.0, gt + 10.0), (tp[6]["x"], tp[6]["y"], gt + 3.0), 35.0),
        "Tour3": ((-110.0, 20.0, gw + 16.0), (OBS_W[0], OBS_W[1], gw + 2.0), 35.0),
        "Tour4": ((235.0, -135.0, ge + 8.0), (OBS_E[0], OBS_E[1], ge + 1.0), 35.0),
        "Tour5": ((-360.0, 80.0, gf + 120.0), (FORT[0], FORT[1], gf + 8.0), 32.0),
        "Tour6": ((-260.0, 50.0, gw + 18.0), (10.0, -5.0, gt + 2.0), 35.0),
    }
    for name, (pos, target, lens) in cams.items():
        camera(f"CAM-Chankillo_{name}", pos, target, lens)
    print("CAMARAS", json.dumps({k: [round(v, 2) for v in (p + t + (l,))] for k, (p, t, l) in cams.items()}))
    print("COTAS", json.dumps({"torres": round(gt, 2), "oeste": round(gw, 2), "este": round(ge, 2),
                               "fortaleza": round(gf, 2), "admin": round(ga, 2), "sector3": round(gs, 2)}))
    sun("LGT-Chankillo_Amanecer", (-0.75, -0.25, 0.3), 3.2, 0.25)
    sun("LGT-Chankillo_Mediodia", (0.0, -0.1, 0.95), 4.0, 0.12)
    sun("LGT-Chankillo_Atardecer", (0.7, -0.2, 0.25), 3.0, 0.3)
    sun("LGT-Chankillo_Noche", (0.2, 0.6, 0.4), 0.6, 0.4)
    for i, light in enumerate([o for o in bpy.data.objects if o.type == "LIGHT"]):
        light.hide_render = i != 1
    bpy.context.scene.world.use_nodes = True
    bg = bpy.context.scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.60, 0.65, 0.74, 1.0)
        bg.inputs[1].default_value = 0.9


def framing_report(prefixes):
    """Comprueba que cada parada encuadra sus objetos sin salir del plano."""
    scene = bpy.context.scene
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    bpy.context.view_layer.update()
    for cam_name, prefixes in prefixes.items():
        if isinstance(prefixes, str):
            prefixes = (prefixes,)
        cam = bpy.data.objects.get(f"CAM-Chankillo_{cam_name}")
        if cam is None:
            continue
        scene.camera = cam
        groups = {p: [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(p)] for p in prefixes}
        for prefix, objs in groups.items():
            xs, ys = [], []
            for obj in objs:
                for corner in obj.bound_box:
                    p = obj.matrix_world @ __import__("mathutils").Vector(corner)
                    co = world_to_camera_view(scene, cam, p)
                    xs.append(co.x)
                    ys.append(co.y)
            if xs:
                print(f"ENCUADRE {cam_name} {prefix}: x[{min(xs):.2f},{max(xs):.2f}] y[{min(ys):.2f},{max(ys):.2f}] n={len(objs)}")


def render_preview():
    scene = bpy.context.scene
    scene.camera = bpy.data.objects.get("CAM-Chankillo_Hero")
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
    print(f"CHANKILLO_PREVIEW {PREVIEW}")


# --------------------------------------------------------------------------
# Escena
# --------------------------------------------------------------------------

MATS = {}


def main():
    global MATS
    base.clean_scene()
    scene_collections(bpy.context.scene)
    MATS = make_materials()
    mats = MATS
    terrain(mats)
    plan, bases, heights = thirteen_towers(mats)
    observatory(mats, *OBS_W)
    east_point(mats, *OBS_E)
    fortified_temple(mats)
    sector_three(mats)
    admin_center(mats)
    vegetation(mats)
    reference(mats)
    cameras_and_lights()
    print("TORRES", [(t["i"] + 1, round(b, 1), round(h, 1), round(t["width"], 1)) for t, b, h in zip(plan, bases, heights)])
    print("HILERA_M", round(math.hypot(plan[-1]["x"] - plan[0]["x"], plan[-1]["y"] - plan[0]["y"]), 1))
    framing_report({
        "Hero": ("GEO-Chankillo_Torre", "GEO-Chankillo_Muralla1", "GEO-Chankillo_Observatorio"),
        "Tour1": ("GEO-Chankillo_Torre", "GEO-Chankillo_Muralla1", "GEO-Chankillo_Observatorio", "GEO-Chankillo_Admin"),
        "Tour2": ("GEO-Chankillo_Torre7",),
        "Tour3": "GEO-Chankillo_Observatorio",
        "Tour4": "GEO-Chankillo_PuntoEste",
        "Tour5": "GEO-Chankillo_Muralla1",
        "Tour6": "GEO-Chankillo_Torre",
    })
    total = 0
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            total += len(obj.data.loop_triangles)
    print(f"CHANKILLO_TRIS {total}")
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"CHANKILLO_BLEND {OUT_BLEND}")
    if os.environ.get("CHANKILLO_RENDER", "0") == "1":
        render_preview()


if __name__ == "__main__":
    main()
