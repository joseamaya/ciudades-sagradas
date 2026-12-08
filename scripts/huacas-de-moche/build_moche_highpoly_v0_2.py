"""Genera el preview v0.2 de Huacas de Moche como escena Blender.

Uso:
  blender --background --python scripts/huacas-de-moche/build_moche_highpoly_v0_2.py

Cambios frente a la v0.1 (scripts/huacas-de-moche/build_moche_highpoly.py, que se
conserva y del que se reutiliza la Huaca de la Luna):
- Posiciones tomadas de OpenStreetMap (ODbL, consulta del 8 de diciembre de 2026):
  contorno conservado de la Huaca del Sol, contorno del complejo, cumbre de Cerro
  Blanco y curso del río Moche. Son marcadores aproximados, no una planimetría. Se
  conserva el marco de la v0.1: OSM (x, y) desde el centroide de la Huaca de la Luna
  pasa a escena como (x + 200, y + 10); x al este, y al norte, en metros.
- La Huaca del Sol queda al noroeste de la Luna, girada según su contorno en OSM;
  la v0.1 la ponía al oeste, alineada con los ejes.
- Cerro Blanco es un macizo mayor al sureste, con la Luna a su pie; el río corre a
  1,5-2 km al noroeste, entre chacras de la campiña de Moche.
- Un solo material de terreno pintado a escala de sitio: arenal, cascajo dentro del
  complejo, calles del núcleo urbano, chacras, monte ribereño y ladera clara del cerro.
- Frisos con color atenuado y más desgaste; sin estrado blanco ante la fachada ni
  postes de referencia junto al Sol; núcleo urbano con recintos de tamaño y estado
  de conservación variables, sin la avenida gris.

Medidas publicadas: ver la v0.1. La traza urbana, la altura del Sol, el contorno
original estimado del Sol y la forma de Cerro Blanco son inferidos o esquemáticos.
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
import build_moche_highpoly as m1  # noqa: E402

OUT_BLEND = os.path.join(ROOT, "blender", "huacas-de-moche", "moche_highpoly_v0.2.blend")
PREVIEW = os.environ.get("MOCHE_PREVIEW", "/tmp/moche_highpoly_v0.2.jpg")
SEED = 5821
rng = random.Random(SEED)
noise = m1.noise

TERRAIN_X = (-2000.0, 1700.0)
TERRAIN_Y = (-1500.0, 2200.0)
TERRAIN_N = 200

# --- OpenStreetMap (ODbL): metros desde el centroide de la Huaca de la Luna ---
OFFSET = (200.0, 10.0)


def osm(points):
    return [(x + OFFSET[0], y + OFFSET[1]) for x, y in points]


SOL_OUTLINE = osm([(-380, 377), (-496, 169), (-632, 240), (-628, 249), (-639, 260), (-542, 305), (-454, 414)])
COMPLEX = osm([(77, -186), (-409, 8), (-376, 134), (-450, 172), (-504, 167), (-633, 236), (-642, 259), (-572, 343),
               (-546, 316), (-447, 424), (-366, 514), (-345, 508), (50, 399), (85, 335), (203, -8), (165, -50)])
CERRO_BLANCO = osm([(685, -287)])[0]
RIVER = osm([(-176, 3124), (-429, 2774), (-443, 2579), (-452, 2485), (-758, 2405), (-810, 2321), (-1121, 1679),
             (-1218, 1606), (-1260, 1570), (-1668, 1139), (-1984, 690), (-2300, 260)])

# Huaca del Sol: marco local desde la esquina sur del contorno OSM.
SOL_O = SOL_OUTLINE[1]
SOL_U = (0.487, 0.873)      # cara este, hacia el norte-noreste
SOL_V = (-0.873, 0.487)     # hacia el oeste-noroeste (lado cortado por el río)
SOL_LEN, SOL_WID = 238.0, 153.0

# Cerro Blanco: lóbulos (x, y, radio, altura), forma esquemática.
HILL_LOBES = [
    (CERRO_BLANCO[0], CERRO_BLANCO[1], 640.0, 330.0),
    (CERRO_BLANCO[0] + 330, CERRO_BLANCO[1] + 260, 520.0, 210.0),
    (CERRO_BLANCO[0] - 180, CERRO_BLANCO[1] - 330, 480.0, 190.0),
    (CERRO_BLANCO[0] - 300, CERRO_BLANCO[1] + 60, 360.0, 70.0),
]

# Núcleo urbano inferido: franja entre la plaza de la Luna y la cara este del Sol.
URBAN_A = (150.0, 120.0)
URBAN_B = (-190.0, 285.0)
URBAN_HALF = 95.0
LUNA_BOX = (95.0, 330.0, -125.0, 136.0)


# --------------------------------------------------------------------------
# Geometría auxiliar
# --------------------------------------------------------------------------


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def river_dist(x, y):
    return min(seg_dist(x, y, *a, *b) for a, b in zip(RIVER, RIVER[1:]))


def inside(px, py, poly):
    hit = False
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if (y0 > py) != (y1 > py) and px < (x1 - x0) * (py - y0) / (y1 - y0) + x0:
            hit = not hit
    return hit


def hill_base(x, y):
    total = 0.0
    for cx, cy, r, h in HILL_LOBES:
        d = math.hypot(x - cx, y - cy)
        if d < r:
            total = max(total, h * smooth(1 - d / r) ** 1.15)
    return total


def hill_height(x, y):
    total = hill_base(x, y)
    if total <= 0:
        return 0.0
    angle = math.atan2(y - CERRO_BLANCO[1], x - CERRO_BLANCO[0])
    ridge = 1 + 0.16 * noise(x, y, 0.012) + 0.07 * math.sin(angle * 9 + noise(x, y, 0.006) * 3)
    gully = 0.07 * abs(noise(x * 1.6, y * 1.6, 0.02))
    return total * (ridge - gully)


def terrain_height(x, y):
    z = -1.0 + 0.45 * noise(x, y, 0.012) + 0.2 * noise(x + 50, y - 30, 0.05)
    z += hill_height(x, y)
    # Pendiente suave del cono de deyección hacia el sureste.
    z += 0.004 * max(0.0, (x - 200) * 0.5 - (y - 10) * 0.8)
    dr = river_dist(x, y)
    if dr < 40:
        z -= 3.2 * (1 - (dr / 40) ** 2)
    return z


def sol_local(x, y):
    dx, dy = x - SOL_O[0], y - SOL_O[1]
    return dx * SOL_U[0] + dy * SOL_U[1], dx * SOL_V[0] + dy * SOL_V[1]


def sol_world(u, v):
    return SOL_O[0] + u * SOL_U[0] + v * SOL_V[0], SOL_O[1] + u * SOL_U[1] + v * SOL_V[1]


def sol_cut(u):
    """Borde oeste-noroeste del volumen conservado (corte del río, aproximado)."""
    notch = 32.0 * smooth((u - 120) / 90)
    return SOL_WID - 6 - notch + 9 * math.sin(u * 0.021 + 0.6) + 4 * math.sin(u * 0.08 + 2.0)


def sol_height(x, y):
    u, v = sol_local(x, y)
    d = min(u, SOL_LEN - u, v + 2, SOL_WID - v)
    if d < -4:
        return -3.0
    south = 1 - smooth(u / 160)
    hmax = 26 + 12 * south
    h = m1.stepped(min(hmax, max(d, 0) * 0.62), 5.5)
    h += 1.3 * noise(x * 1.3, y * 1.3, 0.09) + 0.5 * noise(x * 4, y * 4, 0.2)
    gully = abs(noise(u * 3.0 + 300, v * 0.4, 0.08))
    h -= 2.8 * gully * min(1.0, max(d, 0) / 12)
    cut = (sol_cut(u) - v + 14) * 1.5 - 4.5 * abs(math.sin(u * 0.29 + 2 * noise(x, y, 0.05)))
    h = min(h, cut)
    if d < 0:
        h = min(h, d * 0.8)
    return h + terrain_height(x, y) - 0.6


# --------------------------------------------------------------------------
# Texturas
# --------------------------------------------------------------------------


def np_inside(px, py, poly):
    hit = np.zeros(px.shape, bool)
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        hit ^= ((y0 > py) != (y1 > py)) & (px < (x1 - x0) * (py - y0) / ((y1 - y0) + 1e-9) + x0)
    return hit


def np_seg_dist(px, py, a, b):
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(px - (ax + t * dx), py - (ay + t * dy))


def np_hill(px, py):
    total = np.zeros(px.shape, np.float32)
    for cx, cy, r, h in HILL_LOBES:
        t = np.clip(1 - np.hypot(px - cx, py - cy) / r, 0, 1)
        total = np.maximum(total, h * (t * t * (3 - 2 * t)) ** 1.15)
    return total


def site_texture(size=2048):
    """Textura única de terreno pintada en coordenadas de mundo (1,8 m/px)."""
    x0, x1 = TERRAIN_X
    y0, y1 = TERRAIN_Y
    px, py = np.meshgrid(np.linspace(x0, x1, size, dtype=np.float32), np.linspace(y0, y1, size, dtype=np.float32))
    big = base.fbm(size, 6, SEED)
    mid = base.fbm(size, 40, SEED + 3, 3)
    fine = base.fbm(size, 160, SEED + 5, 2)
    sand_lo = np.array((0.52, 0.42, 0.30), np.float32)
    sand_hi = np.array((0.72, 0.61, 0.45), np.float32)
    h = np.clip(0.15 + 0.55 * big + 0.2 * mid + 0.15 * fine, 0, 1)[:, :, None]
    rgb = sand_lo * (1 - h) + sand_hi * h

    # Chacras de la campiña de Moche, al norte y oeste del complejo.
    dr = np.full(px.shape, 1e9, np.float32)
    for a, b in zip(RIVER, RIVER[1:]):
        dr = np.minimum(dr, np_seg_dist(px, py, a, b))
    nw = (-(px - 200) * 0.6 + (py - 10) * 0.8)
    site = np.zeros(px.shape, np.float32)
    for poly in (COMPLEX,):
        site = np.maximum(site, np_inside(px, py, poly).astype(np.float32))
    hill = np_hill(px, py)
    farm = np.clip((nw - 380 + 120 * big) / 90, 0, 1) * np.clip((6 - hill) / 6, 0, 1) * (1 - site)
    farm *= np.clip((2600 - dr) / 300, 0, 1)
    su = (px - SOL_O[0]) * SOL_U[0] + (py - SOL_O[1]) * SOL_U[1]
    sv = (px - SOL_O[0]) * SOL_V[0] + (py - SOL_O[1]) * SOL_V[1]
    sol_d = np.maximum(np.maximum(-su, su - SOL_LEN), np.maximum(-sv, sv - SOL_WID))
    farm *= np.clip((sol_d - 90 - 60 * mid) / 60, 0, 1)
    ang = math.radians(-34)
    u = px * math.cos(ang) + py * math.sin(ang)
    v = -px * math.sin(ang) + py * math.cos(ang)
    cu, cv = np.floor(u / 64), np.floor(v / 40)
    hsh = np.mod(np.sin(cu * 12.9898 + cv * 78.233) * 43758.5453, 1.0)
    crop = np.stack([0.30 + 0.06 * hsh, 0.33 + 0.06 * hsh, 0.20 + 0.04 * hsh], -1)
    cane = np.stack([0.34 + 0.04 * hsh, 0.37 + 0.04 * hsh, 0.22 + 0.03 * hsh], -1)
    fallow = np.array((0.47, 0.40, 0.29), np.float32)
    field = np.where((hsh > 0.72)[:, :, None], fallow, np.where((hsh > 0.4)[:, :, None], cane, crop))
    border = ((np.mod(u, 64) < 2.0) | (np.mod(v, 40) < 2.0))[:, :, None]
    field = np.where(border, field * 0.8, field)
    field = field * (0.85 + 0.3 * fine[:, :, None])
    rgb = rgb * (1 - farm[:, :, None]) + field * farm[:, :, None]

    # Monte ribereño y cauce pedregoso.
    bank = np.clip((90 - dr) / 50, 0, 1)[:, :, None]
    rgb = rgb * (1 - bank) + np.array((0.15, 0.21, 0.10), np.float32) * (0.75 + 0.5 * mid[:, :, None]) * bank
    bed = np.clip((40 - dr) / 12, 0, 1)[:, :, None]
    rgb = rgb * (1 - bed) + np.array((0.50, 0.47, 0.41), np.float32) * bed

    # Cascajo y adobe disgregado dentro del complejo.
    rubble = np.clip((mid - 0.40) * 2.5, 0, 1) * site
    rgb = rgb * (1 - 0.25 * rubble[:, :, None]) + np.array((0.50, 0.37, 0.27), np.float32) * 0.25 * rubble[:, :, None]

    # Calles apisonadas del núcleo urbano (trazo inferido) y sendero de visita.
    us = np.clip(((px - URBAN_A[0]) * (URBAN_B[0] - URBAN_A[0]) + (py - URBAN_A[1]) * (URBAN_B[1] - URBAN_A[1]))
                 / ((URBAN_B[0] - URBAN_A[0]) ** 2 + (URBAN_B[1] - URBAN_A[1]) ** 2), 0, 1)
    du = np.hypot(px - (URBAN_A[0] + us * (URBAN_B[0] - URBAN_A[0])), py - (URBAN_A[1] + us * (URBAN_B[1] - URBAN_A[1])))
    path = np.clip((3.5 - np_seg_dist(px, py, (215, 260), (-60, 520))) / 2, 0, 1) * 0.6
    path = np.maximum(path, np.clip((4 - np_seg_dist(px, py, (215, 136), (215, 260))) / 2, 0, 1) * 0.6)
    rgb = rgb * (1 - path[:, :, None]) + np.array((0.60, 0.52, 0.40), np.float32) * path[:, :, None]
    core = np.clip((URBAN_HALF + 25 - du) / 25, 0, 1)
    rgb = rgb * (1 - 0.12 * core[:, :, None]) + np.array((0.55, 0.44, 0.32), np.float32) * 0.12 * core[:, :, None]

    # Cerro Blanco: roca parda en crestas y la ladera arenosa clara del oeste.
    slope_rock = np.clip((hill - 18) / 40, 0, 1) * np.clip((mid - 0.30) * 2.2, 0, 1)
    rock = np.array((0.38, 0.33, 0.28), np.float32) * (0.8 + 0.4 * fine[:, :, None])
    rgb = rgb * (1 - 0.7 * slope_rock[:, :, None]) + rock * 0.7 * slope_rock[:, :, None]
    dune_c = (CERRO_BLANCO[0] - 260, CERRO_BLANCO[1] + 40)
    dune = np.clip(1 - np.hypot((px - dune_c[0]) / 190, (py - dune_c[1]) / 300), 0, 1) * np.clip((hill - 10) / 30, 0, 1)
    dune = np.clip(dune * 1.6, 0, 1) * 0.55 * np.clip((60 - hill) / 30 + 0.4, 0, 1)
    rgb = rgb * (1 - dune[:, :, None]) + np.array((0.74, 0.67, 0.55), np.float32) * dune[:, :, None]
    rgb = np.clip(rgb, 0, 1)

    diffuse = base.image("IMG-Moche_Ground_diffuse", rgb)
    rough = base.image("IMG-Moche_Ground_roughness", np.clip(0.8 + 0.15 * fine, 0, 1)[:, :, None].repeat(3, 2), True)
    hgt = big * 0.3 + mid * 0.4 + fine * 0.3
    gy, gx = np.gradient(hgt)
    nx, ny, nz = -gx * 14.0, -gy * 14.0, np.ones_like(hgt)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    normal = np.stack([(nx / length) * 0.5 + 0.5, (ny / length) * 0.5 + 0.5, (nz / length) * 0.5 + 0.5], -1)
    return diffuse, rough, base.image("IMG-Moche_Ground_normal", normal, True)


def soften_friezes():
    """Atenúa la saturación del atlas de frisos y aumenta el desgaste."""
    img = bpy.data.images["IMG-Moche_Frieze_diffuse"]
    w, h = img.size
    px = np.array(img.pixels[:], np.float32).reshape(h, w, 4)
    rgb = px[:, :, :3]
    lum = (rgb @ np.array((0.3, 0.55, 0.15), np.float32))[:, :, None]
    earth = np.array((0.52, 0.40, 0.29), np.float32)
    rgb = rgb * 0.42 + lum * 0.10 + earth * lum * 0.55
    wear = base.fbm(max(w, h), 14, SEED + 40, 3)[:h, :w]
    lost = np.clip((wear - 0.55) * 4.0, 0, 1)[:, :, None]
    adobe = np.array((0.50, 0.38, 0.27), np.float32)
    rgb = rgb * (1 - 0.7 * lost) + adobe * 0.7 * lost
    px[:, :, :3] = np.clip(rgb * 0.85, 0, 1)
    img.pixels[:] = px.ravel()
    img.pack()


def make_materials():
    mats = m1.make_materials()
    soften_friezes()
    mats["ground"] = base.material("MAT-Moche_Ground", *site_texture())
    for key, color in (("plaster", (0.50, 0.42, 0.32, 1.0)), ("plaster_red", (0.40, 0.17, 0.11, 1.0)), ("reference", (0.30, 0.46, 0.52, 1.0))):
        bsdf = next(n for n in mats[key].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = color
        mats[key].diffuse_color = color
    for img in bpy.data.images:
        img.name = img.name.replace("IMG-Aypate_", "IMG-Moche_")
    return mats


# --------------------------------------------------------------------------
# Terreno y río
# --------------------------------------------------------------------------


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
            faces.append((a, a + 1, a + n + 2, a + n + 1))
    return planar_mesh("GEO-Moche_Terrain", verts, faces, mats["ground"])


def river(mats):
    verts, faces = [], []
    pts = []
    for a, b in zip(RIVER, RIVER[1:]):
        steps = max(1, int(math.dist(a, b) / 20))
        for k in range(steps):
            t = k / steps
            pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    pts.append(RIVER[-1])
    for j, (x, y) in enumerate(pts):
        nx_, ny_ = pts[min(j + 1, len(pts) - 1)]
        px_, py_ = pts[max(j - 1, 0)]
        dx, dy = nx_ - px_, ny_ - py_
        ln = math.hypot(dx, dy) or 1.0
        ox, oy = -dy / ln * 24, dx / ln * 24
        z = terrain_height(x, y) + 2.0
        verts.append((x + ox, y + oy, z))
        verts.append((x - ox, y - oy, z))
        if j:
            k = (j - 1) * 2
            faces.append((k, k + 1, k + 3, k + 2))
    mesh = bpy.data.meshes.new("MESH-Moche_River")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("GEO-Moche_River", mesh)
    base.bucket("Props").objects.link(obj)
    obj.data.materials.append(mats["water"])
    obj["layer"] = "props"
    obj["lod1_exclude"] = False
    base.uv_cube(obj, 20.0)


# --------------------------------------------------------------------------
# Huacas
# --------------------------------------------------------------------------


def huaca_de_la_luna(mats):
    bounds = m1.huaca_de_la_luna(mats)
    # Sin estrado ni gradas blancas ante la fachada (no hay base documentada).
    for obj in list(bpy.data.objects):
        if "Luna_Plaza_Dais" in obj.name or "Luna_Plaza_Step" in obj.name:
            bpy.data.objects.remove(obj, do_unlink=True)
    return bounds


def rotated_strip(name, a, b, width, mat):
    (ax, ay), (bx, by) = a, b
    mx, my = (ax + bx) / 2, (ay + by) / 2
    obj = base.box(name, (math.dist(a, b), width, 0.08), (mx, my, terrain_height(mx, my) + 0.15), mat, "reference", 4.0, 0.0)
    obj.rotation_euler.z = math.atan2(by - ay, bx - ax)
    return obj


def huaca_del_sol(mats):
    xs = [p[0] for p in SOL_OUTLINE]
    ys = [p[1] for p in SOL_OUTLINE]
    m1.heightfield("GEO-Sol_Conserved", min(xs) - 10, max(xs) + 10, min(ys) - 10, max(ys) + 10, 1.7,
                   sol_height, mats["eroded"])
    # Huella original estimada (~345 x 160 m) en la capa de referencia, a ras de suelo.
    corners = [sol_world(-60, -4), sol_world(285, -4), sol_world(285, 156), sol_world(-60, 156)]
    for i, side in enumerate("SENW"):
        rotated_strip(f"GEO-Sol_Footprint_{side}", corners[i], corners[(i + 1) % 4], 0.8, mats["reference"])
    # Derrubios al pie del corte.
    for i in range(30):
        u = rng.uniform(10, SOL_LEN - 10)
        x, y = sol_world(u, sol_cut(u) + rng.uniform(16, 34))
        m1.rock_mesh(f"GEO-Sol_Debris_{i}", x, y, terrain_height(x, y), rng.uniform(1.0, 2.6), rng.uniform(0.5, 1.2), mats["eroded"], "props", 1)
    top = max(sol_height(*sol_world(u, v)) for u in range(20, 140, 6) for v in range(20, 120, 6))
    return top


# --------------------------------------------------------------------------
# Núcleo urbano
# --------------------------------------------------------------------------


def urban_dist(x, y):
    return seg_dist(x, y, *URBAN_A, *URBAN_B)


def compound(name, x, y, w, d, mats, state):
    """Recinto de adobe; state 0 conservado, 1 arrasado (solo cimientos)."""
    h = rng.uniform(1.4, 2.4) if state == 0 else rng.uniform(0.35, 0.8)
    t = rng.choice((0.7, 0.8, 0.95))
    z = terrain_height(x, y) - 0.2
    mat = mats["adobe"] if state == 0 else mats["eroded"]
    if state == 0:
        base.box(f"{name}_Floor", (w, d, 0.2), (x, y, z + 0.18), mats["eroded"], "city", 4.0, 0.0)
    door = rng.choice(("N", "S", "E", "W"))

    def openings(side, center, span):
        return [(center + rng.uniform(-span / 5, span / 5), 1.6)] if side == door else []

    base.wall_x(f"{name}_N", x - w / 2, x + w / 2, y + d / 2, z, h, t, mat, openings("N", x, w), "city")
    base.wall_x(f"{name}_S", x - w / 2, x + w / 2, y - d / 2, z, h * rng.uniform(0.7, 1.0), t, mat, openings("S", x, w), "city")
    base.wall_y(f"{name}_W", x - w / 2, y - d / 2, y + d / 2, z, h, t, mat, openings("W", y, d), "city")
    base.wall_y(f"{name}_E", x + w / 2, y - d / 2, y + d / 2, z, h * rng.uniform(0.6, 1.0), t, mat, openings("E", y, d), "city")
    if state == 1:
        return
    # Patio y crujías: divisiones según el tamaño del recinto.
    split = rng.uniform(-0.15, 0.25) * w
    base.wall_y(f"{name}_Inner", x + split, y - d / 2, y + d / 2, z, h * 0.85, 0.55, mats["adobe"], [(y + rng.uniform(-d / 4, d / 4), 1.4)], "city", True)
    rooms = 1 + int(d > 18) + int(rng.random() < 0.4)
    for r in range(rooms):
        ry = y - d / 2 + d * (r + 1) / (rooms + 1)
        base.wall_x(f"{name}_Room_{r}", x + split, x + w / 2, ry, z, h * 0.8, 0.5, mats["adobe"], [(x + split + (w / 2 - split) / 2, 1.2)], "city", True)
    if w > 22 and rng.random() < 0.6:
        base.box(f"{name}_Bench", (w * 0.3, 1.2, 0.5), (x - w / 4, y + d / 2 - 1.3, z + 0.45), mats["plaster"], "props", 2.0, 0.01, True)
    if rng.random() < 0.35:
        for i in range(rng.randint(3, 6)):
            base.cylinder(f"{name}_Jar_{i}", 0.34, 0.75, (x - w / 2 + 1.6 + i * 1.1, y - d / 2 + 1.5, z + 0.6), mats["clay"], "props", 10, True)


def urban_core(mats):
    count = 0
    lx0, lx1, ly0, ly1 = LUNA_BOX
    x = -300.0
    while x < 140:
        w = rng.uniform(14, 34)
        y = 60.0
        while y < 420:
            d = rng.uniform(12, 26)
            cx, cy = x + w / 2, y + d / 2
            ok = urban_dist(cx, cy) < URBAN_HALF - max(w, d) / 2
            ok = ok and inside(cx, cy, COMPLEX) and not (lx0 < cx < lx1 and ly0 < cy < ly1)
            su, sv = sol_local(cx, cy)
            ok = ok and not (-30 < su < SOL_LEN + 30 and -30 < sv < SOL_WID + 30)
            ok = ok and seg_dist(cx, cy, 215, 260, -60, 520) > 8 + max(w, d) / 2
            if ok and rng.random() < 0.8:
                fade = urban_dist(cx, cy) / URBAN_HALF
                state = 1 if rng.random() < 0.25 + 0.5 * fade else 0
                compound(f"GEO-Urban_Compound_{count}", cx, cy, w, d, mats, state)
                count += 1
            y += d + rng.uniform(4.0, 8.0)
        x += w + rng.uniform(4.0, 8.0)
    return count


# --------------------------------------------------------------------------
# Vegetación
# --------------------------------------------------------------------------


def vegetation(mats):
    count = 0
    tries = 0
    while count < 80 and tries < 6000:
        tries += 1
        seg = rng.randrange(len(RIVER) - 1)
        (ax, ay), (bx, by) = RIVER[seg], RIVER[seg + 1]
        t = rng.random()
        x = ax + (bx - ax) * t + rng.uniform(-110, 110)
        y = ay + (by - ay) * t + rng.uniform(-110, 110)
        if not (TERRAIN_X[0] + 40 < x < TERRAIN_X[1] - 40 and TERRAIN_Y[0] + 40 < y < TERRAIN_Y[1] - 40):
            continue
        dr = river_dist(x, y)
        if dr < 28 or dr > 100:
            continue
        base.tree(f"GEO-Moche_Tree_River_{count}", x, y, terrain_height(x, y), rng.uniform(1.0, 1.5), mats, lod1_exclude=(count % 2 == 1))
        count += 1
    # Árboles sueltos en linderos de chacras (al noroeste) y algarrobos dispersos.
    placed = 0
    tries = 0
    while placed < 60 and tries < 6000:
        tries += 1
        x, y = rng.uniform(-1500, 600), rng.uniform(0, 1900)
        nw = -(x - 200) * 0.6 + (y - 10) * 0.8
        if nw < 420 or inside(x, y, COMPLEX) or hill_base(x, y) > 3 or river_dist(x, y) < 30:
            continue
        base.tree(f"GEO-Moche_Tree_{placed}", x, y, terrain_height(x, y), rng.uniform(0.8, 1.2), mats, lod1_exclude=(placed % 2 == 1))
        placed += 1
    for i in range(80):
        cx, cy, r, _ = HILL_LOBES[i % 3]
        a = rng.uniform(0, math.tau)
        rr = rng.uniform(0.15, 0.85) * r
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        if x < 420 and y > -200:
            continue
        m1.rock_mesh(f"GEO-Moche_HillRock_{i}", x, y, terrain_height(x, y) - 0.4, rng.uniform(2.0, 6.0), rng.uniform(1.0, 3.0), mats["stone"], "props", 1)


# --------------------------------------------------------------------------
# Luces y cámaras
# --------------------------------------------------------------------------


def lights_and_cameras(scene, sol_top):
    sun_data = bpy.data.lights.new("LGT-Moche_Sun", "SUN")
    sun_data.energy = 4.2
    sun_data.angle = math.radians(4)
    sun_data.color = (1.0, 0.86, 0.70)
    sun = bpy.data.objects.new("LGT-Moche_Sun", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(44), math.radians(-8), math.radians(-140))
    fill_data = bpy.data.lights.new("LGT-Moche_Fill", "AREA")
    fill_data.energy = 1600
    fill_data.shape = "DISK"
    fill_data.size = 700
    fill_data.color = (0.60, 0.72, 0.90)
    fill = bpy.data.objects.new("LGT-Moche_Fill", fill_data)
    scene.collection.objects.link(fill)
    fill.location = (-200, 900, 400)
    fill.rotation_euler = (Vector((0, 100, 0)) - fill.location).to_track_quat("-Z", "Y").to_euler()

    sx, sy = sol_world(70, 60)
    camera_defs = {
        "Hero": ((-420, 560, 120), (150, 0, 20), 32),
        "Tour1": ((650, -260, 240), (-500, 800, 0), 30),
        "Tour2": ((sx - 230, sy + 150, 60), (sx, sy, sol_top - 14), 34),
        "Tour3": ((-110, 330, 40), (40, 190, 0), 36),
        "Tour4": ((214, 205, 30), (200, 62, 8), 40),
        "Tour5": ((168, 84, 5), (206, 48, 11), 46),
        "Tour6": ((268, 52, 50), (205, -6, 24), 40),
    }
    for name, (pos, target, lens) in camera_defs.items():
        cam_data = bpy.data.cameras.new(f"CAM-Moche_{name}")
        cam_data.lens = lens
        cam_data.clip_end = 8000
        cam = bpy.data.objects.new(f"CAM-Moche_{name}", cam_data)
        scene.collection.objects.link(cam)
        cam.location = pos
        cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = bpy.data.objects["CAM-Moche_Hero"]
    return camera_defs


def main():
    m1.terrain_height = terrain_height
    scene = base.clean_scene()
    scene.world.name = "WORLD-Moche"
    m1.scene_collections(scene)
    mats = make_materials()
    terrain(mats)
    river(mats)
    huaca_de_la_luna(mats)
    sol_top = huaca_del_sol(mats)
    compounds = urban_core(mats)
    vegetation(mats)

    people = [(190, 72, 0.05), (206, 66, 0.05), (224, 96, 0.05), (196, 4, m1.FACADE_H + 0.45)]
    for x, y in ((40, 200), (10, 214), (-100, 330), (-40, 420)):
        people.append((x, y, terrain_height(x, y) + 0.15))
    for i, (x, y, z) in enumerate(people):
        m1.human(f"GEO-Moche_Human_{i}", x, y, z, mats)

    for obj in list(bpy.data.objects):
        if "_lintel_" in obj.name:
            bpy.data.objects.remove(obj, do_unlink=True)
    for obj in list(bpy.data.objects):
        if obj.type == "MESH" and obj.get("layer") == "city" and any(k in obj.name for k in ("Plaza_N", "Plaza_W", "Plaza_E", "Patio_", "Rock_Court")):
            m1.adobe_courses(obj, mats, 200)

    camera_defs = lights_and_cameras(scene, sol_top)
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.48, 0.57, 0.66, 1.0)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90
    scene.render.filepath = PREVIEW
    if os.environ.get("MOCHE_SKIP_RENDER") != "1":
        bpy.ops.render.render(write_still=True)
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    tris = {}
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            tris[obj.get("layer", "?")] = tris.get(obj.get("layer", "?"), 0) + len(obj.data.loop_triangles)
    print("MOCHE_HIGHPOLY_OK", OUT_BLEND, "compounds", compounds, "sol_top", round(sol_top, 1), "tris", sum(tris.values()), tris)
    print("MOCHE_CAMERAS", json.dumps({k: {"position": [round(c, 2) for c in v[0]], "target": [round(c, 2) for c in v[1]], "lens": v[2]} for k, v in camera_defs.items()}))


if __name__ == "__main__":
    main()
