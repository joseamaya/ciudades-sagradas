"""Genera el preview v0.4 de Chan Chan (Nik An y su entorno) como escena Blender.

Uso:
  blender --background --python scripts/chan-chan/build_chanchan_highpoly_v0_4.py

Parte de la v0.3 (build_chanchan_highpoly_v0_3.py), que se importa y se
modifica, y lee geo_chanchan.json:
- Planta de Nik An medida sobre el levantamiento fotogramétrico de CyArk
  (modelo de PolarNick239, CC BY 4.0): 735 tramos de muro vectorizados con su
  posición, grosor y altura conservada, y el suelo de cada patio sin muros. La
  malla del levantamiento no se copia: los muros se modelan de nuevo con adobe
  procedural. Sustituye a la plaza, las audiencias, los depósitos y los recintos
  esquemáticos de la v0.2/v0.3.
- El levantamiento encaja en el contorno OSM de Nik An con < 2 m de error en las
  seis esquinas, girado 3,6° y sin cambio de escala.
- Muralla perimetral con su altura conservada (~8 m), no los 11,5 m inferidos.
- Plataforma funeraria y huachaque en su posición y cota medidas.
- Terreno SRTM 30 m alrededor (cota relativa a Nik An) y mar a nivel 0 SRTM.
"""

import json
import math
import os
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts", "chan-chan"))
os.environ["CHANCHAN_SKIP_RENDER"] = "1"
os.environ["CHANCHAN_V3_SKIP_RENDER"] = "1"
import build_chanchan_highpoly_v0_3 as v3  # noqa: E402

v2 = v3.v2
base = v3.base
moche = v3.moche
osm = v3.osm
GEO = json.load(open(os.path.join(ROOT, "scripts", "chan-chan", "geo_chanchan.json")))
OUT_BLEND = os.path.join(ROOT, "blender", "chan-chan", "chanchan_highpoly_v0.4.blend")
PREVIEW = os.environ.get("CHANCHAN_V4_PREVIEW", "/tmp/chanchan_highpoly_v0.4.jpg")
ZOFF = GEO["survey_fit"]["z_offset"]
smooth = v3.smooth
poly_sdist = v3.poly_sdist


# --- Relieve: SRTM fuera, suelo del levantamiento dentro -----------------------

def _load_srtm():
    s = GEO["srtm"]
    e = np.array(s["elev"], dtype=float).reshape(s["n"], s["n"])
    k = np.array([1.0, 2.0, 1.0])
    for axis in (0, 1):  # suaviza el ruido de vegetación y casas (±3 m)
        e = np.apply_along_axis(lambda r: np.convolve(np.pad(r, 1, mode="edge"), k / 4, "valid"), axis, e)
    return s, e


SRTM, SRTM_E = _load_srtm()
FLOOR = GEO["floor"]
FLOOR_E = np.array(FLOOR["dm"], dtype=float).reshape(FLOOR["ny"], FLOOR["nx"]) / 10.0


def bilinear(grid, gx, gy):
    ny, nx = grid.shape
    gx = min(max(gx, 0.0), nx - 1.001)
    gy = min(max(gy, 0.0), ny - 1.001)
    i, j = int(gx), int(gy)
    fx, fy = gx - i, gy - j
    return ((grid[j, i] * (1 - fx) + grid[j, i + 1] * fx) * (1 - fy)
            + (grid[j + 1, i] * (1 - fx) + grid[j + 1, i + 1] * fx) * fy)


def srtm(x, y):
    s = SRTM
    step = 2 * s["half"] / (s["n"] - 1)
    return bilinear(SRTM_E, (x - s["cx"] + s["half"]) / step, (y - s["cy"] + s["half"]) / step)


def _base_level():
    vals = [srtm(20 + r * math.cos(a), -60 + r * math.sin(a)) for r in (0, 120, 240) for a in np.linspace(0, math.tau, 12)]
    return float(np.mean(vals))


BASE = _base_level()  # cota SRTM de Nik An (~21 m) = nivel 0 de la escena
SEA_Z = -BASE + 0.3


def in_floor(x, y):
    return FLOOR["x0"] <= x <= FLOOR["x0"] + FLOOR["cell"] * (FLOOR["nx"] - 1) and \
        FLOOR["y0"] <= y <= FLOOR["y0"] + FLOOR["cell"] * (FLOOR["ny"] - 1)


