"""Genera el preview v0.2 de Kuélap como escena Blender.

Uso:
  blender --background --python scripts/kuelap/build_kuelap_highpoly_v0_2.py

Cambios frente a la v0.1 (scripts/kuelap/build_kuelap_highpoly.py, que se conserva
y del que se reutilizan materiales, casas, frisos y la casa réplica):
- Contorno de la muralla, muro interior del Pueblo Alto, corredores de los tres
  accesos, Torreón, Tintero (Templo Mayor), 19 casas circulares y la cumbre al
  norte tomados de OpenStreetMap (ODbL, consulta del 8 de diciembre de 2026). Son
  contornos y marcadores aproximados, no una planimetría. Origen en el centroide
  del contorno de la muralla, desplazado 29,5 m al sur para centrar la plataforma;
  x al este, y al norte, en metros.
- La plataforma deja de ser un huso simétrico: sigue el contorno OSM, con el
  ensanche oeste y la punta norte.
- Los accesos pasan a corredores que entran en perpendicular a la muralla (dos al
  este, uno al oeste), en las posiciones de OSM; la v0.1 los trazaba paralelos a
  la muralla y en otras posiciones.
- El Pueblo Alto sigue el muro interior de OSM en lugar de un corte recto.
- La cresta continúa al norte hacia la cumbre; más árboles fuera y dentro de la
  muralla.

Medidas publicadas: ver la v0.1. El desnivel del Pueblo Alto, la altura de los
muros, el ancho y la pendiente de los corredores, las casas que no vienen de OSM y
la forma del cerro siguen siendo inferidos.
"""

import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts", "aypate"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "huacas-de-moche"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "kuelap"))
import build_aypate_blockout as base  # noqa: E402
import build_moche_highpoly as moche  # noqa: E402
import build_kuelap_highpoly as k1  # noqa: E402

OUT_BLEND = os.path.join(ROOT, "blender", "kuelap", "kuelap_highpoly_v0.2.blend")
PREVIEW = os.environ.get("KUELAP_PREVIEW", "/tmp/kuelap_highpoly_v0.2.jpg")
SEED = 3313
rng = random.Random(SEED)
noise = moche.noise

P_LOW, P_HIGH = k1.P_LOW, k1.P_HIGH
WALL_T = k1.WALL_T
YS = -29.5  # desplazamiento en y: centra la plataforma


def osm(points):
    return [(x, y + YS) for x, y in points]


# --- OpenStreetMap (ODbL): metros desde el centroide del contorno de la muralla ---
OUTLINE = osm([(-35.7, -262.3), (-60.9, -234.2), (-70.2, -220.4), (-66.7, -195.1), (-49.4, -161.6), (-46.1, -121.1),
               (-48.3, -105.3), (-51.9, -79.9), (-44.0, -29.8), (-44.5, 0.4), (-53.5, 24.2), (-76.1, 61.3), (-84.3, 96.5),
               (-76.0, 103.9), (-53.4, 112.6), (-40.9, 133.1), (-26.8, 158.0), (-14.1, 185.8), (14.6, 259.5), (41.5, 303.6),
               (62.0, 320.7), (72.3, 315.9), (83.2, 255.4), (65.3, 168.4), (62.0, 150.8), (60.7, 143.6), (59.1, 135.0),
               (44.1, 52.8), (37.5, -10.9), (43.0, -63.3), (62.5, -107.6), (67.4, -122.7), (66.9, -140.5), (41.3, -173.5),
               (32.1, -221.5), (25.0, -235.6), (9.3, -243.7), (-7.0, -252.5)])
ALTO_WALL = osm([(60.5, 306.6), (62.9, 299.5), (62.9, 287.7), (55.2, 278.3), (40.9, 261.8), (32.0, 237.6), (24.3, 212.3),
                 (17.2, 181.6), (14.2, 163.9), (11.8, 155.1), (1.8, 151.5), (-4.8, 142.1), (-2.4, 102.6), (-10.7, 74.9),
                 (-14.3, 56.0), (-35.6, 52.5), (-50.5, 57.8), (-57.6, 77.2), (-56.4, 100.8), (-53.4, 112.6)])
