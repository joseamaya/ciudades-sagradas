"""Genera el preview v0.3 de Chan Chan (Nik An y su entorno) como escena Blender.

Uso:
  blender --background --python scripts/chan-chan/build_chanchan_highpoly_v0_3.py

Parte de la v0.2 (build_chanchan_highpoly_v0_2.py), que se importa y se
modifica, y añade datos de OpenStreetMap (osm_chanchan.py, ODbL):
- Doble muralla de Nik An sobre su contorno real: ~206 m de ancho al norte,
  ~436 m de largo y el anexo sureste. La v0.2 era un rectángulo de 200 x 296 m.
- El huachaque en su forma y posición mapeadas, y los muros interiores del
  sector sur y del anexo este. Recintos menores y plataforma funeraria del sur
  inferidos.
- Suelo de Nik An a nivel 0: en la v0.2 el terreno quedaba 1,2-1,7 m por debajo
  de salas y plazas, que flotaban.
- Nueve ciudadelas vecinas (contornos), muros mapeados dentro de la zona
  arqueológica y cuatro huacas como volúmenes erosionados. Alturas inferidas.
- Costa en su posición real (~1,7 km al sur-suroeste), no a 560 m.

La escena conserva el marco de la v0.2: +Y sigue el eje de Nik An, girado
14,5° al este del norte geográfico.
"""

import json
import math
import os
import random
import re
import sys

import bpy
import bmesh
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts", "chan-chan"))
os.environ["CHANCHAN_SKIP_RENDER"] = "1"
import build_chanchan_highpoly_v0_2 as v2  # noqa: E402
import osm_chanchan as osm  # noqa: E402

base = v2.base
moche = v2.moche
OUT_BLEND = os.path.join(ROOT, "blender", "chan-chan", "chanchan_highpoly_v0.3.blend")
PREVIEW = os.environ.get("CHANCHAN_V3_PREVIEW", "/tmp/chanchan_highpoly_v0.3.jpg")
SEED = 4317
rng = random.Random(SEED)

TERRAIN_CENTER = (20.0, -60.0)
TERRAIN_HALF = 2000.0
TERRAIN_N = 160
SEA_Z = -3.6
FLOOR_Z = 0.0
ALTARCILLO = (46.0, 36.0, 12.0, 10.0)  # cx, cy, semiancho, semifondo (v0.2)
BURIAL = (92.0, -192.0)  # dentro del recinto 1304015717 de OSM (posición inferida)
SOUTH_ZONES = ((-115, -45, -270, -135), (-26, 36, -265, -140), (100, 160, -125, -10))


# --- Geometría 2D ------------------------------------------------------------

def poly_area(poly):
    return sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly))) / 2.0


def inside(poly, x, y):
    c = False
    for i in range(len(poly)):
        x1, y1 = poly[i - 1]
        x2, y2 = poly[i]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def seg_dist(x, y, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    ll = dx * dx + dy * dy
    t = 0.0 if ll == 0 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / ll))
    return math.hypot(x - ax - t * dx, y - ay - t * dy)


def poly_sdist(poly, x, y):
    """Distancia con signo al contorno cerrado (negativa dentro)."""
    d = min(seg_dist(x, y, poly[i - 1], poly[i]) for i in range(len(poly)))
    return -d if inside(poly, x, y) else d


def offset_inward(poly, d):
    """Desplaza un polígono simple hacia dentro (intersección de aristas paralelas)."""
    sign = -1.0 if poly_area(poly) < 0 else 1.0  # horario: el interior queda a la derecha
    lines = []
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        ln = math.hypot(x1 - x0, y1 - y0)
        nx, ny = (-(y1 - y0) / ln * sign, (x1 - x0) / ln * sign)
        lines.append(((x0 + nx * d, y0 + ny * d), (x1 - x0, y1 - y0)))
    out = []
    for i in range(n):
        (p, r), (q, s) = lines[i - 1], lines[i]
        cross = r[0] * s[1] - r[1] * s[0]
        t = ((q[0] - p[0]) * s[1] - (q[1] - p[1]) * s[0]) / cross
        out.append((p[0] + r[0] * t, p[1] + r[1] * t))
    return out


