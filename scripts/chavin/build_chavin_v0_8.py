"""Chavín v0.8: georreferencia con el plano PE-330, relieve SRTM y ríos de OpenStreetMap.

Uso:
  blender --background blender/chavin/chavin_highpoly_v0.7.blend \
    --python scripts/chavin/build_chavin_v0_8.py -- \
    --out-blend blender/chavin/chavin_highpoly_v0.8.blend

Datos: scripts/chavin/geo_chavin.json (marco de escena ajustado a los cuatro puntos UTM
del plano PE-330; ríos y estructuras de OpenStreetMap, ODbL; SRTM GL1 de 30 m).

Cambios respecto a v0.7:
- El Templo Antiguo (Edificio B, galería, Lanzón y Plaza Circular) se desplaza para que la
  Plaza Circular quede sobre el anillo de OSM.
- La Plaza Cuadrada pasa a la posición y tamaño de OSM (50 × 50 m); la Plataforma Norte
  (Edificio D) y la nueva Plataforma Sur siguen el plano PE-330.
- El valle procedural, las crestas y el plano lejano se sustituyen por el relieve SRTM
  (±3,6 km) con el Mosna, el Wacheqsa y el río aguas abajo trazados desde OSM.
- No se modifican el Edificio A, la Portada ni el Lanzón (solo se trasladan).
"""

import argparse
import importlib.util
import json
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("chavin_v7", os.path.join(HERE, "build_chavin_valley_v0_7.py"))
v7 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v7)

with open(os.path.join(HERE, "geo_chavin.json"), encoding="utf-8") as fh:
    GEO = json.load(fh)

DATUM = 3152.0  # cota SRTM del nivel de la Plaza Mayor (z = 0 de la escena)
OLD_TEMPLE_SHIFT = (-16.2, -2.5)
OLD_TEMPLE_BOX = (-32.0, 43.0, 50.0, 90.0)
PLATEAU = (-112.0, -96.0, 192.0, 128.0)
PROTECT = (
    (-88.0, -67.0, 195.0, 113.0),   # terrazas del núcleo
    (-115.0, 34.0, -75.0, 66.0),    # Edificio C
    (97.0, 90.0, 133.0, 120.0),     # Edificio E
    (-102.0, 91.0, -68.0, 119.0),   # Edificio F
    (-7.0, 80.0, 7.0, 163.0),       # acceso norte
    (97.0, -83.0, 182.0, -47.0),    # Plataforma Sur
)
SQUARE = (116.2, -23.2, 166.8, 27.4)          # OSM way 1481212305
NORTH_PLATFORM = (75.0, 44.0, 182.0, 73.0)    # PE-330 + muros OSM 1481212303/1481212304
SOUTH_PLATFORM = [(103.5, -50.6), (179.2, -53.7), (147.8, -80.1), (100.1, -78.1)]  # PE-330
TERRACE_01 = (-85.0, -64.0, 192.0, 110.0)
TERRACE_02 = (-42.0, -56.0, 186.0, 105.0)
RIVER_STYLE = {"mosna": (7.0, 40.0), "wacheqsa": (5.5, 32.0), "downstream": (8.0, 42.0)}


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1 :] if "--" in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-blend", required=True)
    return parser.parse_args(argv)


smoothstep = v7.smoothstep


# --- relieve -----------------------------------------------------------------

def _grid(key):
    g = GEO["srtm"][key]
    n = g["n"]
    return n, float(g["half"]), np.array(g["elev"], dtype=float).reshape(n, n)


FINE = _grid("fine")
COARSE = _grid("coarse")


def _bilinear(grid, x, y):
    n, half, elev = grid
    fx = (x + half) / (2.0 * half) * (n - 1)
    fy = (y + half) / (2.0 * half) * (n - 1)
    fx = min(max(fx, 0.0), n - 1.0001)
    fy = min(max(fy, 0.0), n - 1.0001)
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    return (elev[j, i] * (1 - tx) * (1 - ty) + elev[j, i + 1] * tx * (1 - ty)
            + elev[j + 1, i] * (1 - tx) * ty + elev[j + 1, i + 1] * tx * ty)


def srtm(x, y):
    coarse = _bilinear(COARSE, x, y)
    edge = max(abs(x), abs(y))
    if edge >= FINE[1]:
        return coarse
    w = smoothstep(FINE[1] - 140.0, FINE[1], edge)
    return _bilinear(FINE, x, y) * (1.0 - w) + coarse * w


