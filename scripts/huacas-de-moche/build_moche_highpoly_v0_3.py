"""Genera el preview v0.3 de Huacas de Moche como escena Blender.

Uso:
  blender --background --python scripts/huacas-de-moche/build_moche_highpoly_v0_3.py

Cambios frente a la v0.2 (build_moche_highpoly_v0_2.py, del que se reutilizan
materiales, río y piezas):
- Planta del complejo según el plano general publicado por Castillo, Uceda y March
  (2015, BIFEA 44(1), fig. 1), georreferenciado por su cuadrícula UTM 17S WGS84.
  Se leen coordenadas; no se reproduce la figura. Datos en geo_moche.json.
- Huaca de la Luna girada según el plano: la fachada norte de la plataforma I mira
  a N30°E y la Plaza 1 se extiende ~170 m hacia el norte-noreste con su borde este
  oblicuo. La base de la fachada se mantiene en ~95 m (sitio oficial); el plano da
  ~75 m entre las esquinas del borde norte.
- El núcleo urbano pasa de una franja inferida hacia el Sol a los conjuntos
  excavados del plano (CA5, CA7-CA35, CA42, CA39/43) y las avenidas 1, 2 y 3.
- Relieve SRTM de 30 m con cota absoluta: Cerro Blanco y la llanura reales;
  explanadas bajo la Luna, su plaza y el Sol. La Huaca del Sol sigue el contorno
  OSM, que coincide con el plano a ≤10 m.
"""

import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, "scripts", "huacas-de-moche")
sys.path.insert(0, os.path.join(ROOT, "scripts", "aypate"))
sys.path.insert(0, HERE)
import build_aypate_blockout as base  # noqa: E402
import build_moche_highpoly as m1  # noqa: E402
import build_moche_highpoly_v0_2 as v2  # noqa: E402

OUT_BLEND = os.path.join(ROOT, "blender", "huacas-de-moche", "moche_highpoly_v0.3.blend")
PREVIEW = os.environ.get("MOCHE_PREVIEW", "/tmp/moche_highpoly_v0.3.jpg")
with open(os.path.join(HERE, "geo_moche.json"), encoding="utf-8") as fh:
    GEO = json.load(fh)
SEED = 5833
rng = random.Random(SEED)
smooth = v2.smooth
noise = m1.noise


def L(x, y):
    """Coordenadas locales del plano/OSM (m desde la Luna) a escena."""
    return (x + v2.OFFSET[0], y + v2.OFFSET[1])


# --- Huaca de la Luna (plano de 2015) ---
LUNA_M = L(-20.0, -23.5)   # punto medio del borde norte de la plataforma I
LUNA_DEG = -30.0           # fachada hacia N30°E
BUILD_C = (m1.LUNA_X, m1.FACADE_Y)
# Plaza 1 en el marco de la fachada (u a lo largo, v hacia la plaza).
PLAZA1 = [(-47.5, 0.6), (-47.5, 173.0), (8.0, 170.0), (47.5, 0.6)]

# --- Núcleo urbano (plano de 2015) ---
URBAN_DEG = -21.0
AVENUES = {
    "1": [L(-222, -125), L(-116, 146), L(-85, 225)],
    "2": [L(-196, -68), L(-93, -99)],
    "3": [L(-360, 365), L(-50, 168)],
}
# (eje, semiancho, densidad, fracción conservada)
URBAN_REGIONS = [
    ([L(-305, -30), L(-245, -5), L(-180, 25)], 38.0, 0.95, 0.75),
    ([L(-218, 42), L(-186, 72)], 22.0, 0.8, 0.6),
    ([L(-135, 150), L(-100, 245)], 40.0, 0.9, 0.7),
    ([L(-385, -118), L(-342, -188)], 38.0, 0.85, 0.55),
    ([L(-410, -35), L(-330, -95)], 32.0, 0.45, 0.2),
    ([L(-290, -95), L(-205, -150)], 28.0, 0.4, 0.15),
    ([L(-200, -120), L(-160, -200)], 24.0, 0.3, 0.1),
]
BIG_HALL = (L(-127, -39), -18.0, 58.0, 46.0)

# --- Terreno ---
CX, CY = 0.0, 300.0
INNER_X = (-900.0, 1100.0)
INNER_Y = (-500.0, 900.0)
OUTER = 4400.0


