# Wari — plan 3D v0.3

Fecha: 4 de noviembre de 2026; v0.2 y v0.3 el 8 de diciembre de 2026.
Estado: **preview del núcleo monumental construido; QA de hardware pendiente**.
Alcance: Vegachayoc Moqo, Capillapata, Monqachayoc y Cheqo Huasi; no las 2.000 ha del sitio.

## Objetivo

Publicar un preview navegable del núcleo monumental con seis paradas, LOD0/LOD1, cuatro capas y evidencia explícita. La pieza debe leerse como una lectura de conjunto documentada, no como una reconstrucción final.

## Fuentes y evidencia

- Templos en D: documentados en Vegachayoc Moqo, Capillapata, Monqachayoc y Cheqo Huasi.
- Capillapata: muros dobles de 8–12 m, base ~3 m, coronamiento 0,8–1,2 m y ~400 m de longitud; se modela un segmento de 360 m.
- Monqachayoc: mausoleo, galerías subterráneas, patio hundido y estructura en D; profundidad publicada ~8 m.
- Muros de piedra con mortero y revoques blancos/rojos; murales y policromía parcial.
- Trazado urbano completo, alturas, techos y población: discutidos, inferidos o interpretativos.

## Fases

1. **Fuentes y alcance:** dossier, cobertura y límites; sin copiar planos ni imágenes oficiales.
2. **Blockout:** terrazas, plaza, D-temples, Capillapata, Monqachayoc y Cheqo Huasi.
3. **High-poly:** muros de piedra, nichos, galerías, revoques, terreno y vegetación andina.
4. **Cámaras y datos:** seis paradas, cuatro capas, cámara hero y `city.json`.
5. **LOD y export:** LOD1 + Draco, WebP 80, fallback y `hero.jpg`.
6. **QA:** `validate`, `test`, `build`, `bench`; desktop 1600×900; móvil/1080p pendiente por #71.

## Límites

- No se modelan las 2.000 ha, los barrios completos ni el trazado urbano cerrado.
- No se reconstruyen techos, alturas perdidas, policromía completa ni el interior de las galerías.
- Monqachayoc se representa como corte interpretativo; no cierra la profundidad real.
- No se usan imágenes oficiales ni texturas de IA.
- La QA de hardware real no está cerrada: `qa: partial`, no `released`.

## Criterios de aceptación

- [x] Dossier, cobertura y plan 3D.
- [x] GLB LOD0/LOD1 con `extras.layer`.
- [x] Seis paradas y cuatro capas.
- [x] `hero.jpg` propio y `city.json` coherente con el índice.
- [x] `npm run validate`, `npm run build` y `npm run bench`.
- [x] QA desktop 1600×900.
- [ ] QA móvil/1080p/kiosco.

## v0.2 (8 de diciembre de 2026)

Script: `scripts/wari/build_wari_highpoly_v0_2.py` → `blender/wari/wari_highpoly_v0.2.blend`. La v0.1 se conserva en `build_wari_highpoly.py`.

- **Correcciones:** en la v0.1 la plaza flotaba unos 3 m sobre el terreno, las terrazas quedaban enterradas y Capillapata se apoyaba en una cota plana. La v0.2 asienta todos los sectores sobre el terreno con suelos en heightfield y muros de pirca que siguen la pendiente.
- **Terreno:** meseta de Pacaycasa con pendiente suave al sur, dos quebradas laterales, valle meridional y cerros al fondo; un solo material de suelo seco (textura procedural propia) en lugar de parches por cara.
- **Muros:** pirca de piedra con mortero de barro (Voronoi procedural), talud de derrumbe al pie y coronamiento erosionado; enlucido blanco y banda roja solo en las caras interiores de la plaza y del templo en D.
- **Sectores:** plaza de 46×38 m con patio hundido central; bloque de 3×2 conjuntos de patios rodeados de galerías (inferidos); templo en D de Vegachayoc Moqo sobre plataforma con muro de contención, nichos y altar; Capillapata como doble muro de 11 y 9 m con muros transversales y nichos; Monqachayoc como recinto hundido de 4,4 m con mausoleo de losas y escalera; Cheqo Huasi con diez galerías de dos niveles, ménsulas y dos filas de nichos; cuatro terrazas con canal revestido.
- **Barrios:** 34 recintos de pirca inferidos sustituyen a los bloques aleatorios de la v0.1.
- **Vegetación:** molles, cactus columnares y rocas.
- LOD1 sin decimar los props (`props: 1.0`).

