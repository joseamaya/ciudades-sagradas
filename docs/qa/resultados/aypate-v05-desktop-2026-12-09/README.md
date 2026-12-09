# Aypate v0.5 — QA desktop headless

Fecha: 9 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1600×900 (`chromium-desktop-1600`).
No certifica hardware real ni FPS de GPU física.

| LOD | Calls | Tris | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 17 | 219.160 | 160 MB | 2.213 ms | 0 |
| 1 | 15 | 33.342 | 80 MB | 250 ms | 0 |

- Pruebas de la ciudad en `chromium-desktop-1600`: 8/8 (paradas, luces, capas, evidencia, LOD1, captura, rango de cámara LOD0/LOD1).
- Suite rápida (10 specs) en `chromium-desktop-1600`: 27/27.
- Las seis cámaras del recorrido quedan sobre el nuevo relieve (mínimo 2 m sobre el suelo, en la kallanka y la fuente); no se cambiaron cámaras ni niebla.
- Frente a la v0.4: LOD0 219.160 tris (antes 209.560) y 2.114.528 B (antes 2.139.720); LOD1 33.342 tris (antes 30.663) y 394.772 B (antes 443.372). Mismas texturas.
- Pendiente: 1080p y móvil reales, y kiosco.
