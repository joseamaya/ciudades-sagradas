"""Genera el preview v0.4 de Kuélap: la v0.3 más los edificios del plano oficial.

Uso:
  blender --background --python scripts/kuelap/build_kuelap_highpoly_v0_4.py

La v0.4 parte de la v0.3 (relieve SRTM) y conserva muralla, accesos, Pueblo Alto,
Tintero y Torreón. Añade o corrige lo que el «Plano del circuito cultural de la
llaqta de Kuélap» (Ministerio de Cultura, 2026) y las fuentes de texto permiten
situar:

- El Castillo (plano, n.º 9): planta rectangular de 27 × 9 m y, delante, un altar
  de tres plataformas superpuestas de 1,80 / 1,20 / 0,70 m (Lerche 1996, vía
  peruecologico; Andina). El plano solo da la posición; la orientación sigue la
  dirección de la muralla próxima.
- La Kallanca (plano, n.º 10): recinto rectangular de la fase inca. El plano mide
  unos 20 × 7 m; la planta es esquemática.
- La Plataforma Circular (plano, n.º 1): 23 m de diámetro y 1,80 m de alto, con
  8 edificios circulares —tres de 4 m, dos medianos y uno de 8 m— y un osario
  central de 2,30 m de diámetro (Narváez 2013).
- Las cinco estructuras con frisos (plano, n.º 3–7) y la «estructura más grande»
  (n.º 8), en las posiciones leídas del plano.
- Casas de 4–12 m de diámetro (moda 7–9 m) y muros de hasta 4 m, en lugar de
  5–8 m y 1,3–2,9 m. Los frisos dejan de repartirse al azar: solo los llevan las
  cinco estructuras documentadas.
- Pueblo Alto: segundo acceso y tres sectores. La existencia está documentada
  (Andina); la posición de ambos es inferida.

Georreferenciación del plano
----------------------------
El plano no trae escala gráfica ni cuadrícula. Se ajustó una semejanza (escala,
giro y traslación) con dos anclajes ya presentes en la escena: el Templo Mayor
(plano n.º 2, centro OSM del Tintero) y el Torreón (n.º 11, centro OSM). Resultado:
0,1890 m por píxel a 300 ppp (impresión aproximada 1:2.230), con el norte del plano
hacia la derecha de la lámina. El plano es esquemático y sus huellas no están a
escala; el contorno OSM transformado se separa de la delimitación dibujada entre
~5 m y ~30 m según el tramo. Las posiciones leídas heredan esa incertidumbre
(±10–20 m); se usan para el orden y la vecindad de los edificios, no como
planimetría métrica. No se copian líneas ni se reproduce la imagen del plano.

El número de estructuras con frisos varía entre fuentes: el plano y la ficha de
MinCetur cuentan cinco; Lerche (1996) cuenta seis. Se modelan las cinco del plano.
"""

import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, "scripts", "kuelap")
sys.path.insert(0, HERE)
import build_kuelap_highpoly_v0_3 as v3  # noqa: E402

v2 = v3.v2
k1 = v2.k1
base = v2.base
bpy = v2.bpy

OUT_BLEND = os.path.join(ROOT, "blender", "kuelap", "kuelap_highpoly_v0.4.blend")
PREVIEW = os.environ.get("KUELAP_PREVIEW", "/tmp/kuelap_highpoly_v0.4.jpg")
SEED = 4409
rng = v2.rng
rng.seed(SEED)

P_LOW, P_HIGH = v2.P_LOW, v2.P_HIGH
HOUSE_TARGET = 300
level_xy = v2.level_xy

# Direcciones del plano llevadas al modelo: la lámina tiene el norte a la derecha.
# right = (cos 68,83°, sen 68,83°); up = (-sen, cos) y apunta al oeste.
U = (0.36038, 0.93380)  # eje largo de las estructuras rectangulares (NNE-SSO)
V = (-0.93380, 0.36038)  # perpendicular (ONO-ESE)

