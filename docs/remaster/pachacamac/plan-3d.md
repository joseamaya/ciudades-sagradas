# Pachacamac — plan 3D v0.2

Fecha: 7 de diciembre de 2026; v0.2 el 8 de diciembre de 2026.
Estado: **preview construido; QA de hardware pendiente**.
Alcance: núcleo monumental (Templo del Sol, Templo Viejo, Templo Pintado, Plaza de los Peregrinos, Acllawasi, primera muralla, calle Norte-Sur y una pirámide con rampa).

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
- Murales: atlas procedural de cuatro registros (figuras, peces, plantas, olas); sin fotografías.

## Siguiente versión

- Consultar el levantamiento con dron del Ministerio de Cultura (2020) y ajustar posiciones y dimensiones.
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
