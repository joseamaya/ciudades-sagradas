# Kuélap v0.2 — QA desktop headless

Fecha: 8 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1920×1080 emulado (`chromium-desktop-1080p`).
No certifica hardware real ni FPS de GPU física.

| LOD | Calls | Tris | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 13 | 205.840 | 192 MB | 4499 ms | 0 |
| 1 | 12 | 75.690 | 80 MB | 883 ms | 0 |

- Además, `chromium-desktop-1600`: todas las pruebas de la ciudad (paradas, capas, evidencia, LOD1, cámara, capturas) y la suite `qa:playwright:fast`.
- Draw calls y VRAM estimada no cambian frente a la v0.1 (13/12 calls, 192/80 MB).
- La carga de LOD0 sube de ~1,2 s a ~4,5 s (dos mediciones: 6,1 s y 4,5 s). El tiempo incluye el primer render con sombras, que SwiftShader hace en CPU; la v0.2 tiene más triángulos, más árboles y un encuadre inicial más amplio. Hay que confirmarlo en hardware real.
- Pendiente: Android/iPhone/1080p real y kiosco (#71).
