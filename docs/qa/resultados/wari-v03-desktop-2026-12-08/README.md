# Wari v0.3 — QA desktop headless

Fecha: 8 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1920×1080 emulado (`chromium-desktop-1080p`).
No certifica hardware real ni FPS de GPU física.

| LOD | Calls | Tris | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 17 | 153.516 | 181,3 MB | 441 ms | 0 |
| 1 | 13 | 56.474 | 85,3 MB | 285 ms | 0 |

- Además, `chromium-desktop-1600`: todas las pruebas de la ciudad (paradas, capas, evidencia, LOD1, cámara, capturas) y la suite `qa:playwright:fast`.
- Frente a la v0.2: LOD0 de 173.494 a 153.516 tris (el terreno pasa de 230² a 200² celdas) y LOD1 de 63.275 a 56.474; draw calls 17/13 (antes 15/14). La carga de LOD0 baja de 1,2 s a 0,4 s en SwiftShader.
- Pendiente: iPhone/1080p real y kiosco (#71).
