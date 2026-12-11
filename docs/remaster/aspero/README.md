# Áspero — preview v0.1

Estado: **preview web v0.1 del centro monumental de Áspero**, `availability: available`, `maturity: preview`, `evidence: mixed`, `qa: partial`.
Fecha: 11 de diciembre de 2026.

## Alcance

- Centro urbano del componente AS-01 (18,75 ha) sobre el litoral de Supe Puerto: Huaca Alta, Huaca de los Ídolos, Huaca de los Sacrificios, plazas circulares, Plaza Central, almacenes y sectores residenciales inmediatos.
- Terreno: SRTM de 30 m real del litoral, con la terraza del sitio aplanada de forma suave. Playa, humedal y mar se leen de ese relieve y del contexto costero documentado.
- No representa las 513,08 ha de la poligonal del complejo ni las 22 zonas completas.
- Seis paradas, cuatro capas (city, terrain, props, reference) y cuatro presets de luz.
- Medidas documentadas de las tres huacas, de las plazas circulares y de los sectores según la monografía de 2008; planta interna, casas menores, montículos y vegetación inferidos.
- Sin techos reconstruidos, sin imágenes oficiales y sin texturas de IA.

## Evidencia

- Dossier: [`docs/fuentes/aspero.md`](../../fuentes/aspero.md)
- Cobertura: [`cobertura.md`](./cobertura.md)
- Plan 3D y pipeline: [`plan-3d.md`](./plan-3d.md)
- Ficha publicada: `public/cities/aspero/city.json`

## Decisión

**Decisión actual (11 de diciembre de 2026):** se publica una preview con las tres huacas mayores y el paisaje litoral porque la monografía aporta plano general con escala, UTM central y medidas totales documentadas. La planta interna es inferida y se declara así. No se publica como `released`: falta QA de hardware real (#71). El número de pirámides varía entre fuentes (siete en la ZAC y la monografía, cuatro en el estudio de 2023) y se documenta la discrepancia.