class River:
    def __init__(self, name, pts, step=8.0):
        self.name = name
        self.half, self.bank = RIVER_STYLE[name]
        pts = np.array(pts, dtype=float)
        dense = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            n = max(1, int(math.ceil(np.linalg.norm(b - a) / step)))
            for k in range(1, n + 1):
                dense.append(a + (b - a) * k / n)
        self.p = np.array(dense)
        tang = np.gradient(self.p, axis=0)
        tang /= np.linalg.norm(tang, axis=1)[:, None]
        self.normal = np.stack([-tang[:, 1], tang[:, 0]], axis=1)
        raw = []
        for p, nrm in zip(self.p, self.normal):
            raw.append(min(srtm(*(p + nrm * o)) for o in (-24.0, -12.0, 0.0, 12.0, 24.0)))
        raw = np.convolve(np.pad(raw, 6, mode="edge"), np.ones(13) / 13.0, mode="valid")
        depth = np.array([26.0 - 18.0 * smoothstep(450.0, 1100.0, math.hypot(*p)) for p in self.p])
        self.level = np.minimum.accumulate(raw - DATUM - depth)
        self.a = self.p[:-1]
        self.ab = self.p[1:] - self.p[:-1]
        self.ab2 = (self.ab ** 2).sum(axis=1)
        self.lo = self.p.min(axis=0) - 200.0
        self.hi = self.p.max(axis=0) + 200.0

    def query(self, x, y):
        if x < self.lo[0] or y < self.lo[1] or x > self.hi[0] or y > self.hi[1]:
            return 1e9, 0.0
        q = np.array((x, y))
        t = np.clip(((q - self.a) * self.ab).sum(axis=1) / self.ab2, 0.0, 1.0)
        proj = self.a + self.ab * t[:, None]
        d = np.hypot(*(q - proj).T)
        k = int(np.argmin(d))
        return float(d[k]), float(self.level[k] * (1 - t[k]) + self.level[k + 1] * t[k])

    def center_at(self, value, axis):
        order = np.argsort(self.p[:, axis])
        return float(np.interp(value, self.p[order, axis], self.p[order, 1 - axis]))


RIVERS = {k: River(k, v) for k, v in GEO["rivers"].items()}
_conf = min(RIVERS["mosna"].level[-1], RIVERS["wacheqsa"].level[-1])
RIVERS["downstream"].level = np.minimum.accumulate(np.minimum(RIVERS["downstream"].level, _conf))


def rect_distance(x, y, rect):
    x0, y0, x1, y1 = rect
    dx = max(x0 - x, 0.0, x - x1)
    dy = max(y0 - y, 0.0, y - y1)
    return math.hypot(dx, dy)


def in_rect(x, y, rect, margin=0.0):
    return rect[0] - margin <= x <= rect[2] + margin and rect[1] - margin <= y <= rect[3] + margin


def river_state(x, y):
    best = (1e9, 0.0, None)
    for river in RIVERS.values():
        d, level = river.query(x, y)
        if d - river.half < best[0] - (best[2].half if best[2] else 0.0):
            best = (d, level, river)
    return best


def plateau_weight(x, y):
    w = 1.0 - smoothstep(0.0, 45.0, rect_distance(x, y, PLATEAU))
    for river in RIVERS.values():
        d, _ = river.query(x, y)
        w *= smoothstep(river.half + 6.0, river.half + river.bank + 10.0, d)
    return w


def terrain_height(x, y):
    base = srtm(x, y) - DATUM
    w = plateau_weight(x, y)
    z = base * (1.0 - w) - 0.4 * w
    z += 0.7 * v7.surface_noise(x * 1.7, y * 1.7) * (1.0 - w)
    for river in RIVERS.values():
        d, level = river.query(x, y)
        reach = river.half + river.bank
        if d < reach:
            bed = level - 1.6
            z = min(z, bed + (z - bed) * smoothstep(river.half, reach, d))
    if any(in_rect(x, y, r) for r in PROTECT):
        z = max(z, -0.4)
    return z


