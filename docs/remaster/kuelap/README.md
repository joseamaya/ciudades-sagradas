# Kuélap — preview v0.3

Estado: **preview web v0.3 de la plataforma amurallada sobre el relieve SRTM**, `availability: available`, `maturity: preview`, `qa: partial`.
Fecha: 8 de diciembre de 2026 (v0.1 y v0.2); v0.3 el 9 de diciembre de 2026.

## Alcance

- Relieve v0.3: fuera de la muralla, SRTM de 30 m (cresta, escarpe oeste hacia el Utcubamba y loma norte); junto a la muralla, terreno modelado. Detalle en [`plan-3d.md`](./plan-3d.md#v03-9-de-diciembre-de-2026-relieve-srtm).

- Posiciones v0.2: el contorno de la muralla, el muro del Pueblo Alto, los corredores de los accesos, el Torreón, el Tintero, 19 casas circulares y la cumbre al norte se toman de OpenStreetMap (ODbL). Son contornos y marcadores aproximados, no una planimetría. Detalle en [`plan-3d.md`](./plan-3d.md#v02-8-de-diciembre-de-2026).
- Plataforma alargada de ~584 × 110 m sobre la cresta caliza, con el contorno de OSM (ensanche oeste y punta norte), con muralla perimétrica de 10–20 m de altura según la pendiente.
- Tres accesos en embudo (dos al este y uno al oeste) que entran en perpendicular a la muralla, suben y se estrechan hasta el paso de una persona.
- Pueblo Bajo con unas 210 casas circulares en ruina baja (19 en posiciones de OSM), unas 50 con frisos de rombos y zigzag; Pueblo Alto al norte y oeste, delimitado por el muro interior de OSM.
- Torreón (~7 m) en el extremo norte y Tintero (cono truncado invertido de ~5,5 m) al sur.
- Una casa con techo cónico en la capa `reference`, marcada como hipótesis.
- GLB LOD0/LOD1 con Draco, `hero.jpg` propio, seis paradas y cuatro capas. Sin fotografías oficiales ni texturas de IA.

## Evidencia

- Dossier: [`docs/fuentes/kuelap.md`](../../fuentes/kuelap.md)
- Cobertura: [`cobertura.md`](./cobertura.md)
- Plan 3D y pipeline: [`plan-3d.md`](./plan-3d.md)
- Ficha publicada: `public/cities/kuelap/city.json`

## Decisión

**Decisión actual (8 de diciembre de 2026):** Kuélap pasa a 3D con las medidas publicadas de la muralla, el Tintero, el Torreón y el muro del Pueblo Alto. No se consultó una planimetría detallada, así que el contorno, el trazado de los accesos y la posición de cada casa son inferidos y se declaran así. Se representa la muralla completa, sin el colapso del muro sur de 2022 ni los trabajos de recuperación de 2022–2026. **v0.2 (8 de diciembre de 2026):** contorno, accesos, muro del Pueblo Alto, Torreón, Tintero y 19 casas pasan a OpenStreetMap; siguen siendo aproximados y se declaran así. No se publica como `released`.
