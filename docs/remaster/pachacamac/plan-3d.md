# Pachacamac — plan 3D v0.1

Fecha: 7 de diciembre de 2026.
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
