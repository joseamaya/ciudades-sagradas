# Pachacamac — preview v0.4

Estado: **preview del núcleo monumental**, `availability: available`, `maturity: preview`, `qa: partial`; no es `released`.
Fecha: 7 de diciembre de 2026; v0.2 el 8 de diciembre; v0.3 el 9 de diciembre; v0.4 el 11 de diciembre de 2026.

## Alcance

- v0.4: conserva el relieve SRTM y la planta general de 2020, y añade trazas simplificadas de las planimetrías por edificio (hojas 17, 21, 55, 59, 91 y 95). Detalle en [`plan-3d.md`](./plan-3d.md#v04-11-de-diciembre-de-2026).
- v0.3: la planimetría general de 2020 fija posiciones, orientaciones, huella del Templo del Sol, montículo del Templo Viejo, calles y tramos de muralla; cotas superiores de los MDE. Detalle en [`plan-3d.md`](./plan-3d.md#v03-9-de-diciembre-de-2026).
- Posiciones v0.2: la costa, el río Lurín, el contorno de la zona arqueológica y los marcadores de los templos, el Acllawasi y las pirámides con rampa 1 y 2 se toman de OpenStreetMap (ODbL). Son marcadores aproximados, no una planimetría. Detalle en [`plan-3d.md`](./plan-3d.md#v02-8-de-diciembre-de-2026).
- Templo del Sol, Templo Pintado y Templo Viejo mantienen volúmenes generales; cotas intermedias y erosión son esquemáticas.
- Acllawasi y pirámides con rampa 1 y 2 muestran las trazas simplificadas de las hojas por edificio; la altura de los muros se exagera solo para hacerlas legibles y se registra como esquemática.
- La Plaza de los Peregrinos sigue siendo una identificación hipotética. Permanecen la primera y segunda muralla, calles Norte-Sur y Este-Oeste, cuatro montículos esquemáticos y el Conjunto de Adobitos.
- Terreno con arenal, chacras del valle del Lurín, playa y mar al suroeste.
- El levantamiento aporta planimetría, no alzados detallados: no se reconstruyen cubiertas, decoración ni fases no medidas. Sin fotografías oficiales ni texturas de IA.

## Evidencia

- Dossier: [`docs/fuentes/pachacamac.md`](../../fuentes/pachacamac.md)
- Cobertura: [`cobertura.md`](./cobertura.md)
- Plan 3D y pipeline: [`plan-3d.md`](./plan-3d.md)
- Ficha publicada: `public/cities/pachacamac/city.json`

## Decisión

**Decisión actual (11 de diciembre de 2026):** v0.4 consulta las láminas por edificio y retira elementos que la planimetría no sostiene (motivos murales propios, escalinata no ubicada, patios y rampas tipo). Los muros se muestran como trazas simplificadas, con extrusión esquemática porque no se publican alzados completos. La planta general sigue teniendo ~7 m de residuo al ajustarse a OSM. Se mantiene `qa: partial` y no se marca `released`; falta QA en hardware real.
