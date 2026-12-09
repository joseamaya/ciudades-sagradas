"""Genera el preview v0.3 del núcleo monumental de Wari.

Uso:
  blender --background --python scripts/wari/build_wari_highpoly_v0_3.py

Parte de la v0.2 (build_wari_highpoly_v0_2.py), que se importa y se reubica:
- Terreno real: SRTM de 30 m (srtm_wari.json); meseta que sube al este y cae
  en quebradas al oeste y al norte. La v0.2 era una meseta inventada.
- Posiciones de OpenStreetMap (osm_wari.py, ODbL): templo en D de Vegachayoq
  Moqo sobre la estructura circular mapeada, con el lado recto al norte;
  Monqachayoq junto al mausoleo; segundo templo en D y estructura circular;
  murallas y muros mapeados; huella de las áreas excavadas (bajo cubiertas
  modernas, que no se modelan).
- Plaza, grupos de patio, Cheqo Huasi, terrazas y barrios siguen siendo
  inferidos; se reubican donde no chocan con lo mapeado. Los grupos de patio
  van dentro del gran recinto cercado del norte.
- Capillapata deja de modelarse como un tramo recto inventado: sus murallas de
  más de 8 m están documentadas, pero su posición no figura en las fuentes
  consultadas.
"""

import json
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts", "wari"))
import build_wari_highpoly_v0_2 as v2  # noqa: E402
import osm_wari as osm  # noqa: E402

base = v2.base
moche = v2.moche
w1 = v2.w1
noise = v2.noise
OUT_BLEND = os.path.join(ROOT, "blender", "wari", "wari_highpoly_v0.3.blend")
PREVIEW = os.environ.get("WARI_V3_PREVIEW", "/tmp/wari_highpoly_v0.3.jpg")
SEED = 7519
rng = random.Random(SEED)
v2.rng = random.Random(SEED + 1)

with open(os.path.join(ROOT, "scripts", "wari", "srtm_wari.json")) as fh:
    SRTM = json.load(fh)

TERRAIN_HALF = 1200.0
TERRAIN_N = 200
D_TEMPLE = osm.RUINS[377665706]
D_TEMPLE_2 = osm.RUINS[377665707]
ROUND_S = osm.RUINS[944464389]
MONQ = (4.0, -77.0)
PLAZA = (-90.0, 40.0)
PATIO = (35.0, 190.0, 3, 2, 26.0)
CHEQO = (120.0, 48.0)
TERRACE_SHIFT = (-40.0, 0.0)
TERRACE_Y0 = -150.0
MUSEUM_BOX = (120.0, -215.0, 210.0, -135.0)


def centroid(pts):
    pts = pts[:-1] if pts[0] == pts[-1] else pts
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)


def mean_radius(pts):
    cx, cy = centroid(pts)
    pts = pts[:-1] if pts[0] == pts[-1] else pts
    return sum(math.hypot(p[0] - cx, p[1] - cy) for p in pts) / len(pts)


# --- Terreno (SRTM) ----------------------------------------------------------

def _grid(g, x, y):
    n, half = g["n"], g["half"]
    step = 2 * half / (n - 1)
    fx = min(max((x + half) / step, 0.0), n - 1.001)
    fy = min(max((y + half) / step, 0.0), n - 1.001)
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    e = g["elev"]
    a = e[j * n + i] * (1 - tx) + e[j * n + i + 1] * tx
    b = e[(j + 1) * n + i] * (1 - tx) + e[(j + 1) * n + i + 1] * tx
    return a * (1 - ty) + b * ty


def srtm(x, y):
    coarse = _grid(SRTM["coarse"], x, y)
    half = SRTM["fine"]["half"]
    edge = max(abs(x), abs(y))
    if edge >= half:
        return coarse - SRTM["datum_m"]
    t = v2.smooth((half - edge) / 120.0)
    return coarse * (1 - t) + _grid(SRTM["fine"], x, y) * t - SRTM["datum_m"]


def terrain_height(x, y):
    return srtm(x, y) + 1.2 * noise(x, y, 0.012) + 0.4 * noise(x * 2.3, y * 2.3, 0.04)


