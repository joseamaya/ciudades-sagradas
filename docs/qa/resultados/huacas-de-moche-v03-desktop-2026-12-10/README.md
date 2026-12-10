# Huacas de Moche v0.3 — QA desktop headless

Fecha: 10 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1920×1080 emulado (`chromium-desktop-1080p`).
No certifica hardware real ni FPS de GPU física.

| LOD | Calls | Tris | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 18 | 153.532 | 315 MB | 1906 ms | 0 |
| 1 | 15 | 45.883 | 91 MB | 341 ms | 0 |

- Pruebas de Huacas de Moche en `chromium-desktop-1600` y `chromium-desktop-1080p`: 20/20 (paradas, capas, evidencia, LOD1, rango de cámara, capturas y revisión 1080p).
- Suite rápida (10 specs) en `chromium-desktop-1600`: 27/27.
- Los triángulos bajan frente a la v0.2: 180.946 → 153.532 en LOD0 y 52.638 → 45.883 en LOD1. Las texturas ocupan lo mismo.
- Los draw calls suben de 15 a 18 (LOD0) y de 13 a 15 (LOD1): los recintos y muros girados se agrupan en más primitivas.
- La carga de LOD0 pasa de 1,8 s a 1,9 s en esta ejecución.
- Pendiente: Android/iPhone/1080p real y kiosco (#71).
