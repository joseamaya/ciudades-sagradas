# Pachacamac v0.3 — QA desktop headless

Fecha: 9 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1920×1080 emulado (`chromium-desktop-1080p`).
No certifica hardware real ni FPS de GPU física.

| LOD | Calls | Tris | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 23 | 188.106 | 379 MB | 2584 ms | 0 |
| 1 | 21 | 56.651 | 155 MB | 430 ms | 0 |

- Pruebas de Pachacamac en `chromium-desktop-1600` y `chromium-desktop-1080p`: 20/20 (paradas, capas, evidencia, LOD1, rango de cámara, capturas y revisión 1080p).
- Suite rápida (10 specs) en `chromium-desktop-1600`: 27/27.
- Los triángulos bajan frente a la v0.2: 211.840 → 188.106 en LOD0 y 64.192 → 56.651 en LOD1. Las texturas son las mismas.
- Los draw calls suben en uno (LOD0) y dos (LOD1): la prolongación del mar y los edificios girados se agrupan en más primitivas.
- La carga de LOD0 sube de 1,6 s a 2,6 s en esta ejecución en SwiftShader; hay que confirmarlo en hardware real.
- Pendiente: Android/iPhone/1080p real y kiosco (#71).
