# Chankillo v0.1 — QA desktop headless

Fecha: 11 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1600×900 (`chromium-desktop-1600`).
No certifica hardware real ni FPS de GPU física.

| LOD | Calls | Tris | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 14 | 185.152 | 117,3 MB | 2354 ms | 0 |
| 1 | 13 | 55.569 | 21,3 MB | 1533 ms | 0 |

- Pruebas de Chankillo en Chromium desktop: **8/8** (cámara LOD0/LOD1 con las seis paradas y revisión 1600×900 y 1920×1080 en LOD0/LOD1).
- Suite Playwright completa en Chromium desktop: **144/144**, con Chankillo ya en la matriz de ciudades.
- LOD1 usa texturas de 512 px como máximo para el presupuesto móvil (~21 MB de VRAM); LOD0 llega a 2K en el aparejo de piedra.
- Sin errores de consola en LOD0, LOD1, móvil emulado ni offline.
- Capturas del conjunto, de los modos de luz y del atlas en este directorio; los informes JSON de Playwright acompañan al `bench.json`.
- Pendiente: Android/iPhone/1080p real y kiosco (#71).
