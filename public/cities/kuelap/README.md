# Kuélap — preview v0.2

<!-- metrics:city:kuelap:start -->
**Estado canónico:** `available` · `preview` · v0.2 · evidencia mixta · QA `partial`.

| Modelo | Triángulos | Bytes | Imágenes | Draw calls |
|---|---:|---:|---:|---:|
| LOD0 | 205.840 | 1.486.608 | 15 | 13 |
| LOD1 | 75.690 | 817.156 | 15 | 12 |
<!-- metrics:city:kuelap:end -->

- Estado: **preview navegable**. `availability: "available"`, `maturity: "preview"`, `version: "v0.2"`, `evidence: "mixed"`, `qa: "partial"`.
- Alcance: plataforma amurallada; no representa las ~136 ha del complejo.
- Medidas documentadas de la muralla, el Tintero, el Torreón y el muro del Pueblo Alto; contorno, accesos, muro del Pueblo Alto, Torreón, Tintero y 19 casas según OpenStreetMap (ODbL, aproximados); el resto de casas y los desniveles son inferidos.
- Los frisos son dibujo propio; el techo cónico es una hipótesis en la capa `reference`.
- Se muestra la muralla completa, sin el colapso del muro sur de 2022.
- Fuente Blender: `blender/kuelap/kuelap_highpoly_v0.2.blend` (la v0.1 se conserva); los LOD se regeneran con `scripts/kuelap/` y no se versionan.
- Documentación: `docs/remaster/kuelap/` y `docs/fuentes/kuelap.md`.
- QA desktop headless 1600×900 y 1080p emulado; QA de hardware real pendiente. Sin imágenes oficiales ni texturas de IA.