# --------------------------------------------------------------------------
# SRTM
# --------------------------------------------------------------------------


def _grid(key):
    g = GEO["srtm"][key]
    n = g["n"]
    return n, float(g["half"]), float(g["cx"]), float(g["cy"]), np.array(g["elev"], dtype=float).reshape(n, n)


FINE = _grid("fine")
COARSE = _grid("coarse")


def _cubic(p0, p1_, p2, p3, t):
    return p1_ + 0.5 * t * (p2 - p0 + t * (2 * p0 - 5 * p1_ + 4 * p2 - p3 + t * (3 * (p1_ - p2) + p3 - p0)))


def _sample(grid, x, y):
    n, half, cx, cy, elev = grid
    fx = min(max((x - cx + half) / (2.0 * half) * (n - 1), 0.0), n - 1.0001)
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
    edge = max(abs(x - CX), abs(y - CY))
    if edge >= FINE[1]:
        return _sample(COARSE, x, y)
    w = smooth((edge - (FINE[1] - 200.0)) / 200.0)
    return _sample(FINE, x, y) * (1.0 - w) + _sample(COARSE, x, y) * w


def np_srtm(px, py):
    """Muestreo bilineal vectorizado (para la textura)."""
    out = np.zeros(px.shape, np.float32)
    for grid, mask in ((COARSE, None), (FINE, (np.abs(px - CX) < FINE[1] - 30) & (np.abs(py - CY) < FINE[1] - 30))):
        n, half, cx, cy, elev = grid
        fx = np.clip((px - cx + half) / (2 * half) * (n - 1), 0, n - 1.0001)
        fy = np.clip((py - cy + half) / (2 * half) * (n - 1), 0, n - 1.0001)
        i, j = fx.astype(int), fy.astype(int)
        tx, ty = fx - i, fy - j
        v = (elev[j, i] * (1 - tx) * (1 - ty) + elev[j, i + 1] * tx * (1 - ty)
             + elev[j + 1, i] * (1 - tx) * ty + elev[j + 1, i + 1] * tx * ty)
        out = v.astype(np.float32) if mask is None else np.where(mask, v, out)
    return out


# --------------------------------------------------------------------------
# Marcos locales y explanadas
# --------------------------------------------------------------------------


def to_local(cx, cy, deg, x, y):
    a = math.radians(deg)
    dx, dy = x - cx, y - cy
    return dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)


def to_world(cx, cy, deg, u, v):
    a = math.radians(deg)
    return cx + u * math.cos(a) - v * math.sin(a), cy + u * math.sin(a) + v * math.cos(a)


def luna_world(u, v):
    return to_world(LUNA_M[0], LUNA_M[1], LUNA_DEG, u, v)


def ring_level(cx, cy, deg, hx, hy, off):
    vals = []
    for k in range(64):
        t = k / 64.0
        per = 4 * t
        side = int(per)
        f = per - side
        u, v = ((-1 + 2 * f, -1), (1, -1 + 2 * f), (1 - 2 * f, 1), (-1, 1 - 2 * f))[side]
        x, y = to_world(cx, cy, deg, u * (hx + off), v * (hy + off))
        vals.append(srtm(x, y))
    return float(np.median(vals))


PADS = []


def add_pad(cx, cy, deg, hx, hy, level=None, margin=30.0, ring=35.0):
    if level is None:
        level = ring_level(cx, cy, deg, hx, hy, ring)
    PADS.append((cx, cy, deg, hx, hy, level, margin))
    return level


def pad_weight(pad, x, y):
    cx, cy, deg, hx, hy, _, margin = pad
    if abs(x - cx) > hx + hy + margin or abs(y - cy) > hx + hy + margin:
        return 0.0
    u, v = to_local(cx, cy, deg, x, y)
    du, dv = abs(u) - hx, abs(v) - hy
    d = math.hypot(max(du, 0.0), max(dv, 0.0)) if (du > 0 or dv > 0) else 0.0
    return 1.0 - smooth(d / margin)


def terrain_height(x, y):
    z = srtm(x, y)
    for pad in PADS:
        w = pad_weight(pad, x, y)
        if w > 0.0:
            z = z * (1.0 - w) + pad[5] * w
    dr = v2.river_dist(x, y)
    if dr < 40:
        z -= 3.2 * (1 - (dr / 40) ** 2)
    return z


