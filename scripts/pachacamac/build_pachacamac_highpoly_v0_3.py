"""Genera el preview v0.3 de Pachacamac: relieve SRTM y planta del levantamiento de 2020.

Uso:
  blender --background --python scripts/pachacamac/build_pachacamac_highpoly_v0_3.py

Reutiliza las piezas del generador v0.2 (scripts/pachacamac/build_pachacamac_highpoly_v0_2.py):
materiales, textura del suelo, mar, río, plataformas, rampas, hornacinas y murales.
Lo que cambia:

- Terreno: SRTM GL1 de 30 m (±1,6 km) y 200 m (±4 km) en
  scripts/pachacamac/geo_pachacamac.json, con interpolación bicúbica. La cota es
  absoluta (m s. n. m.); el mar queda en z = 0. Bajo cada edificio el SRTM se
  sustituye por una explanada a la cota media de su entorno, porque en celdas de
  30 m el SRTM mezcla montículos y suelo.
- Planta: la planimetría general del Ministerio de Cultura (2020, lám. p. 105) se
  georreferenció sobre el contorno OSM del sitio (residuo mediano ~7 m). De ella se
  leen la orientación de cada edificio (los muros del santuario giran 22–30° y el
  Templo del Sol 40° respecto del norte), la huella del Templo del Sol, el montículo
  del Templo Viejo, la plaza con doble hilera de columnas, las calles Norte-Sur y
  Este-Oeste y tramos de la primera y la segunda muralla.
- Alturas: techo de cada edificio según el MDE del levantamiento (Templo del Sol
  88 m, Templo Viejo 61 m, Templo Pintado 48 m).

Las demás plantas siguen siendo tipo (inferidas), como en la v0.2.
"""

import json
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, "scripts", "pachacamac")
sys.path.insert(0, HERE)
import build_pachacamac_highpoly_v0_2 as v2  # noqa: E402

bpy = v2.bpy
base, moche, p1 = v2.base, v2.moche, v2.p1
rng, noise, smooth = v2.rng, v2.noise, v2.smooth

OUT_BLEND = os.path.join(ROOT, "blender", "pachacamac", "pachacamac_highpoly_v0.3.blend")
PREVIEW = os.environ.get("PACHA_PREVIEW", "/tmp/pachacamac_highpoly_v0.3.jpg")

with open(os.path.join(HERE, "geo_pachacamac.json"), encoding="utf-8") as fh:
    GEO = json.load(fh)

HALF = 3800.0
CY = 200.0

# Monumentos: centro (m), giro del eje local x respecto del este (°), medio ancho y medio largo.
# Centros y giros leídos del plano de 2020 georreferenciado; ver docs/remaster/pachacamac/plan-3d.md.
SOL = (10.0, -14.0, 40.0)
SOL_W, SOL_D, SOL_TOP, SOL_BASE = 166.0, 184.0, 88.0, 64.0
PINTADO = (38.0, 268.0, 23.5)
PINTADO_TOP = 48.0
VIEJO = (175.0, 195.0, 29.5)
VIEJO_L, VIEJO_W, VIEJO_TOP = 200.0, 110.0, 61.0
PLAZA = (-125.0, 316.0, -78.0)  # eje largo (y local) a 12°: la doble hilera de columnas del plano
PLAZA_W, PLAZA_D = 70.0, 230.0
ACLLA = (-432.0, 670.0, 27.0)
PCR1 = (-62.0, 607.0, 22.0)
PCR2 = (310.0, 820.0, 22.0)
SCHEMATIC = ((-260.0, 880.0), (150.0, 930.0), (440.0, 890.0), (480.0, 560.0))
ADOBITOS = (-517.0, 805.0)
MOUND_DEG = 25.0

STREET_NS = ((61.0, 455.0), (-126.0, 918.0))
STREET_EO = ((-153.5, 486.0), (384.5, 704.0))
MURALLA1_E = [(110, -29), (224, 37), (396, 224), (279, 437), (238, 462)]
MURALLA1_O = [(-44, 85), (-110, 275)]
MURALLA2_O = [(-521, 400), (-249, 539)]


# --------------------------------------------------------------------------
# SRTM
# --------------------------------------------------------------------------


def _grid(key):
    g = GEO["srtm"][key]
    n = g["n"]
    return n, float(g["half"]), float(g.get("cy", 0.0)), np.array(g["elev"], dtype=float).reshape(n, n)


