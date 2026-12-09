# Chan Chan v0.3 — QA desktop headless

Fecha: 8 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1920×1080 emulado (`chromium-desktop-1080p`).
No certifica hardware real ni FPS de GPU física.

| LOD | Calls | Tris | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 16 | 201.426 | 250,7 MB | 2340 ms | 0 |
| 1 | 13 | 70.671 | 74,7 MB | 414 ms | 0 |

- Además, `chromium-desktop-1600`: todas las pruebas de la ciudad (paradas, capas, evidencia, LOD1, cámara, capturas) y la suite `qa:playwright:fast`.
- Frente a la v0.2: LOD0 de 182.500 a 201.426 tris y de 1,92 a 2,49 MB; LOD1 de 68.263 a 70.671 tris. Draw calls 16/13 (antes 17/15); VRAM estimada sin cambios.
- La carga de LOD0 sube de 1,7 s a 2,3 s en SwiftShader; el encuadre inicial es más amplio (ciudadelas vecinas y costa).
- Pendiente: iPhone/1080p real y kiosco (#71).
