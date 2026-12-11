# Kuélap — plan 3D v0.1

Fecha: 8 de diciembre de 2026.
Estado: **preview construido; QA de hardware pendiente**.
Alcance: plataforma amurallada (muralla, tres accesos, Pueblo Bajo, Pueblo Alto, Torreón y Tintero).

## Fuentes y medidas usadas

- Muralla de ~600 m de largo y hasta 20 m de alto ([Ministerio de Cultura](https://kuelap.cultura.pe/)); plataforma de 584 × 110 m (fuente secundaria).
- Tres accesos en embudo, dos al este y uno al oeste (Ministerio de Cultura; fuentes secundarias).
- Pueblo Alto con muro de ~11,5 m; Torreón de ~7 m; ~420 estructuras circulares (dossier).
- Tintero: cono truncado invertido de ~5,5 m de alto y ~13,5–13,7 m de diámetro superior ([Andina](https://andina.pe/ingles/noticia-kuelap-conoce-joya-turistica-de-region-amazonas-hoy-abre-sus-puertas-al-turismo-821234.aspx)).
- Dossier completo: [`docs/fuentes/kuelap.md`](../../fuentes/kuelap.md).

## Pipeline

```bash
blender --background --python scripts/kuelap/build_kuelap_highpoly.py
blender --background blender/kuelap/kuelap_highpoly_v0.1.blend \
  --python scripts/kuelap/build_kuelap_lod.py -- --lod 0 --out-blend blender/kuelap/kuelap_lod0.blend
blender --background blender/kuelap/kuelap_highpoly_v0.1.blend \
  --python scripts/kuelap/build_kuelap_lod.py -- --lod 1 --out-blend blender/kuelap/kuelap_lod1.blend
blender --background blender/kuelap/kuelap_lod0.blend \
  --python scripts/kuelap/export_kuelap_lod.py -- --out public/cities/kuelap/model_lod0.glb
blender --background blender/kuelap/kuelap_lod1.blend \
  --python scripts/kuelap/export_kuelap_lod.py -- --out public/cities/kuelap/model_lod1.glb --max-texture-size 1024
```

- Reutiliza utilidades de `scripts/huacas-de-moche/build_moche_highpoly.py` (heightfields, mallas, rocas) y de Aypate (materiales procedurales, árboles).
- Escala de escena en metros; `city.json` usa `scale: 0.03`.
- La muralla se construye en tramos de 4 m con talud; cada acceso abre un vano de 4 m y un corredor abierto dentro del relleno, que se estrecha de 3,2 m a 0,8 m.
- Aparejo calizo y frisos (rombos, zigzag, cadena y zigzag doble): texturas procedurales propias; sin fotografías.

## Siguiente versión

- Ajustar el contorno y los accesos con una planimetría publicada.
- Más casas, con diámetros medidos; plataformas rectangulares y el Tintero con su cámara interior si hay fuente.
- QA de hardware real (#71).

## Criterios de aceptación

- [x] Dossier, cobertura y plan 3D.
- [x] GLB LOD0/LOD1 con `extras.layer` y Draco.
- [x] Seis paradas y cuatro capas.
- [x] `hero.jpg` propio y `city.json` coherente con el índice.
- [x] `npm run validate`, `npm run build` y `npm run bench`.
- [ ] QA móvil/1080p/kiosco en hardware real.

## v0.2 (8 de diciembre de 2026)

La v0.1 trazaba la plataforma como un huso simétrico, ponía los accesos en posiciones inferidas y paralelos a la muralla, y cortaba el Pueblo Alto con un muro recto. La v0.2 toma la planta de OpenStreetMap (ODbL, consulta Overpass del 8 de diciembre de 2026):

- **Marco:** metros desde el centroide del contorno de la muralla (lat −6,41771, lon −77,92382), desplazado 29,5 m al sur para centrar la plataforma; x al este, y al norte.
- **Muralla:** contorno OSM de 38 vértices, remuestreado en tramos de 4 m con talud; ensanche oeste y punta norte. La altura del muro sigue el nivel interior (Pueblo Bajo o Pueblo Alto).
- **Accesos:** corredores entre los muros OSM, que entran en perpendicular a la muralla: dos al este (sur y norte) y uno al oeste. Ancho de 3,2 a 0,9 m y pendiente inferidos.
- **Pueblo Alto:** delimitado por el muro interior de OSM, al norte y al oeste de la plataforma; desnivel de 9 m y escalinata inferidos.
- **Torreón, Tintero y casas:** posiciones OSM; 19 casas circulares de OSM (casi todas al sur) más ~190 inferidas, que evitan muros, corredores y monumentos.
- **Terreno:** la cresta sigue la plataforma y, tras un collado, sube hacia la cumbre que OSM marca ~1 km al norte (forma esquemática). Más árboles fuera y dentro de la muralla.
- **Presupuesto:** LOD0 205.840 tris (1.486.608 B); LOD1 75.690 tris (817.156 B). LOD1 diezma la ciudad al 0,36 y el terreno al 0,32; `props` no se diezma.
- **Ficha:** las coordenadas pasan a −6,4177, −77,9238; las de la v0.1 caían a ~1 km del sitio.

```bash
blender --background --python scripts/kuelap/build_kuelap_highpoly_v0_2.py
blender --background blender/kuelap/kuelap_highpoly_v0.2.blend \
  --python scripts/kuelap/build_kuelap_lod.py -- --lod 0 --out-blend blender/kuelap/kuelap_lod0.blend
blender --background blender/kuelap/kuelap_highpoly_v0.2.blend \
  --python scripts/kuelap/build_kuelap_lod.py -- --lod 1 --out-blend blender/kuelap/kuelap_lod1.blend
blender --background blender/kuelap/kuelap_lod0.blend \
  --python scripts/kuelap/export_kuelap_lod.py -- --out public/cities/kuelap/model_lod0.glb
blender --background blender/kuelap/kuelap_lod1.blend \
  --python scripts/kuelap/export_kuelap_lod.py -- --out public/cities/kuelap/model_lod1.glb --max-texture-size 1024
```

La portada es el render de `CAM-Kuelap_Hero` que hace el propio script (`KUELAP_PREVIEW`), guardado como JPEG calidad 86. La escena v0.1 (`kuelap_highpoly_v0.1.blend` y `build_kuelap_highpoly.py`) se conserva.

## v0.3 (9 de diciembre de 2026): relieve SRTM

La v0.3 (`scripts/kuelap/build_kuelap_highpoly_v0_3.py`) reutiliza íntegro el generador v0.2 y solo sustituye el terreno. Muralla, accesos, Pueblo Alto, casas, Torreón, Tintero y cámaras no cambian.

- **Datos:** SRTM GL1 (NASA/USGS, dominio público) vía OpenTopoData. Rejilla de 30 m (±1.050 m) y de 180 m (±3,6 km), centradas 150 m al norte del origen, en `scripts/kuelap/geo_kuelap.json`. Se interpolan en bicúbica.
- **Contraste con OSM:** la cresta del SRTM (3.010–3.035 m) corre de norte a sur bajo el contorno de la muralla, en x ≈ 0–100 m. Confirma la posición de OSM.
- **Cota:** z = 8 (Pueblo Bajo) = 3.016 m, media SRTM sobre la plataforma; coherente con la cota publicada de c. 3.000 m.
- **Qué cambia frente a la v0.2:**
  - La ladera oeste cae ~350 m hacia el Utcubamba en ~600 m, con escarpes calizos.
  - La ladera este es más suave.
  - La loma del norte solo sube ~40 m sobre la plataforma; la v0.2 la modelaba ~110 m más alta.
  - Al noroeste, al otro lado del valle, aparecen cerros de más de 3.300 m.
- **Transición:** hasta 35 m de la muralla se conserva el terreno modelado de la v0.2, porque el SRTM promedia en celdas de 30 m la plataforma y los muros. Entre 35 y 160 m se funde con el SRTM. La altura de los muros sigue calculándose contra ese terreno, así que conservan sus 10–20 m.
- **Malla:** celdas de ~13 m en el núcleo (2 × 2 km) que se ensanchan hasta ±3,5 km.
- **Presupuesto:** LOD0 188.658 tris (1.458.248 B); LOD1 70.169 tris (788.596 B); menos que la v0.2.
- **Límites:**
  - Las caras de roca de los escarpes se asignan por pendiente y cara, y se ven en bloques.
  - Más allá de ~480 m no hay vegetación.
  - El SRTM es un modelo de superficie y no resuelve la plataforma.

![Kuélap v0.3 sobre el relieve SRTM, vista desde el norte](v0.3-relieve-srtm.webp)

```bash
blender --background --python scripts/kuelap/build_kuelap_highpoly_v0_3.py
blender --background blender/kuelap/kuelap_highpoly_v0.3.blend \
  --python scripts/kuelap/build_kuelap_lod.py -- --lod 0 --out-blend blender/kuelap/kuelap_lod0.blend
blender --background blender/kuelap/kuelap_highpoly_v0.3.blend \
  --python scripts/kuelap/build_kuelap_lod.py -- --lod 1 --out-blend blender/kuelap/kuelap_lod1.blend
```

La exportación no cambia. `build_kuelap_lod.py` parte ahora de la v0.4.

## v0.4 (11 de diciembre de 2026): edificios del plano oficial

La v0.4 (`scripts/kuelap/build_kuelap_highpoly_v0_4.py`) reutiliza la v0.3 y añade o corrige lo que el «Plano del circuito cultural de la llaqta de Kuélap» ([Ministerio de Cultura](https://kuelap.cultura.pe/data/documentos/circuitoculturalllaqta.pdf)) numera y las fuentes de texto describen.

- **Plano:** es un mapa de circuito, esquemático y sin escala gráfica. Se ajustó una semejanza (escala, giro y traslación) anclada en el Templo Mayor (n.º 2) y el Torreón (n.º 11): 0,1890 m/px a 300 ppp (impresión ≈ 1:2.230) y giro de 69,05°, con el norte del plano hacia la derecha de la lámina. Las posiciones heredan ±10–20 m de incertidumbre y se declaran inferidas; se usan para el orden y la vecindad, no como planimetría métrica.
- **Edificios añadidos:**
  - Castillo (n.º 9): 27 × 9 m, con altar de tres plataformas delante (1,80 / 1,20 / 0,70 m). Centrado dentro del Pueblo Alto para no cruzar el muro interior de OSM; orientación según el eje largo del plano.
  - Kallanca (n.º 10): recinto rectangular inca de 20 × 7 m.
  - Plataforma Circular (n.º 1): 23 m de diámetro y 1,80 m de alto, con ocho casas en el borde y osario central de 2,30 m; a ~11 m del Templo Mayor.
  - Cinco estructuras con frisos (n.º 3–7) y la «estructura más grande» (n.º 8).
- **Casas:** 300, con diámetros de 7–12 m (radios 3,5–6,0, moda 3,7) y muros de hasta 4 m; antes eran 5–8 m. Los frisos dejan de repartirse al azar: solo los llevan las cinco estructuras documentadas.
- **Pueblo Alto:** segundo acceso y tres sectores (posición inferida) Además las divisiones dejan un vano central.
- **Presupuesto:** LOD0 205.538 tris (1.600.392 B); LOD1 74.928 tris (860.288 B). High-poly 205.538 tris.
- **Límites:**
  - La huella de los edificios del plano no está a escala: el Castillo y la Kallanca dibujados son mayores que las medidas textuales; se usan las medidas textuales.
  - Las alturas de muro conservadas son las de las ruinas; no se reconstruyen alturas originales.
  - El número de estructuras con frisos varía entre fuentes: el plano y MinCetur cuentan cinco; Lerche (1996) cuenta seis. Se modelan las cinco del plano.

```bash
blender --background --python scripts/kuelap/build_kuelap_highpoly_v0_4.py
blender --background blender/kuelap/kuelap_highpoly_v0.4.blend \
  --python scripts/kuelap/build_kuelap_lod.py -- --lod 0 --out-blend blender/kuelap/kuelap_lod0.blend
blender --background blender/kuelap/kuelap_highpoly_v0.4.blend \
  --python scripts/kuelap/build_kuelap_lod.py -- --lod 1 --out-blend blender/kuelap/kuelap_lod1.blend
```
