# Kuélap — preview v0.4

<!-- metrics:city:kuelap:start -->
**Estado canónico:** `available` · `preview` · v0.4 · evidencia mixta · QA `partial`.

| Modelo | Triángulos | Bytes | Imágenes | Draw calls |
|---|---:|---:|---:|---:|
| LOD0 | 205.538 | 1.600.392 | 15 | 13 |
| LOD1 | 74.928 | 860.288 | 15 | 12 |
<!-- metrics:city:kuelap:end -->

- Estado: **preview navegable**. `availability: "available"`, `maturity: "preview"`, `version: "v0.4"`, `evidence: "mixed"`, `qa: "partial"`.
- Alcance: plataforma amurallada; no representa las ~136 ha del complejo.
- Medidas documentadas de la muralla, el Tintero, el Torreón, el muro del Pueblo Alto, el Castillo, la Kallanca y la Plataforma Circular; contorno, accesos, muro del Pueblo Alto, Torreón, Tintero y 19 casas según OpenStreetMap (ODbL, aproximados); la posición de los edificios mayores se lee del plano del circuito cultural del Ministerio de Cultura (esquemático, sin escala) y el resto de casas, desniveles y orientaciones son inferidos.
- Los frisos son dibujo propio, solo en las cinco estructuras documentadas; el techo cónico es una hipótesis en la capa `reference`.
- Se muestra la muralla completa, sin el colapso del muro sur de 2022.
- Fuente Blender: `blender/kuelap/kuelap_highpoly_v0.4.blend` (las versiones anteriores se conservan); los LOD se regeneran con `scripts/kuelap/` y no se versionan.
- Documentación: `docs/remaster/kuelap/` y `docs/fuentes/kuelap.md`.
- QA desktop headless 1600×900 y 1080p emulado; QA de hardware real pendiente. Sin imágenes oficiales ni texturas de IA.