def floor_z(x, y):
    """Suelo medido sin muros, en cota de escena."""
    return bilinear(FLOOR_E, (x - FLOOR["x0"]) / FLOOR["cell"], (y - FLOOR["y0"]) / FLOOR["cell"]) + ZOFF


def terrain_height(x, y):
    z = srtm(x, y) - BASE
    s = v3.coast_sdist(x, y)
    if s > -40:  # playa y fondo marino bajo el nivel del mar
        z = min(z, SEA_Z + 0.6 - 1.2 * smooth((s + 40) / 40) - 4.0 * smooth(s / 120))
    dn = poly_sdist(osm.NIKAN_OUTER, x, y)
    if dn < 0:
        return floor_z(x, y) - 0.6
    if dn < 70 and in_floor(x, y):
        w = smooth(1.0 - (dn - 6.0) / 64.0)
        z = z * (1 - w) + (floor_z(x, y) - 0.15) * w
    return z


# --- Nik An --------------------------------------------------------------------

def nikan_walls(mats):
    """Muralla perimetral sobre el contorno OSM, con la altura conservada."""
    crest = GEO["perimeter_crest"] + ZOFF  # ~8,2 m sobre el terreno exterior
    poly = osm.NIKAN_OUTER
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        ln = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / ln, (y1 - y0) / ln
        p0 = (x0 - ux * 2.5, y0 - uy * 2.5)
        p1 = (x1 + ux * 2.5, y1 + uy * 2.5)
        gaps = [((0.0 - p0[0]) / ux, 4.0)] if i == 0 else []  # vano único al norte, visible en el levantamiento
        v2.eroded_wall(f"GEO-ChanChan_Muralla_Outer_{i}", p0, p1, (crest + 0.6) / 0.91, 5.0, 1.6, -0.6,
                       mats["adobe"], gaps, step=3.0, talus=2.2, seed=i + 1)


def surveyed_walls(mats):
    """Muros vectorizados del levantamiento: posición, grosor y altura conservada."""
    groups = {"High": ([], []), "Low": ([], [])}
    for k, (ax, ay, bx, by, h, cw, crest) in enumerate(GEO["walls"]):
        ln = math.hypot(bx - ax, by - ay)
        if ln < 0.5:
            continue
        ux, uy = (bx - ax) / ln, (by - ay) / ln
        nx, ny = -uy, ux
        tt = max(0.5, min(cw, 6.0))
        top0 = crest + ZOFF
        verts, faces = groups["High" if h > 2.2 else "Low"]
        n = max(1, int(math.ceil(ln / 4.0)))
        start = len(verts)
        for i in range(n + 1):
            t = ln * i / n
            px, py = ax + ux * t, ay + uy * t
            off = tt / 2 + 1.5
            zb = min(floor_z(px + nx * off, py + ny * off), floor_z(px - nx * off, py - ny * off)) - 0.25
            e = moche.noise(px * 1.1 + k, py * 1.1, 0.05)
            top = max(zb + 0.5, top0 - 0.2 * e)
            bt = tt + (0.3 if h > 4.0 else 2 * min(0.2 * (top - zb), 1.0))  # muros altos restaurados: casi verticales
            for o, z in ((-bt / 2, zb), (-tt / 2, top), (tt / 2, top), (bt / 2, zb)):
                verts.append((px + nx * o, py + ny * o, z))
        for i in range(n):
            for q in range(3):
                a = start + i * 4 + q
                faces.append((a, a + 1, a + 5, a + 4))
        faces.append(tuple(start + q for q in range(3, -1, -1)))
        faces.append(tuple(start + n * 4 + q for q in range(4)))
    for tag, (verts, faces) in groups.items():
        v3.build_mesh(f"GEO-ChanChan_NikAn_Walls_{tag}", verts, faces, mats["adobe"], uv=3.0)


