# Chan Chan — plan 3D v0.2

Fecha: 4 de noviembre de 2026.
Estado: **preview de Nik An construido; QA de hardware pendiente**.
Alcance: conjunto amurallado Nik An, no las nueve ciudadelas ni los 20 km² de la ciudad.

## Objetivo

Publicar un preview navegable de Nik An con seis paradas, LOD0/LOD1, cuatro capas y evidencia explícita. La pieza debe leerse como una lectura de conjunto documentada, no como una reconstrucción final.

## Fuentes y evidencia

- Plaza principal: 65 × 75 m; cuatro accesos y rampa; muros de ~4 m de espesor.
- Muralla perimetral: 9–12 m de altura, base de ~5 m y coronamiento de ~1 m; acceso único por el norte.
- Nik An: plaza ceremonial principal, corredor de peces y aves, sala del altarcillo, audiencias, segunda plaza y reservorio.
- Adobe y relieves: técnica documentada; motivos geométricos, antropomorfos y zoomorfos citados en la literatura.
- Techos, alturas originales completas, policromía y posición fina de recintos: inferidos o interpretativos.

## Fases

1. **Fuentes y alcance:** dossier, cobertura y límites; sin copiar planos ni imágenes oficiales.
2. **Blockout:** recinto, plaza, corredor, audiencias, segunda plaza, depósitos, reservorio y plataforma.
3. **High-poly:** cursos de adobe, nichos, banquetas, relieves geométricos, terreno desértico y vegetación dispersa.
4. **Cámaras y datos:** seis paradas, cuatro capas, cámara hero y `city.json`.
5. **LOD y export:** LOD1 + Draco, WebP 80, fallback y `hero.jpg`.
6. **QA:** `validate`, `test`, `build`, `bench`; desktop 1600×900; móvil/1080p pendiente por #71.

## Límites

- No se modelan las nueve ciudadelas, los 32 conjuntos semi-monumentales ni la ciudad completa.
- No se reconstruyen techos, alturas perdidas, policromía completa ni relieves iconográficos cerrados.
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

Script: `scripts/chan-chan/build_chanchan_highpoly_v0_2.py` → `blender/chan-chan/chanchan_highpoly_v0.2.blend`. La v0.1 se conserva en `build_chanchan_highpoly.py`.

- **Corrección:** la muralla perimetral de la v0.1 estaba a 120–140 m de altura por un error en la tupla de `z0`; no se veía y proyectaba sombras sobre la escena. La v0.2 la rehace a nivel del suelo como doble muralla (11,5 y 9 m) con talud de derrumbe, coronamiento erosionado y un único vano al norte.
- **Frisos:** atlas procedural de cuatro registros (red con peces, peces, aves marinas, olas), en relieve con mapa normal y sin color. Van en la plaza principal (olas y aves), el corredor (peces y aves), las audiencias y el altarcillo (red) y la segunda plaza (olas). Sustituyen a los rombos geométricos y a las hiladas en relieve, que tapaban los frisos.
- **Densidad:** altarcillo separado del corredor, depósitos en cinco columnas por ala y unos cien recintos menores inferidos en las zonas vacías.
- **Contexto:** conjuntos vecinos como lomas de adobe erosionado y litoral al suroeste, ambos esquemáticos.
- LOD1 sin decimar los frisos (`props: 1.0`) para que los quads no colapsen.

```bash
blender --background --python scripts/chan-chan/build_chanchan_highpoly_v0_2.py
blender --background blender/chan-chan/chanchan_highpoly_v0.2.blend \
  --python scripts/chan-chan/build_chanchan_lod.py -- --lod 0 --out-blend blender/chan-chan/chanchan_lod0.blend
blender --background blender/chan-chan/chanchan_highpoly_v0.2.blend \
  --python scripts/chan-chan/build_chanchan_lod.py -- --lod 1 --out-blend blender/chan-chan/chanchan_lod1.blend
blender --background blender/chan-chan/chanchan_lod0.blend \
  --python scripts/chan-chan/export_chanchan_lod.py -- --out public/cities/chan-chan/model_lod0.glb
blender --background blender/chan-chan/chanchan_lod1.blend \
  --python scripts/chan-chan/export_chanchan_lod.py -- --out public/cities/chan-chan/model_lod1.glb --max-texture-size 1024
```
