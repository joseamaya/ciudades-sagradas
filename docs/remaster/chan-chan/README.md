# Chan Chan — preview de Nik An

Estado: **preview web v0.4 de Nik An**, `availability: available`, `maturity: preview`, `qa: partial`.
Fecha: 4 de noviembre de 2026; v0.2 y v0.3 el 8 de diciembre de 2026; v0.4 el 10 de diciembre de 2026.

## Alcance

El piloto documental se conserva como base de evidencia. El preview 3D se limita a **Nik An**, el conjunto amurallado visitable, no a las nueve ciudadelas ni a los 20 km² de la ciudad.

- GLB LOD0/LOD1, `hero.jpg`, seis paradas, cuatro capas y cuatro presets de luz.
- Métricas actuales en `public/cities/chan-chan/README.md` (generadas por `npm run docs:metrics`).
- v0.2: doble muralla a nivel del suelo (corrige la muralla flotante de la v0.1), frisos de red, peces, aves y olas, más depósitos y recintos menores, conjuntos vecinos y litoral esquemáticos. Ver [`plan-3d.md`](./plan-3d.md#v02-8-de-diciembre-de-2026).
- v0.3: muralla sobre el contorno real de Nik An (OpenStreetMap), gran huachaque y sector sur, suelo a nivel 0 (corrige las salas flotantes), contornos de las ciudadelas vecinas y costa real. Ver [`plan-3d.md`](./plan-3d.md#v03-8-de-diciembre-de-2026).
- v0.4: planta interior medida en un levantamiento fotogramétrico publicado (CC BY 4.0): 735 tramos de muro con su grosor y altura conservada, suelos de cada patio, plaza con frisos, audiencias, depósitos del anexo este, huachaque y plataforma funeraria; muralla con su altura conservada y entorno sobre relieve SRTM. Ver [`plan-3d.md`](./plan-3d.md#v04-10-de-diciembre-de-2026).
- No se copian fotografías oficiales de UNESCO/Mincul/ICOMOS; no hay texturas de IA.

## Evidencia

- Dossier: [`docs/fuentes/chan-chan.md`](../../fuentes/chan-chan.md)
- Cobertura: [`cobertura.md`](./cobertura.md)
- Plan 3D: [`plan-3d.md`](./plan-3d.md)
- Plan histórico del piloto: [`plan.md`](./plan.md)
- Ficha publicada: `public/cities/chan-chan/city.json`

## Decisión

**Decisión actual (4 de noviembre de 2026):** se construye un preview 3D de Nik An. Las alturas originales, techos, colores, relieves y posición de algunos recintos se presentan como inferidos o interpretativos, nunca como hechos cerrados. La QA de hardware sigue pendiente; no se publica como `released`.

El siguiente paso es Wari, con el mismo criterio de núcleo representativo y evidencia explícita. Ver [`plan-3d.md`](./plan-3d.md).

## Documentos

- [`plan-3d.md`](./plan-3d.md): alcance, fases y límites del preview.
- [`plan.md`](./plan.md): plan histórico del piloto solo-datos.
- [`cobertura.md`](./cobertura.md): elementos modelados, inferidos y diferidos.
