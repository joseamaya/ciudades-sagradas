# Pachacamac — preview v0.4

<!-- metrics:city:pachacamac:start -->
**Estado canónico:** `available` · `preview` · v0.4 · evidencia mixta · QA `partial`.

| Modelo | Triángulos | Bytes | Imágenes | Draw calls |
|---|---:|---:|---:|---:|
| LOD0 | 159.942 | 2.498.296 | 24 | 17 |
| LOD1 | 58.940 | 1.044.252 | 24 | 16 |
<!-- metrics:city:pachacamac:end -->

- Estado: **preview navegable**. `availability: "available"`, `maturity: "preview"`, `version: "v0.4"`, `evidence: "mixed"`, `qa: "partial"`.
- Alcance: núcleo monumental; no representa las ~500 ha.
- Relieve SRTM de 30 m. Posiciones, orientaciones y huellas generales del levantamiento con dron del Ministerio de Cultura (2020), georreferenciado sobre OpenStreetMap. Se añaden trazas simplificadas de las planimetrías de seis edificios (hojas 17, 21, 55, 59, 91 y 95); no son una digitalización métrica exhaustiva.
- El levantamiento aporta planimetría, no alzados detallados. Altura y espesor de las trazas se representan de forma esquemática; no se reconstruyen cubiertas, decoración ni fases no medidas. La identificación de la Plaza de los Peregrinos sigue siendo hipotética.
- Fuente Blender: `blender/pachacamac/pachacamac_highpoly_v0.4.blend` (v0.1–v0.3 se conservan); los LOD se regeneran con `scripts/pachacamac/` y no se versionan.
- Documentación: `docs/remaster/pachacamac/` y `docs/fuentes/pachacamac.md`.
- QA de hardware real pendiente. `qa: partial`; no se declara `released`. Sin imágenes oficiales ni texturas de IA.