FINE = _grid("fine")
COARSE = _grid("coarse")


def _cubic(p0, p1_, p2, p3, t):
    return p1_ + 0.5 * t * (p2 - p0 + t * (2 * p0 - 5 * p1_ + 4 * p2 - p3 + t * (3 * (p1_ - p2) + p3 - p0)))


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
    edge = max(abs(x), abs(y - CY))
    if edge >= FINE[1]:
        return _sample(COARSE, x, y)
    w = smooth((edge - (FINE[1] - 200.0)) / 200.0)
    return _sample(FINE, x, y) * (1.0 - w) + _sample(COARSE, x, y) * w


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


def ring_level(cx, cy, deg, hx, hy, off):
    vals = []
    for k in range(48):
        t = k / 48.0
        per = 4 * t
        side = int(per)
        f = per - side
        u, v = ((-1 + 2 * f, -1), (1, -1 + 2 * f), (1 - 2 * f, 1), (-1, 1 - 2 * f))[side]
        x, y = to_world(cx, cy, deg, u * (hx + off), v * (hy + off))
        vals.append(srtm(x, y))
    return float(np.median(vals))


# (cx, cy, deg, hx, hy, cota, borde de transición)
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
    # Valle: cauce del Lurín.
    dr = v2.river_dist(x, y)
    if dr < 20:
        z -= 1.6 * (1 - (dr / 20) ** 2)
    # Playa: el SRTM no resuelve la orilla; bajo el mar el terreno se hunde.
    dc = v2.coast_dist(x, y)
    if dc < 220:
        shore = 1.2 + 13.0 * smooth((dc - 50) / 170)
        if dc < 0:
            shore = 1.2 + dc * 0.05
        w = smooth((dc - 60) / 160)
        z = min(z, shore) * (1.0 - w) + z * w
    return z


def setup_pads():
    PADS.clear()
    levels = {}
    levels["sol"] = add_pad(SOL[0], SOL[1], SOL[2], SOL_W / 2 + 4, SOL_D / 2 + 4, SOL_BASE, 45.0)
    levels["pintado"] = add_pad(PINTADO[0], PINTADO[1], PINTADO[2], 56.0, 32.0, None, 24.0)
    levels["viejo"] = add_pad(VIEJO[0], VIEJO[1], VIEJO[2], VIEJO_L / 2 + 6, VIEJO_W / 2 + 6, None, 30.0, 45.0)
    levels["plaza"] = add_pad(PLAZA[0], PLAZA[1], PLAZA[2], PLAZA_W / 2 + 3, PLAZA_D / 2 + 3, None, 25.0)
    levels["aclla"] = add_pad(ACLLA[0], ACLLA[1], ACLLA[2], 58.0, 72.0, None, 25.0)
    levels["pcr1"] = add_pad(PCR1[0], PCR1[1], PCR1[2], 48.0, 58.0, None, 22.0)
    levels["pcr2"] = add_pad(PCR2[0], PCR2[1], PCR2[2], 48.0, 58.0, None, 22.0)
    for k, (x, y) in enumerate(SCHEMATIC):
        add_pad(x, y, MOUND_DEG, 36.0, 46.0, None, 20.0)
    add_pad(ADOBITOS[0], ADOBITOS[1], MOUND_DEG, 44.0, 34.0, None, 20.0)
    return levels


# --------------------------------------------------------------------------
# Terreno
# --------------------------------------------------------------------------


def axis(c, inner_half, cells):
    inner = np.linspace(c - inner_half, c + inner_half, cells + 1)
    outer = inner_half + (HALF - inner_half) * (np.arange(1, 13) / 12.0) ** 1.5
    return np.concatenate([c - outer[::-1], inner, c + outer])


