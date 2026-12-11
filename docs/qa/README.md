# Registro de QA del atlas

Actualizado: 5 de noviembre de 2026.
Protocolo: [`../estandares/qa-hardware.md`](../estandares/qa-hardware.md). Base de producción: `https://joseamaya.github.io/ciudades-sagradas/`.
Revisión funcional automatizada: [`revision-playwright.md`](./revision-playwright.md).
Auditoría de calidad desktop: [`auditoria-calidad-desktop-2026-10-31.md`](./auditoria-calidad-desktop-2026-10-31.md).
Revisión desktop con Playwright: [`revision-playwright-desktop-2026-11-05.md`](./revision-playwright-desktop-2026-11-05.md).
Revisión de iluminación de Chavín: [`revision-iluminacion-chavin-2026-11-05.md`](./revision-iluminacion-chavin-2026-11-05.md).
Revisión de atmósfera de Aypate: [`revision-atmosfera-aypate-2026-11-05.md`](./revision-atmosfera-aypate-2026-11-05.md).

Este registro guarda los informes reales de `?debug=1`. No se marca un resultado como aprobado sin dispositivo, navegador, GPU, LOD, viewport y JSON completo.

## Reglas

- Un informe = un escenario. No mezclar LOD0 y LOD1 en el mismo JSON.
- Guardar el JSON completo en `docs/qa/resultados/` con nombre `YYYY-MM-DD_<ciudad>_<dispositivo>_<lod>[_<flags>].json`.
- Anotar aparte lo que el JSON no captura: paradas recorridas, capas, luces, PWA instalada, offline, 10 minutos y percepción visual.
- Un `pass` de producto no es un `pass` de rendimiento.
- Si falta GPU, navegador o viewport, el resultado es **parcial**, no aprobado.
- No se declara 1080p si la pantalla física no es 1080p.


## Playwright

```bash
npm run qa:playwright          # todos los proyectos por defecto (incluye 1080p emulado)
npm run qa:playwright:review   # Chromium desktop + Firefox + Chromium mobile (nightly)
npm run qa:playwright:review:chromium  # solo Chromium desktop + mobile
xvfb-run -a npm run qa:playwright:review:firefox  # Firefox con WebGL por software
npm run qa:playwright:chromium # solo Chromium desktop 1600×900
npm run qa:playwright:pr       # gate de PR: 24 pruebas rápidas
npm run qa:playwright:smoke    # gate de main/Pages: 47 pruebas en Chromium desktop
npm run qa:playwright:webkit   # opcional; requiere dependencias del host
npm run qa:playwright:desktop-review:1600
npm run qa:playwright:desktop-review:1080
```

Los artefactos quedan en `qa-output/` (ignorado por git) y el informe HTML en `playwright-report/`. Los JSON seleccionados se copian a `docs/qa/resultados/playwright/`.

Playwright arranca su propio servidor en `4175` y no reutiliza servidores existentes, para no confundirse con otro proyecto que ocupe `4173`. `PLAYWRIGHT_PORT` cambia el puerto y `PLAYWRIGHT_BASE_URL` permite usar un servidor externo. El preview público sigue en `4173`.

La suite incluye `lazy-viewer.spec.js`: verifica que el catálogo no descarga el visor, que una ciudad sí lo carga y que un fallo del chunk muestra el estado recuperable. Los tests acceden a `window.__ciudadesSagradas` con `?qa=1`; sin `?debug` ni `?qa` la API no se expone en producción.

CI ejecuta `qa:playwright:pr` en cada PR: 24 pruebas rápidas (atlas, LOD1, lazy-viewer, QA API, service worker, render bajo demanda, offline, carga cancelada, fallback y navegador sin WebGL). El workflow de Pages ejecuta `validate` + smoke completo en `main` antes de desplegar: 47 pruebas, incluidas accesibilidad, cámara, ciclo de vida y fallback del visor. La suite completa de Chromium desktop (87 pruebas, incluida `desktop-review.spec.js`) y la revisión multi-navegador quedan en el workflow manual y en el nightly.

El workflow `.github/workflows/nightly.yml` ejecuta cada noche dos jobs en paralelo: `qa:playwright:review:chromium` (Chromium desktop y mobile) y `qa:playwright:review:firefox`. Firefox headless solo crea contextos WebGL con un servidor X, así que corre bajo `xvfb-run` con Mesa llvmpipe. `QA_REQUIRE_WEBGL=1` hace que una prueba falle, en vez de saltarse, si el navegador no expone WebGL. El workflow manual `.github/workflows/qa-playwright.yml` ejecuta la suite completa de Chromium desktop (87 pruebas) y sube los artefactos.