ALTO_OUTER = osm([(-40.9, 133.1), (-26.8, 158.0), (-14.1, 185.8), (14.6, 259.5), (41.5, 303.6), (62.0, 320.7)])
TORREON = osm([(54.0, 295.4)])[0]
TINTERO = osm([(-24.2, -213.2)])[0]
PEAK = osm([(224.3, 1000.5)])[0]
OSM_HOUSES = osm([(17.5, -14.0), (-4.5, -128.9), (-59.4, -219.7), (-57.8, -207.9), (-63.6, -213.2), (-47.4, -211.1),
                  (-53.5, -224.3), (-35.2, -203.3), (-42.6, -189.9), (-43.9, -178.2), (-37.7, -183.6), (-10.8, -181.2),
                  (-11.0, -192.2), (-0.6, -208.7), (-38.6, -244.7), (-36.5, -229.0), (-15.3, -238.5), (-52.5, -195.4),
                  (-15.1, -170.7)])
OSM_HOUSE_R = 3.7
# Accesos: (puerta en la muralla, extremo interior, lado); corredores entre los muros OSM.
ACCESSES = [
    (osm([(65.0, -115.2)])[0], osm([(5.3, -104.4)])[0], 1),
    (osm([(60.6, 142.9)])[0], osm([(32.1, 154.2)])[0], 1),
    (osm([(-48.3, -105.3)])[0], osm([(-21.5, -99.7)])[0], -1),
]

WEST = OUTLINE[:21]
EAST = list(reversed(OUTLINE[21:] + OUTLINE[:1]))
Y_MIN, Y_MAX = WEST[0][1], WEST[-1][1]
HALF_LEN = max(-Y_MIN, Y_MAX)


# --------------------------------------------------------------------------
# Planta
# --------------------------------------------------------------------------


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def interp(side, y):
    if y <= side[0][1]:
        return side[0][0]
    for (x0, y0), (x1, y1) in zip(side, side[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / ((y1 - y0) or 1.0)
            return x0 + (x1 - x0) * t
    return side[-1][0]


def center_x(y):
    return (interp(WEST, y) + interp(EAST, y)) / 2


def half_width(y):
    if not (Y_MIN <= y <= Y_MAX):
        return 0.0
    return max(0.0, (interp(EAST, y) - interp(WEST, y)) / 2)


def inside(x, y, margin=0.0):
    return Y_MIN < y < Y_MAX and abs(x - center_x(y)) < half_width(y) - margin


def point_in_poly(px, py, poly):
    hit = False
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if (y0 > py) != (y1 > py) and px < (x1 - x0) * (py - y0) / (y1 - y0) + x0:
            hit = not hit
    return hit


ALTO_POLY = ALTO_WALL + ALTO_OUTER


def level_xy(x, y):
    return P_HIGH if point_in_poly(x, y, ALTO_POLY) else P_LOW


def seg_dist(px, py, a, b):
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy)), t


def poly_dist(px, py, pts):
    return min(seg_dist(px, py, a, b)[0] for a, b in zip(pts, pts[1:]))


def corridor_width(t):
    return 3.2 - 2.3 * t


def in_corridor(x, y, pad=0.0):
    for gate, inner, _ in ACCESSES:
        # El corredor empieza 6 m fuera de la muralla.
        d, t = seg_dist(x, y, gate, inner)
        if t <= 0.0:
            continue
        if d < corridor_width(t) / 2 + pad:
            return True
    return False


# --------------------------------------------------------------------------
# Terreno: cresta que sigue la plataforma y sube al norte hacia la cumbre
# --------------------------------------------------------------------------


def ridge_x(y):
    if y < Y_MIN:
        return center_x(Y_MIN + 1)
    if y <= Y_MAX:
        return center_x(y)
    t = smooth((y - Y_MAX) / (PEAK[1] - Y_MAX))
    return center_x(Y_MAX - 1) * (1 - t) + PEAK[0] * t


def crest_z(y):
    if y < -250:
        d = -250 - y
        return -3.0 - 0.18 * d - 0.0004 * d * d
    if y <= 250:
        return -3.0
    # Collado y subida a la cumbre del norte (forma esquemática).
    d = y - 250
    saddle = -3.0 - 30.0 * smooth(d / 160) + 30.0 * smooth((d - 160) / 120)
    return saddle + 110.0 * smooth((y - 420) / (PEAK[1] - 420))


