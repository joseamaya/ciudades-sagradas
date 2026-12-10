# Pachacamac — preview v0.3

<!-- metrics:city:pachacamac:start -->
**Estado canónico:** `available` · `preview` · v0.3 · evidencia mixta · QA `partial`.

| Modelo | Triángulos | Bytes | Imágenes | Draw calls |
|---|---:|---:|---:|---:|
| LOD0 | 188.106 | 2.939.220 | 29 | 23 |
| LOD1 | 56.651 | 1.189.852 | 29 | 21 |
<!-- metrics:city:pachacamac:end -->

- Estado: **preview navegable**. `availability: "available"`, `maturity: "preview"`, `version: "v0.3"`, `evidence: "mixed"`, `qa: "partial"`.
- Alcance: núcleo monumental; no representa las ~500 ha.
- Relieve SRTM de 30 m. Posiciones, orientaciones y huellas de los templos, el Acllawasi, las pirámides 1 y 2, las calles y tramos de muralla según la planimetría general del levantamiento con dron del Ministerio de Cultura (2020), georreferenciada sobre OpenStreetMap; cotas de cima de su MDE. La identificación de la plaza, las plantas internas y las pirámides esquemáticas son inferidas.
- Los murales del Templo Pintado son motivos propios, no la iconografía real.
- Fuente Blender: `blender/pachacamac/pachacamac_highpoly_v0.3.blend` (v0.1 y v0.2 se conservan); los LOD se regeneran con `scripts/pachacamac/` y no se versionan.
- Documentación: `docs/remaster/pachacamac/` y `docs/fuentes/pachacamac.md`.
- QA desktop headless 1600×900 y 1080p emulado; QA de hardware real pendiente. Sin imágenes oficiales ni texturas de IA.