def terrain(mats):
    """Malla general (~14 m) con hueco en el promontorio, que se rellena con celdas 4×4 más finas.

    Los vértices finos que caen en una arista compartida con la malla general toman
    la interpolación lineal de esa arista, así que no quedan rendijas entre ambas.
    """
    xs = axis(0.0, 1150.0, 160)
    ys = axis(CY, 1150.0, 160)
    nx, ny = len(xs), len(ys)
    zc = [[terrain_height(float(x), float(y)) for x in xs] for y in ys]
    hole = [[v2.hill_e((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2) < 1.05 for i in range(nx - 1)] for j in range(ny - 1)]
    verts = [(float(xs[i]), float(ys[j]), zc[j][i]) for j in range(ny) for i in range(nx)]
    faces = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            if not hole[j][i]:
                a = j * nx + i
                faces.append((a, a + 1, a + nx + 1, a + nx))
    coarse = _mesh_obj("GEO-Pachacamac_Terrain", verts, faces, mats)
    coarse["evidence"] = "SRTM GL1 30 m; explanadas bajo los edificios a la cota de su entorno"

    sub = 4

    def is_hole(i, j):
        return 0 <= i < nx - 1 and 0 <= j < ny - 1 and hole[j][i]

    fverts, findex, ffaces = [], {}, []

    def fvert(I, J):
        key = (I, J)
        if key in findex:
            return findex[key]
        ci, ti = divmod(I, sub)
        cj, tj = divmod(J, sub)
        x = xs[ci] + (xs[min(ci + 1, nx - 1)] - xs[ci]) * ti / sub
        y = ys[cj] + (ys[min(cj + 1, ny - 1)] - ys[cj]) * tj / sub
        if ti == 0 and tj == 0:
            z = zc[cj][ci]
        elif ti == 0 and not (is_hole(ci - 1, cj) and is_hole(ci, cj)):
            z = zc[cj][ci] + (zc[cj + 1][ci] - zc[cj][ci]) * tj / sub
        elif tj == 0 and not (is_hole(ci, cj - 1) and is_hole(ci, cj)):
            z = zc[cj][ci] + (zc[cj][ci + 1] - zc[cj][ci]) * ti / sub
        else:
            z = terrain_height(float(x), float(y))
        findex[key] = len(fverts)
        fverts.append((float(x), float(y), z))
        return findex[key]

    for j in range(ny - 1):
        for i in range(nx - 1):
            if not hole[j][i]:
                continue
            for b in range(sub):
                for a in range(sub):
                    I, J = i * sub + a, j * sub + b
                    ffaces.append((fvert(I, J), fvert(I + 1, J), fvert(I + 1, J + 1), fvert(I, J + 1)))
    fine = _mesh_obj("GEO-Pachacamac_Promontory", fverts, ffaces, mats)
    fine["evidence"] = "SRTM GL1 30 m; explanada del Templo del Sol a 64 m"
    return coarse, fine


def _mesh_obj(name, verts, faces, mats):
    mesh = bpy.data.meshes.new(f"MESH-{name[4:]}")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    uv = mesh.uv_layers.new(name="UVMap")
    (x0, x1), (y0, y1) = v2.TERRAIN_X, v2.TERRAIN_Y
    for poly in mesh.polygons:
        poly.use_smooth = True
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            u = min(max((co.x - x0) / (x1 - x0), 0.001), 0.999)
            v = min(max((co.y - y0) / (y1 - y0), 0.001), 0.999)
            uv.data[loop].uv = (u, v)
    obj = bpy.data.objects.new(name, mesh)
    base.bucket("Terrain").objects.link(obj)
    obj.data.materials.append(mats["ground"])
    obj["layer"] = "terrain"
    obj["lod1_exclude"] = False
    return obj


# --------------------------------------------------------------------------
# Construcción en marco local girado
# --------------------------------------------------------------------------

COURSE_KEYS = ("Aclla_Wall", "PCR1_Wall", "PCR2_Wall", "Plaza_N", "Plaza_S")


def build_rotated(fn, cx, cy, deg):
    """Construye fn en ejes alineados alrededor de (cx, cy) y luego gira el resultado.

    Mientras se construye, el terreno se consulta ya en la posición girada, así que
    zócalos, rampas y muros apoyan en el suelo real.
    """
    from mathutils import Matrix

    before = set(bpy.data.objects)
    world = v2.terrain_height

    def local_height(x, y):
        return world(*to_world(cx, cy, deg, x - cx, y - cy))

    v2.terrain_height = local_height
    p1.terrain_height = local_height
    try:
        result = fn()
    finally:
        v2.terrain_height = world
        p1.terrain_height = world
    new = [o for o in bpy.data.objects if o not in before]
    for obj in list(new):
        if "_lintel_" in obj.name:
            new.remove(obj)
            bpy.data.objects.remove(obj, do_unlink=True)
    for obj in list(new):
        if obj.type == "MESH" and obj.get("layer") == "city" and any(k in obj.name for k in COURSE_KEYS):
            moche.adobe_courses(obj, MATS, 200)
    new = [o for o in bpy.data.objects if o not in before]
    rot = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(math.radians(deg), 4, "Z") @ Matrix.Translation((-cx, -cy, 0.0))
    for obj in new:
        if obj.parent is None:
            obj.matrix_world = rot @ obj.matrix_world
    return result


def th(x, y):
    return v2.terrain_height(x, y)


def sea_skirt(mats):
    """Prolonga el mar de la v0.2 mar adentro (×4) para que llegue al horizonte."""
    c = v2.COAST
    far = [(c[-1][0] + 3000, c[-1][1] - 3000), (-6500.0, -6500.0), (c[0][0] - 3000, c[0][1] + 3000)]
    ring = far + [(x * 4.0, y * 4.0) for x, y in far[::-1]]
    verts = [(x, y, -0.02) for x, y in ring]
    faces = [(0, 5, 4, 1), (1, 4, 3, 2)]
    mesh = bpy.data.meshes.new("MESH-Pachacamac_SeaSkirt")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    for poly in mesh.polygons:
        if poly.normal.z < 0:
            poly.flip()
    mesh.update()
    obj = bpy.data.objects.new("GEO-Pachacamac_SeaSkirt", mesh)
    base.bucket("Terrain").objects.link(obj)
    obj.data.materials.append(mats["sea"])
    obj["layer"] = "terrain"
    obj["lod1_exclude"] = False
    base.uv_cube(obj, 40.0)
    return obj


# --------------------------------------------------------------------------
# Monumentos (en marco local; build_rotated los gira)
# --------------------------------------------------------------------------


def templo_del_sol(mats):
    sx, sy = SOL[0], SOL[1]
    base_z = SOL_BASE
    kw, kd = SOL_W / 150.0, SOL_D / 196.0
    levels = [(150.0 * kw, 196.0 * kd, 6.0), (128.0 * kw, 170.0 * kd, 5.0), (106.0 * kw, 142.0 * kd, 5.0), (84.0 * kw, 114.0 * kd, 4.5), (60.0 * kw, 84.0 * kd, 3.5)]
    th_ = v2.terrain_height
    w0, d0 = levels[0][0], levels[0][1]
    corners = [th_(sx + a * w0 / 2, sy + b * d0 / 2) for a in (-1, 1) for b in (-1, 1)]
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
            if i == 0 and abs(y - sy) < 10:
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
    # Escalinata este: desde el pie de la explanada hasta la cima.
    x_start, x_end, steps = sx + 150.0, tops[-1][0] + tops[-1][1] / 2 - 0.5, 48
    run = (x_start - x_end) / steps
    ground = th_(x_start, sy) - 0.3
    for i in range(steps):
        zt = ground + (top - ground) * (i + 1) / steps
        x = x_start - run * (i + 0.5)
        zb = min(th_(x, sy - 3), th_(x, sy + 3)) - 0.6
        base.box(f"GEO-Sol_Stair_East_{i}", (run, 6.0, zt - zb), (x, sy, (zt + zb) / 2), mats["sillar"], "city", 2.0, 0.01)
    for k in range(26):
        a = rng.uniform(0, math.tau)
        x = sx + math.cos(a) * (w0 / 2 + rng.uniform(3, 14))
        y = sy + math.sin(a) * (d0 / 2 + rng.uniform(3, 14))
        moche.rock_mesh(f"GEO-Sol_Debris_{k}", x, y, th_(x, y) - 0.3, rng.uniform(1.2, 2.6), rng.uniform(0.5, 1.2), mats["eroded"], "props", 1)
    return top


def templo_viejo(mats, zg):
    """Montículo de adobe de ~200 m: parte alta al oeste, plataforma este con recinto hundido."""
    cx, cy = VIEJO[0], VIEJO[1]
    x0, x1, y0, y1 = cx - VIEJO_L / 2, cx + VIEJO_L / 2, cy - VIEJO_W / 2, cy + VIEJO_W / 2
    hmax = VIEJO_TOP - zg
    sx0, sx1, sy0, sy1 = cx + 48, cx + 86, cy - 20, cy + 20
    th_ = v2.terrain_height

    def height(x, y):
        d = moche.rect_depth(x, y, x0, x1, y0, y1)
        if d < -4:
            return th_(x, y) - 3.0
        h = moche.stepped(min(hmax, max(d, 0) * 0.62), 4.0)
        h += 0.8 * noise(x * 1.4, y * 1.4, 0.1)
        h -= 2.4 * abs(noise(x * 0.6 + 40, y * 2.2, 0.09)) * min(1.0, max(d, 0) / 10)
        if x > cx + 25:  # plataforma este, más baja
            h = min(h, hmax - 9.0 + 0.3 * noise(x, y, 0.2))
        if sx0 < x < sx1 and sy0 < y < sy1:  # recinto hundido
            h = min(h, hmax - 14.0)
        if cy - 6 < y < cy + 6 and x > x1 - 46:  # rampa de acceso por el este
            h = min(h, max(0.0, (x1 + 6 - x) * 0.42))
        if d < 0:
            h = d * 1.0 - 0.8
        return h + zg - 0.6

    moche.heightfield("GEO-Viejo_Mound", x0 - 6, x1 + 6, y0 - 6, y1 + 6, 1.6, height, mats["eroded"])
    z = zg - 0.6 + hmax - 9.0
    base.box("GEO-Viejo_Bench_S", (38.0, 4.0, 1.0), ((sx0 + sx1) / 2, sy0 - 2, z + 0.5), mats["adobe"], "city", 3.0, 0.02)
    base.box("GEO-Viejo_Bench_W", (4.0, 40.0, 1.0), (sx0 - 2, cy, z + 0.5), mats["adobe"], "city", 3.0, 0.02)
    return zg - 0.6 + hmax


def templo_pintado(mats):
    cx, cy = PINTADO[0], PINTADO[1]
    x0, x1, y0, y1 = cx - 50, cx + 50, cy - 25, cy + 25
    th_ = v2.terrain_height
    zb = min(th_(x, y) for x in (x0, cx, x1) for y in (y0, y1)) - 0.4
    terraces = 10
    step = min(2.2, max(0.9, (PINTADO_TOP - 0.3 - zb) / terraces))
    for i in range(terraces):
        ax0, ax1 = x0 + i * 1.7, x1 - i * 1.7
        ay0, ay1 = y0 + i * 0.6, y1 - i * 1.7
        z = zb + i * step
        hz = step + (2.0 if i == 0 else 0)
        base.box(f"GEO-Pintado_Terrace_{i}", (ax1 - ax0, ay1 - ay0, hz), ((ax0 + ax1) / 2, (ay0 + ay1) / 2, z + step - hz / 2), mats["cream"], "city", 4.0, 0.03)
        if i < 6:
            reg = (v2.REG_FIGURES, v2.REG_FISH, v2.REG_PLANTS, v2.REG_WAVES)[i % 4]
            moche.frieze(f"GEO-Pintado_Mural_N_{i}", ax0 + 1.0, ax1 - 1.0, ay1, z + 0.12, z + step * 0.9, reg, mats["mural"], 1)
            moche.frieze(f"GEO-Pintado_Mural_W_{i}", ay0 + 1.0, ay1 - 1.0, ax0, z + 0.12, z + step * 0.9, reg, mats["mural"], -1, "y")
    top = zb + terraces * step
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
    half = terraces * step / 2
    p1.ramp_x("GEO-Pintado_Ramp_0", y0 - 1.8, x0 + 8, x0 + 40, zb, zb + half, 3.2, mats["eroded"])
    base.box("GEO-Pintado_Landing_0", (7.0, 7.0, half), (x0 + 43.5, y0 - 3.5, zb + half / 2), mats["eroded"], "city", 3.0, 0.02)
    p1.ramp_x("GEO-Pintado_Ramp_1", y0 - 5.2, x0 + 47, x0 + 80, zb + half, top, 3.2, mats["eroded"])
    base.box("GEO-Pintado_Landing_1", (7.0, 14.0, top - zb), (x0 + 83.5, y0 + 0.0, (top + zb) / 2), mats["eroded"], "city", 3.0, 0.02)
    return zb


def walls_and_streets(mats):
    v2.wall_path("GEO-Muralla1_E", MURALLA1_E, 4.0, 2.6, mats["adobe"], [(330, 150, 14)])
    v2.wall_path("GEO-Muralla1_O", MURALLA1_O, 4.0, 2.6, mats["adobe"])
    v2.wall_path("GEO-Muralla2_O", MURALLA2_O, 3.2, 2.2, mats["eroded"])
    for name, ((ax, ay), (bx, by)), half, hgt in (("NS", STREET_NS, 6.0, 2.6), ("EO", STREET_EO, 7.0, 2.2)):
        ln = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / ln, (bx - ax) / ln
        cross = _intersection()
        for side in (-1, 1):
            pts = [(ax + nx * half * side, ay + ny * half * side), (bx + nx * half * side, by + ny * half * side)]
            v2.wall_path(f"GEO-Calle_{name}_{side}", pts, hgt, 1.0, mats["adobe"], [(cross[0], cross[1], 13)])


def _intersection():
    (ax, ay), (bx, by) = STREET_NS
    (cx, cy), (dx, dy) = STREET_EO
    den = (bx - ax) * (dy - cy) - (by - ay) * (dx - cx)
    t = ((cx - ax) * (dy - cy) - (cy - ay) * (dx - cx)) / den
    return ax + t * (bx - ax), ay + t * (by - ay)


def footprints():
    return [
        (SOL[0], SOL[1], SOL[2], SOL_W / 2 + 10, SOL_D / 2 + 10),
        (PINTADO[0], PINTADO[1], PINTADO[2], 60, 36),
        (VIEJO[0], VIEJO[1], VIEJO[2], VIEJO_L / 2 + 10, VIEJO_W / 2 + 10),
    ]


def vegetation(mats):
    v2.vegetation(mats)
    for obj in list(bpy.data.objects):
        if "Pachacamac_Rock" not in obj.name:
            continue
        x, y = obj.location.x, obj.location.y
        if obj.location.length < 1e-3 and obj.type == "MESH" and obj.data.vertices:
            co = obj.data.vertices[0].co
            x, y = co.x, co.y
        for cx, cy, deg, hx, hy in footprints():
            u, v = to_local(cx, cy, deg, x, y)
            if abs(u) < hx and abs(v) < hy:
                bpy.data.objects.remove(obj, do_unlink=True)
                break


# --------------------------------------------------------------------------
# Luces, cámaras y escena
# --------------------------------------------------------------------------


def lights_and_cameras(scene, z):
    from mathutils import Vector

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
    fill.location = (300, 900, 330)
    fill.rotation_euler = (Vector((100, 300, 30)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    sol_c = (SOL[0], SOL[1])
    sol_cam = to_world(SOL[0], SOL[1], SOL[2], -205.0, -55.0)
    plaza_cam = to_world(PLAZA[0], PLAZA[1], PLAZA[2], 70.0, -150.0)
    aclla_cam = to_world(ACLLA[0], ACLLA[1], ACLLA[2], 95.0, -105.0)
    pcr_cam = to_world(PCR1[0], PCR1[1], PCR1[2], 20.0, 150.0)
    camera_defs = {
        "Hero": ((520.0, 120.0, 140.0), (0.0, 20.0, 55.0), 30),
        "Tour1": ((950.0, 560.0, 330.0), (-100.0, 150.0, 30.0), 30),
        "Tour2": ((sol_cam[0], sol_cam[1], z["sol_top"] - 2.0), (sol_c[0], sol_c[1], z["sol_top"] - 8.0), 34),
        "Tour3": ((plaza_cam[0], plaza_cam[1], z["plaza"] + 26.0), (PLAZA[0], PLAZA[1], z["plaza"] + 1.0), 34),
        "Tour4": ((-130.0, 105.0, 100.0), (105.0, 235.0, 44.0), 32),
        "Tour5": ((aclla_cam[0], aclla_cam[1], z["aclla"] + 32.0), (ACLLA[0], ACLLA[1], z["aclla"]), 34),
        "Tour6": ((pcr_cam[0], pcr_cam[1], z["pcr"] + 28.0), (PCR1[0], PCR1[1], z["pcr"] + 2.0), 34),
    }
    for name, (pos, target, lens) in camera_defs.items():
        cam_data = bpy.data.cameras.new(f"CAM-Pachacamac_{name}")
        cam_data.lens = lens
        cam_data.clip_end = 9000
        cam = bpy.data.objects.new(f"CAM-Pachacamac_{name}", cam_data)
        scene.collection.objects.link(cam)
        cam.location = pos
        cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = bpy.data.objects["CAM-Pachacamac_Hero"]
    return camera_defs


MATS = {}


def main():
    levels = setup_pads()
    print("PACHA_PADS", json.dumps({k: round(v, 1) for k, v in levels.items()}))
    v2.terrain_height = terrain_height
    p1.terrain_height = terrain_height
    v2.OUT_BLEND, v2.PREVIEW = OUT_BLEND, PREVIEW
    scene = base.clean_scene()
    scene.world.name = "WORLD-Pachacamac"
    p1.scene_collections(scene)
    mats = v2.make_materials()
    MATS.clear()
    MATS.update(mats)
    terrain(mats)
    v2.sea_and_river(mats)
    sea_skirt(mats)
    z = {}
    z["sol_top"] = build_rotated(lambda: templo_del_sol(mats), SOL[0], SOL[1], SOL[2])
    z["viejo_top"] = build_rotated(lambda: templo_viejo(mats, levels["viejo"]), VIEJO[0], VIEJO[1], VIEJO[2])
    z["pintado"] = build_rotated(lambda: templo_pintado(mats), PINTADO[0], PINTADO[1], PINTADO[2])
    v2.PLAZA = (PLAZA[0] - PLAZA_W / 2, PLAZA[0] + PLAZA_W / 2, PLAZA[1] - PLAZA_D / 2, PLAZA[1] + PLAZA_D / 2)
    z["plaza"] = build_rotated(lambda: v2.plaza_peregrinos(mats), PLAZA[0], PLAZA[1], PLAZA[2])
    v2.ACLLA = (ACLLA[0], ACLLA[1])
    z["aclla"] = build_rotated(lambda: v2.acllawasi(mats), ACLLA[0], ACLLA[1], ACLLA[2])
    z["pcr"] = build_rotated(lambda: v2.ramp_pyramid(mats, "PCR1", PCR1[0], PCR1[1]), PCR1[0], PCR1[1], PCR1[2])
    z["pcr2"] = build_rotated(lambda: v2.ramp_pyramid(mats, "PCR2", PCR2[0], PCR2[1]), PCR2[0], PCR2[1], PCR2[2])
    for k, (x, y) in enumerate(SCHEMATIC):
        build_rotated(lambda x=x, y=y, k=k: v2.eroded_mound(f"GEO-PCR_Schematic_{k}", x, y, 64.0, 84.0, 6.5, mats), x, y, MOUND_DEG)
    build_rotated(lambda: v2.eroded_mound("GEO-Adobitos_Mound", ADOBITOS[0], ADOBITOS[1], 80.0, 60.0, 6.0, mats, ramp=False), ADOBITOS[0], ADOBITOS[1], MOUND_DEG)
    walls_and_streets(mats)
    vegetation(mats)
    plaza_p = [to_world(PLAZA[0], PLAZA[1], PLAZA[2], u, v) for u, v in ((-8, -40), (-4, -52))]
    aclla_p = to_world(ACLLA[0], ACLLA[1], ACLLA[2], 5, 10)
    pcr_p = [to_world(PCR1[0], PCR1[1], PCR1[2], u, v) for u, v in ((0, 20), (-4, 12))]
    ns = [(STREET_NS[0][0] + (STREET_NS[1][0] - STREET_NS[0][0]) * t, STREET_NS[0][1] + (STREET_NS[1][1] - STREET_NS[0][1]) * t) for t in (0.3, 0.38)]
    pint_p = to_world(PINTADO[0], PINTADO[1], PINTADO[2], 30, -34)
    sol_p = to_world(SOL[0], SOL[1], SOL[2], 16, 0)
    people = [(plaza_p[0], z["plaza"]), (plaza_p[1], z["plaza"]), (aclla_p, z["aclla"]), (pcr_p[0], z["pcr"]), (pcr_p[1], z["pcr"]),
              (sol_p, z["sol_top"]), (ns[0], th(*ns[0])), (ns[1], th(*ns[1])), (pint_p, th(*pint_p))]
    for i, ((x, y), zz) in enumerate(people):
        p1.human(f"GEO-Pachacamac_Human_{i}", x, y, zz + 0.05, mats)
    camera_defs = lights_and_cameras(scene, z)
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
    print("PACHA_LEVELS", json.dumps({k: round(v, 2) for k, v in z.items()}))
    print("PACHA_CAMERAS", json.dumps({k: {"position": [round(c, 2) for c in v[0]], "target": [round(c, 2) for c in v[1]], "lens": v[2]} for k, v in camera_defs.items()}))


if __name__ == "__main__":
    main()
