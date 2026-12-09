# Aypate — pase v0.5: marco georreferenciado y relieve SRTM

Fecha: 9 de diciembre de 2026.
Estado: **preview controlado; versión pública del visor v0.5**. No es reconstrucción final ni topografía levantada.
Fuente: `blender/aypate/aypate_highpoly_v0.5.blend`, derivada de v0.4.
Generador: `scripts/aypate/build_aypate_highpoly_v0_5.py`, con los datos de `scripts/aypate/geo_aypate.json`.
Derivados: LOD0/LOD1 con `scripts/aypate/build_aypate_lod.py` y `scripts/aypate/export_aypate_lod.py`; portada con `scripts/aypate/render_aypate_hero.py`.

## Alcance

La v0.5 **no reabre el layout** de la v0.4: plaza, ushnu, kallanka, acllawasi, palacio, colcas, fuente, andenes y Qhapaq Ñan conservan posición, escala y cota. Lo que cambia es el entorno: las lomas procedurales que rodeaban la meseta se sustituyen por el relieve real.

## Marco de referencia

- El plano de 2013 (Campos Napán 2017, fig. 1) trae una cuadrícula UTM 17S (WGS84) cada 300 m. Leído sobre esa cuadrícula, el ushnu queda en torno a 658.160 E / 9.479.452 N y la kallanka en torno a 657.956 E / 9.479.390 N.
- La escena conserva sus ejes (+X = este, +Y = norte, sin giro), porque el plano ya está orientado al norte. El origen de la escena se ancla en UTM 658.056,7 E / 9.479.408,5 N; la plaza queda en −4,70842, −79,57495. Error estimado: **±25 m**, por la resolución de la figura publicada.
- Verificación independiente con OpenStreetMap:
  - el polígono del complejo arqueológico (way 260101247) envuelve la plaza, la kallanka y el acllawasi en el marco de escena (x −156…122, y −186…94);
  - el sendero del norte (way 260101249) arranca en (−83, 93), en la prolongación del Qhapaq Ñan modelado (x ≈ −78);
  - el Cerro Aypate (node 6564905761) queda a unos 540 m al oeste-noroeste.
- `city.json` pasa de −4,7078, −79,5759 a −4,7084, −79,5750 (la plaza, unos 120 m al sureste del punto anterior).

## Cota

- El SRTM da 2.824 m en la plaza. Las curvas del plano de 2013 junto a la plaza están rotuladas 2.800 y 2.825 m, de modo que ambas fuentes coinciden.
- La ficha pasa de "2.920 m s. n. m." a "≈2.820 m s. n. m.". La cifra de ~2.900 m que circula en fuentes divulgativas corresponde a las partes altas del cerro, no a la plaza.
- En la escena, z = 8 (la cota de la plaza) corresponde a 2.824 m.

## Relieve

- Las rejillas SRTM GL1 de 30 m (±900 m) y de 180 m (±3,6 km) se consultaron vía OpenTopoData. Son de NASA/USGS y de dominio público.
- Se conserva el terreno modelado de la v0.4 en tres rectángulos:
  - la meseta (x −250…250, y −170…170);
  - el corredor del Qhapaq Ñan (x −108…−48, y −290…60);
  - los andenes del este (x 225…310, y −90…70).

  Fuera de ellos, el terreno pasa al SRTM en 90 m. Las lomas inventadas de la v0.4 se eliminan.
- La malla tiene 111 × 111 celdas de 10,9 m en el kilómetro central, que se ensanchan hasta ±3,5 km. Así el horizonte del hero no muestra el borde del terreno.
- Se recolocan 158 árboles, arbustos y rocas sobre el nuevo relieve.
- **Lectura:** el Cerro Aypate al oeste-noroeste (unos 60–80 m sobre la plaza), la caída al norte hacia la quebrada, el espolón del sureste y la ladera que cae más de 100 m al este y al suroeste son relieve real.

## Límites

- La meseta de la v0.4 es una abstracción plana. Hacia el este (x > 180) el SRTM cae 20–38 m por debajo de la meseta modelada, y los andenes conservan su cota v0.4. Por eso la escena muestra un borde más alto que el real y, al sureste, un barranco del SRTM que parece una hondonada junto a ese borde. Corregirlo exigiría reabrir las cotas de los andenes; queda **diferido** hasta disponer de cotas publicadas.
- El SRTM de 30 m es un modelo de superficie: en el bosque incluye parte del dosel y no resuelve muros ni terrazas.
- La lectura UTM del plano tiene un error de ±25 m; OSM no es planimetría y solo se usa como verificación.

## Métricas

| Métrica | v0.4 | v0.5 |
|---|---:|---:|
| High-poly | 209.560 tris | 219.160 tris |
| LOD0 | 209.560 tris / 2.139.720 B | 219.160 tris / 2.114.528 B |
| LOD1 | 30.663 tris / 443.372 B | 33.342 tris / 394.772 B |
| Draw calls (QA headless) | 15 / 15 | 17 / 15 |
| Texturas | 160 / 80 MB | 160 / 80 MB |

QA: [`docs/qa/resultados/aypate-v05-desktop-2026-12-09/`](../../qa/resultados/aypate-v05-desktop-2026-12-09/README.md).

## Vistas

### Hero desde el sureste

![Aypate v0.5, vista desde el sureste con el Cerro Aypate al fondo](highpoly-v0.5-hero.webp)

### Entorno SRTM

![Aypate v0.5 sobre el relieve SRTM, vista lejana desde el sureste](highpoly-v0.5-entorno.webp)

## Atribución

- Plano: Campos Napán (2017), *Cuadernos del Qhapaq Ñan* 5, fig. 1. Se consulta solo su cuadrícula y sus curvas; la imagen no se copia.
- © colaboradores de OpenStreetMap, ODbL 1.0.
- SRTM GL1: NASA/USGS, dominio público.
