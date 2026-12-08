# Huacas de Moche — plan 3D v0.1

Fecha: 7 de diciembre de 2026.
Estado: **preview construido; QA de hardware pendiente**.
Alcance: Huaca de la Luna, un tramo del núcleo urbano y la Huaca del Sol conservada.

## Objetivo

Publicar un preview navegable con seis paradas, LOD0/LOD1, cuatro capas y evidencia explícita. La zona hero es la fachada norte escalonada del Templo Viejo; la Huaca del Sol se muestra como está, sin reconstruir lo que destruyó el desvío del río.

## Fuentes y evidencia

- Fachada norte del Templo Viejo: ~95 m de base, ~24 m de altura, siete plataformas (sitio oficial).
- Huaca del Sol: ~345 × 160 m; se conserva cerca de un tercio; altura original estimada.
- Núcleo urbano entre ambas huacas con viviendas, talleres, plazas, calles y canales.
- Afloramiento rocoso integrado al Templo Viejo.
- Dossier completo: [`docs/fuentes/huacas-de-moche.md`](../../fuentes/huacas-de-moche.md).

## Pipeline

```bash
blender --background --python scripts/huacas-de-moche/build_moche_highpoly.py
blender --background blender/huacas-de-moche/moche_highpoly_v0.1.blend \
  --python scripts/huacas-de-moche/build_moche_lod.py -- --lod 0 --out-blend blender/huacas-de-moche/moche_lod0.blend
blender --background blender/huacas-de-moche/moche_highpoly_v0.1.blend \
  --python scripts/huacas-de-moche/build_moche_lod.py -- --lod 1 --out-blend blender/huacas-de-moche/moche_lod1.blend
blender --background blender/huacas-de-moche/moche_lod0.blend \
  --python scripts/huacas-de-moche/export_moche_lod.py -- --out public/cities/huacas-de-moche/model_lod0.glb
blender --background blender/huacas-de-moche/moche_lod1.blend \
  --python scripts/huacas-de-moche/export_moche_lod.py -- --out public/cities/huacas-de-moche/model_lod1.glb --max-texture-size 1024
```

- Escala de escena en metros; `city.json` usa `scale: 0.04`.
- Los frisos son un atlas procedural de cuatro registros (figuras, rombos, gradas y olas) generado con NumPy; sin fotografías.
- Los frisos son quads sueltos en la capa `props`; LOD1 no diezma `props` para no colapsarlos.
- Los LOD intermedios (`moche_lod0/1.blend`) no se versionan.

## Límites

- No se reconstruyen el volumen perdido del Sol, techos, ni la iconografía real de los frisos.
- No se modela el Templo Nuevo en detalle ni toda la extensión urbana.
- La QA de hardware real no está cerrada: `qa: partial`.

## Criterios de aceptación

- [x] Dossier, cobertura y plan 3D.
- [x] GLB LOD0/LOD1 con `extras.layer` y Draco.
- [x] Seis paradas y cuatro capas.
- [x] `hero.jpg` propio y `city.json` coherente con el índice.
- [x] `npm run validate`, `npm run build` y `npm run bench`.
- [ ] QA móvil/1080p/kiosco en hardware real.