# Posiciones leídas del plano, en metros de la escena (x al este, y al norte).
# La Plataforma Circular se separa 29,25 m del Templo Mayor para dejar el hueco
# documentado de 11 m entre sus muros (23 m y 13,5 m de diámetro); el plano da la
# dirección. El Castillo y la Kallanca se centran en la huella dibujada, no en el
# marcador, que va al borde sur para no tapar el edificio.
PLATAFORMA = (-29.25, -271.51)  # n.º 1, centro del anillo
FRIEZE_STRUCTURES = [  # n.º 3–7, centros de los marcadores del plano
    (3.8, -162.2),
    (-20.8, -36.6),
    (-5.7, -18.5),
    (24.9, -43.8),
    (31.7, 67.9),
]
LARGEST = (44.7, 64.3)  # n.º 8
CASTILLO = (-7.47, 130.82)  # n.º 9, centro de la huella dibujada
KALLANCA = (7.17, 184.93)  # n.º 10, centro de la huella dibujada

BLOCKERS = [
    (PLATAFORMA[0], PLATAFORMA[1], 14.5),
    (CASTILLO[0], CASTILLO[1], 18.0),
    (CASTILLO[0] + V[0] * 8.0, CASTILLO[1] + V[1] * 8.0, 9.0),
    (KALLANCA[0], KALLANCA[1], 15.0),
    (LARGEST[0], LARGEST[1], 9.0),
] + [(x, y, 8.0) for x, y in FRIEZE_STRUCTURES]


# --------------------------------------------------------------------------
# Utilidades de planta
# --------------------------------------------------------------------------


def rect(cx, cy, length, width):
    """Esquinas de un rectángulo orientado según U (sin rotar en z)."""
    hl, hw = length / 2.0, width / 2.0
    return [
        (cx + U[0] * hl + V[0] * hw, cy + U[1] * hl + V[1] * hw),
        (cx - U[0] * hl + V[0] * hw, cy - U[1] * hl + V[1] * hw),
        (cx - U[0] * hl - V[0] * hw, cy - U[1] * hl - V[1] * hw),
        (cx + U[0] * hl - V[0] * hw, cy + U[1] * hl - V[1] * hw),
    ]


def slab(name, cx, cy, length, width, z0, z1, mat, layer="city", bevel=0.03):
    return k1.prism(
        name,
        [(x, y, z0) for x, y in rect(cx, cy, length, width)],
        [(x, y, z1) for x, y in rect(cx, cy, length, width)],
        mat,
        layer,
        4.0,
        bevel,
    )


def wall_seg(name, a, b, z0, z1, thickness, mat):
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = dy / ln * thickness / 2.0, -dx / ln * thickness / 2.0
    quad = [
        (a[0] + nx, a[1] + ny),
        (b[0] + nx, b[1] + ny),
        (b[0] - nx, b[1] - ny),
        (a[0] - nx, a[1] - ny),
    ]
    return k1.prism(name, [(x, y, z0) for x, y in quad], [(x, y, z1) for x, y in quad], mat, "city", 6.0)


def oriented(cx, cy, length, width):
    """Punto sobre el eje largo (u) y el corto (v) del rectángulo."""
    return lambda s, t: (cx + U[0] * s + V[0] * t, cy + U[1] * s + V[1] * t)


def room(name, cx, cy, length, width, z0, height, mat, doors=()):
    """Recinto rectangular de muros de piedra con vanos en los lados largos.

    doors: lista de (lado_v, desde_s, hasta_s); lado_v = +1 (oeste) o -1 (este).
    """
    t = 0.62
    pos = oriented(cx, cy, length, width)
    for side in (1, -1):
        edges = [(-length / 2, length / 2)]
        for dside, s0, s1 in doors:
            if dside == side:
                nxt = []
                for a, b in edges:
                    if s1 <= a or s0 >= b:
                        nxt.append((a, b))
                    else:
                        if a < s0:
                            nxt.append((a, s0))
                        if s1 < b:
                            nxt.append((s1, b))
                edges = nxt
        for i, (a, b) in enumerate(edges):
            wall_seg(f"{name}_Long{'WE'[side > 0]}_{i}", pos(a, side * width / 2), pos(b, side * width / 2), z0, z0 + height, t, mat)
    for side in (1, -1):
        wall_seg(f"{name}_Short{'NS'[side > 0]}", pos(side * length / 2, -width / 2), pos(side * length / 2, width / 2), z0, z0 + height, t, mat)