def sol_pad_frame():
    cx, cy = v2.sol_world(112.5, 76.0)
    return cx, cy, math.degrees(math.atan2(v2.SOL_U[1], v2.SOL_U[0]))


def setup_pads():
    PADS.clear()
    levels = {}
    # Plataforma I y Plaza 1 en un solo nivel (v de -110 a 175 en el marco de la fachada).
    lx, ly = luna_world(0.0, 32.0)
    levels["luna"] = add_pad(lx, ly, LUNA_DEG, 62.0, 143.0, None, 35.0, 40.0)
    sx, sy, sdeg = sol_pad_frame()
    levels["sol"] = add_pad(sx, sy, sdeg, 178.0, 86.0, None, 45.0, 45.0)
    return levels


def relief(x, y):
    """Altura sobre la llanura, para rocas y pintura del cerro."""
    return max(0.0, srtm(x, y) - 58.0)


def np_relief(px, py):
    r = np.clip(np_srtm(px, py) - 58.0, 0, None)
    lx, ly = luna_world(0.0, -20.0)
    near_luna = np.hypot(px - lx, py - ly) < 160
    return np.where(near_luna, 0.0, r).astype(np.float32)


# --------------------------------------------------------------------------
# Textura del terreno
# --------------------------------------------------------------------------


def np_poly_dist(px, py, pts):
    d = np.full(px.shape, 1e9, np.float32)
    for a, b in zip(pts, pts[1:]):
        d = np.minimum(d, v2.np_seg_dist(px, py, a, b))
    return d


