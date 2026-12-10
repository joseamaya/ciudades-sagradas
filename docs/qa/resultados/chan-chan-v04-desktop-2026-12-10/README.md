# Chan Chan v0.4 — QA desktop headless

Fecha: 10 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1920×1080 emulado (`chromium-desktop-1080p`).
No certifica hardware real ni FPS de GPU física.

| LOD | Calls | Tris | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 13 | 189.036 | 250,7 MB | 1174 ms | 0 |
| 1 | 11 | 66.117 | 74,7 MB | 309 ms | 0 |

- Pruebas de Chan Chan en `chromium-desktop-1600` y `chromium-desktop-1080p`: 20/20 (paradas, capas, evidencia, LOD1, rango de cámara, capturas y revisión 1080p).
- Frente a la v0.3: los triángulos bajan de 201.426 a 189.036 (LOD0) y de 70.671 a 66.117 (LOD1); los draw calls, de 16 a 13 y de 13 a 11; la carga de LOD0, de 2,3 s a 1,2 s. Las texturas no cambian.
- Cámara de la parada 1 comprobada en el visor con `?qa=1`: coincide con `city.json`.
- Pendiente: Android/iPhone/1080p real y kiosco (#71).
