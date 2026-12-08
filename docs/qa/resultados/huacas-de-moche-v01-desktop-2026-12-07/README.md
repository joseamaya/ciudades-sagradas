# Huacas de Moche v0.1 — QA desktop headless

Fecha: 7 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1920×1080 emulado (`chromium-desktop-1080p`).
No certifica hardware real ni FPS de GPU física.

| LOD | Calls | Tris | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 20 | 171.450 | 315 MB | 2075 ms | 0 |
| 1 | 17 | 50.988 | 91 MB | 341 ms | 0 |

- Además, `chromium-desktop-1600`: 10/10 pruebas de la ciudad (paradas, capas, evidencia, LOD1, cámara, capturas).
- La VRAM estimada de LOD0 (315 MB) queda por debajo de Caral (373 MB); el atlas del friso usa 2K como zona hero.
- Pendiente: Android/iPhone/1080p real y kiosco (#71).