def site_texture(size=2048):
    """Textura única pintada en coordenadas de mundo (1,8 m/px)."""
    x0, x1 = v2.TERRAIN_X
    y0, y1 = v2.TERRAIN_Y
    px, py = np.meshgrid(np.linspace(x0, x1, size, dtype=np.float32), np.linspace(y0, y1, size, dtype=np.float32))
    big = base.fbm(size, 6, SEED)
    mid = base.fbm(size, 40, SEED + 3, 3)
    fine = base.fbm(size, 160, SEED + 5, 2)
    sand_lo = np.array((0.52, 0.42, 0.30), np.float32)
    sand_hi = np.array((0.72, 0.61, 0.45), np.float32)
    h = np.clip(0.15 + 0.55 * big + 0.2 * mid + 0.15 * fine, 0, 1)[:, :, None]
    rgb = sand_lo * (1 - h) + sand_hi * h

    dr = np_poly_dist(px, py, v2.RIVER)
    urban = np.zeros(px.shape, np.float32)
    for pts, hw, _, _ in URBAN_REGIONS:
        urban = np.maximum(urban, np.clip((hw + 30 - np_poly_dist(px, py, pts)) / 30, 0, 1))
    site = np.maximum(v2.np_inside(px, py, v2.COMPLEX).astype(np.float32), urban)
    hill = np_relief(px, py)

    # Chacras de la campiña de Moche, al norte y oeste del complejo.
    nw = (-(px - 200) * 0.6 + (py - 10) * 0.8)
    farm = np.clip((nw - 380 + 120 * big) / 90, 0, 1) * np.clip((6 - hill) / 6, 0, 1) * (1 - site)
    farm *= np.clip((2600 - dr) / 300, 0, 1)
    su = (px - v2.SOL_O[0]) * v2.SOL_U[0] + (py - v2.SOL_O[1]) * v2.SOL_U[1]
    sv = (px - v2.SOL_O[0]) * v2.SOL_V[0] + (py - v2.SOL_O[1]) * v2.SOL_V[1]
    sol_d = np.maximum(np.maximum(-su, su - v2.SOL_LEN), np.maximum(-sv, sv - v2.SOL_WID))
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

    # Cascajo y adobe disgregado en el complejo y los conjuntos del núcleo urbano.
    rubble = np.clip((mid - 0.40) * 2.5, 0, 1) * site
    rgb = rgb * (1 - 0.25 * rubble[:, :, None]) + np.array((0.50, 0.37, 0.27), np.float32) * 0.25 * rubble[:, :, None]
    core = urban * 0.14
    rgb = rgb * (1 - core[:, :, None]) + np.array((0.55, 0.44, 0.32), np.float32) * core[:, :, None]

    # Avenidas 1, 2 y 3 del plano: piso apisonado.
    for pts in AVENUES.values():
        ave = np.clip((4.5 - np_poly_dist(px, py, pts)) / 2.0, 0, 1) * 0.55
        rgb = rgb * (1 - ave[:, :, None]) + np.array((0.62, 0.54, 0.42), np.float32) * ave[:, :, None]

    # Cerro Blanco (relieve SRTM): roca parda en crestas y ladera arenosa clara al oeste.
    slope_rock = np.clip((hill - 10) / 30, 0, 1) * np.clip((mid - 0.22) * 2.2, 0, 1)
    rock = np.array((0.36, 0.31, 0.27), np.float32) * (0.8 + 0.4 * fine[:, :, None])
    rgb = rgb * (1 - 0.75 * slope_rock[:, :, None]) + rock * 0.75 * slope_rock[:, :, None]
    dune_c = (v2.CERRO_BLANCO[0] - 260, v2.CERRO_BLANCO[1] + 40)
    dune = np.clip(1 - np.hypot((px - dune_c[0]) / 190, (py - dune_c[1]) / 300), 0, 1) * np.clip((hill - 10) / 30, 0, 1)
    dune = np.clip(dune * 1.6, 0, 1) * 0.55 * np.clip((60 - hill) / 30 + 0.4, 0, 1)
    rgb = rgb * (1 - dune[:, :, None]) + np.array((0.74, 0.67, 0.55), np.float32) * dune[:, :, None]
    # Borde: arenal liso, para que el terreno exterior (UV recortadas) no muestre franjas.
    edge = np.minimum(np.minimum(np.arange(size), np.arange(size)[::-1]), 10_000).astype(np.float32)
    fade = np.clip((np.minimum(edge[None, :], edge[:, None]) - 8) / 70, 0, 1)[:, :, None]
    rgb = rgb * fade + (sand_lo * 0.45 + sand_hi * 0.55) * (1 - fade)
    rgb = np.clip(rgb, 0, 1)

    diffuse = base.image("IMG-Moche_Ground_diffuse", rgb)
    rough = base.image("IMG-Moche_Ground_roughness", np.clip(0.8 + 0.15 * fine, 0, 1)[:, :, None].repeat(3, 2), True)
    hgt = big * 0.3 + mid * 0.4 + fine * 0.3
    gy, gx = np.gradient(hgt)
    nx, ny, nz = -gx * 14.0, -gy * 14.0, np.ones_like(hgt)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    normal = np.stack([(nx / length) * 0.5 + 0.5, (ny / length) * 0.5 + 0.5, (nz / length) * 0.5 + 0.5], -1)
    return diffuse, rough, base.image("IMG-Moche_Ground_normal", normal, True)


# --------------------------------------------------------------------------
# Terreno
# --------------------------------------------------------------------------


def axis(lo, hi, cell, outer_lo, outer_hi, rings=12):
    inner = np.linspace(lo, hi, int(round((hi - lo) / cell)) + 1)
    t = (np.arange(1, rings + 1) / rings) ** 1.5
    left = lo - (lo - outer_lo) * t
    right = hi + (outer_hi - hi) * t
    return np.concatenate([left[::-1], inner, right])


def terrain(mats):
    xs = axis(*INNER_X, 11.0, CX - OUTER, CX + OUTER)
    ys = axis(*INNER_Y, 11.0, CY - OUTER, CY + OUTER)
    nx = len(xs)
    verts = [(float(x), float(y), terrain_height(float(x), float(y))) for y in ys for x in xs]
    faces = []
    for j in range(len(ys) - 1):
        for i in range(nx - 1):
            a = j * nx + i
            faces.append((a, a + 1, a + nx + 1, a + nx))
    mesh = bpy.data.meshes.new("MESH-Moche_Terrain")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    uv = mesh.uv_layers.new(name="UVMap")
    (x0, x1), (y0, y1) = v2.TERRAIN_X, v2.TERRAIN_Y
    for poly in mesh.polygons:
        poly.use_smooth = True
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv = (min(max((co.x - x0) / (x1 - x0), 0.001), 0.999), min(max((co.y - y0) / (y1 - y0), 0.001), 0.999))
    obj = bpy.data.objects.new("GEO-Moche_Terrain", mesh)
    base.bucket("Terrain").objects.link(obj)
    obj.data.materials.append(mats["ground"])
    obj["layer"] = "terrain"
    obj["lod1_exclude"] = False
    obj["evidence"] = "SRTM GL1 30 m; explanadas bajo la Luna y su plaza y bajo el Sol"
    return obj


