"""Aypate v0.5: entorno con relieve SRTM sobre el high-poly v0.4.

Uso:
  blender --background blender/aypate/aypate_highpoly_v0.4.blend \
    --python scripts/aypate/build_aypate_highpoly_v0_5.py

No cambia el layout de la v0.4 (plaza, ushnu, kallanka, acllawasi, palacio, colcas,
fuente, andenes y Qhapaq Ñan). La meseta modelada y el corredor del camino conservan
su terreno; fuera de ellos el terreno procedural se sustituye por el relieve SRTM de
30 m (Cerro Aypate al oeste, caídas al norte y al suroeste). La vegetación y las rocas
se reasientan sobre el nuevo relieve.

Datos: scripts/aypate/geo_aypate.json (marco anclado a la cuadrícula UTM 17S del plano
de 2013 y rejillas SRTM).
"""

import json
import math
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_aypate_blockout_v0_4 as block  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "blender", "aypate", "aypate_highpoly_v0.5.blend")
PREVIEW = os.environ.get("AYPATE_V5_PREVIEW")

with open(os.path.join(HERE, "geo_aypate.json"), encoding="utf-8") as fh:
    GEO = json.load(fh)

# z = 8 (cota de la plaza en la escena) corresponde a 2.824 m, cota SRTM de la plaza.
DATUM = 2824.0 - block.PLAZA_Z
HALF = 3500.0
# Zonas que conservan el terreno modelado de la v0.4: meseta, corredor del camino y andenes.
KEEP = (
    (-250.0, -170.0, 250.0, 170.0),
    (-108.0, -290.0, -48.0, 60.0),
    (225.0, -90.0, 310.0, 70.0),
)
BLEND = 90.0


def smoothstep(e0, e1, v):
    t = max(0.0, min(1.0, (v - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def _grid(key):
    g = GEO["srtm"][key]
    n = g["n"]
    return n, float(g["half"]), np.array(g["elev"], dtype=float).reshape(n, n)


FINE = _grid("fine")
COARSE = _grid("coarse")


def _bilinear(grid, x, y):
    n, half, elev = grid
    fx = min(max((x + half) / (2.0 * half) * (n - 1), 0.0), n - 1.0001)
    fy = min(max((y + half) / (2.0 * half) * (n - 1), 0.0), n - 1.0001)
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    return (elev[j, i] * (1 - tx) * (1 - ty) + elev[j, i + 1] * tx * (1 - ty)
            + elev[j + 1, i] * (1 - tx) * ty + elev[j + 1, i + 1] * tx * ty)


def srtm(x, y):
    edge = max(abs(x), abs(y))
    if edge >= FINE[1]:
        return _bilinear(COARSE, x, y)
    w = smoothstep(FINE[1] - 140.0, FINE[1], edge)
    return _bilinear(FINE, x, y) * (1.0 - w) + _bilinear(COARSE, x, y) * w


def rect_distance(x, y, rect):
    dx = max(rect[0] - x, 0.0, x - rect[2])
    dy = max(rect[1] - y, 0.0, y - rect[3])
    return math.hypot(dx, dy)


def keep_weight(x, y):
    return max(1.0 - smoothstep(0.0, BLEND, rect_distance(x, y, r)) for r in KEEP)


def modeled_height(x, y):
    """Terreno de la v0.4 sin las lomas inventadas que lo rodeaban (las sustituye el SRTM)."""
    dx = max(0, abs(x) - 250)
    dy = max(0, abs(y + 20) - 150)
    d = math.hypot(dx, dy)
    plateau = 1.0 if d <= 0 else max(0.0, 1.0 - d / 120)
    corridor = 1.0 if abs(x + 78) < 30 and -285 < y < 55 else 0.0
    flat = max(plateau, corridor)
    return (block.PLAZA_Z - 7.0 * (1 - flat)
            + 0.22 * math.sin(x * 0.026) * math.cos(y * 0.021) * (1 - flat))


def terrain_height(x, y):
    w = keep_weight(x, y)
    if w >= 1.0:
        return modeled_height(x, y)
    real = srtm(x, y) - DATUM
    if w <= 0.0:
        return real
    return modeled_height(x, y) * w + real * (1.0 - w)


def axis_coords():
    inner = np.linspace(-600.0, 600.0, 111)
    outer = 600.0 + (HALF - 600.0) * (np.arange(1, 11) / 10.0) ** 1.6
    return np.concatenate([-outer[::-1], inner, outer])


def rebuild_terrain():
    old = bpy.data.objects["GEO-Aypate_Terrain"]
    material = old.data.materials[0]
    collections = list(old.users_collection)
    layer = old.get("layer", "terrain")
    bpy.data.objects.remove(old, do_unlink=True)
    xs = axis_coords()
    n = len(xs)
    verts = [(float(x), float(y), terrain_height(float(x), float(y))) for y in xs for x in xs]
    faces = []
    for j in range(n - 1):
        for i in range(n - 1):
            a = j * n + i
            faces.append((a, a + 1, a + n + 1, a + n))
    mesh = bpy.data.meshes.new("MESH-Aypate_Terrain")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj = bpy.data.objects.new("GEO-Aypate_Terrain", mesh)
    for col in collections:
        col.objects.link(obj)
    obj.data.materials.append(material)
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv = ((co.x + 300.0) / 220.0, (co.y + 300.0) / 220.0)
    obj["layer"] = layer
    obj["evidence"] = "meseta y corredor modelados (v0.4); entorno con relieve SRTM 30 m"
    return obj


def reseat_props():
    prefixes = ("GEO-Aypate_Tree", "GEO-Aypate_HighTree", "GEO-Aypate_Forest", "GEO-Aypate_Shrub",
                "GEO-Aypate_HighShrub", "GEO-Aypate_Rock")
    moved = 0
    for obj in bpy.data.objects:
        if obj.type != "MESH" or obj.parent is not None or not obj.name.startswith(prefixes):
            continue
        x, y = obj.matrix_world.translation.x, obj.matrix_world.translation.y
        dz = terrain_height(x, y) - block.terrain_height(x, y)
        if abs(dz) > 1e-3:
            obj.location.z += dz
            moved += 1
    return moved


def main():
    rebuild_terrain()
    moved = reseat_props()
    for obj in bpy.data.objects:
        if obj.type == "CAMERA":
            obj.data.clip_end = max(obj.data.clip_end, 3000.0)
    bpy.context.scene["aypate:terrain"] = "v0.5-meseta-v0.4-entorno-srtm"
    if PREVIEW:
        bpy.context.scene.camera = bpy.data.objects["CAM-Aypate_Hero"]
        bpy.context.scene.render.filepath = PREVIEW
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print("AYPATE_V05_OK", OUT, "reseated", moved, "tris", tris)


if __name__ == "__main__":
    main()
