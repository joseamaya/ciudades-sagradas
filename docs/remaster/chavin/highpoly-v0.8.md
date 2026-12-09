# Chavín — pase v0.8: planta georreferenciada y relieve SRTM

Fecha: 9 de diciembre de 2026.
Estado: **preview controlado; versión pública del visor v0.4**. No es reconstrucción final ni topografía levantada.
Fuente: `blender/chavin/chavin_highpoly_v0.8.blend`, derivada de v0.7.
Generador: `scripts/chavin/build_chavin_v0_8.py`, con los datos de `scripts/chavin/geo_chavin.json`.
Derivados: LOD0/LOD1 con `scripts/chavin/build_chavin_lod.py` y `scripts/chavin/export_chavin_lod.py`; portada con `scripts/chavin/render_chavin_hero.py`.

## Marco de referencia

- El plano PE-330 del Ministerio de Cultura publica cuatro puntos del límite del sitio en UTM 18S (WGS84) con su latitud y longitud. Con ellos se ajusta la conversión entre coordenadas geográficas y UTM (residuo < 5 cm).
- Leído sobre la cuadrícula UTM del plano, el Edificio A ("The Castle") es un cuadrado de unos 71 × 69 m **girado 13,8°**: el eje del conjunto apunta unos 13,8° al sur del este. La escena conserva sus ejes (+X = frente este del Edificio A) y el origen en el centro del Edificio A (UTM 260.926 E, 8.938.693 N; −9,5942, −77,1783).
- En ese marco, los muros de OpenStreetMap quedan alineados con los ejes, lo que confirma el giro.
- La lectura de la explanada como rectángulo de 295,9 × 313,7 m (blockout v0.1) era errónea: esos cuatro puntos son el límite de la propiedad del Patrimonio Mundial, de forma triangular. La v0.8 sustituye la explanada rectangular por una plataforma que sigue el relieve.

## Qué cambió

| Elemento | v0.7 | v0.8 | Fuente |
|---|---|---|---|
| Plaza Circular | centro (35, 62) | centro (18,8, 59,5) | Anillo de OSM (way 1481212307); PE-330 da (15, 57) |
| Templo Antiguo (Edificio B, galería, Lanzón) | — | desplazado (−16,2, −2,5) m junto con la Plaza Circular | Relación con la Plaza Circular conservada |
| Plaza Cuadrada | 60 × 60 m, centro (85, 10) | 50,6 × 50,6 m, centro (141,5, 2,1) | OSM (way 1481212305); PE-330 coincide a < 10 m |
| Plataforma Norte (Edificio D) | 60 × 34 m | 107 × 29 m (x 75–182, y 44–73) | PE-330 y muros de OSM 1481212303/1481212304 |
| Plataforma Sur | no existía | planta trapezoidal de PE-330, 7 m de alto | PE-330; altura inferida |
| Terrazas | hasta x = 125 | hasta x = 192 (borde este de la Plaza Mayor) | Muro de OSM 1481212302 en x ≈ 182 |
| Relieve | valle procedural 1,3 km + crestas inventadas | SRTM de 30 m (±900 m) y 180 m (±3,6 km) | NASA/USGS, dominio público |
| Ríos | curvas sinusoidales | Mosna, Wacheqsa y río aguas abajo de OSM | OSM (ways 401271390, 619918082, 441880000, 619918083, 619918081) |

El Edificio A, la Portada de las Falcónidas, las galerías y el Lanzón no se modifican; el Templo Antiguo solo se traslada.

## Relieve y cauces

- Cota de referencia: z = 0 corresponde a 3.152 m (SRTM al nivel de la Plaza Mayor).
- El SRTM promedia el cauce en celdas de 30 m y no registra el encajonamiento. Por eso el nivel del agua se calcula como el mínimo SRTM del cauce, suavizado y descendente aguas abajo, menos un encajonamiento de **26 m** junto al sitio, que baja a 8 m a más de 1,1 km. Junto al sitio el agua queda a −26,6 m, coherente con los ~30 m del Plan de Manejo 2020. El encajonamiento es **inferido**.
- La explanada del sitio se aplana en z = −0,4 y se funde con el SRTM en 45 m; junto al Mosna cede al barranco. Las terrazas y plataformas están protegidas para no quedar colgadas.
- La malla de terreno usa una rejilla de 97 × 97 con celdas de 16,8 m en el núcleo, que se ensanchan hasta 3,6 km. Sustituye al valle, las seis crestas inventadas y el plano lejano.
- Vegetación, rocas y bloques se recolocan sobre el nuevo relieve. Las barras de grava y los bloques de borde de la v0.7 se retiran porque dependían de la explanada rectangular.

## Métricas

| Métrica | v0.7 | v0.8 |
|---|---:|---:|
| Triángulos LOD0 | 249.942 | 249.926 |
| Triángulos LOD1 | 42.842 | 42.423 |

## Evidencia

**Documentado:** puntos UTM del plano PE-330; posición y tamaño de la Plaza Circular y la Plaza Cuadrada (OSM y PE-330); plantas de las plataformas Norte y Sur (PE-330); trazado de los ríos (OSM); relieve del valle (SRTM); Mosna ~30 m por debajo del sitio (Plan de Manejo 2020).

**Inferido:** huellas y alturas del Edificio B y de las plataformas; plataforma de la explanada; encajonamiento de los cauces; materiales y vegetación.

## Vistas

![Portada v0.8](highpoly-v0.8-hero.webp)

![Planta v0.8](highpoly-v0.8-plan.webp)

![Valle v0.8](highpoly-v0.8-valley.webp)

## Reproducción

```bash
blender --background blender/chavin/chavin_highpoly_v0.7.blend \
  --python scripts/chavin/build_chavin_v0_8.py -- \
  --out-blend blender/chavin/chavin_highpoly_v0.8.blend
blender --background blender/chavin/chavin_highpoly_v0.8.blend \
  --python scripts/chavin/build_chavin_lod.py -- --lod 0 --out-blend blender/chavin/chavin_lod0.blend
blender --background blender/chavin/chavin_highpoly_v0.8.blend \
  --python scripts/chavin/build_chavin_lod.py -- --lod 1 --out-blend blender/chavin/chavin_lod1.blend
blender --background blender/chavin/chavin_lod0.blend \
  --python scripts/chavin/export_chavin_lod.py -- --out public/cities/chavin/model_lod0.glb
blender --background blender/chavin/chavin_lod1.blend \
  --python scripts/chavin/export_chavin_lod.py -- --out public/cities/chavin/model_lod1.glb --max-texture-size 1024
blender --background blender/chavin/chavin_highpoly_v0.8.blend \
  --python scripts/chavin/render_chavin_hero.py -- --out /tmp/chavin_hero.png
```
