# Kuélap — preview v0.4

Estado: **preview web v0.4 de la plataforma amurallada**, `availability: available`, `maturity: preview`, `qa: partial`.
Fechas: v0.1 y v0.2 el 8 de diciembre de 2026; v0.3 (relieve SRTM) el 9; v0.4 el 11 de diciembre de 2026.

## Alcance

- **v0.4: edificios mayores del plano del circuito cultural** (Ministerio de Cultura): el Castillo (n.º 9, 27 × 9 m, con altar de tres plataformas), la Kallanca (n.º 10), la Plataforma Circular (n.º 1, 23 m de diámetro) junto al Templo Mayor (n.º 2), las cinco estructuras con frisos (n.º 3–7) y la estructura más grande (n.º 8). Detalle en [`plan-3d.md`](./plan-3d.md#v04-11-de-diciembre-de-2026-edificios-del-plano-oficial).
- **v0.4: casas corregidas**: 300 casas con diámetros documentados de 7–12 m y muros de hasta 4 m; los frisos ya no se reparten al azar, solo los llevan las cinco estructuras documentadas.
- Relieve v0.3: fuera de la muralla, SRTM de 30 m (cresta, escarpe oeste hacia el Utcubamba y loma norte); junto a la muralla, terreno modelado. Detalle en [`plan-3d.md`](./plan-3d.md#v03-9-de-diciembre-de-2026-relieve-srtm).
- Posiciones v0.2: el contorno de la muralla, el muro del Pueblo Alto, los corredores de los accesos, el Torreón, el Tintero, 19 casas circulares y la cumbre al norte se toman de OpenStreetMap (ODbL). Son contornos y marcadores aproximados, no una planimetría. Detalle en [`plan-3d.md`](./plan-3d.md#v02-8-de-diciembre-de-2026).
- Plataforma alargada de ~584 × 110 m sobre la cresta caliza, con el contorno de OSM (ensanche oeste y punta norte), con muralla perimétrica de 10–20 m de altura según la pendiente.
- Tres accesos en embudo (dos al este y uno al oeste) que entran en perpendicular a la muralla, suben y se estrechan hasta el paso de una persona.
- Pueblo Alto al norte y oeste, delimitado por el muro interior de OSM, con tres sectores y dos accesos (uno al norte y centro y otro solo al sur).
- Torreón (~7 m) en el extremo norte y Tintero (cono truncado invertido de ~5,5 m) al sur.
- Una casa con techo cónico en la capa `reference`, marcada como hipótesis.
- GLB LOD0/LOD1 con Draco, `hero.jpg` propio, seis paradas y cuatro capas. Sin fotografías oficiales ni texturas de IA.

## Evidencia

- Dossier: [`docs/fuentes/kuelap.md`](../../fuentes/kuelap.md)
- Cobertura: [`cobertura.md`](./cobertura.md)
- Plan 3D y pipeline: [`plan-3d.md`](./plan-3d.md)
- Ficha publicada: `public/cities/kuelap/city.json`

## Decisión

**Decisión actual (11 de diciembre de 2026):** la v0.4 incorpora los edificios mayores que el plano oficial del circuito cultural numera y que las fuentes de texto describen. El plano es esquemático y no trae escala gráfica: se usó una semejanza anclada en el Templo Mayor y el Torreón para leer posiciones, con ±10–20 m de incertidumbre, y se declara inferido. No se reconstruyen techos cónicos ni alturas originales no conservadas; no se reproducen paños concretos de frisos. **v0.2 (8 de diciembre de 2026):** contorno, accesos, muro del Pueblo Alto, Torreón, Tintero y 19 casas pasan a OpenStreetMap; siguen siendo aproximados y se declaran así. No se publica como `released`.
