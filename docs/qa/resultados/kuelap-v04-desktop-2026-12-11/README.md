# Kuélap v0.4 — QA desktop headless

Fecha: 11 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1600×900 (`chromium-desktop-1600`).
No certifica hardware real ni FPS de GPU física.

| LOD | Calls | Tris | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 15 | 205.538 | 192 MB | 3477 ms | 0 |
| 1 | 14 | 74.928 | 80 MB | 2567 ms | 0 |

- Suite Playwright completa en Chromium desktop: **126/126** (incluye las seis paradas y el rango de cámara de Kuélap en LOD0 y LOD1, capas, evidencia y fallback).
- Capturas del recorrido, de las capas y de los modos de luz en este directorio.
- Draw calls y texturas suben respecto de la v0.3 (13/192 MB → 15/192 MB en LOD0; 12/80 → 14/80 en LOD1) por los edificios nuevos; los triángulos suben de 188.658 a 205.538 en LOD0 y de 70.169 a 74.928 en LOD1.
- Sin errores de consola en LOD0, LOD1, móvil emulado ni offline.
- Pendiente: Android/iPhone/1080p real y kiosco (#71).
