# Chankillo — preview v0.1

Estado: **preview web v0.1 del núcleo monumental de Chankillo**, `availability: available`, `maturity: preview`, `evidence: mixed`, `qa: partial`.
Fecha: 11 de diciembre de 2026.

## Alcance

- Núcleo de los grandes monumentos del bien inscrito: Trece Torres, Edificio del Observatorio con su punto de observación oeste, punto de observación este, Templo Fortificado y Centro Administrativo, más un tramo representativo del Sector 3 (plaza, plataforma en U, recintos y almacenes).
- Terreno: SRTM de 30 m real del valle de Casma; la cresta de las torres se perfila localmente para que las alturas documentadas (2–6 m) compensen el descenso de la colina.
- No representa las 4.480 ha del bien ni las 17,41 km² de la zona monumental.
- Seis paradas, cuatro capas (city, terrain, props, reference) y cuatro presets de luz.
- Medidas documentadas del expediente; alturas conservadas, plantas internas y trazado de sectores inferidos.
- Sin techos reconstruidos, sin imágenes oficiales y sin texturas de IA.

## Evidencia

- Dossier: [`docs/fuentes/chankillo.md`](../../fuentes/chankillo.md)
- Cobertura: [`cobertura.md`](./cobertura.md)
- Plan 3D y pipeline: [`plan-3d.md`](./plan-3d.md)
- Ficha publicada: `public/cities/chankillo/city.json`

## Decisión

**Decisión actual (11 de diciembre de 2026):** se publica una preview acotada al núcleo monumental porque el expediente de nominación aporta medidas totales por edificio (torres, observatorios, murallas, templo) y la relación astronómica está publicada y revisada. No se usa la documentación 3D de CyArk: su licencia y disponibilidad deben verificarse, y la política de datos puede excluir usos comerciales. No se publica como `released`: falta QA de hardware real (#71) y la topografía fina del núcleo no está resuelta con SRTM de 30 m.