WebKit no está activo por defecto: en este host faltan dependencias del sistema. Requiere `sudo npx playwright install-deps` o las librerías `libavif16`, `libgav1-1`, `libyuv0` y `libjxl0.8`. Playwright headless no certifica FPS ni GPU reales.

## Resultados recibidos

| Fecha | Ciudad | Escenario | Dispositivo / GPU | Navegador | LOD | Viewport | FPS | Frame | Calls | Tris | Texturas | Carga | PWA / offline | Issues | Estado | JSON |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|
| 2026-10-30 | Caral | Desktop GPU integrada | Intel RPL-S (Mesa) | Chrome 139 / Linux | 0/1 | 1600×900 | 58–60 | 16,6–17,3 ms | 31–44 | 56.332–230.800 | 208–373,3 MB | Offline y standalone probados | 0 | **Desktop 1600×900 completo**; faltan 1080p y móvil | [`JSON`](./resultados/2026-10-30-caral-desktop-intel-lod0.json) |
| 2026-10-31 | Chavín v0.7 | Desktop GPU integrada | Intel RPL-S (Mesa) | Chrome 139 / Linux | 0/1 | 1600×900 | 60,0 | 16,7 ms | 19/16 | 42.842–249.942 | 72,0–136,0 MB | No probado en esta pasada | 0 | **Desktop 1600×900 v0.7 completo**; móvil/1080p pendientes | [`JSON`](./resultados/chavin-v07-desktop-2026-10-31/desktop.json) |
| 2026-11-04 | Chan Chan v0.1 | Desktop headless (CI) | SwiftShader / Chromium | Chrome 139 / Linux | 0/1 | 1280×720 | 0 (render on demand) | — | 14/13 | 27.192–156.624 | 64–208 MB | 1326/915 ms | No probado | 0 | **LOD0/LOD1 OK**; QA móvil/1080p pendiente | [`JSON`](./resultados/chan-chan-v01-desktop-2026-11-04/chan-chan-lod0.json) |
| 2026-11-04 | Wari v0.1 | Desktop headless (CI) | SwiftShader / Chromium | Chrome 139 / Linux | 0/1 | 1280×720 | 0 (render on demand) | — | 15/13 | 26.224–158.216 | 80–176 MB | 920/665 ms | No probado | 0 | **LOD0/LOD1 OK**; QA móvil/1080p pendiente | [`JSON`](./resultados/wari-v01-desktop-2026-11-04/wari-lod0.json) |
| 2026-11-05 | Atlas desktop | Revisión Playwright | SwiftShader / Chromium + Firefox | Chrome/Firefox Linux | 0/1 | 1600×900 + 1920×1080 emulado | — | — | 13–45 | 26.224–249.942 | 40–373,3 MB | — | No probado | 0 | **84/84 Chromium; 32/32 Firefox; 0 errores** | [`Informe`](./revision-playwright-desktop-2026-11-05.md) |
| 2026-11-05 | Caral v2 | Repaso LOD1 tras optimización | SwiftShader / Chromium | Chrome 156 / Linux | 1 | 1600×900 | 0 (render on demand) | — | 31 | 56.332 | 40 MB | 335 ms | No probado | 0 | **LOD1 regenerado**; informe QA alineado con el GLB | [`JSON`](./resultados/desktop-review-2026-11-05/chromium-desktop-1600_caral-lod1.json) |
| 2026-10-31 | Atlas | Calidad desktop | Intel RPL-S (Mesa) | Chromium + Firefox / Linux | — | 1600×900 y 1920×1080 emulado | — | — | — | — | — | — | 0 | **Auditoría desktop completa**; móvil/kiosco/1080p real pendientes | [`Informe`](./auditoria-calidad-desktop-2026-10-31.md) |
| 2026-12-11 | Pachacamac v0.4 | Desktop headless (CI) | SwiftShader / Chromium | Chrome 159 / Linux | 0/1 | 1600×900 | 0 (render on demand) | — | 17/16 | 58.940–159.942 | 128–320 MB | 3340/364 ms | No probado | 0 | **LOD0/LOD1 OK**; planimetría por edificio con alzados esquemáticos; hardware real pendiente | [`JSON`](./resultados/pachacamac-v04-desktop-2026-12-11/chromium-desktop-1600_pachacamac-lod0.json) |