def terrain_color(x, y, z):
    n = 0.5 + 0.5 * v7.surface_noise(x * 0.8, y * 0.8)
    n2 = 0.5 + 0.5 * v7.surface_noise(x * 3.4 + 11.0, y * 3.4 - 7.0)
    d, level, river = river_state(x, y)
    if river is not None and d < river.half + 3.0:
        return (0.40 + 0.08 * n, 0.38 + 0.06 * n, 0.32 + 0.04 * n)
    if river is not None and d < river.half + river.bank * 0.6 and z < level + 10.0:
        return (0.62 + 0.07 * n, 0.58 + 0.06 * n, 0.48 + 0.04 * n)
    if plateau_weight(x, y) > 0.85:
        return (0.70 + 0.05 * n, 0.63 + 0.04 * n, 0.48 + 0.03 * n)
    slope = math.hypot(terrain_height(x + 6.0, y) - z, terrain_height(x, y + 6.0) - z) / 6.0
    if slope > 0.95 or z > 900.0:
        return (0.56 + 0.06 * n, 0.55 + 0.05 * n, 0.49 + 0.04 * n)
    if z > 560.0:
        return (0.60 + 0.05 * n, 0.56 + 0.05 * n, 0.40 + 0.04 * n)
    if n2 > 0.56:
        return (0.38 + 0.06 * n, 0.50 + 0.06 * n, 0.24 + 0.04 * n)
    return (0.56 + 0.06 * n, 0.51 + 0.05 * n, 0.36 + 0.04 * n)


# --- arquitectura --------------------------------------------------------------

def world_bbox(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts),
            max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))


def map_rect_matrix(src, dst):
    """Matriz que lleva el rectángulo XY src=(x0,y0,x1,y1) a dst."""
    sx = (dst[2] - dst[0]) / (src[2] - src[0])
    sy = (dst[3] - dst[1]) / (src[3] - src[1])
    return (Matrix.Translation((dst[0], dst[1], 0.0))
            @ Matrix.Diagonal((sx, sy, 1.0, 1.0))
            @ Matrix.Translation((-src[0], -src[1], 0.0)))


def apply_world(obj, matrix):
    obj.matrix_world = matrix @ obj.matrix_world


def bake_scale(obj):
    """Aplica la escala para que las texturas en espacio objeto no se estiren raro."""
    for other in bpy.context.selected_objects:
        other.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.select_set(False)


def uv_density(obj):
    """Unidades UV por metro del objeto, medidas sobre sus aristas en espacio mundo."""
    mesh = obj.data
    if not mesh.uv_layers:
        return 0.1
    uv = mesh.uv_layers.active.data
    world = obj.matrix_world
    total_uv = total_len = 0.0
    for poly in mesh.polygons:
        loops = list(poly.loop_indices)
        for a, b in zip(loops, loops[1:] + loops[:1]):
            va = world @ mesh.vertices[mesh.loops[a].vertex_index].co
            vb = world @ mesh.vertices[mesh.loops[b].vertex_index].co
            total_len += (va - vb).length
            total_uv += (Vector(uv[a].uv) - Vector(uv[b].uv)).length
    return total_uv / total_len if total_len else 0.1


def box_uv(obj, density):
    """Proyección de caja en espacio mundo: evita texturas estiradas tras escalar."""
    mesh = obj.data
    if not mesh.uv_layers:
        mesh.uv_layers.new(name="UVMap")
    uv = mesh.uv_layers.active.data
    world = obj.matrix_world
    for poly in mesh.polygons:
        n = poly.normal
        axis = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = world @ mesh.vertices[mesh.loops[li].vertex_index].co
            u, v = {0: (co.y, co.z), 1: (co.x, co.z), 2: (co.x, co.y)}[axis]
            uv[li].uv = (u * density, v * density)


