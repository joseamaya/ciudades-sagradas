"""Genera src/data/peru-map.js: contorno simplificado del Perú y sus vecinos.

Fuente: Natural Earth 1:50m Admin 0 – Countries (dominio público),
https://github.com/nvkelso/natural-earth-vector (geojson/ne_50m_admin_0_countries.geojson).

Uso:
  python3 scripts/tools/build_peru_map.py /ruta/ne_50m_admin_0_countries.geojson
"""

import json
import math
import sys

LON0, LON1, LAT0, LAT1 = -82.0, -68.0, -18.8, 0.6
K = math.cos(math.radians(-9.5))  # equirectangular con escala a la latitud media
W = 600
SCALE = W / ((LON1 - LON0) * K)
H = round((LAT1 - LAT0) * SCALE)
TOL = 0.035  # grados, Douglas-Peucker


def project(lon, lat):
    return ((lon - LON0) * K * SCALE, (LAT1 - lat) * SCALE)


def dp(pts, tol):
    if len(pts) < 3:
        return pts
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1e-12
    best, idx = -1.0, 0
    for i in range(1, len(pts) - 1):
        d = abs(dy * pts[i][0] - dx * pts[i][1] + x1 * y0 - y1 * x0) / ln
        if d > best:
            best, idx = d, i
    if best <= tol:
        return [pts[0], pts[-1]]
    return dp(pts[: idx + 1], tol)[:-1] + dp(pts[idx:], tol)


def rings(geom):
    polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    for poly in polys:
        yield poly[0]


def path(geom):
    out = []
    for ring in rings(geom):
        if not any(LON0 - 3 < x < LON1 + 3 and LAT0 - 3 < y < LAT1 + 3 for x, y in ring):
            continue
        mid = len(ring) // 2  # anillo cerrado: se simplifica en dos mitades
        simp = dp(ring[: mid + 1], TOL)[:-1] + dp(ring[mid:], TOL)
        if len(simp) < 4:
            continue
        pts = [project(x, y) for x, y in simp]
        out.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z")
    return "".join(out)


def main():
    data = json.load(open(sys.argv[1]))
    shapes = {}
    for f in data["features"]:
        code = f["properties"]["ADM0_A3"]
        if code in ("PER", "ECU", "COL", "BRA", "BOL", "CHL"):
            shapes[code] = path(f["geometry"])
    js = f"""// Generado por scripts/tools/build_peru_map.py. No editar a mano.
// Contornos: Natural Earth 1:50m Admin 0 – Countries (dominio público).
export const MAP = {{
  width: {W},
  height: {H},
  bounds: {{ lon0: {LON0}, lon1: {LON1}, lat0: {LAT0}, lat1: {LAT1} }},
  k: {K:.6f},
  scale: {SCALE:.6f},
}};

export const PERU = '{shapes['PER']}';

export const NEIGHBOURS = [
{chr(10).join(f"  ['{c}', '{shapes[c]}']," for c in ('ECU', 'COL', 'BRA', 'BOL', 'CHL'))}
];

export function project(lat, lon) {{
  return [(lon - MAP.bounds.lon0) * MAP.k * MAP.scale, (MAP.bounds.lat1 - lat) * MAP.scale];
}}
"""
    open("src/data/peru-map.js", "w").write(js)
    print("peru-map.js", len(js), "bytes", W, "x", H)


if __name__ == "__main__":
    main()