def coast_sdist(x, y):
    """Distancia con signo a la costa de OSM (positiva hacia el mar, al sur)."""
    best, sgn = 1e9, 1.0
    pts = osm.COAST
    for i in range(1, len(pts)):
        a, b = pts[i - 1], pts[i]
        d = seg_dist(x, y, a, b)
        if d < best:
            cross = (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])
            best, sgn = d, (-1.0 if cross > 0 else 1.0)
    return best * sgn


NIKAN_INNER = offset_inward(osm.NIKAN_OUTER, 8.0)
NIKAN_SLAB = offset_inward(osm.NIKAN_OUTER, 2.0)


# --- Terreno ----------------------------------------------------------------

def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def terrain_height(x, y):
    z = -1.2
    z += 0.55 * math.sin(x * 0.018) * math.cos(y * 0.015)
    z += 0.25 * math.sin((x + y) * 0.035)
    d = math.hypot(x, y)
    if d > 260:
        z += 0.9 * math.sin(x * 0.011 + 1.3) * math.cos(y * 0.009) * smooth((d - 260) / 200)
    if d > 900:  # dunas bajas y lomas lejanas hacia el interior (esquemático)
        z += 2.2 * moche.noise(x + 400, y, 0.0022) * smooth((d - 900) / 600)
    s = coast_sdist(x, y)
    z -= 5.5 * smooth((s + 60) / 140)
    dn = poly_sdist(osm.NIKAN_OUTER, x, y)
    if dn < 0:
        return -1.6 + 0.05 * moche.noise(x, y, 0.05)
    return z + (-0.35 - z) * smooth(1.0 - dn / 50.0)


def grid_coord(u):
    a = 0.28
    return TERRAIN_HALF * (a * u + (1 - a) * u ** 3)


def terrain(mats):
    n = TERRAIN_N
    verts, faces = [], []
    for j in range(n + 1):
        y = TERRAIN_CENTER[1] + grid_coord(-1 + 2 * j / n)
        for i in range(n + 1):
            x = TERRAIN_CENTER[0] + grid_coord(-1 + 2 * i / n)
            verts.append((x, y, terrain_height(x, y)))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            faces.append((a, a + 1, a + n + 2, a + n + 1))
    mesh = bpy.data.meshes.new("MESH-ChanChan_Terrain")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("GEO-ChanChan_Terrain", mesh)
    base.bucket("Terrain").objects.link(obj)
    obj.data.materials.append(mats["sand"])
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv = (co.x / 22.0, co.y / 22.0)
        poly.use_smooth = True
    obj["layer"] = "terrain"
    return obj


# --- Muros ------------------------------------------------------------------

def resample(points, step, closed):
    pts = list(points) + ([points[0]] if closed else [])
    out = [pts[0]]
    for i in range(1, len(pts)):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
        n = max(1, int(math.ceil(math.hypot(x1 - x0, y1 - y0) / step)))
        for k in range(1, n + 1):
            out.append((x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n))
    return out


