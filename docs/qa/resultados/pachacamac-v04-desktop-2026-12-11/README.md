# Pachacamac v0.4 — QA desktop headless

Fecha: 11 de diciembre de 2026.
Escenario: Chromium headless / SwiftShader, 1600×900 (`chromium-desktop-1600`).
**No certifica hardware real ni FPS de GPU física.**

| LOD | Draw calls | Triángulos | Texturas | Carga | Errores |
|---|---:|---:|---:|---:|---:|
| 0 | 17 | 159.942 | 320 MB | 3.340 ms | 0 |
| 1 | 16 | 58.940 | 128 MB | 364 ms | 0 |

- Chromium desktop headless: revisión LOD0/LOD1 (seis paradas, capas, luces y captura) e informe QA: **sin errores de consola**.
- `npm run qa:playwright:chromium`: **126/126 pruebas** en Chromium 1600×900 (la pasada se cortó por timeout del runner tras 122 pruebas; las 4 restantes se ejecutaron aparte y pasaron). Incluye Pachacamac LOD0/LOD1, recorrido, cámara, 1080p emulado y captura.
- Benchmark completo (`npm run bench -- --city pachacamac --qa`): LOD0/LOD1, presets, seis cámaras, mobile-auto, fallback sin LOD0, offline, panel móvil simulado y kiosco; sin errores de consola salvo el 404 esperado al bloquear LOD0. Capturas en `/tmp/opencode/pachacamac-bench-v0.4`.
- `npm run validate`: OK; `npm test`: 34/34.
- La escena v0.4 usa trazas simplificadas de las planimetrías de 2020. La altura y el espesor de los muros son esquemáticos; no se reconstruyen alzados, cubiertas ni iconografía mural.
- Pendiente: QA en hardware real, 1080p físico, móvil y kiosco; no se declara `released`.

Informes QA: [`chromium-desktop-1600_pachacamac-lod0.json`](./chromium-desktop-1600_pachacamac-lod0.json) y [`chromium-desktop-1600_pachacamac-lod1.json`](./chromium-desktop-1600_pachacamac-lod1.json).