def heightfield(name, x0, x1, y0, y1, step, func, keep, mat, layer="city"):
    """Como m1.heightfield, pero con cotas absolutas y un predicado de huella."""
    nx = int(round((x1 - x0) / step))
    ny = int(round((y1 - y0) / step))
    verts, inside = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            y = y0 + (y1 - y0) * j / ny
            verts.append((x, y, func(x, y)))
            inside.append(keep(x, y))
    faces = []
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            quad = (a, a + 1, a + nx + 2, a + nx + 1)
            if any(inside[k] for k in quad):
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


# --------------------------------------------------------------------------
# Construcción en marco local
# --------------------------------------------------------------------------

MATS = {}


def build_at(fn, cx, cy, deg, target=None, dz=0.0, local_terrain=True):
    """Construye fn en ejes alineados alrededor de (cx, cy) y lo lleva a target girado deg.

    Mientras se construye, el terreno se consulta ya en la posición final.
    """
    tx, ty = target if target else (cx, cy)
    before = set(bpy.data.objects)
    world = v2.terrain_height

    def local_height(x, y):
        return world(*to_world(tx, ty, deg, x - cx, y - cy)) - dz

    if local_terrain:
        v2.terrain_height = local_height
        m1.terrain_height = local_height
    try:
        result = fn()
    finally:
        v2.terrain_height = world
        m1.terrain_height = world
    new = [o for o in bpy.data.objects if o not in before]
    for obj in list(new):
        if "_lintel_" in obj.name:
            new.remove(obj)
            bpy.data.objects.remove(obj, do_unlink=True)
    rot = Matrix.Translation((tx, ty, dz)) @ Matrix.Rotation(math.radians(deg), 4, "Z") @ Matrix.Translation((-cx, -cy, 0.0))
    for obj in new:
        if obj.parent is None:
            obj.matrix_world = rot @ obj.matrix_world
    return result


def oblique_wall(name, a, b, z0, height, thickness, mat, layer="city"):
    (ax, ay), (bx, by) = a, b
    obj = base.box(name, (math.dist(a, b), thickness, height), ((ax + bx) / 2, (ay + by) / 2, z0 + height / 2), mat, layer, 4.0, 0.025)
    obj.rotation_euler.z = math.atan2(by - ay, bx - ax)
    return obj


# --------------------------------------------------------------------------
# Huaca de la Luna
# --------------------------------------------------------------------------


def huaca_de_la_luna(mats, level):
    cx, cy = BUILD_C
    hf = m1.heightfield

    def trimmed(name, x0, x1, y0, y1, *args, **kwargs):
        # La masa posterior llega hasta el muro perimetral sur del plano (~110 m tras la fachada).
        if name == "GEO-Luna_Mound_Back":
            y0 = max(y0, cy - 112.0)
        return hf(name, x0, x1, y0, y1, *args, **kwargs)

    def build():
        m1.heightfield = trimmed
        try:
            v2.huaca_de_la_luna(mats)
        finally:
            m1.heightfield = hf
        for obj in list(bpy.data.objects):
            if obj.name.startswith("GEO-Luna_Plaza_"):
                bpy.data.objects.remove(obj, do_unlink=True)
        # Plaza 1 según el plano: losa trapezoidal y muros perimetrales.
        pts = [(cx + u, cy + v) for u, v in PLAZA1]
        verts = [(x, y, 0.1) for x, y in pts] + [(x, y, -0.8) for x, y in pts]
        faces = [(0, 3, 2, 1), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]
        floor = m1.mesh_obj("GEO-Luna_Plaza1_Floor", verts, faces, mats["sand"], "city", 0.0, 6.0)
        floor["evidence"] = "Plaza 1: contorno del plano de 2015 (borde oeste ajustado a la fachada)"
        (wx0, wy0), (wx1, wy1), (nx1, ny1), (ex0, ey0) = pts
        base.wall_y("GEO-Luna_Plaza1_W", wx0 - 0.8, wy0, wy1, 0.0, 3.0, 1.6, mats["adobe"], [(cy + 70, 5.0)], "city")
        gate = (wx1 + 0.42 * (nx1 - wx1), wy1 + 0.42 * (ny1 - wy1))
        oblique_wall("GEO-Luna_Plaza1_N_0", (wx1, wy1), (gate[0] - 3.5, gate[1] + 0.2), 0.0, 3.0, 1.6, mats["adobe"])
        oblique_wall("GEO-Luna_Plaza1_N_1", (gate[0] + 3.5, gate[1] - 0.2), (nx1, ny1), 0.0, 3.0, 1.6, mats["adobe"])
        oblique_wall("GEO-Luna_Plaza1_E", (ex0 + 0.8, ey0), (nx1 + 0.8, ny1), 0.0, 3.0, 1.6, mats["adobe"])
        for obj in list(bpy.data.objects):
            if obj.type == "MESH" and obj.get("layer") == "city" and any(k in obj.name for k in ("Plaza1_W", "Patio_", "Rock_Court")):
                m1.adobe_courses(obj, mats, 200)
        people = [(cx - 10, cy + 22, 0.1), (cx + 6, cy + 16, 0.1), (cx + 24, cy + 46, 0.1), (cx - 30, cy + 95, 0.1),
                  (cx - 4, cy - 46, m1.FACADE_H + 0.45)]
        for i, (x, y, z) in enumerate(people):
            m1.human(f"GEO-Moche_Human_Luna_{i}", x, y, z, mats)

    build_at(build, cx, cy, LUNA_DEG, LUNA_M, level, local_terrain=False)