def terrain_height(x, y):
    d = abs(x - ridge_x(y))
    z = crest_z(y) - (0.0022 * d * d + 0.05 * d)
    if y > Y_MAX + 60:  # lomas y quebradas en la subida a la cumbre
        z += smooth((y - Y_MAX - 60) / 200) * (14 * noise(x, y, 0.008) - 8 * abs(noise(x * 1.3, y * 0.7, 0.015)))
    z = max(z, -420.0 + 30 * noise(x, y, 0.004))
    z += 300.0 * smooth((abs(x - ridge_x(y)) - 650) / 450)
    z += 3.0 * noise(x, y, 0.02) * min(1.0, d / 40) + 1.0 * noise(x * 3, y * 3, 0.05)
    return z


def terrain(mats, size=2600.0, n=200, y_off=150.0):
    """Malla de terreno desplazada al norte para cubrir la cumbre."""
    verts, faces = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x = -size / 2 + size * i / n
            y = y_off - size / 2 + size * j / n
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
            uv.data[loop].uv = ((co.x + size / 2) / 20.0, (co.y - y_off + size / 2) / 20.0)
    obj["layer"] = "terrain"
    obj["lod1_exclude"] = False
    return obj


# --------------------------------------------------------------------------
# Muralla, plataforma, Pueblo Alto y accesos
# --------------------------------------------------------------------------


def outline(step=4.0):
    n = int((Y_MAX - Y_MIN) / step)
    ys = [Y_MIN + (Y_MAX - Y_MIN) * i / n for i in range(n + 1)]
    east = [(interp(EAST, y), y) for y in ys]
    west = [(interp(WEST, y), y) for y in reversed(ys)]
    return east + west[1:-1]


def in_gate(x, y):
    return any(math.hypot(x - g[0], y - g[1]) < 3.0 for g, _, _ in ACCESSES)


def perimeter_wall(mats):
    pts = outline()
    count = 0
    for i in range(len(pts)):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        if in_gate(mx, my) or math.hypot(x1 - x0, y1 - y0) < 0.2:
            continue
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        nx, ny = dy / ln, -dx / ln  # contorno antihorario: normal exterior
        top = max(level_xy(x0 - nx * 8, y0 - ny * 8), level_xy(x1 - nx * 8, y1 - ny * 8)) + 1.4
        zb = min(terrain_height(x0 + nx * 2, y0 + ny * 2), terrain_height(x1 + nx * 2, y1 + ny * 2)) - 1.5
        batter = (top - zb) * 0.06
        t = WALL_T
        bottom = [(x0 + nx * batter, y0 + ny * batter, zb), (x1 + nx * batter, y1 + ny * batter, zb),
                  (x1 - nx * t, y1 - ny * t, zb), (x0 - nx * t, y0 - ny * t, zb)]
        topq = [(x0, y0, top), (x1, y1, top), (x1 - nx * t, y1 - ny * t, top), (x0 - nx * t, y0 - ny * t, top)]
        k1.prism(f"GEO-Kuelap_Wall_{count:03d}", bottom, topq, mats["wall"], "city", 9.0)
        count += 1
    return count


def platform_fill(mats):
    def height(x, y):
        if inside(x, y, 1.0) and not in_corridor(x, y, 1.0):
            return level_xy(x, y) + 0.25 * noise(x * 2, y * 2, 0.1) - 0.1
        return terrain_height(x, y) - 3.0

    xs = [p[0] for p in OUTLINE]
    return moche.heightfield("GEO-Kuelap_Platform", min(xs) - 12, max(xs) + 12, Y_MIN - 4, Y_MAX + 4, 2.5, height, mats["soil"], "city", -60.0)


def wall_path(prefix, pts, z0, z1, t, mat):
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = dy / ln * t / 2, -dx / ln * t / 2
        ex, ey = dx / ln * t / 2, dy / ln * t / 2
        quad = [(x0 - ex + nx, y0 - ey + ny), (x1 + ex + nx, y1 + ey + ny), (x1 + ex - nx, y1 + ey - ny), (x0 - ex - nx, y0 - ey - ny)]
        k1.prism(f"{prefix}_{i:02d}", [(x, y, z0) for x, y in quad], [(x, y, z1) for x, y in quad], mat, "city", 6.0)


