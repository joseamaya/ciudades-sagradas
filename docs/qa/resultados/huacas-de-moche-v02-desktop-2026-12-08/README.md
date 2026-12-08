# Huacas de Moche v0.2 — QA desktop headless

Fecha: 8 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1920×1080 emulado (`chromium-desktop-1080p`).
No certifica hardware real ni FPS de GPU física.

| LOD | Calls | Tris | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 15 | 180.946 | 315 MB | 1773 ms | 0 |
| 1 | 13 | 52.638 | 91 MB | 287 ms | 0 |

- Además, `chromium-desktop-1600`: todas las pruebas de la ciudad (paradas, capas, evidencia, LOD1, cámara, capturas) y la suite `qa:playwright:fast`.
- La VRAM estimada no cambia frente a la v0.1 (315/91 MB): la textura de terreno pintada sustituye a la del cerro y las draw calls bajan de 20/17 a 15/13.
- Pendiente: Android/iPhone/1080p real y kiosco (#71).