# --------------------------------------------------------------------------
# Huaca del Sol
# --------------------------------------------------------------------------


def sol_depth(x, y):
    u, v = v2.sol_local(x, y)
    return min(u, v2.SOL_LEN - u, v + 2, v2.SOL_WID - v)


def sol_height(x, y):
    d = sol_depth(x, y)
    g = v2.terrain_height(x, y)
    if d < -4:
        return g - 3.0
    u, v = v2.sol_local(x, y)
    south = 1 - smooth(u / 160)
    hmax = 26 + 12 * south
    h = m1.stepped(min(hmax, max(d, 0) * 0.62), 5.5)
    h += 1.3 * noise(x * 1.3, y * 1.3, 0.09) + 0.5 * noise(x * 4, y * 4, 0.2)
    gully = abs(noise(u * 3.0 + 300, v * 0.4, 0.08))
    h -= 2.8 * gully * min(1.0, max(d, 0) / 12)
    cut = (v2.sol_cut(u) - v + 14) * 1.5 - 4.5 * abs(math.sin(u * 0.29 + 2 * noise(x, y, 0.05)))
    h = min(h, cut)
    if d < 0:
        h = min(h, d * 0.8)
    return h + g - 0.6


def huaca_del_sol(mats):
    xs = [p[0] for p in v2.SOL_OUTLINE]
    ys = [p[1] for p in v2.SOL_OUTLINE]
    obj = heightfield("GEO-Sol_Conserved", min(xs) - 10, max(xs) + 10, min(ys) - 10, max(ys) + 10, 1.7,
                      sol_height, lambda x, y: sol_depth(x, y) > -4, mats["eroded"])
    obj["evidence"] = "contorno conservado OSM; coincide con el plano de 2015 a ≤10 m; alturas inferidas"
    corners = [v2.sol_world(-60, -4), v2.sol_world(285, -4), v2.sol_world(285, 156), v2.sol_world(-60, 156)]
    for i, side in enumerate("SENW"):
        v2.rotated_strip(f"GEO-Sol_Footprint_{side}", corners[i], corners[(i + 1) % 4], 0.8, mats["reference"])
    for i in range(30):
        u = rng.uniform(10, v2.SOL_LEN - 10)
        x, y = v2.sol_world(u, v2.sol_cut(u) + rng.uniform(16, 34))
        m1.rock_mesh(f"GEO-Sol_Debris_{i}", x, y, terrain_height(x, y), rng.uniform(1.0, 2.6), rng.uniform(0.5, 1.2), mats["eroded"], "props", 1)
    return max(sol_height(*v2.sol_world(u, v)) for u in range(20, 140, 6) for v in range(20, 120, 6))