def floor_mesh(mats):
    """Suelo de patios y plazas a 2,5 m (levantamiento), solo dentro de la muralla."""
    f = FLOOR
    c = f["cell"]
    verts, faces, index = [], [], {}

    def vid(i, j):
        key = (i, j)
        if key not in index:
            x, y = f["x0"] + i * c, f["y0"] + j * c
            index[key] = len(verts)
            verts.append((x, y, floor_z(x, y)))
        return index[key]

    for j in range(f["ny"] - 1):
        for i in range(f["nx"] - 1):
            cx, cy = f["x0"] + (i + 0.5) * c, f["y0"] + (j + 0.5) * c
            if poly_sdist(osm.NIKAN_OUTER, cx, cy) > 1.5:
                continue
            faces.append((vid(i, j), vid(i + 1, j), vid(i + 1, j + 1), vid(i, j + 1)))
    obj = v3.build_mesh("GEO-ChanChan_NikAn_Floor", verts, faces, mats["sand"], uv=4.0)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def platform(mats):
    p = GEO["platform"]
    (x0, x1), (y0, y1) = p["x"], p["y"]
    top = p["top"] + ZOFF
    bottom = min(floor_z(x, y) for x in (x0 - 3, x1 + 3) for y in (y0 - 3, y1 + 3)) - 0.3
    bm = bmesh.new()
    inset = 1.2
    lo = [bm.verts.new(v) for v in ((x0, y0, bottom), (x1, y0, bottom), (x1, y1, bottom), (x0, y1, bottom))]
    hi = [bm.verts.new(v) for v in ((x0 + inset, y0 + inset, top), (x1 - inset, y0 + inset, top),
                                     (x1 - inset, y1 - inset, top), (x0 + inset, y1 - inset, top))]
    bm.faces.new(hi)
    for i in range(4):
        bm.faces.new((lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("MESH-ChanChan_Burial_Platform")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("GEO-ChanChan_Burial_Platform", mesh)
    base.bucket("City").objects.link(obj)
    obj.data.materials.append(mats["adobe"])
    obj["layer"] = "city"
    obj["lod1_exclude"] = False
    base.uv_cube(obj, 3.0)
    # Celdas funerarias: hileras de cámaras abiertas en la cima (disposición inferida).
    verts, faces, mids = [], [], []
    k = 0
    for row in range(6):
        for col in range(7):
            cx = x0 + 6.0 + col * (x1 - x0 - 12.0) / 6
            cy = y0 + 7.0 + row * (y1 - y0 - 14.0) / 5
            for sx, sy, w, d in ((0, 1.6, 3.4, 0.4), (0, -1.6, 3.4, 0.4), (1.5, 0, 0.4, 2.8), (-1.5, 0, 0.4, 2.8)):
                v3.add_box(verts, faces, mids, cx + sx, cy + sy, top + 0.45, w, d, 0.9, 0)
            k += 1
    mesh = bpy.data.meshes.new("MESH-ChanChan_Burial_Cells")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(mats["adobe_dark"])
    cells = bpy.data.objects.new("GEO-ChanChan_Burial_Cells", mesh)
    base.bucket("City").objects.link(cells)
    cells["layer"] = "city"
    cells["lod1_exclude"] = False
    base.uv_cube(cells, 2.0)
    zs = floor_z((x0 + x1) / 2, y1 + 8.0)
    base.stairs("GEO-ChanChan_Burial_Stairs", ((x0 + x1) / 2, y1 + 11.0, zs - 0.1), 3.2, -0.9, (top - zs) / 12, 12, "y",
                mats["adobe_dark"])
    return k


def huachaque(mats):
    """Agua del huachaque a la cota medida (~4 m bajo el suelo vecino) y totorales."""
    level = GEO["huachaque"]["water"] + ZOFF
    pts = osm.HUACHAQUE[:-1]
    inner = v3.offset_inward(pts, 4.0)
    mesh = bpy.data.meshes.new("MESH-ChanChan_Huachaque_Water")
    mesh.from_pydata([(x, y, level) for x, y in inner], [], [tuple(range(len(inner)))])
    mesh.update()
    obj = bpy.data.objects.new("GEO-ChanChan_Huachaque_Water", mesh)
    base.bucket("Props").objects.link(obj)
    obj.data.materials.append(mats["water"])
    if obj.data.polygons[0].normal.z < 0:
        obj.data.flip_normals()
    obj["layer"] = "props"
    obj["lod1_exclude"] = False
    base.uv_cube(obj, 4.0)
    cx = sum(p[0] for p in inner) / len(inner)
    cy = sum(p[1] for p in inner) / len(inner)
    for i, (x, y) in enumerate(v3.resample(inner, 8.0, True)):
        if v3.rng.random() < 0.4:
            continue
        dx, dy = cx - x, cy - y
        ln = math.hypot(dx, dy)
        px, py = x + dx / ln * v3.rng.uniform(1.0, 6.0), y + dy / ln * v3.rng.uniform(1.0, 6.0)
        for j in range(3):
            hgt = v3.rng.uniform(1.8, 2.8)
            base.cylinder(f"GEO-ChanChan_Totora_{i}_{j}", v3.rng.uniform(0.3, 0.5), hgt,
                          (px + v3.rng.uniform(-1.2, 1.2), py + v3.rng.uniform(-1.2, 1.2), level + hgt / 2 - 0.2),
                          mats["leaf_dark"] if j % 2 else mats["leaf"], "props", 6, lod1_exclude=True)


# Caras interiores de la plaza principal (levantamiento) y su suelo.
PLAZA = {"x": (-59.4, 4.2), "y": (64.0, 134.2)}  # caras interiores; al sur, banqueta y rampa


def plaza_walls():
    """Tramos altos del levantamiento que forman las caras N, O y E de la plaza principal."""
    (xw, xe), (ys, yn) = PLAZA["x"], PLAZA["y"]
    out = []
    for ax, ay, bx, by, h, cw, crest in GEO["walls"]:
        if h < 3.0 or math.hypot(bx - ax, by - ay) < 15:
            continue
        mx, my = (ax + bx) / 2, (ay + by) / 2
        horiz = abs(by - ay) < abs(bx - ax)
        if horiz and abs(my - (yn + cw / 2)) < 2.5 and xw - 5 < mx < xe + 5:
            out.append(("N", (ax, ay), (bx, by), cw))
        elif not horiz and my > ys and (abs(mx - (xw - cw / 2)) < 2.5 or abs(mx - (xe + cw / 2)) < 2.5):
            out.append(("W" if mx < (xw + xe) / 2 else "E", (ax, ay), (bx, by), cw))
    return out


def plaza_friezes(mats):
    """Frisos de olas y aves en la plaza principal (motivos documentados; dibujo propio)."""
    (xw, xe), (ys, yn) = PLAZA["x"], PLAZA["y"]
    pcx, pcy = (xw + xe) / 2, (ys + yn) / 2
    zf = floor_z(pcx, pcy)
    regs = ((0.75, 1.95, v2.REG_WAVE), (2.15, 3.55, v2.REG_BIRD))
    count = 0
    for r, (side, a, b, cw) in enumerate(plaza_walls()):
        if side in ("W", "E"):  # solo sobre la plaza, sin la banqueta sur
            if a[1] > b[1]:
                a, b = b, a
            t0 = (ys + 6.0 - a[1]) / (b[1] - a[1])
            a = (a[0] + (b[0] - a[0]) * max(0.0, t0), max(a[1], ys + 6.0))
            b = (b[0], min(b[1], yn - 1.0))
        else:
            a = (max(min(a[0], b[0]), xw + 1.0), a[1] if a[0] < b[0] else b[1])
            b = (min(max(a[0], b[0], a[0]), xe - 1.0), b[1] if a[0] < b[0] else a[1])
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy)
        if ln < 3:
            continue
        nx, ny = -dy / ln, dx / ln
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if nx * (pcx - mx) + ny * (pcy - my) < 0:
            a, b = b, a
            dx, dy, nx, ny = -dx, -dy, -nx, -ny
        ang = math.atan2(dy, dx)
        for k, (z0, z1, reg) in enumerate(regs):
            obj = moche.frieze(f"GEO-ChanChan_Plaza_Frieze_{side}{k}_{r}", 0.0, ln, 0.0, zf + z0, zf + z1, reg,
                               mats["frieze"], 1, "x")
            obj.rotation_euler = (0.0, 0.0, ang)
            obj.location = (a[0] + nx * (cw / 2 + 0.12), a[1] + ny * (cw / 2 + 0.12), 0.0)
            count += 1
    return count


def remove_old_interior():
    prefixes = ("GEO-ChanChan_Altarcillo_", "GEO-ChanChan_Audiencia_", "GEO-ChanChan_Burial_", "GEO-ChanChan_Corridor_",
                "GEO-ChanChan_Human_", "GEO-ChanChan_Plaza_", "GEO-ChanChan_Processional_", "GEO-ChanChan_Room_",
                "GEO-ChanChan_Store_", "GEO-ChanChan_RoomsSouth", "GEO-ChanChan_NikAn_InnerWalls_OSM", "CAM-ChanChan_")
    names = [o.name for o in bpy.data.objects if o.name.startswith(prefixes)]
    for o in bpy.data.objects:
        if o.name.startswith(("GEO-ChanChan_Tree_", "GEO-ChanChan_Rock_")):
            if poly_sdist(osm.NIKAN_OUTER, o.location.x, o.location.y) < 15:
                names.append(o.name)
    for name in set(names):
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    return len(set(names))


# --- Cámaras -------------------------------------------------------------------

def cam_z(x, y, dz):
    return floor_z(x, y) + dz if poly_sdist(osm.NIKAN_OUTER, x, y) < 0 else terrain_height(x, y) + dz


def cameras(scene):
    fz = floor_z
    camera_defs = {
        "Hero": ((300, 250, 170), (10, -70, -10), 30),
        "Tour1": ((20, 245, cam_z(20, 245, 24)), (0, 150, 3), 34),
        "Tour2": ((-6, 74, fz(-6, 74) + 7), (-36, 128, fz(-36, 128) + 2.5), 30),
        "Tour3": ((60, 120, fz(60, 120) + 34), (30, 60, fz(30, 60) + 3), 34),
        "Tour4": ((120, -10, fz(120, -10) + 28), (140, -80, fz(140, -80) + 1), 34),
        "Tour5": ((-20, -200, fz(-20, -200) + 46), (5, -60, fz(5, -60)), 32),
        "Tour6": ((150, -150, fz(150, -150) + 26), (95, -208, fz(95, -208) + 2), 34),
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
    return {k: (tuple(round(c, 2) for c in p), tuple(round(c, 2) for c in t), f) for k, (p, t, f) in camera_defs.items()}


def main():
    v3.OUT_BLEND = OUT_BLEND
    v3.terrain_height = terrain_height
    v3.SEA_Z = SEA_Z
    v3.nikan_walls = nikan_walls
    v3.slab_with_holes = lambda mats: None
    v3.altarcillo_stairs = lambda mats: None
    v3.huachaque = huachaque
    v3.south_sector = lambda mats: 0
    v3.cameras = lambda scene: {}
    v3.main()

    scene = bpy.context.scene
    mats = {k: bpy.data.materials[f"MAT-ChanChan_{n}"] for k, n in (
        ("adobe", "Adobe"), ("adobe_dark", "AdobeDark"), ("sand", "Sand"), ("stone", "Stone"), ("water", "Water"),
        ("leaf", "Leaf"), ("leaf_dark", "LeafDark"), ("sea", "Sea"), ("wood", "Wood"), ("frieze", "Frieze"))}
    removed = remove_old_interior()
    floor_mesh(mats)
    surveyed_walls(mats)
    friezes = plaza_friezes(mats)
    cells = platform(mats)
    for i, (x, y) in enumerate(((-30, 95), (-22, 100), (2, 140), (10, -30), (95, -195), (140, -70))):
        v2.human(f"GEO-ChanChan_Human_{i}", x, y, floor_z(x, y) + 0.2, mats)
    camera_defs = cameras(scene)

    sun = bpy.data.objects["LGT-ChanChan_Sun"]
    sun.rotation_euler = (math.radians(38), math.radians(-14), math.radians(-34))
    scene.render.filepath = PREVIEW
    if os.environ.get("CHANCHAN_V4_SKIP_RENDER") != "1":
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    tris, by_layer = 0, {}
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            n = len(obj.data.loop_triangles)
            tris += n
            by_layer[obj.get("layer", "city")] = by_layer.get(obj.get("layer", "city"), 0) + n
    print("CHANCHAN_V4_OK", OUT_BLEND, PREVIEW, "tris", tris, by_layer, "removed", removed, "friezes", friezes,
          "cells", cells, "base", round(BASE, 2))
    print("CHANCHAN_LEVELS", json.dumps({"plaza": round(floor_z(-28, 100), 2), "second": round(floor_z(5, -25), 2),
                                         "platform": GEO["platform"]["top"] + ZOFF, "sea": round(SEA_Z, 2)}))
    print("CHANCHAN_CAMERAS", json.dumps({k: {"position": v[0], "target": v[1], "fov": v[2]} for k, v in camera_defs.items()}))


if __name__ == "__main__":
    main()