def pueblo_alto_wall(mats):
    wall_path("GEO-Kuelap_PuebloAlto_Wall", ALTO_WALL, P_LOW - 0.5, P_HIGH + 1.2, 2.6, mats["wall"])
    # Escalinata adosada al muro, desde el Pueblo Bajo (posición inferida).
    (ax, ay), (bx, by) = ALTO_WALL[11], ALTO_WALL[12]
    mx, my = (ax + bx) / 2, (ay + by) / 2
    steps = 14
    for i in range(steps):
        zt = P_LOW + (P_HIGH - P_LOW) * (i + 1) / steps
        xx = mx + 2.0 + (steps - i) * 0.9
        base.box(f"GEO-Kuelap_PuebloAlto_Stair_{i}", (0.9, 3.0, zt - P_LOW + 0.5), (xx - 0.45, my, (zt + P_LOW - 0.5) / 2), mats["wall"], "city", 2.0, 0.01)
    return mx, my


def access(mats, k, gate, inner):
    """Corredor que entra en perpendicular a la muralla, sube y se estrecha."""
    gx, gy = gate
    ix, iy = inner
    dx, dy = ix - gx, iy - gy
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    px, py = -uy, ux
    sx, sy = gx - ux * 6, gy - uy * 6
    g0 = terrain_height(sx - ux * 2, sy - uy * 2) + 0.4
    top = level_xy(ix + ux * 4, iy + uy * 4)
    n = 18
    total = ln + 6
    for i in range(n):
        s0, s1 = total * i / n, total * (i + 1) / n
        t0, t1 = max(0.0, (s0 - 6) / ln), max(0.0, (s1 - 6) / ln)
        w0, w1 = corridor_width(t0) / 2, corridor_width(t1) / 2
        a = (sx + ux * s0, sy + uy * s0)
        b = (sx + ux * s1, sy + uy * s1)
        floor = g0 + (top - g0) * min(1.0, (i + 1) / (n - 2))
        quad = [(a[0] + px * w0, a[1] + py * w0), (b[0] + px * w1, b[1] + py * w1), (b[0] - px * w1, b[1] - py * w1), (a[0] - px * w0, a[1] - py * w0)]
        k1.prism(f"GEO-Kuelap_Access{k}_Step_{i:02d}", [(x, y, g0 - 3) for x, y in quad], [(x, y, floor) for x, y in quad], mats["house"], "city", 2.0, 0.01)
        for side in (-1, 1):
            o0, o1 = w0 + 0.1, w1 + 0.1
            wq = [(a[0] + side * px * o0, a[1] + side * py * o0), (b[0] + side * px * o1, b[1] + side * py * o1),
                  (b[0] + side * px * (o1 + 3.0), b[1] + side * py * (o1 + 3.0)), (a[0] + side * px * (o0 + 3.0), a[1] + side * py * (o0 + 3.0))]
            k1.prism(f"GEO-Kuelap_Access{k}_Side{'LR'[side > 0]}_{i:02d}", [(x, y, g0 - 3) for x, y in wq],
                     [(x, y, max(floor, top) + 0.4) for x, y in wq], mats["wall"], "city", 6.0)


# --------------------------------------------------------------------------
# Casas, Tintero y Torreón
# --------------------------------------------------------------------------


def blocked(x, y, r, stair):
    if not inside(x, y, r + 6):
        return True
    if poly_dist(x, y, ALTO_WALL) < r + 3.5:
        return True
    if math.hypot(x - TINTERO[0], y - TINTERO[1]) < r + 14 or math.hypot(x - TORREON[0], y - TORREON[1]) < r + 9:
        return True
    if math.hypot(x - stair[0] - 8, y - stair[1]) < r + 9:
        return True
    for gate, inner, _ in ACCESSES:
        if seg_dist(x, y, gate, inner)[0] < r + 6:
            return True
    return False


