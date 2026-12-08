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

## v0.2 (8 de diciembre de 2026)

La v0.1 situaba la Huaca del Sol al oeste de la Luna y alineada con los ejes, el río a menos de 700 m y Cerro Blanco como un cono bajo; el terreno era un arenal uniforme, el núcleo urbano una retícula de recintos iguales con una avenida gris, y ante la fachada había un estrado blanco. La v0.2 corrige la implantación con OpenStreetMap (ODbL, consulta Overpass del 8 de diciembre de 2026):

- **Marco:** se conserva el de la v0.1. Las coordenadas OSM se convierten a metros desde el centroide del contorno de la Huaca de la Luna (lat −8,13442, lon −78,99043) y pasan a escena como (x + 200, y + 10); x al este, y al norte.
- **Huaca del Sol:** contorno conservado de OSM (~238 × 153 m), girado unos 61° respecto al este. El corte del río queda en el lado oeste-noroeste, con la muesca norte del contorno. La huella original estimada (~345 × 160 m, inferida) se marca a ras de suelo en la capa de referencia, sin postes.
- **Cerro Blanco:** cumbre en la posición OSM, unos 740 m al sureste de la Luna; macizo esquemático de cuatro lóbulos (~330 m sobre el llano) con la Luna al pie de la ladera.
- **Río Moche y campiña:** curso de OSM a 1,5–2 km al noroeste; entre el complejo y el río, chacras pintadas en la textura (parcelario inferido).
- **Terreno:** malla de 3,7 × 3,7 km con una sola textura pintada en coordenadas de mundo (2048 px, ~1,8 m/px): arenal, cascajo dentro del contorno del complejo, calles apisonadas y sendero de visita, chacras, monte ribereño, roca y ladera arenosa clara del cerro (interpretativa).
- **Núcleo urbano:** franja inferida entre la plaza de la Luna y la cara este del Sol, dentro del contorno del complejo; 68 recintos de 14–34 m, unos con muros bajos y divisiones, otros arrasados hasta los cimientos hacia los bordes. Sin avenida ni canal.
- **Huaca de la Luna:** se reutiliza la geometría de la v0.1 sin el estrado ni las gradas blancas ante la fachada.
- **Frisos:** el atlas procedural se atenúa (menos saturación, tono tierra) y se añade desgaste por manchas; los enlucidos claros se oscurecen.
- **Presupuesto:** LOD0 180.946 tris (2.572.944 B); LOD1 52.638 tris (778.648 B). LOD1 diezma el terreno al 0,32 y la ciudad al 0,40; `props` no se diezma.
- **Portada:** render de la cámara `CAM-Moche_Hero` con `scripts/huacas-de-moche/render_moche_hero.py` (look AgX de contraste medio-alto, exposición −0,25, huella de referencia oculta).

```bash
blender --background --python scripts/huacas-de-moche/build_moche_highpoly_v0_2.py
blender --background blender/huacas-de-moche/moche_highpoly_v0.2.blend \
  --python scripts/huacas-de-moche/build_moche_lod.py -- --lod 0 --out-blend blender/huacas-de-moche/moche_lod0.blend
blender --background blender/huacas-de-moche/moche_highpoly_v0.2.blend \
  --python scripts/huacas-de-moche/build_moche_lod.py -- --lod 1 --out-blend blender/huacas-de-moche/moche_lod1.blend
blender --background blender/huacas-de-moche/moche_lod0.blend \
  --python scripts/huacas-de-moche/export_moche_lod.py -- --out public/cities/huacas-de-moche/model_lod0.glb
blender --background blender/huacas-de-moche/moche_lod1.blend \
  --python scripts/huacas-de-moche/export_moche_lod.py -- --out public/cities/huacas-de-moche/model_lod1.glb --max-texture-size 1024
blender --background blender/huacas-de-moche/moche_highpoly_v0.2.blend \
  --python scripts/huacas-de-moche/render_moche_hero.py -- /tmp/moche_hero.png
```

La escena v0.1 (`moche_highpoly_v0.1.blend` y `build_moche_highpoly.py`) se conserva; `build_moche_lod.py` parte ahora de la v0.2.