# --------------------------------------------------------------------------
# Núcleo urbano
# --------------------------------------------------------------------------


def poly_dist(x, y, pts):
    return min(v2.seg_dist(x, y, *a, *b) for a, b in zip(pts, pts[1:]))


def urban_core(mats):
    count = 0
    ox, oy = L(-250.0, 60.0)
    u = -300.0
    while u < 300:
        w = rng.uniform(14, 32)
        v = -320.0
        while v < 320:
            d = rng.uniform(12, 24)
            cu, cv = u + w / 2, v + d / 2
            x, y = to_world(ox, oy, URBAN_DEG, cu, cv)
            size = max(w, d) / 2
            region = next((r for r in URBAN_REGIONS if poly_dist(x, y, r[0]) < r[1] - size * 0.2), None)
            ok = region is not None and rng.random() < region[2]
            ok = ok and all(poly_dist(x, y, pts) > 6 + size for pts in AVENUES.values())
            ok = ok and math.dist((x, y), BIG_HALL[0]) > 40 + size
            if ok:
                state = 0 if rng.random() < region[3] else 1
                build_at(lambda: v2.compound(f"GEO-Urban_Compound_{count}", x, y, w, d, mats, state), x, y, URBAN_DEG)
                count += 1
            v += d + rng.uniform(3.5, 7.0)
        u += w + rng.uniform(3.5, 7.0)
    (hx, hy), deg, hw, hd = BIG_HALL
    build_at(lambda: v2.compound("GEO-Urban_Hall", hx, hy, hw, hd, mats, 0), hx, hy, deg)
    return count + 1


