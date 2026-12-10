# Pachacamac — preview v0.3

Estado: **preview web v0.3 del núcleo monumental**, `availability: available`, `maturity: preview`, `qa: partial`.
Fecha: 7 de diciembre de 2026; v0.2 el 8 de diciembre de 2026; v0.3 el 9 de diciembre de 2026.

## Alcance

- v0.3: relieve SRTM y planta del levantamiento con dron del Ministerio de Cultura (2020), georreferenciado sobre OpenStreetMap: posiciones, orientaciones, huella del Templo del Sol, montículo del Templo Viejo, plaza, calles y tramos de muralla; cotas de cima del MDE del levantamiento. Detalle en [`plan-3d.md`](./plan-3d.md#v03-9-de-diciembre-de-2026).
- Posiciones v0.2: la costa, el río Lurín, el contorno de la zona arqueológica y los marcadores de los templos, el Acllawasi y las pirámides con rampa 1 y 2 se toman de OpenStreetMap (ODbL). Son marcadores aproximados, no una planimetría. Detalle en [`plan-3d.md`](./plan-3d.md#v02-8-de-diciembre-de-2026).
- Templo del Sol sobre un promontorio marcado (~26 m), con zócalo de piedra, plataformas de adobe y enlucido rojo ocre, hornacinas al oeste y escalinata este.
- Templo Viejo erosionado (~200 m de largo y ~30 m de alto desde la v0.3) y Templo Pintado con terrazas, murales propios, patios y rampas.
- Plaza de los Peregrinos con doble columnata y ushnu; Acllawasi con base de piedra rosada, puquio y cisternas.
- Primera y segunda muralla, calles Norte-Sur y Este-Oeste, dos pirámides con rampa detalladas, cuatro esquemáticas y el Conjunto de Adobitos.
- Terreno con arenal, chacras del valle del Lurín, playa y mar al suroeste.
- GLB LOD0/LOD1 con Draco, `hero.jpg` propio, seis paradas, cuatro capas y cuatro presets de luz. Sin fotografías oficiales ni texturas de IA.

## Evidencia

- Dossier: [`docs/fuentes/pachacamac.md`](../../fuentes/pachacamac.md)
- Cobertura: [`cobertura.md`](./cobertura.md)
- Plan 3D y pipeline: [`plan-3d.md`](./plan-3d.md)
- Ficha publicada: `public/cities/pachacamac/city.json`

## Decisión

**Decisión actual (7 de diciembre de 2026):** Pachacamac pasa a 3D con medidas publicadas del Templo del Sol, el Templo Viejo, el Templo Pintado y la rampa de la pirámide III. La planimetría completa no se pudo consultar (el levantamiento de 2020 no se descargó). **v0.2 (8 de diciembre de 2026):** las posiciones pasan a marcadores de OpenStreetMap, que corrigen sobre todo el Acllawasi (al noroeste, no al este); siguen siendo aproximadas y se declaran así. **v0.3 (9 de diciembre de 2026):** se consulta por fin el levantamiento con dron de 2020; su planimetría general, georreferenciada sobre OSM, fija posición y orientación de los edificios y mueve el Templo Viejo ~160 m al sur. Las plantas internas siguen inferidas. Es la ciudad con más inferencia del atlas después de Narihualá; no se publica como `released`.