Lectura: el equipo es una GPU integrada Intel, no dedicada. A 1600×900 las cuatro ciudades iniciales sostienen ~58–60 fps en LOD0/LOD1; Chan Chan y Wari v0.1 se midieron en headless y quedan pendientes de hardware real. La revisión del 5 de noviembre sumó 84/84 en Chromium desktop y 32/32 en Firefox desktop. Caral pasó flags, offline, standalone y 10 minutos con heap estable. Chavín v0.7 se repitió tras el pase de valle y la revisión visual: 59,8/60,0 fps, 19/16 calls y 0 errores. No certifica 1080p ni móvil. La auditoría desktop añade regresión Chromium/Firefox, accesibilidad, movimiento reducido y fallo recuperable de GLB; 1080p es emulación, no hardware. Detalle: [`resultados/desktop-2026-10-30/`](./resultados/desktop-2026-10-30/) y [`resultados/chavin-v07-desktop-2026-10-31/`](./resultados/chavin-v07-desktop-2026-10-31/).

## Matriz pendiente

### Escritorio actual (Intel RPL-S, Chrome/Linux, 1600×900)

| Escenario | URL | Estado | JSON |
|---|---|---|---|
| Caral LOD0 | `?debug=1&lod=0#/ciudad/caral` | Hecho | [`JSON`](./resultados/desktop-2026-10-30/caral-lod0.json) |
| Caral LOD1 | `?debug=1&lod=1#/ciudad/caral` | Hecho | [`JSON`](./resultados/desktop-2026-10-30/caral-lod1.json) |
| Caral sin suelo | `?debug=1&lod=0&noground=1#/ciudad/caral` | Hecho | [`JSON`](./resultados/desktop-2026-10-30/caral-flags-noground.json) |
| Caral sin sombras | `?debug=1&lod=0&noshadows=1#/ciudad/caral` | Hecho | [`JSON`](./resultados/desktop-2026-10-30/caral-flags-noshadows.json) |
| Caral sin suelo ni sombras | `?debug=1&lod=0&noground=1&noshadows=1#/ciudad/caral` | Hecho | [`JSON`](./resultados/desktop-2026-10-30/caral-flags-noground-noshadows.json) |
| Caral standalone/app | Abrir en modo app | Hecho | [`JSON`](./resultados/desktop-2026-10-30/caral-standalone-lod0.json) |
| Caral offline | Cargar online, esperar caché, modo avión y recargar | Hecho | [`JSON`](./resultados/desktop-2026-10-30/caral-offline-lod0.json) |
| Caral 10 minutos | Escena quieta con órbitas suaves; informe final | Hecho | [`JSON`](./resultados/desktop-2026-10-30/caral-long-session-lod0.json) |
| Chavín LOD0 v0.7 | `?debug=1&lod=0#/ciudad/chavin` | Hecho | [`JSON`](./resultados/chavin-v07-desktop-2026-10-31/desktop.json) |
| Chavín LOD1 v0.7 | `?debug=1&lod=1#/ciudad/chavin` | Hecho | [`JSON`](./resultados/chavin-v07-desktop-2026-10-31/desktop.json) |
| Aypate LOD0 | `?debug=1&lod=0#/ciudad/aypate` | Hecho | [`JSON`](./resultados/desktop-2026-10-30/aypate-lod0.json) |
| Aypate LOD1 | `?debug=1&lod=1#/ciudad/aypate` | Hecho | [`JSON`](./resultados/desktop-2026-10-30/aypate-lod1.json) |
| Narihualá v0.2 LOD0 | `?debug=1&lod=0#/ciudad/narihuala` | Hecho en v0.2 | [`JSON`](./resultados/desktop-2026-10-30/narihuala-lod0.json) |
| Narihualá v0.2 LOD1 | `?debug=1&lod=1#/ciudad/narihuala` | Hecho en v0.2 | [`JSON`](./resultados/desktop-2026-10-30/narihuala-lod1.json) |
| Narihualá v0.3 LOD0 | Chromium headless / SwiftShader 1600×900 | Hecho; no hardware real | [`JSON`](./resultados/narihuala-v03-desktop-2026-12-11/chromium-desktop-1600_narihuala-lod0.json) |
| Narihualá v0.3 LOD1 | Chromium headless / SwiftShader 1600×900 | Hecho; no hardware real | [`JSON`](./resultados/narihuala-v03-desktop-2026-12-11/chromium-desktop-1600_narihuala-lod1.json) |
| Pachacamac v0.4 LOD0 | Chromium headless / SwiftShader 1600×900 | Hecho; no hardware real | [`JSON`](./resultados/pachacamac-v04-desktop-2026-12-11/chromium-desktop-1600_pachacamac-lod0.json) |
| Pachacamac v0.4 LOD1 | Chromium headless / SwiftShader 1600×900 | Hecho; no hardware real | [`JSON`](./resultados/pachacamac-v04-desktop-2026-12-11/chromium-desktop-1600_pachacamac-lod1.json) |
| Chan Chan LOD0 | `?debug=1&lod=0#/ciudad/chan-chan` | Hecho | [`JSON`](./resultados/chan-chan-v01-desktop-2026-11-04/chan-chan-lod0.json) |
| Chan Chan LOD1 | `?debug=1&lod=1#/ciudad/chan-chan` | Hecho | [`JSON`](./resultados/chan-chan-v01-desktop-2026-11-04/chan-chan-lod1.json) |
| Wari LOD0 | `?debug=1&lod=0#/ciudad/wari` | Hecho | [`JSON`](./resultados/wari-v01-desktop-2026-11-04/wari-lod0.json) |
| Wari LOD1 | `?debug=1&lod=1#/ciudad/wari` | Hecho | [`JSON`](./resultados/wari-v01-desktop-2026-11-04/wari-lod1.json) |