def terrace_under(name, cx, cy, length, width, z_bottom, z_top, mat):
    """Plataforma de apoyo para edificios sobre el borde del Pueblo Alto."""
    return slab(name, cx, cy, length, width, z_bottom, z_top, mat)


# --------------------------------------------------------------------------
# Edificios documentados
# --------------------------------------------------------------------------


def castillo(mats):
    x, y = CASTILLO
    z0 = level_xy(x, y)
    terrace_under("GEO-Kuelap_Castillo_Terrace", x, y, 30.0, 12.0, P_LOW - 1.5, z0 - 0.1, mats["wall"])
    slab("GEO-Kuelap_Castillo_Floor", x, y, 27.4, 9.4, z0 - 0.35, z0 + 0.1, mats["house"])
    room("GEO-Kuelap_Castillo", x, y, 27.0, 9.0, z0, 2.6, mats["wall"], doors=((1, -1.4, 1.4),))
    obj = bpy.data.objects.get("GEO-Kuelap_Castillo")
    if obj:
        obj["evidence"] = "documentado: 27 x 9 m (Lerche 1996; Andina); posición del plano, orientación inferida"

    # Altar de tres plataformas delante del edificio. Las alturas (1,80 / 1,20 /
    # 0,70 m) son documentadas; la planta es inferida para que quepa en la banda
    # del Pueblo Alto.
    ax, ay = x + V[0] * 8.0, y + V[1] * 8.0
    for k, (length, width, top) in enumerate(((10.0, 6.5, 0.70), (7.0, 4.5, 1.20), (4.5, 3.0, 1.80))):
        slab(
            f"GEO-Kuelap_Castillo_Altar_{k}",
            ax,
            ay,
            length,
            width,
            z0 - 0.3,
            z0 + top,
            mats["wall"],
        )
    return x, y, z0


def kallanca(mats):
    x, y = KALLANCA
    z0 = level_xy(x, y)
    terrace_under("GEO-Kuelap_Kallanca_Terrace", x, y, 22.0, 9.0, P_LOW - 1.5, z0 - 0.1, mats["wall"])
    slab("GEO-Kuelap_Kallanca_Floor", x, y, 20.4, 7.4, z0 - 0.3, z0 + 0.15, mats["house"])
    room(
        "GEO-Kuelap_Kallanca",
        x,
        y,
        20.0,
        7.0,
        z0,
        3.0,
        mats["wall"],
        doors=((1, -7.2, -5.2), (1, -1.0, 1.0), (1, 5.2, 7.2)),
    )
    obj = bpy.data.objects.get("GEO-Kuelap_Kallanca")
    if obj:
        obj["evidence"] = "documentado: recinto rectangular inca (plano n.º 10); planta esquemática de 20 x 7 m"
    return x, y, z0


