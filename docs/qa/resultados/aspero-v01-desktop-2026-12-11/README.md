# Áspero v0.1 — QA desktop headless

Fecha: 11 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1600×900 (`chromium-desktop-1600`).
No certifica hardware real ni FPS de GPU física.

| LOD | Calls | Tris | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 18 | 161.934 | 121,3 MB | 3169 ms | 0 |
| 1 | 14 | 49.241 | 25,3 MB | 2006 ms | 0 |

- Suite Playwright completa en Chromium desktop: **135/135**, con Áspero ya en la matriz de ciudades (cámara y seis paradas en LOD0/LOD1) y en la revisión 1080p.
- Tras el ajuste fino de la escalera de las huacas se repitieron las pruebas de Áspero sobre el GLB final: **8/8** (cámara LOD0/LOD1, revisión 1600×900 y 1920×1080 en LOD0/LOD1).
- LOD1 usa texturas de 512 px como máximo para el presupuesto móvil (~25 MB de VRAM); LOD0 llega a 2K en el aparejo de piedra.
- Sin errores de consola en LOD0, LOD1, móvil emulado ni offline.
- Capturas del recorrido, de las capas y de los modos de luz en este directorio; los informes JSON de Playwright acompañan al `bench.json`.
- Pendiente: Android/iPhone/1080p real y kiosco (#71).
