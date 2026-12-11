# Pachacamac — plan 3D v0.4

Fecha: 7 de diciembre de 2026; v0.2 el 8 de diciembre; v0.3 el 9 de diciembre; v0.4 el 11 de diciembre de 2026.
Estado: **preview construido; QA de hardware pendiente**.
Alcance: núcleo monumental (Templo del Sol, Templo Viejo, Templo Pintado, Plaza de los Peregrinos, Acllawasi, primera muralla, calle Norte-Sur y pirámides con rampa 1 y 2).

## Fuentes y medidas usadas

- Templo del Sol: planta trapezoidal ~48.000 m², ~20 m de altura, plataformas de 2, 4 y 7 m, en el extremo suroeste sobre el promontorio más alto ([Mincul](https://mnaahp.cultura.pe/santuario-arqueologico/conservacion/templo-del-sol)). Cinco plataformas y frente oeste con hornacinas (fuentes secundarias).
- Templo Viejo: 150 × 123 × 20 m; patio de 60 × 50 m (Franco y Paredes 2005, citado en fuente secundaria).
- Templo Pintado: ~100 × 50 m; terrazas de ~1 m; murales en el frente noroeste (Ravines; Uhle 1903, citados en fuente secundaria).
- Pirámides con rampa: catorce según Eeckhout (2003), dieciséis según otras fuentes; rampa de la pirámide III-B de 10 × 3,4 m (Eeckhout 1999).
- Sitio a medio kilómetro del océano, en la margen derecha del Lurín (Eeckhout 2003).
- Dossier completo: [`docs/fuentes/pachacamac.md`](../../fuentes/pachacamac.md).

## Pipeline

```bash
blender --background --python scripts/pachacamac/build_pachacamac_highpoly.py
blender --background blender/pachacamac/pachacamac_highpoly_v0.1.blend \
  --python scripts/pachacamac/build_pachacamac_lod.py -- --lod 0 --out-blend blender/pachacamac/pachacamac_lod0.blend
blender --background blender/pachacamac/pachacamac_highpoly_v0.1.blend \
  --python scripts/pachacamac/build_pachacamac_lod.py -- --lod 1 --out-blend blender/pachacamac/pachacamac_lod1.blend
blender --background blender/pachacamac/pachacamac_lod0.blend \
  --python scripts/pachacamac/export_pachacamac_lod.py -- --out public/cities/pachacamac/model_lod0.glb
blender --background blender/pachacamac/pachacamac_lod1.blend \
  --python scripts/pachacamac/export_pachacamac_lod.py -- --out public/cities/pachacamac/model_lod1.glb --max-texture-size 1024
```

- Reutiliza utilidades de `scripts/huacas-de-moche/build_moche_highpoly.py` (heightfields, frisos, muros) y de Aypate (materiales procedurales).
- Escala de escena en metros; `city.json` usa `scale: 0.03`.
- El promontorio es una malla de 4 m aparte del terreno de 12 m para que la roca no se vea a manchas.
- Murales: el atlas procedural de v0.1–v0.3 se retiró en la v0.4 porque la planimetría de 2020 no documenta motivos; no se usa iconografía de otras fuentes.

## Siguiente versión

- Contrastar el detalle de las trazas con nuevas planimetrías o alzados publicados; no inventar alturas ni elementos no medidos.
- QA de hardware real (#71).

## Criterios de aceptación

- [x] Dossier, cobertura y plan 3D.
- [x] GLB LOD0/LOD1 con `extras.layer` y Draco.
- [x] Seis paradas y cuatro capas.
- [x] `hero.jpg` propio y `city.json` coherente con el índice.
- [x] `npm run validate`, `npm run build` y `npm run bench`.
- [ ] QA móvil/1080p/kiosco en hardware real.

## v0.2 (8 de diciembre de 2026)

Script: `scripts/pachacamac/build_pachacamac_highpoly_v0_2.py` → `blender/pachacamac/pachacamac_highpoly_v0.2.blend`. La v0.1 se conserva en `build_pachacamac_highpoly.py`.

- **Posiciones:** consulta Overpass a OpenStreetMap (ODbL). Se toman la línea de costa, el curso del Lurín, el contorno de la zona arqueológica y los marcadores del Templo del Sol (origen), Templo Pintado (40, 266 m), Templo Viejo (205, 357 m), Acllawasi (−401, 666 m), pirámides con rampa 1 (−67, 623 m) y 2 (260, 744 m) y Conjunto de Adobitos (−517, 805 m); x al este, y al norte. Son marcadores puntuales: dan la posición, no el contorno ni la orientación.
- **Correcciones:** el Acllawasi estaba al este del Templo del Sol y pasa al noroeste; el Templo Pintado queda al norte y el Templo Viejo al noreste; la costa queda a ~1 km al suroeste y el río al este y sureste, como en OSM. El mar de la v0.1 rodeaba todo el horizonte; ahora solo ocupa el lado suroeste de la costa.
- **Templo del Sol:** promontorio de ~26 m con cima plana y laderas rocosas; zócalo de piedra bajo la primera plataforma (inferido); dos plataformas bajas de adobe erosionado y tres altas con enlucido rojo ocre atenuado; derrumbes al pie.
- **Terreno:** una sola textura de 2048 px pintada en coordenadas de mundo (1,6 m/px): arenal, cascajo dentro de la zona, chacras del valle alineadas con el río, monte ribereño, playa y arena húmeda.
- **Más edificios:** segunda pirámide con rampa detallada, cuatro esquemáticas y el Conjunto de Adobitos; la Plaza de los Peregrinos pasa al noreste del Templo del Sol (inferido) con piso nivelado.
- LOD0 211.840 tris; LOD1 64.192 tris; props sin diezmar.

```bash
blender --background --python scripts/pachacamac/build_pachacamac_highpoly_v0_2.py
blender --background blender/pachacamac/pachacamac_highpoly_v0.2.blend \
  --python scripts/pachacamac/build_pachacamac_lod.py -- --lod 0 --out-blend blender/pachacamac/pachacamac_lod0.blend
blender --background blender/pachacamac/pachacamac_highpoly_v0.2.blend \
  --python scripts/pachacamac/build_pachacamac_lod.py -- --lod 1 --out-blend blender/pachacamac/pachacamac_lod1.blend
blender --background blender/pachacamac/pachacamac_lod0.blend \
  --python scripts/pachacamac/export_pachacamac_lod.py -- --out public/cities/pachacamac/model_lod0.glb
blender --background blender/pachacamac/pachacamac_lod1.blend \
  --python scripts/pachacamac/export_pachacamac_lod.py -- --out public/cities/pachacamac/model_lod1.glb --max-texture-size 1024
```

## v0.3 (9 de diciembre de 2026)

Script: `scripts/pachacamac/build_pachacamac_highpoly_v0_3.py` → `blender/pachacamac/pachacamac_highpoly_v0.3.blend`. Reutiliza materiales, textura del suelo, mar, río y piezas de la v0.2; datos en `scripts/pachacamac/geo_pachacamac.json`.

- **Fuente de planta:** la planimetría general (lám. 105) del levantamiento con dron del Ministerio de Cultura (2020) se georreferenció por semejanza sobre el contorno OSM del sitio (residuo mediano ~7 m). Se leyeron centros, giros y huellas; no se reproduce ninguna lámina. Detalle en [`docs/fuentes/pachacamac.md`](../../fuentes/pachacamac.md#preview-v03-levantamiento-con-dron-de-2020-y-relieve-srtm).
- **Terreno:** SRTM de 30 m (±1,6 km) y 200 m (±4 km), bicúbico; cota absoluta con el mar a 0 m. Bajo cada edificio, una explanada a la cota mediana de su entorno (el SRTM mezcla montículos y suelo en celdas de 30 m); el Templo del Sol apoya a 64 m. El promontorio usa celdas 4 × 4 más finas cosidas a la malla general sin rendijas. El mar se prolonga hasta el horizonte.
- **Orientación:** cada edificio se construye en ejes propios y se gira: Templo del Sol 40°, Pintado 23,5°, Viejo 29,5°, Acllawasi 27°, pirámides con rampa 22°, montículos esquemáticos 25°. El terreno se consulta ya en la posición girada.
- **Templo del Sol:** huella de 166 × 184 m; cinco plataformas de 24 m en total hasta la cima a 88 m (MDE); frente suroeste al mar.
- **Templo Viejo:** pasa de (205, 357) a (175, 195) m, al montículo del plano y del SRTM; 200 × 110 m, cima a ~60 m, plataforma este más baja con recinto hundido y rampa de acceso por el este.
- **Templo Pintado:** diez terrazas hasta ~48 m (MDE).
- **Plaza de los Peregrinos (inferido):** al patio alargado con doble hilera de pilares del plano, al noroeste del Pintado (230 × 70 m).
- **Calles y murallas:** calle Norte-Sur (12 m) y Este-Oeste (14 m) y tramos de la primera y la segunda muralla según el plano; se retiran los trazados inferidos de la v0.2.
- **Cámaras:** nuevas para la portada y las seis paradas; la portada mira al suroeste desde el valle, con el Templo del Sol y el mar al fondo.
- LOD0 188.106 tris; LOD1 56.651 tris (la v0.2 tenía 211.840 y 64.192).
- **Límites:** las plantas internas siguen siendo tipo (inferidas); la Plaza de los Peregrinos es una identificación; las pirámides esquemáticas no corresponden a edificios concretos. Las demás pirámides con rampa del plano (I–IX, XI–XIII), Taurichumpi y la Casa de los Quipus no se modelan.

![Planta del modelo v0.3, vista cenital](./v0.3-planta.webp)

![Vista general v0.3 sobre el relieve SRTM](./v0.3-relieve-srtm.webp)

```bash
blender --background --python scripts/pachacamac/build_pachacamac_highpoly_v0_3.py
blender --background blender/pachacamac/pachacamac_highpoly_v0.3.blend \
  --python scripts/pachacamac/build_pachacamac_lod.py -- --lod 0 --out-blend blender/pachacamac/pachacamac_lod0.blend
blender --background blender/pachacamac/pachacamac_highpoly_v0.3.blend \
  --python scripts/pachacamac/build_pachacamac_lod.py -- --lod 1 --out-blend blender/pachacamac/pachacamac_lod1.blend
blender --background blender/pachacamac/pachacamac_lod0.blend \
  --python scripts/pachacamac/export_pachacamac_lod.py -- --out public/cities/pachacamac/model_lod0.glb
blender --background blender/pachacamac/pachacamac_lod1.blend \
  --python scripts/pachacamac/export_pachacamac_lod.py -- --out public/cities/pachacamac/model_lod1.glb --max-texture-size 1024
blender --background blender/pachacamac/pachacamac_highpoly_v0.3.blend \
  --python scripts/aypate/render_aypate_hero.py -- --out /tmp/pachacamac_hero.png \
  --pos 520 120 140 --target 0 20 55 --lens 30
```

La portada se guarda como JPEG 1600×900, calidad 86.

## v0.4 (11 de diciembre de 2026)

Script: `scripts/pachacamac/build_pachacamac_highpoly_v0_4.py` → `blender/pachacamac/pachacamac_highpoly_v0.4.blend`.

- **Planimetría por edificio:** trazas simplificadas de las hojas impresas 17 (Templo del Sol), 21 (Templo Pintado), 55 y 59 (pirámides con rampa 1 y 2), 91 (Acllawasi) y 95 (Templo Viejo). Se conservan posición y orientación del plano general p. 105, georreferenciado sobre OSM.
- **Leyenda:** el modelo separa muros definidos/expuestos, erosionados y proyectados siguiendo las clases de la fuente. Las trazas son una lectura simplificada, no una digitalización métrica exhaustiva ni una copia de las láminas.
- **Límites verticales:** las hojas consultadas son planimetrías, no alzados muro por muro. La extrusión de las trazas (1,05 m / 0,55 m / 0,28 m según clase) es únicamente gráfica y se marca en los metadatos de los objetos. No se toma como altura arqueológica.
- **Cambios de rigor:** se retiran las hornacinas repetidas, el recinto superior y la escalinata este no verificada del Templo del Sol; los motivos murales, pedestales, patios y rampas tipo del Templo Pintado; los patios, graderías, puquio y cisternas esquemáticos del Acllawasi; y los patios, postes y depósitos tipo de las pirámides con rampa. La descripción de la rampa y el recinto del Templo Viejo se conserva como evidencia textual, con geometría simplificada.
- **Alturas:** los MDE publicados dan máximos de Sol 88 m, Pintado 48,1 m, Viejo 61 m, pirámide 1 35,8 m y pirámide 2 49,5 m. Las tres primeras informan el volumen general; para las pirámides se usa como apoyo la cota baja del MDE, sin reconstruir el desnivel ni la elevación de las plataformas.
- **Resultado:** high-poly 159.942 triángulos (ciudad 62.252; terreno 86.808; props 10.450; escala 432). LOD0 159.942 tris / 2.498.296 bytes; LOD1 58.940 tris / 1.044.252 bytes; ambos GLB usan Draco y tienen 24 imágenes. El render de comprobación se generó en `/tmp/pachacamac_highpoly_v0.4.jpg`; la portada actualizada es `public/cities/pachacamac/hero.jpg`.
- **Validación:** `npm run validate`, `npm run build` y `npm test` correctos (34 tests). Benchmark `npm run bench -- --city pachacamac --qa` completo: LOD0 17 calls / 159.942 tris / 4,7 fps y LOD1 16 calls / 58.940 tris / 6,0 fps en SwiftShader, móvil automático 14 calls / 58.940 tris / 16,5 fps, más las seis paradas, luces, fallback sin LOD0, offline, panel móvil y kiosco; sin errores de consola salvo el 404 esperado al bloquear LOD0. QA Playwright Chromium 1600×900: 126/126 pruebas. Informe en `docs/qa/resultados/pachacamac-v04-desktop-2026-12-11/`. Las cifras son SwiftShader, no GPU física; QA de hardware real pendiente y no se declara `released`.

```bash
blender --background --python scripts/pachacamac/build_pachacamac_highpoly_v0_4.py
blender --background blender/pachacamac/pachacamac_highpoly_v0.4.blend \
  --python scripts/pachacamac/build_pachacamac_lod.py -- --lod 0 --out-blend blender/pachacamac/pachacamac_lod0_v0.4.blend
blender --background blender/pachacamac/pachacamac_highpoly_v0.4.blend \
  --python scripts/pachacamac/build_pachacamac_lod.py -- --lod 1 --out-blend blender/pachacamac/pachacamac_lod1_v0.4.blend
blender --background blender/pachacamac/pachacamac_lod0_v0.4.blend \
  --python scripts/pachacamac/export_pachacamac_lod.py -- --out public/cities/pachacamac/model_lod0.glb
blender --background blender/pachacamac/pachacamac_lod1_v0.4.blend \
  --python scripts/pachacamac/export_pachacamac_lod.py -- --out public/cities/pachacamac/model_lod1.glb --max-texture-size 1024
```
