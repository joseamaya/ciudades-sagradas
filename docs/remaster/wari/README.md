# Wari — preview del núcleo monumental

Estado: **preview web v0.3 del núcleo monumental**, `availability: available`, `maturity: preview`, `qa: partial`.
Fecha: 4 de noviembre de 2026; v0.2 y v0.3 el 8 de diciembre de 2026.

## Alcance

El piloto documental se conserva como base de evidencia. El preview 3D se limita al **núcleo monumental**: Vegachayoc Moqo, Capillapata, Monqachayoc y Cheqo Huasi, no a las 2.000 ha del sitio.

- GLB LOD0/LOD1, `hero.jpg`, seis paradas, cuatro capas y cuatro presets de luz.
- Métricas actuales en `public/cities/wari/README.md` (generadas por `npm run docs:metrics`).
- Templos en D, muros dobles, plaza con patio hundido, conjuntos de patios, galerías, terrazas con canal y barrios de pirca inferidos.
- La v0.2 asienta todos los sectores sobre el terreno (en la v0.1 la plaza flotaba y las terrazas quedaban enterradas) y sustituye los bloques lisos por pirca con derrumbe. Detalle en [`plan-3d.md`](./plan-3d.md#v02-8-de-diciembre-de-2026).
- La v0.3 usa el relieve real (SRTM) y las posiciones de OpenStreetMap para el templo en D de Vegachayoc Moqo, Monqachayoc, las murallas y las áreas excavadas; reubica los sectores inferidos y retira el tramo inventado de Capillapata. Detalle en [`plan-3d.md`](./plan-3d.md#v03-8-de-diciembre-de-2026).
- No se copian fotografías oficiales de Ministerio de Cultura, museos ni academia; no hay texturas de IA.
- No se presenta como ciudad inca ni como reconstrucción arqueológica final.

## Evidencia

- Dossier: [`docs/fuentes/wari.md`](../../fuentes/wari.md)
- Cobertura: [`cobertura.md`](./cobertura.md)
- Plan 3D: [`plan-3d.md`](./plan-3d.md)
- Plan histórico del piloto: [`plan.md`](./plan.md)
- Ficha publicada: `public/cities/wari/city.json`

## Decisión

**Decisión actual (4 de noviembre de 2026):** se construye un preview 3D del núcleo monumental. El trazado urbano completo, las alturas, los techos, la policromía y la población se presentan como discutidos, inferidos o interpretativos, nunca como hechos cerrados. La QA de hardware sigue pendiente; no se publica como `released`.

Wari no figura en la Lista del Patrimonio Mundial; su ficha se apoya en Ministerio de Cultura, museos y academia. Ver [`plan-3d.md`](./plan-3d.md).