def houses(mats, stair, replica):
    regs = (k1.REG_RHOMB, k1.REG_ZIGZAG, k1.REG_CHAIN, k1.REG_DOUBLE)
    placed = [(x, y, OSM_HOUSE_R) for x, y in OSM_HOUSES]
    placed.append((replica[0], replica[1], 4.6))
    attempts = 0
    while len(placed) < 211 and attempts < 12000:
        attempts += 1
        y = rng.uniform(Y_MIN + 25, Y_MAX - 25)
        x = center_x(y) + rng.uniform(-1, 1) * (half_width(y) - 8)
        r = rng.uniform(2.5, 4.0)
        if blocked(x, y, r, stair):
            continue
        if any(math.hypot(x - px, y - py) < r + pr + 1.6 for px, py, pr in placed):
            continue
        placed.append((x, y, r))
    placed.pop(len(OSM_HOUSES))  # la réplica se construye aparte
    frieze_count = 0
    for k, (x, y, r) in enumerate(placed):
        z0 = level_xy(x, y) - 0.2
        featured = k < 2
        h = 2.9 if featured else rng.uniform(1.3, 2.6)
        gap = rng.uniform(0.35, 0.55)
        rot = math.pi * 0.75 if featured else rng.uniform(0, math.tau)
        name = f"GEO-Kuelap_House_{k:03d}"
        obj = k1.ring(name, 0, 0, 0, r, h, 0.55, mats["house"], 24, gap, "city", False)
        obj.location = (x, y, z0)
        obj.rotation_euler = (0, 0, rot)
        if featured or (rng.random() < 0.3 and h > 1.8):
            reg = (k1.REG_RHOMB, k1.REG_ZIGZAG)[k] if featured else regs[k % 4]
            band = k1.frieze_band(f"{name}_Frieze", 0, 0, h - 0.95, h - 0.25, r + 0.04, reg, mats["frieze"], 24, gap)
            band.location = (x, y, z0)
            band.rotation_euler = (0, 0, rot)
            frieze_count += 1
        if rng.random() < 0.25:
            base.box(f"{name}_Mortar", (1.0, 0.7, 0.5), (x + r * 0.35, y, z0 + 0.25), mats["rock"], "props", 1.0, 0.01, True)
    return placed, frieze_count


def tintero(mats):
    x, y = TINTERO
    z0 = level_xy(x, y) - 0.3
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=4.6, radius2=6.8, depth=5.5, location=(x, y, z0 + 2.75))
    cone = bpy.context.object
    cone.name = "GEO-Kuelap_Tintero"
    cone.data.name = "MESH-Kuelap_Tintero"
    cone.data.materials.append(mats["wall"])
    cone["layer"] = "city"
    cone["lod1_exclude"] = False
    base.add_to(cone, base.bucket("City"))
    base.uv_cube(cone, 4.0)
    k1.ring("GEO-Kuelap_Tintero_Parapet", x, y, z0 + 5.5, 6.8, 0.7, 0.6, mats["wall"], 40, 0.02, "city")
    return x, y, z0


def torreon(mats):
    x, y = TORREON
    z0 = level_xy(x, y) - 0.3
    frustum = [(x - 3.5, y - 4.5, z0), (x + 3.5, y - 4.5, z0), (x + 3.5, y + 4.5, z0), (x - 3.5, y + 4.5, z0)]
    top = [(x - 3.1, y - 4.1, z0 + 7.0), (x + 3.1, y - 4.1, z0 + 7.0), (x + 3.1, y + 4.1, z0 + 7.0), (x - 3.1, y + 4.1, z0 + 7.0)]
    k1.prism("GEO-Kuelap_Torreon", frustum, top, mats["wall"], "city", 4.0, 0.03)
    return x, y, z0


