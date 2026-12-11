# Narihualá v0.3 — QA desktop headless

Fecha: 11 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1600×900 (`chromium-desktop-1600`).
**No certifica hardware real ni FPS de GPU física.**

| LOD | Draw calls | Triángulos | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 14 | 117.420 | 96 MB | 343 ms | 0 |
| 1 | 13 | 25.347 | 48 MB | 289 ms | 0 |

- Chromium desktop headless: revisión LOD0 (seis paradas, capas, luces y captura) + carga/informe LOD1: **2/2 pruebas**.
- Suite rápida `npm run qa:playwright:pr`: **36/36** en Chromium 1600×900, incluida la ficha de Narihualá v0.3 y su recorrido; no certifica hardware físico.
- Benchmark completo (`npm run bench -- --city narihuala --qa`): LOD0/LOD1, presets, seis cámaras, mobile-auto, fallback, offline, panel móvil simulado y kiosco; sin errores de consola. Capturas auxiliares en `/tmp/opencode/narihuala-v03-bench-final2`.
- `npm run validate`: OK; informa la desviación del objetivo de triángulos LOD0 como advertencia.
- La escena v0.3 no representa escalinatas. Las rampas documentadas se dejan sin dibujar, pues las fuentes públicas no resuelven su ubicación ni cotas.
- LOD0 queda por debajo del objetivo orientativo del estándar tras retirar geometría no sustentada; no se añadió detalle especulativo para compensarlo.
- Pendiente: QA en hardware real, 1080p, móvil y kiosco; plano arqueológico sectorial.

Informes QA: [`chromium-desktop-1600_narihuala-lod0.json`](./chromium-desktop-1600_narihuala-lod0.json) y [`chromium-desktop-1600_narihuala-lod1.json`](./chromium-desktop-1600_narihuala-lod1.json).