def plataforma_circular(mats):
    x, y = PLATAFORMA
    top = P_LOW + 1.8
    base.cylinder(
        "GEO-Kuelap_PlataformaCircular",
        11.5,
        4.4,
        (x, y, top - 2.2),
        mats["wall"],
        "city",
        vertices=48,
    )
    base.cylinder(
        "GEO-Kuelap_PlataformaCircular_Piso",
        11.15,
        0.12,
        (x, y, top + 0.06),
        mats["house"],
        "city",
        vertices=48,
    )
    obj = bpy.data.objects.get("GEO-Kuelap_PlataformaCircular")
    if obj:
        obj["evidence"] = "documentado: 23 m de diámetro y 1,80 m de alto (Narváez 2013)"

    # Osario central: boca de 2,30 m de diámetro, hoy sin bóveda.
    k1.ring("GEO-Kuelap_PlataformaCircular_Osario", x, y, top, 1.15, 0.55, 0.25, mats["wall"], 24, 0.0, "city")
    fondo = base.cylinder("GEO-Kuelap_PlataformaCircular_Osario_Fondo", 0.95, 0.10, (x, y, top + 0.18), mats["rock"], "props", vertices=24)
    fondo["evidence"] = "inferido: boca del osario"

    # Ocho casas sobre la plataforma: tres de 4 m de diámetro, dos medianas, la
    # principal de 8 m y dos más. La casa de 8 m (r = 4,0) va al norte, delante
    # del osario; las otras siete se reparten por el borde sin solaparse.
    layout = [
        (math.radians(90), 6.4, 4.0),
        (math.radians(0), 7.4, 2.0),
        (math.radians(35), 7.4, 2.0),
        (math.radians(180), 7.4, 2.2),
        (math.radians(215), 7.4, 2.2),
        (math.radians(250), 7.4, 2.0),
        (math.radians(285), 7.4, 2.0),
        (math.radians(320), 7.4, 2.0),
    ]
    for k, (ang, dist, r) in enumerate(layout):
        hx = x + math.cos(ang) * dist
        hy = y + math.sin(ang) * dist
        h = 2.9 if r > 2.5 else 2.4
        k1.ring(f"GEO-Kuelap_PlataformaCircular_House_{k}", hx, hy, top, r, h, 0.5, mats["house"], 24, 0.45, "city")
    return x, y, top


def frieze_structures(mats):
    regs = (k1.REG_RHOMB, k1.REG_ZIGZAG, k1.REG_CHAIN, k1.REG_DOUBLE, k1.REG_RHOMB)
    for k, (x, y) in enumerate(FRIEZE_STRUCTURES):
        z0 = level_xy(x, y)
        r = 4.5
        base.cylinder(f"GEO-Kuelap_Frieze{k}_Base", r + 0.6, 1.4, (x, y, z0 + 0.4), mats["wall"], "city", vertices=32)
        obj = k1.ring(f"GEO-Kuelap_Frieze{k}", x, y, z0 + 1.1, r, 3.0, 0.6, mats["house"], 28, 0.5, "city")
        obj["evidence"] = "documentado: estructura con frisos (plano n.º %d); diámetro inferido" % (k + 3)
        band = k1.frieze_band(f"GEO-Kuelap_Frieze{k}_Band", x, y, z0 + 2.6, z0 + 3.6, r + 0.05, regs[k], mats["frieze"], 28, 0.5)
        band["evidence"] = "motivos documentados; dibujo propio"

    x, y = LARGEST
    z0 = level_xy(x, y)
    obj = k1.ring("GEO-Kuelap_Largest", x, y, z0 + 0.6, 5.5, 3.4, 0.65, mats["house"], 32, 0.5, "city")
    obj["evidence"] = "documentado: «estructura más grande» (plano n.º 8); diámetro inferido"
    base.cylinder("GEO-Kuelap_Largest_Base", 6.1, 1.0, (x, y, z0 + 0.2), mats["wall"], "city", vertices=32)
    return FRIEZE_STRUCTURES


# --------------------------------------------------------------------------
# Pueblo Alto: segundo acceso y sectores
# --------------------------------------------------------------------------


def alto_second_access(mats):
    """Acceso al sector norte y central. Existencia documentada; posición inferida."""
    (ax, ay), (bx, by) = v2.ALTO_WALL[3], v2.ALTO_WALL[4]
    mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
    steps = 14
    for i in range(steps):
        zt = P_LOW + (P_HIGH - P_LOW) * (i + 1) / steps
        xx = mx + 2.0 + (steps - i) * 0.9
        base.box(
            f"GEO-Kuelap_PuebloAlto_StairN_{i}",
            (0.9, 3.0, zt - P_LOW + 0.5),
            (xx - 0.45, my, (zt + P_LOW - 0.5) / 2),
            mats["wall"],
            "city",
            2.0,
            0.01,
        )