```bash
blender --background --python scripts/wari/build_wari_highpoly_v0_2.py
blender --background blender/wari/wari_highpoly_v0.2.blend \
  --python scripts/wari/build_wari_lod.py -- --lod 0 --out-blend blender/wari/wari_lod0.blend
blender --background blender/wari/wari_highpoly_v0.2.blend \
  --python scripts/wari/build_wari_lod.py -- --lod 1 --out-blend blender/wari/wari_lod1.blend
blender --background blender/wari/wari_lod0.blend \
  --python scripts/wari/export_wari_lod.py -- --out public/cities/wari/model_lod0.glb
blender --background blender/wari/wari_lod1.blend \
  --python scripts/wari/export_wari_lod.py -- --out public/cities/wari/model_lod1.glb --max-texture-size 1024
```

## v0.3 (8 de diciembre de 2026)

Script: `scripts/wari/build_wari_highpoly_v0_3.py` (importa y reubica la v0.2), con `scripts/wari/osm_wari.py` (OpenStreetMap, ODbL, consulta Overpass del 8 de diciembre de 2026) y `scripts/wari/srtm_wari.json` (SRTM GL1 de 30 m, dominio público, vía OpenTopoData) → `blender/wari/wari_highpoly_v0.3.blend`. Marco: origen en −13,0600, −74,1995; +X este, +Y norte.

- **Relieve real:** el terreno sigue SRTM (rejilla de 30 m en ±600 m y de 75 m hasta ±1,5 km): la meseta sube unos 60 m hacia el este y cae entre 100 y 170 m en quebradas al oeste y al norte. La v0.2 era una meseta inventada.
- **Vegachayoc Moqo:** el templo en D se levanta sobre la estructura circular de OSM (way 377665706, ~10 m de radio), con el lado recto al norte y acceso único en su eje, como describen las fuentes; en la v0.2 estaba 140 m al oeste y miraba al este. La plataforma sigue siendo inferida.
- **Monqachayoc:** el recinto hundido se abre junto al mausoleo que marca OSM. Otra estructura circular (way 377665707) se modela como un segundo templo en D erosionado y una tercera (way 944464389) como recinto circular bajo, ambos con forma inferida.
- **Murallas:** cuatro murallas (`city_wall`) y dos muros de OSM como pirca de 9,5 y 3,4 m (alturas inferidas). OSM no indica a qué sector pertenecen.
- **Áreas excavadas:** el contorno de las cubiertas modernas de protección (`building=roof`) se modela como muros bajos; las cubiertas no se modelan.
- **Inferidos y reubicados:** plaza al oeste de Vegachayoc Moqo, grupos de patio dentro del gran recinto cercado del norte, terrazas al sur de Monqachayoc, Cheqo Huasi al este del núcleo (las fuentes consultadas no dan su posición) y 40 recintos de barrio en zonas de pendiente moderada sin estructuras mapeadas.
- **Capillapata:** deja de modelarse como un tramo recto inventado; sus murallas de más de 8 m están documentadas, pero su posición no figura en las fuentes consultadas. La parada 4 pasa a «Las grandes murallas».

```bash
blender --background --python scripts/wari/build_wari_highpoly_v0_3.py
blender --background blender/wari/wari_highpoly_v0.3.blend \
  --python scripts/wari/build_wari_lod.py -- --lod 0 --out-blend blender/wari/wari_lod0.blend
blender --background blender/wari/wari_highpoly_v0.3.blend \
  --python scripts/wari/build_wari_lod.py -- --lod 1 --out-blend blender/wari/wari_lod1.blend
blender --background blender/wari/wari_lod0.blend \
  --python scripts/wari/export_wari_lod.py -- --out public/cities/wari/model_lod0.glb
blender --background blender/wari/wari_lod1.blend \
  --python scripts/wari/export_wari_lod.py -- --out public/cities/wari/model_lod1.glb --max-texture-size 1024
```
