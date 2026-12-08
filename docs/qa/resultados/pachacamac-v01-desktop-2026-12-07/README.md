# Pachacamac v0.1 — QA desktop headless

Fecha: 7 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1920×1080 emulado (`chromium-desktop-1080p`).
No certifica hardware real ni FPS de GPU física.

| LOD | Calls | Tris | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 23 | 169.300 | 299 MB | 2574 ms | 0 |
| 1 | 22 | 51.552 | 123 MB | 402 ms | 0 |

- Además, `chromium-desktop-1600`: todas las pruebas de la ciudad (paradas, capas, evidencia, LOD1, cámara, capturas) y la suite `qa:playwright:fast`.
- Pendiente: Android/iPhone/1080p real y kiosco (#71).