def terrain(mats):
    n, half = TERRAIN_N, TERRAIN_HALF
    verts, faces = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x = -half + 2 * half * i / n
            y = -half + 2 * half * j / n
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
            uv.data[loop].uv = (co.x / 22.0, co.y / 22.0)
    obj["layer"] = "terrain"
    obj["lod1_exclude"] = False
    mcx, mcy = MONQ
    for v in mesh.vertices:
        if max(abs(v.co.x - mcx), abs(v.co.y - mcy)) < 13.5:
            v.co.z = terrain_height(mcx, mcy) - 6.0
    mesh.update()
    return obj


# --- Construcción reubicada ----------------------------------------------------

def build_at(fn, c_build, c_final, angle_deg, *args):
    """Construye con una función de la v0.2 y mueve el resultado.

    Durante la llamada el terreno se consulta en las coordenadas finales, así
    que los muros que siguen el terreno quedan asentados tras moverlos.
    """
    th = math.radians(angle_deg)
    co, si = math.cos(th), math.sin(th)

    def to_final(x, y):
        dx, dy = x - c_build[0], y - c_build[1]
        return c_final[0] + co * dx - si * dy, c_final[1] + si * dx + co * dy

    before = {o.name for o in bpy.data.objects}
    v2.terrain_height = lambda x, y: terrain_height(*to_final(x, y))
    try:
        result = fn(*args)
    finally:
        v2.terrain_height = terrain_height
    mat = Matrix.Translation((c_final[0], c_final[1], 0)) @ Matrix.Rotation(th, 4, "Z") @ Matrix.Translation((-c_build[0], -c_build[1], 0))
    for obj in bpy.data.objects:
        if obj.name not in before:
            obj.matrix_world = mat @ obj.matrix_world
    return result, to_final


def osm_walls(mats):
    for k, (wid, (kind, pts)) in enumerate(osm.WALLS.items()):
        for i in range(1, len(pts)):
            if math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]) < 1.0:
                continue
            if kind == "city_wall":
                v2.pirca(f"GEO-Wari_Muralla_{wid}_{i}", pts[i - 1], pts[i], 9.5, 2.8, 1.0, mats["stone"], step=3.0, talus=2.0, seed=300 + k * 7 + i, ruin=0.28)
            else:
                v2.pirca(f"GEO-Wari_Muro_{wid}_{i}", pts[i - 1], pts[i], 3.4, 1.2, 0.8, mats["stone_dark"], step=2.5, talus=1.0, seed=320 + k * 7 + i, ruin=0.35)


def bbox_hit(pts, boxes, margin=0.0):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return any(max(xs) > b[0] - margin and min(xs) < b[2] + margin and max(ys) > b[1] - margin and min(ys) < b[3] + margin for b in boxes)


def excavated(mats, skip_boxes):
    """Huella de las áreas excavadas: muros bajos sobre el contorno de las cubiertas."""
    count = 0
    for rid, pts in osm.ROOFS.items():
        if bbox_hit(pts, skip_boxes):
            continue
        for i in range(1, len(pts)):
            if math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]) < 1.5:
                continue
            v2.pirca(f"GEO-Wari_Excavated_{rid}_{i}", pts[i - 1], pts[i], 2.4, 1.0, 0.7, mats["stone"], step=2.0, talus=0.6, seed=500 + i, ruin=0.35)
        count += 1
    return count