def relocate_architecture():
    arch = {"COL-Chavin_Architecture", "COL-Chavin_Plazas", "COL-Chavin_Details",
            "COL-Chavin_Reference", "COL-Chavin_Portada", "Collection"}
    shift = Matrix.Translation((OLD_TEMPLE_SHIFT[0], OLD_TEMPLE_SHIFT[1], 0.0))
    moved = 0
    for obj in list(bpy.data.objects):
        if obj.type == "MESH" and any(c.name in arch for c in obj.users_collection):
            if obj.parent is not None:
                continue
            if obj.name.startswith(("GEO-Chavin_EdificioA", "GEO-Chavin_Facade_HP_A", "GEO-Chavin_Portada")):
                continue
            b = world_bbox(obj)
            cx, cy = (b[0] + b[3]) * 0.5, (b[1] + b[4]) * 0.5
            if OLD_TEMPLE_BOX[0] <= cx <= OLD_TEMPLE_BOX[2] and OLD_TEMPLE_BOX[1] <= cy <= OLD_TEMPLE_BOX[3]:
                apply_world(obj, shift)
                moved += 1
    for name in ("LGT-Chavin_GalleryFill", "LGT-Chavin_HP_LanzonFill", "LGT-Chavin_LanzonFill",
                 "Empty-CAM-Chavin_PortalTarget", "Empty-CAM-Chavin_SectionTarget",
                 "Empty-Chavin_CoreTarget", "Empty-Chavin_GalleryTarget", "Empty-Chavin_LanzonTarget",
                 "CAM-Chavin_Lanzon", "CAM-Chavin_HP_Lanzon", "CAM-Chavin_HP_LanzonFace",
                 "CAM-Chavin_Portal", "CAM-Chavin_Section"):
        obj = bpy.data.objects.get(name)
        if obj is not None and obj.parent is None:
            apply_world(obj, shift)

    floor = bpy.data.objects["GEO-Chavin_PlazaMayor_Floor"]
    fb = world_bbox(floor)
    m = map_rect_matrix((fb[0], fb[1], fb[3], fb[4]), SQUARE)
    for name in ("GEO-Chavin_PlazaMayor_Floor", "GEO-Chavin_PlazaMayor_Wall_E", "GEO-Chavin_PlazaMayor_Wall_W"):
        obj = bpy.data.objects[name]
        density = uv_density(obj)
        apply_world(obj, m)
        bake_scale(obj)
        box_uv(obj, density)

    tier1 = bpy.data.objects["GEO-Chavin_EdificioD_Tier_01"]
    stone_density = uv_density(tier1)
    tb = world_bbox(tier1)
    m = map_rect_matrix((tb[0], tb[1], tb[3], tb[4]), NORTH_PLATFORM)
    for name in ("GEO-Chavin_EdificioD_Tier_01", "GEO-Chavin_EdificioD_Tier_02"):
        obj = bpy.data.objects[name]
        apply_world(obj, m)
        bake_scale(obj)
        box_uv(obj, stone_density)

    for name, rect in (("GEO-Chavin_Terrain_Terrace_01", TERRACE_01), ("GEO-Chavin_Terrain_Terrace_02", TERRACE_02)):
        obj = bpy.data.objects[name]
        density = uv_density(obj)
        b = world_bbox(obj)
        apply_world(obj, map_rect_matrix((b[0], b[1], b[3], b[4]), rect))
        bake_scale(obj)
        box_uv(obj, density)

    box_uv(add_south_platform(tier1), stone_density)
    for name in ("GEO-Chavin_Shrub_06",):
        obj = bpy.data.objects.get(name)
        if obj is not None:
            bpy.data.objects.remove(obj, do_unlink=True)
    return moved