### Móvil real

| Escenario | Android/Chrome | iPhone/Safari |
|---|---|---|
| Caral LOD1 + 6 paradas | Pendiente | Pendiente |
| Caral `?noground=1` / `?noshadows=1` | Pendiente; incidencia `CARAL-ANDROID-GROUND-001` | Pendiente |
| Caral PWA + offline | Pendiente | Pendiente |
| Caral 10 minutos | Pendiente | Pendiente |
| Chavín LOD1 | Pendiente | Pendiente |
| Aypate LOD1 | Pendiente | Pendiente |
| Narihualá LOD1 | Pendiente | Pendiente |

### 1080p real

Pendiente de hardware. La revisión del 5 de noviembre ejecutó 1920×1080 **emulado** para Chan Chan/Wari (4/4), pero no certifica FPS ni una pantalla física 1080p.

## Secuencia de captura

### A. Caral en escritorio

1. Abrir `https://joseamaya.github.io/ciudades-sagradas/?debug=1&lod=0#/ciudad/caral`.
2. Comprobar que el LOD es `0` y que el panel muestra GPU y WebGL.
3. Pulsar **Copiar informe QA**.
4. Repetir con `?lod=1`.
5. Repetir con `?noground=1`, `?noshadows=1` y la combinación.
6. Instalar la PWA, abrirla y repetir LOD0.
7. Cargar online, esperar a que el modelo quede en caché, activar modo avión y recargar.
8. Dejar la escena 10 minutos y capturar el informe final.

### B. Chavín, Aypate y Narihualá en escritorio

1. Abrir cada ciudad con `?debug=1&lod=0#/ciudad/<id>`.
2. Recorrer las seis paradas y probar las cuatro luces y las cuatro capas.
3. Copiar el informe QA.
4. Repetir con `?lod=1`.
5. Guardar cada JSON con el nombre acordado.

### C. Móvil real

1. Android/Chrome: Caral LOD1, `?noground=1`, `?noshadows=1`, combinación, PWA, offline y 10 minutos.
2. iPhone/Safari: el mismo recorrido; usar **Copiar informe QA** y guardar el JSON en Notas o Archivos si el portapapeles falla.
3. Anotar modelo, versión de SO, navegador y GPU si está disponible.
4. No cerrar `CARAL-ANDROID-GROUND-001` hasta completar la matriz.

### D. Revisión desktop automatizada

1. `npm run qa:playwright:desktop-review:1600` recorre las seis ciudades, seis paradas, capas y luces, y guarda hero + paradas.
2. `npm run qa:playwright:desktop-review:1080` repite Chan Chan/Wari en LOD0/LOD1 a 1920×1080 emulado.
3. Los JSON quedan en `qa-output/qa-reports/` y las capturas en `qa-output/qa-shots/`.
4. Copiar solo la selección usada como evidencia a `docs/qa/resultados/` y `docs/qa/capturas/`.
5. No presentar la pasada como certificación de GPU real ni de FPS.

## Cómo guardar un resultado

1. Copiar el JSON del botón.
2. Guardarlo como `docs/qa/resultados/YYYY-MM-DD_<ciudad>_<dispositivo>_<lod>[_<flags>].json`.
3. Añadir una fila a la tabla de resultados con el enlace al archivo.
4. Si el resultado cambia el estado de una ciudad, actualizar `docs/estandares/auditoria-ciudades.md`, `docs/estado.md` y el `qa` de `city.json` en el mismo PR.
5. No cambiar `maturity` ni `evidence` por un resultado de rendimiento.

## Criterio de cierre por ciudad

- Escritorio LOD0 y LOD1.
- Móvil real en LOD1.
- PWA instalada y offline.
- Seis paradas, cuatro luces y cuatro capas.
- 10 minutos sin errores ni crecimiento anómalo.
- 1080p real si el gate lo exige.
- JSON, captura o vídeo y dispositivo/GPU documentados.