def wall_strip(verts, faces, points, closed, height, bt, tt, talus, step, seed, zfix=None, crest=True):
    """Muro de adobe erosionado que sigue una polilínea; acumula en verts/faces."""
    pts = resample(points, step, closed)
    if len(pts) < 2:
        return
    start = len(verts)
    for i, (px, py) in enumerate(pts):
        if closed:
            a, b = pts[i - 1] if i > 0 else pts[-2], pts[i + 1] if i < len(pts) - 1 else pts[1]
        else:
            a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / ln, tx / ln
        zb = terrain_height(px, py) if zfix is None else zfix
        e = moche.noise(px * 1.3 + seed, py * 1.3, 0.04)
        top = zb + height * (0.72 + 0.22 * e)
        if crest:
            prof = [(-(bt / 2 + talus), zb - 0.4), (-bt / 2, zb + 0.9 + 0.5 * e), (-tt / 2, top),
                    (tt / 2, top - 0.2 * e), (bt / 2, zb + 0.9 - 0.4 * e), (bt / 2 + talus, zb - 0.4)]
        else:
            prof = [(-(bt / 2 + talus), zb - 0.4), (-tt / 2, top), (tt / 2, top - 0.15 * e), (bt / 2 + talus, zb - 0.4)]
        for o, z in prof:
            verts.append((px + nx * o, py + ny * o, z))
    m = len(prof)
    count = len(pts)
    for i in range(count - 1):
        for k in range(m - 1):
            a = start + i * m + k
            faces.append((a, a + 1, a + m + 1, a + m))
    if not closed:
        faces.append(tuple(start + k for k in range(m - 1, -1, -1)))
        faces.append(tuple(start + (count - 1) * m + k for k in range(m)))


def build_mesh(name, verts, faces, mat, layer="city", lod1_exclude=False, uv=4.0):
    obj = moche.mesh_obj(name, verts, faces, mat, layer, 0.0, uv)
    obj["lod1_exclude"] = lod1_exclude
    for poly in obj.data.polygons:
        poly.use_smooth = False
    return obj


