"""Genera el preview v0.3 de Kuélap: la v0.2 sobre el relieve SRTM.

Uso:
  blender --background --python scripts/kuelap/build_kuelap_highpoly_v0_3.py

Reutiliza íntegro el generador v0.2 (scripts/kuelap/build_kuelap_highpoly_v0_2.py):
contorno de la muralla, accesos, Pueblo Alto, casas, Tintero y Torreón de
OpenStreetMap no cambian. Solo se sustituye el terreno:

- Fuera de la muralla, la cresta y los cerros procedurales pasan al SRTM GL1 de
  30 m (±1.050 m) y 180 m (±3,6 km), en scripts/kuelap/geo_kuelap.json. Se ven la
  caída de ~350 m al oeste hacia el Utcubamba, la ladera más suave al este y la
  loma del norte, que solo sube ~40 m sobre la plataforma (la v0.2 la modelaba
  ~110 m más alta).
- Junto a la muralla (hasta 35 m) se conserva el terreno modelado de la v0.2,
  porque el SRTM promedia en celdas de 30 m la plataforma y los muros; entre 35 y
  160 m se funde con el SRTM. La altura de los muros sigue calculándose contra
  ese terreno.
- La malla de terreno usa celdas de ~13 m en el núcleo y se ensancha hasta
  ±3,5 km para cerrar el horizonte; el SRTM se interpola en bicúbica.

Cota: z = 8 (Pueblo Bajo) corresponde a 3.016 m, media SRTM sobre la plataforma
(3.010–3.030 m), coherente con la cota publicada de c. 3.000 m.
"""

import json
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, "scripts", "kuelap")
sys.path.insert(0, HERE)
import build_kuelap_highpoly_v0_2 as v2  # noqa: E402

v2.OUT_BLEND = os.path.join(ROOT, "blender", "kuelap", "kuelap_highpoly_v0.3.blend")
v2.PREVIEW = os.environ.get("KUELAP_PREVIEW", "/tmp/kuelap_highpoly_v0.3.jpg")

with open(os.path.join(HERE, "geo_kuelap.json"), encoding="utf-8") as fh:
    GEO = json.load(fh)

DATUM = 3016.0 - v2.P_LOW
KEEP = 35.0
BLEND = 160.0
HALF = 3500.0
CY = 150.0
model_height = v2.terrain_height


def _grid(key):
    g = GEO["srtm"][key]
    n = g["n"]
    return n, float(g["half"]), float(g.get("cy", 0.0)), np.array(g["elev"], dtype=float).reshape(n, n)


FINE = _grid("fine")
COARSE = _grid("coarse")


def _cubic(p0, p1, p2, p3, t):
    return p1 + 0.5 * t * (p2 - p0 + t * (2 * p0 - 5 * p1 + 4 * p2 - p3 + t * (3 * (p1 - p2) + p3 - p0)))


def _sample(grid, x, y):
    """Interpolación bicúbica (Catmull-Rom): evita las facetas de la rejilla de 180 m."""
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
    w = v2.smooth((edge - (FINE[1] - 150.0)) / 150.0)
    return _sample(FINE, x, y) * (1.0 - w) + _sample(COARSE, x, y) * w


def wall_distance(x, y):
    if v2.inside(x, y):
        return 0.0
    return v2.poly_dist(x, y, v2.OUTLINE + v2.OUTLINE[:1])


def terrain_height(x, y):
    if abs(x) < 400 and -700 < y < 750:
        d = wall_distance(x, y)
    else:
        d = BLEND
    w = 1.0 - v2.smooth((d - KEEP) / (BLEND - KEEP))
    real = srtm(x, y) - DATUM
    if w <= 0.0:
        return real
    return model_height(x, y) * w + real * (1.0 - w)


def axis(c, inner_half, cells):
    inner = np.linspace(c - inner_half, c + inner_half, cells + 1)
    outer = inner_half + (HALF - inner_half) * (np.arange(1, 15) / 14.0) ** 1.5
    return np.concatenate([c - outer[::-1], inner, c + outer])


def terrain(mats, **_):
    bpy, noise = v2.bpy, v2.noise
    xs = axis(0.0, 1000.0, 150)
    ys = axis(CY, 1000.0, 150)
    nx = len(xs)
    verts = [(float(x), float(y), terrain_height(float(x), float(y))) for y in ys for x in xs]
    faces = []
    for j in range(len(ys) - 1):
        for i in range(nx - 1):
            a = j * nx + i
            faces.append((a, a + 1, a + nx + 1, a + nx))
    mesh = bpy.data.meshes.new("MESH-Kuelap_Terrain")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("GEO-Kuelap_Terrain", mesh)
    v2.base.bucket("Terrain").objects.link(obj)
    obj.data.materials.append(mats["grass"])
    obj.data.materials.append(mats["rock"])
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        poly.use_smooth = True
        if poly.normal.z < 0.5 + 0.06 * noise(poly.center.x, poly.center.y, 0.03):
            poly.material_index = 1
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv = ((co.x + 1300.0) / 20.0, (co.y - CY + 1300.0) / 20.0)
    obj["layer"] = "terrain"
    obj["lod1_exclude"] = False
    obj["evidence"] = "SRTM 30 m fuera de la muralla; terreno modelado v0.2 junto a ella"
    return obj


v2.terrain_height = terrain_height
v2.terrain = terrain

if __name__ == "__main__":
    v2.main()
