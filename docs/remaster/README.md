# Remasterizaciones

El estándar de calidad es [`../estandares/ciudad.md`](../estandares/ciudad.md). Toda ciudad publicada debe cumplirlo; la auditoría está en [`../estandares/auditoria-ciudades.md`](../estandares/auditoria-ciudades.md). La caché vigente se genera por hash en build; las menciones a `v7`, `v22`, `v27`, `v34`, `v38` o `v39` en documentos de release son históricas.

- [Caral](./caral/README.md): remaster v2 desplegado y contenido cerrado como ciudad representativa; LOD0/LOD1 con Draco y fallback v1. Es la plantilla técnica del proyecto. Incidencia Android P2 documentada.
- [Chavín de Huántar](./chavin/README.md): preview web v0.4 con pase v0.8; planta ajustada a PE-330 y OpenStreetMap, relieve SRTM, ríos de OSM, Lanzón derivado del escaneo CyArk (CC BY-NC-SA 4.0) y Portada con fustes acanalados. Dintel y escalera cerrados en `chavin/decisiones.md`; QA móvil/1080p pendiente y kiosco comercial bloqueado por la licencia del Lanzón.
- [Aypate](./aypate/README.md): preview web v0.5 con high-poly navegable y entorno con relieve SRTM; núcleo inca, Qhapaq Ñan y bosque de neblina, con layout macro y escala contrastados con el plano de 2013. Cotas de conjunto cerradas en `aypate/cotas.md`; cotas finas cerradas como no alcanzables con fuente pública. QA móvil/1080p pendiente.
- [Narihualá](./narihuala/README.md): preview web v0.3 interpretativo; montículo este y capilla desde SIGRID 2018; montículo oeste, plaza y accesos inferidos. Se retiraron las escalinatas esquemáticas de v0.2; las rampas documentadas se omiten hasta contar con planimetría que las ubique. Plano de sectores y QA móvil/1080p pendientes.
- [Chan Chan](./chan-chan/README.md): preview web v0.3 de Nik An sobre su contorno de OpenStreetMap, con huachaque, sector sur y contornos de las ciudadelas vecinas; LOD0/LOD1, seis paradas, cuatro capas y QA desktop headless. QA de hardware real pendiente.
- [Wari](./wari/README.md): preview web v0.3 del núcleo monumental sobre relieve SRTM y posiciones de OpenStreetMap; LOD0/LOD1, seis paradas, cuatro capas y QA desktop headless. No representa las 2.000 ha; QA de hardware real pendiente.

<!-- metrics:remaster-status:start -->
| Ciudad | Disponibilidad | Madurez | Evidencia | QA | LOD0 tris / bytes | LOD1 tris / bytes | Draw calls LOD0/LOD1 |
|---|---|---|---|---|---|---|---|
| Caral | `available` | `released` · v2 | Mixta | `waived` (P2 Android) | 230.800 / 3.277.080 B | 56.332 / 799.260 B | 45 / 31 |
| Chavín de Huántar | `available` | `preview` · v0.4 | Mixta | `partial` | 249.926 / 1.730.124 B | 42.422 / 741.056 B | 19 / 16 |
| Chan Chan | `available` | `preview` · v0.4 | Mixta | `partial` | 189.036 / 2.258.636 B | 66.117 / 863.548 B | 13 / 11 |
| Wari | `available` | `preview` · v0.3 | Mixta | `partial` | 153.516 / 1.754.036 B | 56.474 / 1.070.008 B | 17 / 13 |
| Aypate | `available` | `preview` · v0.5 | Mixta | `partial` | 219.160 / 2.114.528 B | 33.342 / 394.772 B | 17 / 15 |
| Narihualá | `available` | `preview` · v0.3 | Interpretativa | `partial` | 117.420 / 1.352.368 B | 25.347 / 405.668 B | 14 / 13 |
| Huacas de Moche | `available` | `preview` · v0.3 | Mixta | `partial` | 153.532 / 2.550.088 B | 45.883 / 768.560 B | 18 / 15 |
| Pachacamac | `available` | `preview` · v0.4 | Mixta | `partial` | 159.942 / 2.498.296 B | 58.940 / 1.044.252 B | 17 / 16 |
| Kuélap | `available` | `preview` · v0.4 | Mixta | `partial` | 205.538 / 1.600.392 B | 74.928 / 860.288 B | 13 / 12 |
| Áspero | `available` | `preview` · v0.1 | Mixta | `partial` | 161.934 / 637.556 B | 49.241 / 330.360 B | 18 / 14 |
| Chankillo | `available` | `preview` · v0.1 | Mixta | `partial` | 185.152 / 1.524.060 B | 55.569 / 532.036 B | 14 / 13 |
| El Brujo | `research` | `research` | No aplica | No aplica | — | — | — |
| Túcume | `research` | `research` | No aplica | No aplica | — | — | — |
| Marcahuamachuco | `research` | `research` | No aplica | No aplica | — | — | — |
<!-- metrics:remaster-status:end -->