def avenues(mats):
    """Muros bajos y discontinuos a ambos lados de las avenidas del plano."""
    n = 0
    for key, pts in AVENUES.items():
        for a, b in zip(pts, pts[1:]):
            length = math.dist(a, b)
            dx, dy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
            for side in (-1, 1):
                ox, oy = -dy * 5.0 * side, dx * 5.0 * side
                s = rng.uniform(0, 12)
                while s < length - 8:
                    seg = rng.uniform(10, 30)
                    if rng.random() < 0.55:
                        e = min(length, s + seg)
                        p = (a[0] + dx * s + ox, a[1] + dy * s + oy)
                        q = (a[0] + dx * e + ox, a[1] + dy * e + oy)
                        h = rng.uniform(0.5, 1.3)
                        z = min(terrain_height(*p), terrain_height(*q), terrain_height((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)) - 0.4
                        oblique_wall(f"GEO-Urban_Avenue{key}_Wall_{n}", p, q, z, h + 0.4, 0.8, mats["eroded"])
                        n += 1
                    s += seg + rng.uniform(4, 14)
    return n


# --------------------------------------------------------------------------
# Vegetación y rocas
# --------------------------------------------------------------------------


def vegetation(mats):
    count = 0
    tries = 0
    while count < 80 and tries < 6000:
        tries += 1
        seg = rng.randrange(len(v2.RIVER) - 1)
        (ax, ay), (bx, by) = v2.RIVER[seg], v2.RIVER[seg + 1]
        t = rng.random()
        x = ax + (bx - ax) * t + rng.uniform(-110, 110)
        y = ay + (by - ay) * t + rng.uniform(-110, 110)
        if not (v2.TERRAIN_X[0] + 40 < x < v2.TERRAIN_X[1] - 40 and v2.TERRAIN_Y[0] + 40 < y < v2.TERRAIN_Y[1] - 40):
            continue
        dr = v2.river_dist(x, y)
        if dr < 28 or dr > 100:
            continue
        base.tree(f"GEO-Moche_Tree_River_{count}", x, y, terrain_height(x, y), rng.uniform(1.0, 1.5), mats, lod1_exclude=(count % 2 == 1))
        count += 1
    placed = 0
    tries = 0
    while placed < 60 and tries < 6000:
        tries += 1
        x, y = rng.uniform(-1500, 600), rng.uniform(0, 1900)
        nw = -(x - 200) * 0.6 + (y - 10) * 0.8
        if nw < 420 or v2.inside(x, y, v2.COMPLEX) or relief(x, y) > 3 or v2.river_dist(x, y) < 30:
            continue
        base.tree(f"GEO-Moche_Tree_{placed}", x, y, terrain_height(x, y), rng.uniform(0.8, 1.2), mats, lod1_exclude=(placed % 2 == 1))
        placed += 1
    rocks = 0
    tries = 0
    while rocks < 80 and tries < 8000:
        tries += 1
        x, y = rng.uniform(250, 1500), rng.uniform(-1100, 500)
        if relief(x, y) < 20:
            continue
        m1.rock_mesh(f"GEO-Moche_HillRock_{rocks}", x, y, terrain_height(x, y) - 0.4, rng.uniform(2.0, 6.0), rng.uniform(1.0, 3.0), mats["stone"], "props", 1)
        rocks += 1


# --------------------------------------------------------------------------
# Luces y cámaras
# --------------------------------------------------------------------------


def lights_and_cameras(scene, levels, sol_top):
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
    fill.location = (-200, 900, 500)
    fill.rotation_euler = (Vector((0, 100, 40)) - fill.location).to_track_quat("-Z", "Y").to_euler()

    zl = levels["luna"]
    sx, sy = v2.sol_world(70, 60)
    face = luna_world(0, 0)
    camera_defs = {
        "Hero": ((20, 470, 150), (330, -150, 70), 30),
        "Tour1": ((-700, 900, 260), (500, -200, 80), 30),
        "Tour2": ((sx - 230, sy + 150, sol_top - 10), (sx, sy, sol_top - 14), 34),
        "Tour3": (L(-150, 120) + (75.0,), L(-250, 10) + (38.0,), 36),
        "Tour4": (luna_world(-60, 165) + (zl + 22,), luna_world(0, 40) + (zl + 2,), 36),
        "Tour5": (luna_world(-15, 55) + (zl + 3,), face + (zl + 11,), 40),
        "Tour6": (luna_world(60, 10) + (zl + 52,), luna_world(5, -46) + (zl + 24,), 40),
    }
    for name, (pos, target, lens) in camera_defs.items():
        cam_data = bpy.data.cameras.new(f"CAM-Moche_{name}")
        cam_data.lens = lens
        cam_data.clip_end = 12000
        cam = bpy.data.objects.new(f"CAM-Moche_{name}", cam_data)
        scene.collection.objects.link(cam)
        cam.location = pos
        cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = bpy.data.objects["CAM-Moche_Hero"]
    return camera_defs


# --------------------------------------------------------------------------


def make_materials():
    mats = m1.make_materials()
    v2.soften_friezes()
    mats["ground"] = base.material("MAT-Moche_Ground", *site_texture())
    for key, color in (("plaster", (0.50, 0.42, 0.32, 1.0)), ("plaster_red", (0.40, 0.17, 0.11, 1.0)), ("reference", (0.30, 0.46, 0.52, 1.0))):
        bsdf = next(n for n in mats[key].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = color
        mats[key].diffuse_color = color
    for img in bpy.data.images:
        img.name = img.name.replace("IMG-Aypate_", "IMG-Moche_")
    return mats


def main():
    levels = setup_pads()
    v2.terrain_height = terrain_height
    m1.terrain_height = terrain_height
    scene = base.clean_scene()
    scene.world.name = "WORLD-Moche"
    m1.scene_collections(scene)
    mats = make_materials()
    MATS.update(mats)
    terrain(mats)
    v2.river(mats)
    huaca_de_la_luna(mats, levels["luna"])
    sol_top = huaca_del_sol(mats)
    compounds = urban_core(mats)
    walls = avenues(mats)
    vegetation(mats)
    for i, (x, y) in enumerate((L(-240, 2), L(-226, -6), L(-120, 180), L(-160, 80))):
        m1.human(f"GEO-Moche_Human_{i}", x, y, terrain_height(x, y) + 0.15, mats)

    camera_defs = lights_and_cameras(scene, levels, sol_top)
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
    print("MOCHE_HIGHPOLY_OK", OUT_BLEND, "compounds", compounds, "avenue_walls", walls, "sol_top", round(sol_top, 1), "tris", sum(tris.values()), tris)
    print("MOCHE_LEVELS", json.dumps({k: round(v, 1) for k, v in levels.items()}))
    print("MOCHE_CAMERAS", json.dumps({k: {"position": [round(c, 2) for c in v[0]], "target": [round(c, 2) for c in v[1]], "lens": v[2]} for k, v in camera_defs.items()}))


if __name__ == "__main__":
    main()