def poly_span(poly, y):
    """Intersecciones de la recta horizontal y con el polígono; devuelve (xmin, xmax)."""
    xs = []
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y):
            xs.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
    return (min(xs), max(xs)) if len(xs) >= 2 else None


def alto_sectors(mats):
    """Dos divisiones bajas entre los tres sectores del Pueblo Alto (posición inferida).

    Dejan un vano central para no cerrar el paso entre sectores.
    """
    for k, y in enumerate((160.0, 250.0)):
        span = poly_span(v2.ALTO_POLY, y)
        if not span:
            continue
        xw, xe = span[0] + 1.5, span[1] - 1.5
        xm = (xw + xe) / 2.0
        for side, (a, b) in enumerate(((xw, max(xw, xm - 2.5)), (min(xe, xm + 2.5), xe))):
            if b - a < 1.0:
                continue
            wall_seg(f"GEO-Kuelap_AltoSector_{k}{'ab'[side]}", (a, y), (b, y), P_HIGH - 0.2, P_HIGH + 0.45, 0.5, mats["wall"])


# --------------------------------------------------------------------------
# Casas
# --------------------------------------------------------------------------


def blocked(x, y, r, stair):
    if not v2.inside(x, y, r + 6):
        return True
    if v2.poly_dist(x, y, v2.ALTO_WALL) < r + 3.5:
        return True
    if math.hypot(x - v2.TINTERO[0], y - v2.TINTERO[1]) < r + 14:
        return True
    if math.hypot(x - v2.TORREON[0], y - v2.TORREON[1]) < r + 9:
        return True
    if math.hypot(x - stair[0] - 8, y - stair[1]) < r + 9:
        return True
    for px, py, pr in BLOCKERS:
        if math.hypot(x - px, y - py) < r + pr:
            return True
    for gate, inner, _ in v2.ACCESSES:
        if v2.seg_dist(x, y, gate, inner)[0] < r + 6:
            return True
    return False


def houses(mats, stair, replica):
    placed = [(x, y, v2.OSM_HOUSE_R) for x, y in v2.OSM_HOUSES]
    placed.append((replica[0], replica[1], 4.6))
    attempts = 0
    while len(placed) < HOUSE_TARGET + 1 and attempts < 120000:
        attempts += 1
        y = rng.uniform(v2.Y_MIN + 20, v2.Y_MAX - 20)
        x = v2.center_x(y) + rng.uniform(-1, 1) * (v2.half_width(y) - 6)
        # Diámetros documentados de 7 a 12 m (media 7 m): radios 3,5–6,0 con moda 3,7.
        r = rng.triangular(3.5, 6.0, 3.7)
        if blocked(x, y, r, stair):
            continue
        if any(math.hypot(x - px, y - py) < r + pr + 0.6 for px, py, pr in placed):
            continue
        placed.append((x, y, r))
    placed.pop(len(v2.OSM_HOUSES))  # la réplica se construye aparte
    for k, (x, y, r) in enumerate(placed):
        z0 = level_xy(x, y) - 0.2
        h = rng.uniform(1.8, min(3.9, 0.75 * r + 0.9))
        gap = rng.uniform(0.35, 0.55)
        rot = rng.uniform(0, math.tau)
        name = f"GEO-Kuelap_House_{k:03d}"
        obj = k1.ring(name, 0, 0, 0, r, h, 0.55, mats["house"], 24, gap, "city", False)
        obj.location = (x, y, z0)
        obj.rotation_euler = (0, 0, rot)
        if rng.random() < 0.18:
            base.box(f"{name}_Mortar", (1.0, 0.7, 0.5), (x + r * 0.35, y, z0 + 0.25), mats["rock"], "props", 1.0, 0.01, True)
    return placed, 0


# --------------------------------------------------------------------------
# Cámaras
# --------------------------------------------------------------------------