def add_south_platform(reference):
    mesh = bpy.data.meshes.new("MESH-Chavin_PlataformaSur")
    bm = bmesh.new()
    bottom = [bm.verts.new((x, y, -0.4)) for x, y in SOUTH_PLATFORM]
    top = [bm.verts.new((x, y, 7.0)) for x, y in SOUTH_PLATFORM]
    bm.faces.new(list(reversed(bottom)))
    bm.faces.new(top)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((bottom[i], bottom[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("GEO-Chavin_PlataformaSur", mesh)
    reference.users_collection[0].objects.link(obj)
    for mat in reference.data.materials:
        mesh.materials.append(mat)
    obj["chavin:evidence"] = "posición y planta según el plano PE-330; altura inferida"
    return obj


# --- terreno -------------------------------------------------------------------

def clear_terrain():
    keep = {"GEO-Chavin_Terrain_Terrace_01", "GEO-Chavin_Terrain_Terrace_02", "GEO-Chavin_Terrain_Terrace_03"}
    coll = bpy.data.collections["COL-Chavin_Terrain"]
    for obj in list(coll.objects):
        if obj.name not in keep:
            bpy.data.objects.remove(obj, do_unlink=True)


def axis_coords():
    inner = np.linspace(-640.0, 640.0, 77)
    outer = 640.0 + (3600.0 - 640.0) * (np.arange(1, 11) / 10.0) ** 1.6
    return np.concatenate([-outer[::-1], inner, outer])


def build_terrain(material):
    xs = axis_coords()
    n = len(xs)
    verts, colors = [], []
    for y in xs:
        for x in xs:
            z = terrain_height(x, y)
            verts.append((float(x), float(y), z))
            colors.append(v7.brighten(terrain_color(x, y, z)))
    faces = []
    for j in range(n - 1):
        for i in range(n - 1):
            a = j * n + i
            faces.append((a, a + 1, a + n + 1, a + n))
    obj = v7.mesh_object("GEO-Chavin_Terrain_Valley", verts, faces, material, colors)
    obj["chavin:evidence"] = "relieve SRTM 30 m; cauces de OpenStreetMap; encajonamiento de ~26 m inferido"
    return obj


def build_site_ground(material):
    cols, rows = 32, 24
    x0, y0, x1, y1 = PLATEAU
    verts, colors, ok = [], [], []
    for j in range(rows + 1):
        y = y0 + (y1 - y0) * j / rows
        for i in range(cols + 1):
            x = x0 + (x1 - x0) * i / cols
            verts.append((x, y, 0.03))
            ok.append(terrain_height(x, y) > -0.45)
            n = 0.5 + 0.5 * v7.surface_noise(x * 1.7, y * 1.7)
            n2 = 0.5 + 0.5 * v7.surface_noise(x * 4.1, y * 4.1)
            if n2 > 0.63:
                colors.append(v7.brighten((0.60 + 0.05 * n, 0.55 + 0.04 * n, 0.42 + 0.03 * n)))
            else:
                colors.append(v7.brighten((0.70 + 0.05 * n, 0.64 + 0.04 * n, 0.50 + 0.03 * n)))
    faces = []
    for j in range(rows):
        for i in range(cols):
            a = j * (cols + 1) + i
            quad = (a, a + 1, a + cols + 2, a + cols + 1)
            if all(ok[k] for k in quad):
                faces.append(quad)
    used = sorted({k for f in faces for k in f})
    remap = {k: i for i, k in enumerate(used)}
    obj = v7.mesh_object("GEO-Chavin_Terrain_SiteGround", [verts[k] for k in used],
                         [tuple(remap[k] for k in f) for f in faces], material, [colors[k] for k in used])
    obj["chavin:evidence"] = "superficie inferida"
    return obj


def build_water(material):
    for name, river in RIVERS.items():
        mask = (np.abs(river.p) < 1500.0).all(axis=1)
        idx = np.nonzero(mask)[0]
        if len(idx) < 2:
            continue
        verts, faces = [], []
        for k, i in enumerate(range(idx[0], idx[-1] + 1)):
            p, nrm, z = river.p[i], river.normal[i], float(river.level[i])
            half = river.half * (1.0 + 0.08 * math.sin(i / 4.0))
            verts.append((p[0] - nrm[0] * half, p[1] - nrm[1] * half, z))
            verts.append((p[0] + nrm[0] * half, p[1] + nrm[1] * half, z))
            if k:
                a = (k - 1) * 2
                faces.append((a, a + 1, a + 3, a + 2))
        label = {"mosna": "Mosna", "wacheqsa": "Wacheqsa", "downstream": "Downstream"}[name]
        obj = v7.mesh_object(f"GEO-Chavin_River_{label}", verts, faces, material, smooth=False)
        v7.set_water_uvs(obj, len(verts) // 2 - 1)
        obj["chavin:evidence"] = "trazado de OpenStreetMap; nivel inferido desde SRTM"


def add_river_rocks(stone, count=95):
    rng = random.Random(1407)
    names = ("mosna", "wacheqsa", "mosna", "downstream")
    placed = 0
    while placed < count:
        river = RIVERS[names[placed % len(names)]]
        i = rng.randrange(len(river.p))
        p = river.p[i]
        if abs(p[0]) > 640 or abs(p[1]) > 640:
            continue
        side = rng.choice((-1.0, 1.0))
        q = p + river.normal[i] * side * (river.half + rng.uniform(-2.0, 10.0))
        x, y = float(q[0]), float(q[1])
        if any(in_rect(x, y, r, 4.0) for r in PROTECT):
            continue
        z = max(terrain_height(x, y), float(river.level[i]) - 0.3) + 0.25
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0, location=(x, y, z))
        obj = bpy.context.object
        obj.name = f"GEO-Chavin_Rock_River_{placed:03d}"
        obj.data.name = "MESH-Chavin_Rock_River"
        obj.dimensions = (rng.uniform(0.7, 2.4), rng.uniform(0.5, 1.8), rng.uniform(0.35, 1.1))
        obj.rotation_euler = (rng.uniform(0, math.tau), rng.uniform(0, math.tau), rng.uniform(0, math.tau))
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        for owner in list(obj.users_collection):
            owner.objects.unlink(obj)
        v7.collection(v7.TERRAIN_COLLECTION).objects.link(obj)
        obj.data.materials.append(stone)
        if placed % 3:
            obj["lod1_exclude"] = True
        placed += 1


def patch_v7():
    v7.terrain_height = terrain_height
    v7.SITE_HALF_X = 195.0
    v7.SITE_HALF_Y = 130.0
    mosna = RIVERS["mosna"]
    down = RIVERS["downstream"]
    wach = RIVERS["wacheqsa"]
    v7.mosna_center = lambda y: (mosna if y < 405.0 else down).center_at(y, 1)
    v7.wacheqsa_center = lambda x: wach.center_at(x, 0)


def main():
    args = parse_args()
    moved = relocate_architecture()
    clear_terrain()
    patch_v7()
    earth = v7.material_earth()
    water = v7.material_water()
    light = v7.material_vegetation("MAT-Chavin_Vegetation", (0.30, 0.45, 0.17))
    dark = v7.material_vegetation("MAT-Chavin_Vegetation_Dark", (0.20, 0.32, 0.12))
    stone = bpy.data.materials["MAT-Chavin_Stone_Tiled"]
    for name in ("GEO-Chavin_Terrain_Terrace_01", "GEO-Chavin_Terrain_Terrace_02", "GEO-Chavin_Terrain_Terrace_03"):
        v7.ensure_color(bpy.data.objects[name], v7.site_surface_color)
    for name in ("GEO-Chavin_Path_Ramp_N", "GEO-Chavin_Path_Terrace_N"):
        obj = bpy.data.objects.get(name)
        if obj is not None and (not obj.data.color_attributes or obj.data.color_attributes.get("Col")):
            v7.ensure_color(obj, v7.site_surface_color)  # sin color de vértice el visor lo pinta negro
    build_terrain(earth)
    build_site_ground(earth)
    build_water(water)
    add_river_rocks(stone)
    v7.add_boulders(stone)
    v7.add_vegetation(light, dark)

    conf = RIVERS["mosna"].p[-1]
    v7.update_camera("CAM-Chavin_Hero", (420.0, -60.0, 260.0), (80.0, 10.0, -10.0), 45.0)
    v7.update_camera("CAM-Chavin_Plan", (40.0, 20.0, 900.0), (40.0, 20.0, 0.0), 50.0)
    v7.update_camera("CAM-Chavin_HP_Valley", (360.0, -420.0, 170.0), (40.0, 40.0, 0.0), 34.0)
    v7.update_camera("CAM-Chavin_HP_Confluence", (420.0, 260.0, 120.0), (float(conf[0]), float(conf[1]), -28.0), 40.0)
    v7.update_camera("CAM-Chavin_HP_River", (330.0, -90.0, 40.0), (240.0, 20.0, -24.0), 50.0)
    bpy.context.scene.camera = bpy.data.objects.get("CAM-Chavin_Hero")
    bpy.context.scene["chavin:terrain"] = "v0.8-srtm-osm"
    bpy.context.scene["chavin:terrain_evidence"] = "SRTM 30 m; ríos de OpenStreetMap; encajonamiento inferido"
    out = os.path.abspath(args.out_blend)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    levels = {k: (round(float(r.level.min()), 1), round(float(r.level.max()), 1)) for k, r in RIVERS.items()}
    near = RIVERS["mosna"].query(240.0, 0.0)
    print("CHAVIN_V08_OK", out, "moved", moved, "tris", tris, "levels", levels, "mosna_at_site", round(near[1], 1))


if __name__ == "__main__":
    main()