def vegetation(mats):
    count = 0
    tries = 0
    while count < 340 and tries < 9000:
        tries += 1
        y = rng.uniform(-750, 1100)
        x = ridge_x(y) + rng.choice((-1, 1)) * rng.uniform(25, 480)
        if inside(x, y, -14):
            continue
        z = terrain_height(x, y)
        if z < -300:
            continue
        base.tree(f"GEO-Kuelap_Tree_{count:03d}", x, y, z, rng.uniform(0.9, 1.7), mats, lod1_exclude=(count % 2 == 1))
        count += 1
    k = 0
    tries = 0
    while k < 26 and tries < 3000:
        tries += 1
        y = rng.uniform(Y_MIN + 30, Y_MAX - 30)
        x = center_x(y) + rng.uniform(-1, 1) * (half_width(y) - 10)
        if inside(x, y, 9) and not in_corridor(x, y, 5) and poly_dist(x, y, ALTO_WALL) > 6 and math.hypot(x - TINTERO[0], y - TINTERO[1]) > 30 and math.hypot(x - OSM_HOUSES[0][0], y - OSM_HOUSES[0][1]) > 28:
            base.tree(f"GEO-Kuelap_Tree_In_{k:02d}", x, y, level_xy(x, y) - 0.2, rng.uniform(0.8, 1.2), mats, lod1_exclude=(k % 2 == 1))
            k += 1
    for i in range(60):
        y = rng.uniform(-500, 600)
        x = ridge_x(y) + rng.choice((-1, 1)) * rng.uniform(70, 300)
        moche.rock_mesh(f"GEO-Kuelap_Rock_{i:02d}", x, y, terrain_height(x, y) - 0.5, rng.uniform(1.5, 4.0), rng.uniform(0.8, 2.2), mats["rock"], "props", 1)


# --------------------------------------------------------------------------
# Luces y cámaras
# --------------------------------------------------------------------------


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
    fx, fy, _ = frieze_house
    (gx, gy), (ix, iy), _ = ACCESSES[0]
    th = terrain_height
    camera_defs = {
        "Hero": ((330, -330, 90), (0, -40, -8), 30),
        "Tour1": ((260, -420, 150), (10, 0, -10), 30),
        "Tour2": ((gx + 34, gy - 6, th(gx + 34, gy - 6) + 6), (gx, gy, th(gx + 3, gy) + 5), 30),
        "Tour3": ((center_x(-190) + 10, -200, P_LOW + 14), (center_x(-110), -100, P_LOW), 36),
        "Tour4": ((fx + 5.0, fy - 12.5, level_xy(fx, fy) + 2.2), (fx - 3.0, fy + 2.0, level_xy(fx, fy) + 1.6), 34),
        "Tour5": ((center_x(60) + 35, 60, P_HIGH + 26), (tower[0] - 20, tower[1] - 40, P_HIGH + 2), 34),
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
    # Las funciones reutilizadas de la v0.1 leen planta y terreno de su módulo.
    k1.center_x, k1.half_width, k1.inside = center_x, half_width, inside
    k1.terrain_height = terrain_height
    k1.level = lambda y: P_LOW
    scene = base.clean_scene()
    scene.world.name = "WORLD-Kuelap"
    k1.scene_collections(scene)
    mats = k1.make_materials()
    terrain(mats)
    platform_fill(mats)
    segments = perimeter_wall(mats)
    for k, (gate, inner, _) in enumerate(ACCESSES):
        access(mats, k, gate, inner)
    stair = pueblo_alto_wall(mats)
    replica = (center_x(-80) + 16, -80.0)
    placed, friezes = houses(mats, stair, replica)
    tint = tintero(mats)
    tower = torreon(mats)
    k1.replica_house(mats, *replica)
    vegetation(mats)
    people = ((center_x(-110) + 6, -110), (center_x(-180), -175), (tint[0] + 9, tint[1] + 2), (tower[0] - 6, tower[1] - 12), (replica[0] + 6, replica[1] - 2))
    for i, (x, y) in enumerate(people):
        moche.human(f"GEO-Kuelap_Human_{i}", x, y, level_xy(x, y) - 0.15, mats)
    camera_defs = lights_and_cameras(scene, placed[0], tint, tower)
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
    tris = {}
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            tris[obj.get("layer", "?")] = tris.get(obj.get("layer", "?"), 0) + len(obj.data.loop_triangles)
    print("KUELAP_HIGHPOLY_OK", OUT_BLEND, "segments", segments, "houses", len(placed), "friezes", friezes, "tris", sum(tris.values()), tris)
    print("KUELAP_CAMERAS", json.dumps({k: {"position": [round(c, 2) for c in v[0]], "target": [round(c, 2) for c in v[1]], "lens": v[2]} for k, v in camera_defs.items()}))


if __name__ == "__main__":
    main()
