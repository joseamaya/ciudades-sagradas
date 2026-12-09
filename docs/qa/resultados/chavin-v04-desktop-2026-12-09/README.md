# Chavín v0.4 — QA desktop headless

Fecha: 9 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1600×900 (`chromium-desktop-1600`).
No certifica hardware real ni FPS de GPU física.

| LOD | Calls | Tris | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 19 | 249.926 | 136 MB | 2.015 ms | 0 |
| 1 | 16 | 42.422 | 72 MB | 801 ms | 0 |

- Pruebas de la ciudad en `chromium-desktop-1600`: 8/8 (paradas, luces, capas, evidencia, LOD1, captura, rango de cámara LOD0/LOD1).
- El rango de cámara limita `camera.far` a 245 (relación far/near < 5.000 con el near de la parada del Lanzón); la niebla llega a 240.
- Frente a la v0.3: mismo número de draw calls (19/16) y de texturas; LOD0 249.926 tris (antes 249.942) y LOD1 42.423 (antes 42.842).
- Pendiente: 1080p y móvil reales, y kiosco.