def round_structures(mats):
    cx, cy = centroid(D_TEMPLE_2)
    r = mean_radius(D_TEMPLE_2) - 0.6
    z = min(terrain_height(cx + dx, cy + dy) for dx in (-r, 0, r) for dy in (-r, 0, r))
    w1.d_wall("GEO-Wari_D_Temple2", cx, cy, r, 1.1, 3.0, z - 0.3, math.radians(180), math.radians(360), mats["stone"], 24)
    v2.pirca("GEO-Wari_D_Temple2_Flat", (cx - r - 1.1, cy), (cx + r + 1.1, cy), 2.8, 1.1, 0.9, mats["stone"], [(r + 1.1, 2.0)], base_z=z - 0.3, talus=0.3, seed=611, ruin=0.25)
    base.box("GEO-Wari_D_Temple2_Floor", (2 * r, r, 0.2), (cx, cy - r / 2, z), mats["earth"], "city", 3.0, 0.01)
    sx, sy = centroid(ROUND_S)
    rs = mean_radius(ROUND_S) - 0.4
    zs = min(terrain_height(sx + dx, sy + dy) for dx in (-rs, rs) for dy in (-rs, rs))
    w1.d_wall("GEO-Wari_Round_S", sx, sy, rs, 0.9, 2.0, zs - 0.3, 0.0, math.tau, mats["stone_dark"], 20)
    return (cx, cy, z)


def barrios(mats, boxes):
    segs = []
    for _, pts in osm.WALLS.values():
        segs += [(pts[i - 1], pts[i]) for i in range(1, len(pts))]

    def seg_dist(x, y, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        ll = dx * dx + dy * dy or 1.0
        t = max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / ll))
        return math.hypot(x - a[0] - t * dx, y - a[1] - t * dy)

    sites = []
    tries = 0
    while len(sites) < 40 and tries < 6000:
        tries += 1
        x, y = rng.uniform(-260, 250), rng.uniform(-240, 330)
        w, d = rng.uniform(10, 20), rng.uniform(9, 16)
        if any(b[0] - w / 2 - 5 < x < b[2] + w / 2 + 5 and b[1] - d / 2 - 5 < y < b[3] + d / 2 + 5 for b in boxes):
            continue
        if any(seg_dist(x, y, a, b) < max(w, d) / 2 + 6 for a, b in segs):
            continue
        if any(abs(x - sx) < (w + sw) / 2 + 5 and abs(y - sy) < (d + sd) / 2 + 5 for sx, sy, sw, sd in sites):
            continue
        slope = abs(terrain_height(x + w / 2, y) - terrain_height(x - w / 2, y)) / w + abs(terrain_height(x, y + d / 2) - terrain_height(x, y - d / 2)) / d
        if slope > 0.22:
            continue
        sites.append((x, y, w, d))
    for k, (x, y, w, d) in enumerate(sites):
        h = rng.uniform(1.2, 3.2)
        door = rng.choice(("S", "E", "W"))
        for tag, p0, p1, size in (("S", (x - w / 2, y - d / 2), (x + w / 2, y - d / 2), w), ("N", (x - w / 2, y + d / 2), (x + w / 2, y + d / 2), w),
                                  ("W", (x - w / 2, y - d / 2 - 0.4), (x - w / 2, y + d / 2 + 0.4), d), ("E", (x + w / 2, y - d / 2 - 0.4), (x + w / 2, y + d / 2 + 0.4), d)):
            gaps = [(size / 2, 1.4)] if tag == door else []
            v2.pirca(f"GEO-Wari_Barrio_{k:02d}_{tag}", p0, p1, h, 0.9, 0.7, mats["stone_dark"], gaps, step=2.5, talus=0.9, seed=200 + k * 4 + ord(tag), ruin=0.45)
    return len(sites)


