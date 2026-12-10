# Huacas de Moche — preview v0.3

Estado: **preview web v0.3**, `availability: available`, `maturity: preview`, `qa: partial`.
Fecha: 7 de diciembre de 2026; v0.2 el 8 de diciembre de 2026; v0.3 el 10 de diciembre de 2026.

## Alcance

- v0.3: relieve SRTM y planta del plano general publicado por el proyecto (Castillo, Uceda y March, BIFEA 2015), georreferenciado por su cuadrícula UTM: orientación de la Luna (fachada a N30°E), Plaza 1 de ~170 m, conjuntos excavados del núcleo urbano y avenidas 1, 2 y 3. Detalle en [`plan-3d.md`](./plan-3d.md#v03-10-de-diciembre-de-2026).
- Posiciones v0.2: el contorno conservado de la Huaca del Sol, el contorno del complejo, la cumbre de Cerro Blanco y el curso del río Moche se toman de OpenStreetMap (ODbL). El Sol queda al noroeste de la Luna, girado según su contorno. Son contornos y marcadores aproximados, no una planimetría. Detalle en [`plan-3d.md`](./plan-3d.md#v02-8-de-diciembre-de-2026).
- Huaca de la Luna: fachada norte escalonada del Templo Viejo (~95 m de base, ~24 m, siete plataformas) con frisos, plaza, rampa este, patio superior, afloramiento rocoso, masa posterior erosionada y Templo Nuevo esquemático.
- Núcleo urbano entre ambas huacas, agrupado desde la v0.3 donde el plano registra los conjuntos excavados: recintos de tamaño variable, unos con muros bajos y otros arrasados hasta los cimientos, y talleres.
- Huaca del Sol en su estado conservado, con el corte oeste del río; la huella original estimada se marca a ras de suelo en la capa de referencia.
- Cerro Blanco con el relieve SRTM desde la v0.3 (esquemático en la v0.2), con la Luna a su pie, y campiña de Moche con chacras hacia el río.
- GLB LOD0/LOD1 con Draco, `hero.jpg` propio, seis paradas, cuatro capas y cuatro presets de luz.
- Sin fotografías oficiales ni texturas de IA: los frisos son un atlas procedural de motivos propios en la paleta moche.

## Evidencia

- Dossier: [`docs/fuentes/huacas-de-moche.md`](../../fuentes/huacas-de-moche.md)
- Cobertura: [`cobertura.md`](./cobertura.md)
- Plan 3D y pipeline: [`plan-3d.md`](./plan-3d.md)
- Ficha publicada: `public/cities/huacas-de-moche/city.json`

## Decisión

**Decisión actual (7 de diciembre de 2026):** de las tres fichas en investigación, Huacas de Moche pasa primero a 3D porque la fachada norte tiene medidas publicadas, comparte el pipeline de adobe con Chan Chan y el dossier ya fijaba un alcance. No se reconstruye el volumen perdido del Sol ni la iconografía real de los frisos. **v0.2 (8 de diciembre de 2026):** las posiciones pasan a contornos y marcadores de OpenStreetMap, que corrigen sobre todo la Huaca del Sol (al noroeste de la Luna, no al oeste) y la distancia al río; siguen siendo aproximadas y se declaran así. **v0.3 (10 de diciembre de 2026):** se usa el plano general publicado por el proyecto, que gira la Luna y su plaza y lleva el núcleo urbano a los conjuntos excavados; el relieve pasa a SRTM. Las plantas de los recintos siguen inferidas. La QA de hardware sigue pendiente; no se publica como `released`.
