# Visor — alineación con el render

## Objetivo

Acercar el aspecto del visor web al render de Blender del remaster y corregir la cámara inicial, que estaba en el lado opuesto de la Pirámide Mayor.

## Cambios aplicados

- **Color management:** ACES Filmic → **AgX**, con exposición ajustada.
- **Ambiente:** mapa de entorno PMREM generado desde el cielo; `scene.environmentIntensity` por hora del día.
- **Sol:** dirección invertida para coincidir con la luz clave de Blender; luz cálida más intensa y relleno neutro.
- **Sombras:** `PCFShadowMap` (2048 escritorio, 1024 móvil), con shadow map estático que se refresca al cargar, cambiar hora o capas.
- **Cámara inicial:** equivalente a `CAM-Caral_RTS_Hero` de Blender, desde el sur, con `fov` vertical 25,4°.
- **Rango de cámara:** `near`/`far` se ajustan por ciudad al cargar (0,3 y ≈299 en Caral), reduciendo la relación de profundidad de 1:10.000 a ≈1:1.000; pendiente de verificación Android (#60).
- **Ciclo de vida:** `dispose()` libera el contexto WebGL con `forceContextLoss()`, `load()` aborta si el visor se destruyó durante la carga y ambos protegen los callbacks tardíos (#61, #62).
- **Encuadre:** objetivo desplazado para que la Pirámide Mayor quede a la izquierda del panel de ficha.
- **Recorrido:** stops 2–5 recentrados desde el sur; Plaza Circular y Anfiteatro reencuadrados.
- **Móvil:** FOV responsivo en vertical (hasta 60°) y pixel ratio 1,25 para que la ciudad no quede recortada sin castigar de más la GPU.
- **Materiales:** culling en sólidos; doble cara solo en vegetación/totora/algodón/agua/fuego. Agua sin transmisión para evitar la pasada extra de Three.js.
- **Entorno:** cielos y PMREM cacheados por hora; cambiar de luz no regenera todo cada vez.
- **Diagnóstico:** `?debug=1` muestra LOD, draw calls, triángulos, texturas, FPS y carga; `?qa=1` expone la API sin overlay para tests y benchmark; `?noground=1` y `?noshadows=1` permiten aislar suelo/sombras.
- **Suelo del visor:** color de arena ajustado al material del remaster.

## Capturas

- `viewer-before.webp`: cámara antigua y ACES.
- `viewer-after.webp`: cámara sur, AgX y PMREM, luz de amanecer.
- `viewer-dusk.webp`: misma cámara, preset atardecer.
- `viewer-tour-03.webp`: Plaza Circular.
- `viewer-tour-05.webp`: conjunto del Anfiteatro.
- `viewer-mobile.webp` y `viewer-mobile-panel.webp`: 390×844.
- `viewer-kiosk.webp`: 1920×1080 con `?kiosk=1`.

## Resultado

- El GLB del remaster carga en el visor.
- La Pirámide Mayor queda visible fuera del panel.
- Los seis stops del recorrido se probaron en escritorio y móvil emulado; el kiosco queda congelado.
- El suelo ya no presenta la retícula del pase anterior.
- La luz cálida y el ambiente del cielo se acercan más al render de Blender.

## Limitaciones

- Los stops están revisados, pero falta validación en hardware real y una pasada de arte final.
- El panel de ficha sigue ocupando el lado derecho en escritorio.
- El terreno, las colinas y la vegetación usan los materiales procedurales del remaster; no queda material del piloto.
- El encuadre hero y la luz de atardecer definitivos aún requieren una pasada de arte.
- Caral v2 está publicado con LOD0/LOD1 y Draco; la escala 0,08 se mantiene como diorama y la 1.0 queda fuera.
- El ajuste de `near`/`far` no cierra la incidencia Android #10; requiere verificación en hardware real.

## Probar

```bash
npm run build
npm run serve
# http://127.0.0.1:4173/?lod=0#/ciudad/caral
# http://127.0.0.1:4173/?lod=1#/ciudad/caral
```

La caché de servicio actual se genera por hash en build; `v7` era la versión del release de Caral v2. El visor cachea el LOD cargado, no el fallback v1.