def lights_and_cameras(scene, temple, monq, cheqo, plaza_z):
    v2.lights_and_cameras(scene, temple, monq, cheqo, plaza_z)
    for obj in [o for o in bpy.data.objects if o.name.startswith("CAM-Wari_")]:
        bpy.data.objects.remove(obj, do_unlink=True)
    fill = bpy.data.objects["LGT-Wari_Fill"]
    fill.location = (-300, -260, 260)
    fill.rotation_euler = (Vector((0, 0, 0)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    tcx, tcy, tz = temple
    mcx, mcy, mz = monq
    ccx, ccy = cheqo
    px, py = PLAZA
    th = terrain_height
    camera_defs = {
        "Hero": ((-200, -250, th(0, 0) + 115), (25, 55, th(25, 55) - 6), 32),
        "Tour1": ((260, -300, th(0, 0) + 170), (0, 40, th(0, 40)), 30),
        "Tour2": ((tcx + 26, tcy + 34, tz + 12), (tcx, tcy, tz + 1.5), 34),
        "Tour3": ((px + 16, py - 36, plaza_z + 15), (px, py + 4, plaza_z - 0.5), 30),
        "Tour4": ((40, 150, th(40, 150) + 18), (140, 220, th(140, 220) + 4), 32),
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
    v2.terrain_height = terrain_height
    v2.MONQ = MONQ
    v2.PATIO = PATIO
    v2.TERRACE_Y0 = TERRACE_Y0
    scene = base.clean_scene()
    scene.world.name = "WORLD-Wari"
    v2.scene_collections(scene)
    mats = v2.make_materials()
    terrain(mats)

    # Vegachayoq Moqo: la v0.2 tiene el templo en (-122, 42) con el lado recto al este;
    # aquí se lleva a la estructura circular de OSM y se gira 90° (lado recto al norte).
    tcx, tcy = centroid(D_TEMPLE)
    temple_b, to_final = build_at(v2.vegachayoc, (-122.0, 42.0), (tcx, tcy), 90.0, mats)
    temple = (tcx, tcy, temple_b[2])
    plaza_z, _ = build_at(v2.plaza, (0.0, 0.0), PLAZA, 0.0, mats)
    v2.patio_groups(mats)
    monq = v2.monqachayoc(mats)
    cheqo, _ = build_at(v2.cheqo_huasi, (120.0, 48.0), CHEQO, 0.0, mats)
    build_at(v2.terraces, (0.0, 0.0), TERRACE_SHIFT, 0.0, mats)
    osm_walls(mats)
    round_structures(mats)
    veg_box = (tcx - 31, tcy - 37, tcx + 31, tcy + 36)
    monq_box = (MONQ[0] - 16, MONQ[1] - 16, MONQ[0] + 16, MONQ[1] + 16)
    n_exc = excavated(mats, [veg_box, monq_box])
    x0, y0, cols, rows, c = PATIO
    boxes = [
        veg_box, monq_box,
        (PLAZA[0] - 27, PLAZA[1] - 23, PLAZA[0] + 27, PLAZA[1] + 23),
        (x0 - 4, y0 - 4, x0 + cols * c + 4, y0 + rows * c + 4),
        (CHEQO[0] - 34, CHEQO[1] - 20, CHEQO[0] + 34, CHEQO[1] + 26),
        (-190 + TERRACE_SHIFT[0] + 40 - 4, TERRACE_Y0 - 4 * 17 - 4, 150 + TERRACE_SHIFT[0] + 4, TERRACE_Y0 + 6),
        MUSEUM_BOX,
    ]
    for pts in list(osm.ROOFS.values()) + list(osm.RUINS.values()):
        boxes.append((min(p[0] for p in pts) - 3, min(p[1] for p in pts) - 3, max(p[0] for p in pts) + 3, max(p[1] for p in pts) + 3))
    n_barrios = barrios(mats, boxes)
    v2.vegetation(mats)
    for i, (x, y) in enumerate(((PLAZA[0] - 6, PLAZA[1] + 8), (PLAZA[0] + 10, PLAZA[1] - 4), (tcx + 2, tcy + 4), (monq[0] + 4, monq[1] - 4),
                                (cheqo[0] - 2, cheqo[1] - 14), (-30, TERRACE_Y0 - 8), (70, 175))):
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
    if os.environ.get("WARI_V3_SKIP_RENDER") != "1":
        bpy.ops.render.render(write_still=True)
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    tris = 0
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            tris += len(obj.data.loop_triangles)
    print("WARI_V3_OK", OUT_BLEND, "barrios", n_barrios, "excavated", n_exc, "tris", tris)
    print("WARI_CAMERAS", json.dumps({k: {"position": [round(c, 2) for c in v[0]], "target": [round(c, 2) for c in v[1]], "lens": v[2]} for k, v in camera_defs.items()}))


if __name__ == "__main__":
    main()
