# Pachacamac v0.2 — QA desktop headless

Fecha: 8 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1920×1080 emulado (`chromium-desktop-1080p`).
No certifica hardware real ni FPS de GPU física.

| LOD | Calls | Tris | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 22 | 211.840 | 379 MB | 1588 ms | 0 |
| 1 | 19 | 64.192 | 155 MB | 383 ms | 0 |

- Además, `chromium-desktop-1600`: todas las pruebas de la ciudad (paradas, capas, evidencia, LOD1, cámara, capturas) y la suite `qa:playwright:fast`.
- La VRAM estimada sube frente a la v0.1 (299/123 MB) por las texturas nuevas de terreno, zócalo, enlucido rojo ocre y crema.
- Pendiente: Android/iPhone/1080p real y kiosco (#71).