def nikan_walls(mats):
    for tag, poly, h, bt, tt in (("Outer", osm.NIKAN_OUTER, 11.5, 5.0, 1.3), ("Inner", NIKAN_INNER, 9.0, 4.2, 1.2)):
        n = len(poly)
        for i in range(n):
            (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
            ln = math.hypot(x1 - x0, y1 - y0)
            ux, uy = (x1 - x0) / ln, (y1 - y0) / ln
            p0 = (x0 - ux * bt / 2, y0 - uy * bt / 2)
            p1 = (x1 + ux * bt / 2, y1 + uy * bt / 2)
            gaps = []
            if i == 0:  # vano único en la muralla norte, en x = 0 como en la v0.2
                gaps = [((0.0 - p0[0]) / ux, 4.0)]
            v2.eroded_wall(f"GEO-ChanChan_Muralla_{tag}_{i}", p0, p1, h, bt, tt, -1.3, mats["adobe"], gaps, seed=i + 1)
    verts, faces = [], []
    for k, pts in enumerate(osm.NIKAN_WALLS.values()):
        wall_strip(verts, faces, pts, False, 3.6, 2.2, 0.8, 0.8, 2.5, k * 7.0, zfix=-0.3)
    build_mesh("GEO-ChanChan_NikAn_InnerWalls_OSM", verts, faces, mats["adobe"])


def neighbours(mats):
    """Ciudadelas, muros y huacas de OSM fuera de Nik An (alturas inferidas)."""
    for k, (name, pts) in enumerate(osm.CIUDADELAS.items()):
        slug = re.sub(r"[^A-Za-z]+", "", name.split(" - ")[0])
        verts, faces = [], []
        wall_strip(verts, faces, pts[:-1] if pts[0] == pts[-1] else pts, True, 7.5, 6.0, 1.3, 3.0, 6.0, k * 11.0)
        build_mesh(f"GEO-ChanChan_Ciudadela_{slug}", verts, faces, mats["adobe_dark"])
    near_v, near_f, far_v, far_f = [], [], [], []
    for k, pts in enumerate(osm.WALLS.values()):
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        closed = len(pts) > 3 and pts[0] == pts[-1]
        body = pts[:-1] if closed else pts
        if math.hypot(cx - 20, cy + 60) < 700:
            wall_strip(near_v, near_f, body, closed, 3.4, 2.6, 0.8, 1.4, 6.0, k * 3.0, crest=False)
        else:
            wall_strip(far_v, far_f, body, closed, 3.0, 2.6, 0.8, 1.6, 10.0, k * 3.0, crest=False)
    build_mesh("GEO-ChanChan_OSM_Walls_Near", near_v, near_f, mats["adobe_dark"])
    build_mesh("GEO-ChanChan_OSM_Walls_Far", far_v, far_f, mats["adobe_dark"], lod1_exclude=True)
    heights = {"Huaca Toledo": 9.0, "Huaca Las Conchas": 5.0, "Huaca El Higo": 6.0}
    for k, (name, pts) in enumerate(osm.HUACAS):
        poly = pts[:-1] if pts[0] == pts[-1] else pts
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        hmax = heights.get(name, 5.0)

        def height(x, y, poly=poly, hmax=hmax, k=k):
            d = poly_sdist(poly, x, y)
            tz = terrain_height(x, y)
            if d > 0:
                return tz - 0.5
            return tz - 0.3 + hmax * smooth(-d / 26.0) * (0.85 + 0.2 * moche.noise(x + k * 50, y, 0.03))

        slug = re.sub(r"[^A-Za-z]+", "", name) + (str(k) if name == "Huaca" else "")
        moche.heightfield(f"GEO-ChanChan_{slug}", min(xs) - 4, max(xs) + 4, min(ys) - 4, max(ys) + 4, 9.0,
                          height, mats["adobe_dark"], "city", -50.0)


# --- Nik An: suelo, huachaque y sector sur ------------------------------------

def slab_with_holes(mats):
    """Suelo de Nik An a nivel 0, con el Altarcillo y el huachaque hundidos."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, -1.6)) for x, y in NIKAN_SLAB]
    face = bm.faces.new(vs)
    if face.normal.z < 0:
        face.normal_flip()
    ext = bmesh.ops.extrude_face_region(bm, geom=[face])
    for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z = FLOOR_Z
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("MESH-ChanChan_NikAn_Floor")
    bm.to_mesh(mesh)
    bm.free()
    slab = bpy.data.objects.new("GEO-ChanChan_NikAn_Floor", mesh)
    base.bucket("City").objects.link(slab)
    slab.data.materials.append(mats["sand"])

    def prism(name, poly, z0, z1):
        b = bmesh.new()
        vv = [b.verts.new((x, y, z0)) for x, y in poly]
        f = b.faces.new(vv)
        if f.normal.z < 0:
            f.normal_flip()
        e = bmesh.ops.extrude_face_region(b, geom=[f])
        for v in [g for g in e["geom"] if isinstance(g, bmesh.types.BMVert)]:
            v.co.z = z1
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        me = bpy.data.meshes.new(name)
        b.to_mesh(me)
        b.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob

    ax, ay, aw, ad = ALTARCILLO
    cutters = [
        prism("CUT-Altarcillo", [(ax - aw, ay - ad), (ax + aw, ay - ad), (ax + aw, ay + ad), (ax - aw, ay + ad)], -1.7, 2.0),
        prism("CUT-Huachaque", osm.HUACHAQUE[:-1], -1.2, 2.0),
    ]
    bpy.context.view_layer.objects.active = slab
    for cut in cutters:
        mod = slab.modifiers.new(cut.name, "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.solver = "EXACT"
        mod.object = cut
        bpy.ops.object.modifier_apply(modifier=mod.name)
    for cut in cutters:
        bpy.data.objects.remove(cut, do_unlink=True)
    slab["layer"] = "city"
    slab["lod1_exclude"] = False
    base.uv_cube(slab, 4.0)
    return slab


def huachaque(mats):
    pts = osm.HUACHAQUE[:-1]
    mesh = bpy.data.meshes.new("MESH-ChanChan_Huachaque_Water")
    mesh.from_pydata([(x, y, -1.0) for x, y in pts], [], [tuple(range(len(pts)))])
    mesh.update()
    obj = bpy.data.objects.new("GEO-ChanChan_Huachaque_Water", mesh)
    base.bucket("Props").objects.link(obj)
    obj.data.materials.append(mats["water"])
    obj["layer"] = "props"
    obj["lod1_exclude"] = False
    base.uv_cube(obj, 4.0)
    # Totorales en el borde (inferido).
    edge = resample(pts, 9.0, True)
    for i, (x, y) in enumerate(edge):
        if rng.random() < 0.45:
            continue
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        dx, dy = cx - x, cy - y
        ln = math.hypot(dx, dy)
        px, py = x + dx / ln * rng.uniform(2.0, 5.0), y + dy / ln * rng.uniform(2.0, 5.0)
        for j in range(3):
            hgt = rng.uniform(1.8, 2.8)
            base.cylinder(f"GEO-ChanChan_Totora_{i}_{j}", rng.uniform(0.3, 0.5), hgt,
                          (px + rng.uniform(-1.2, 1.2), py + rng.uniform(-1.2, 1.2), -1.0 + hgt / 2),
                          mats["leaf_dark"] if j % 2 else mats["leaf"], "props", 6, lod1_exclude=True)


def altarcillo_stairs(mats):
    ax, ay, aw, ad = ALTARCILLO
    for i in range(5):
        top = FLOOR_Z - (i + 1) * 0.2
        h = top + 1.25
        base.box(f"GEO-ChanChan_Altarcillo_Stairs_{i}", (3.0, 0.8, h), (ax, ay - ad + 0.9 + i * 0.8, -1.25 + h / 2),
                 mats["adobe_dark"], "city", 3.0, 0.015)


def osm_wall_segments():
    segs = []
    for pts in osm.NIKAN_WALLS.values():
        segs += [(pts[i - 1], pts[i]) for i in range(1, len(pts))]
    return segs


def add_box(verts, faces, mids, cx, cy, cz, sx, sy, sz, mi):
    n = len(verts)
    for dz in (-sz / 2, sz / 2):
        verts += [(cx - sx / 2, cy - sy / 2, cz + dz), (cx + sx / 2, cy - sy / 2, cz + dz),
                  (cx + sx / 2, cy + sy / 2, cz + dz), (cx - sx / 2, cy + sy / 2, cz + dz)]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        faces.append(tuple(n + i for i in f))
        mids.append(mi)


def room_boxes(verts, faces, mids, x, y, w, d):
    """Recinto menor como storeroom() de la v0.2, en una sola malla y sin bisel."""
    h, t, z = 2.6, 0.55, FLOOR_Z
    add_box(verts, faces, mids, x, y, z + 0.12, w, d, 0.25, 1)
    add_box(verts, faces, mids, x, y + d / 2, z + h / 2, w, t, h, 0)
    add_box(verts, faces, mids, x - w / 2, y, z + h / 2, t, d, h, 0)
    add_box(verts, faces, mids, x + w / 2, y, z + h / 2, t, d, h, 0)
    add_box(verts, faces, mids, x - w / 4 - 0.4, y - d / 2, z + h / 2, w / 2 - 0.8, t, h, 0)
    add_box(verts, faces, mids, x + w / 4 + 0.4, y - d / 2, z + h / 2, w / 2 - 0.8, t, h, 0)


def south_sector(mats):
    segs = osm_wall_segments()
    hx = [p[0] for p in osm.HUACHAQUE]
    hy = [p[1] for p in osm.HUACHAQUE]
    verts, faces, mids = [], [], []
    k = 0
    for x0, x1, y0, y1 in SOUTH_ZONES:
        y = y0 + 4
        while y + 4 <= y1:
            x = x0 + 3
            h = rng.uniform(5.5, 8.0)
            while x + 3 <= x1:
                w = rng.uniform(5.0, 8.5)
                if x + w > x1:
                    break
                cx, cy = x + w / 2, y + h / 2 - 1
                corners = [(cx + sx * w / 2, cy + sy * h / 2) for sx in (-1, 1) for sy in (-1, 1)]
                ok = rng.random() < 0.55
                ok = ok and all(poly_sdist(NIKAN_INNER, px, py) < -3.5 for px, py in corners)
                ok = ok and not (min(hx) - 5 < cx < max(hx) + 5 and min(hy) - 5 < cy < max(hy) + 5)
                ok = ok and math.hypot(cx - BURIAL[0], cy - BURIAL[1]) > 30
                ok = ok and all(seg_dist(cx, cy, a, b) > max(w, h) / 2 + 2.5 for a, b in segs)
                if ok:
                    room_boxes(verts, faces, mids, cx, cy, w - 0.8, h - 1.0)
                    k += 1
                x += w
            y += h
    mesh = bpy.data.meshes.new("MESH-ChanChan_RoomsSouth")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(mats["adobe"])
    mesh.materials.append(mats["adobe_dark"])
    for poly, mi in zip(mesh.polygons, mids):
        poly.material_index = mi
    obj = bpy.data.objects.new("GEO-ChanChan_RoomsSouth", mesh)
    base.bucket("City").objects.link(obj)
    obj["layer"] = "city"
    obj["lod1_exclude"] = False
    base.uv_cube(obj, 2.0)
    bx, by = BURIAL
    for i, (size, h) in enumerate(((22, 1.4), (17, 1.4), (12, 1.4))):
        base.box(f"GEO-ChanChan_Burial_Tier_{i}", (size, size, h), (bx, by, FLOOR_Z + h * (i + 0.5)), mats["adobe"], "city", 3.0, 0.03)
    base.stairs("GEO-ChanChan_Burial_Stairs", (bx, by - 17, FLOOR_Z), 3.2, 0.9, 0.22, 7, "y", mats["adobe_dark"])
    return k


# --- Limpieza de la v0.2 ------------------------------------------------------

def remove_v02_objects():
    hx = [p[0] for p in osm.HUACHAQUE]
    hy = [p[1] for p in osm.HUACHAQUE]
    drop_prefix = ("GEO-ChanChan_Muralla_", "GEO-ChanChan_Reservoir_", "GEO-ChanChan_Burial_", "GEO-ChanChan_Sea",
                   "GEO-ChanChan_Human_4_", "GEO-ChanChan_Human_5_", "GEO-ChanChan_Altarcillo_Stairs", "CAM-ChanChan_")
    groups = {}
    for obj in bpy.data.objects:
        m = re.match(r"(GEO-ChanChan_(?:Room_\d+|Store_[WE]_\d+_\d+))_", obj.name)
        if m:
            groups.setdefault(m.group(1), []).append(obj)
    drop = [o for o in bpy.data.objects if o.name.startswith(drop_prefix)]
    for objs in groups.values():
        corners = []
        for o in objs:
            corners += [o.matrix_world @ Vector(c) for c in o.bound_box]
        x0, x1 = min(c.x for c in corners), max(c.x for c in corners)
        y0, y1 = min(c.y for c in corners), max(c.y for c in corners)
        hits_water = x1 > min(hx) - 4 and x0 < max(hx) + 4 and y1 > min(hy) - 4 and y0 < max(hy) + 4
        outside = any(poly_sdist(NIKAN_INNER, c.x, c.y) > -2.5 for c in corners)
        if hits_water or outside:
            drop += objs
    for o in bpy.data.objects:
        if o.name.startswith(("GEO-ChanChan_Tree_", "GEO-ChanChan_Rock_")):
            if poly_sdist(osm.NIKAN_OUTER, o.location.x, o.location.y) < 15:
                drop.append(o)
    names = sorted({o.name for o in drop})
    for name in names:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    return len(names)


def sea(mats):
    pts = osm.COAST
    (ax, ay), (bx, by) = pts[0], pts[-1]
    ln = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / ln, -(bx - ax) / ln  # derecha del sentido O→E: mar
    ux, uy = (bx - ax) / ln, (by - ay) / ln
    far = 6000.0
    poly = [(ax - ux * far - nx * 80, ay - uy * far - ny * 80), (bx + ux * far - nx * 80, by + uy * far - ny * 80),
            (bx + ux * far + nx * far, by + uy * far + ny * far), (ax - ux * far + nx * far, ay - uy * far + ny * far)]
    mesh = bpy.data.meshes.new("MESH-ChanChan_Sea")
    mesh.from_pydata([(x, y, SEA_Z) for x, y in poly], [], [(0, 1, 2, 3)])
    mesh.update()
    obj = bpy.data.objects.new("GEO-ChanChan_Sea", mesh)
    base.bucket("Terrain").objects.link(obj)
    obj.data.materials.append(mats["sea"])
    if obj.data.polygons[0].normal.z < 0:
        obj.data.flip_normals()
    obj["layer"] = "terrain"
    obj["lod1_exclude"] = False
    return obj


def cameras(scene):
    camera_defs = {
        "Hero": ((300, 250, 170), (10, -70, -10), 30),
        "Tour1": ((22, 200, 12), (0, 146, 6), 40),
        "Tour2": ((14, 58, 6), (-4, 112, 2.6), 36),
        "Tour3": ((0.9, 21, 1.6), (0, 46, 1.9), 30),
        "Tour4": ((21.5, 6, 3.6), (18, 27, 2.6), 34),
        "Tour5": ((-22, -72, 22), (0, -38, 4), 42),
        "Tour6": ((-80, -180, 30), (0, -95, -2), 36),
    }
    for name, (pos, target, lens) in camera_defs.items():
        cam_data = bpy.data.cameras.new(f"CAM-ChanChan_{name}")
        cam_data.lens = lens
        cam_data.clip_end = 6000
        cam = bpy.data.objects.new(f"CAM-ChanChan_{name}", cam_data)
        scene.collection.objects.link(cam)
        cam.location = pos
        cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = bpy.data.objects["CAM-ChanChan_Hero"]
    return camera_defs


def main():
    v2.OUT_BLEND = OUT_BLEND
    v2.terrain_height = terrain_height
    v2.terrain = terrain
    v2.neighbours = lambda mats: None
    v2.main()

    scene = bpy.context.scene
    mats = {k: bpy.data.materials[f"MAT-ChanChan_{n}"] for k, n in (
        ("adobe", "Adobe"), ("adobe_dark", "AdobeDark"), ("sand", "Sand"), ("stone", "Stone"), ("water", "Water"),
        ("leaf", "Leaf"), ("leaf_dark", "LeafDark"), ("sea", "Sea"), ("wood", "Wood"))}
    removed = remove_v02_objects()
    slab_with_holes(mats)
    altarcillo_stairs(mats)
    nikan_walls(mats)
    huachaque(mats)
    rooms = south_sector(mats)
    neighbours(mats)
    sea(mats)
    for i, (x, y) in enumerate(((6, -40), (-60, -150))):
        v2.human(f"GEO-ChanChan_Human_{i + 4}", x, y, FLOOR_Z + 0.2, mats)
    camera_defs = cameras(scene)

    fill = bpy.data.objects["LGT-ChanChan_Fill"]
    fill.location = (0, -320, 160)
    fill.rotation_euler = (Vector((0, -60, 10)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = PREVIEW
    if os.environ.get("CHANCHAN_V3_SKIP_RENDER") != "1":
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    tris = 0
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            tris += len(obj.data.loop_triangles)
    print("CHANCHAN_V3_OK", OUT_BLEND, PREVIEW, "tris", tris, "removed", removed, "south_rooms", rooms)
    print("CHANCHAN_CAMERAS", json.dumps({k: {"position": v[0], "target": v[1], "fov": v[2]} for k, v in camera_defs.items()}))


if __name__ == "__main__":
    main()
