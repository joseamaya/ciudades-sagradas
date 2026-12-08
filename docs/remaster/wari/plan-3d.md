# Wari — plan 3D v0.2

Fecha: 4 de noviembre de 2026; v0.2 el 8 de diciembre de 2026.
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