def lights_and_cameras(scene, tower, tint):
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
    fill.rotation_euler = (v2.Vector((0, 0, 0)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    th = v2.terrain_height
    (gx, gy), (ix, iy), _ = v2.ACCESSES[0]
    z_plat = P_LOW + 1.8
    camera_defs = {
        "Hero": ((330, -330, 95), (0, -10, -6), 30),
        "Tour1": ((260, -420, 150), (10, 0, -10), 30),
        "Tour2": ((gx + 34, gy - 6, th(gx + 34, gy - 6) + 6), (gx, gy, th(gx + 3, gy) + 5), 30),
        "Tour3": ((v2.center_x(-190) + 10, -200, P_LOW + 14), (v2.center_x(-110), -100, P_LOW), 36),
        "Tour4": (
            (FRIEZE_STRUCTURES[4][0] - 18.0, FRIEZE_STRUCTURES[4][1] - 18.0, P_HIGH + 12.0),
            (FRIEZE_STRUCTURES[4][0], FRIEZE_STRUCTURES[4][1], P_HIGH + 2.6),
            28,
        ),
        "Tour5": ((-5.0, 60.0, P_HIGH + 25.0), (8.0, 200.0, P_HIGH), 30),
        "Tour6": ((-2.0, -302.0, z_plat + 14.0), (PLATAFORMA[0] + 3.0, PLATAFORMA[1] + 22.0, z_plat + 2.0), 32),
    }
    for name, (pos, target, lens) in camera_defs.items():
        cam_data = bpy.data.cameras.new(f"CAM-Kuelap_{name}")
        cam_data.lens = lens
        cam_data.clip_end = 6000
        cam = bpy.data.objects.new(f"CAM-Kuelap_{name}", cam_data)
        scene.collection.objects.link(cam)
        cam.location = pos
        cam.rotation_euler = (v2.Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = bpy.data.objects["CAM-Kuelap_Hero"]
    return camera_defs


# --------------------------------------------------------------------------
# Escena
# --------------------------------------------------------------------------


def main():
    v2.OUT_BLEND = OUT_BLEND
    v2.PREVIEW = PREVIEW
    k1.center_x, k1.half_width, k1.inside = v2.center_x, v2.half_width, v2.inside
    k1.terrain_height = v2.terrain_height
    k1.level = lambda y: P_LOW

    scene = base.clean_scene()
    scene.world.name = "WORLD-Kuelap"
    k1.scene_collections(scene)
    mats = k1.make_materials()
    v2.terrain(mats)
    v2.platform_fill(mats)
    segments = v2.perimeter_wall(mats)
    for k, (gate, inner, _) in enumerate(v2.ACCESSES):
        v2.access(mats, k, gate, inner)
    stair = v2.pueblo_alto_wall(mats)
    replica = (v2.center_x(-80) + 16, -80.0)
    placed, friezes = houses(mats, stair, replica)
    tint = v2.tintero(mats)
    tower = v2.torreon(mats)
    castillo(mats)
    kallanca(mats)
    plataforma_circular(mats)
    frieze_structures(mats)
    alto_second_access(mats)
    alto_sectors(mats)
    k1.replica_house(mats, *replica)
    v2.vegetation(mats)
    people = (
        (v2.center_x(-110) + 6, -110),
        (v2.center_x(-180), -175),
        (tint[0] + 9, tint[1] + 2),
        (tower[0] - 6, tower[1] - 12),
        (replica[0] + 6, replica[1] - 2),
    )
    for i, (x, y) in enumerate(people):
        v2.moche.human(f"GEO-Kuelap_Human_{i}", x, y, v2.level_xy(x, y) - 0.15, mats)
    camera_defs = lights_and_cameras(scene, tower, tint)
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
    print("KUELAP_HIGHPOLY_OK", OUT_BLEND, "segments", segments, "houses", len(placed), "tris", sum(tris.values()), tris)
    print(
        "KUELAP_CAMERAS",
        json.dumps(
            {
                k: {"position": [round(c, 2) for c in v[0]], "target": [round(c, 2) for c in v[1]], "lens": v[2]}
                for k, v in camera_defs.items()
            }
        ),
    )


if __name__ == "__main__":
    main()
