# Kuélap v0.3 — QA desktop headless

Fecha: 9 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1920×1080 emulado (`chromium-desktop-1080p`).
No certifica hardware real ni FPS de GPU física.

| LOD | Calls | Tris | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 13 | 188.658 | 192 MB | 1675 ms | 0 |
| 1 | 12 | 70.169 | 80 MB | 384 ms | 0 |

- Pruebas de Kuélap en `chromium-desktop-1600` y `chromium-desktop-1080p`: 20/20 (paradas, capas, evidencia, LOD1, rango de cámara, capturas y revisión 1080p).
- Suite rápida (10 specs) en `chromium-desktop-1600`: 27/27.
- Mismos draw calls y texturas que la v0.2. Los triángulos bajan: 205.840 → 188.658 en LOD0 y 75.690 → 70.169 en LOD1.
- La carga de LOD0 baja de 4,5 s a 1,7 s en esta ejecución, en SwiftShader; queda por confirmar en hardware real.
- Pendiente: Android/iPhone/1080p real y kiosco (#71).
