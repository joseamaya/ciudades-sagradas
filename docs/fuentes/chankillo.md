# Chankillo — ficha de investigación

**Estado:** preview 3D v0.1 del núcleo monumental (11 de diciembre de 2026).
**Consulta:** 11 de diciembre de 2026.
**Tipología:** observatorio solar y centro ceremonial amurallado; no una ciudad reconstruida.

## Cronología y contexto

El complejo se ubica en el valle de Casma, Áncash. La ficha de UNESCO sitúa el bien prehistórico en torno a 500–200 a. C.; la descripción de UNESCO y el estudio de Ghezzi y Ruggles destacan las Trece Torres como marcadores del horizonte solar. Las cronologías varían según el componente: no asignar automáticamente la fecha de las torres a todos los edificios.

UNESCO inscribió el **Complejo Arqueoastronómico de Chankillo en 2021**, no en 2025. En 2025 el Ministerio de Cultura informó nuevos hallazgos; son investigación reciente, no base para rehacer retrospectivamente la fecha de las torres sin publicación técnica.

## Arquitectura y paisaje

- Trece torres cúbicas alineadas sobre una cresta.
- Edificio y puntos de observación al este y oeste, según el expediente y la investigación publicada.
- Complejo amurallado, sectores administrativos/ceremoniales y relación con el horizonte y el paisaje desértico.
- El expediente de nominación incluye mapas y referencias a levantamientos topográficos, escaneo láser terrestre y LiDAR aéreo.

## Evidencia, límites y propuesta

| Tema | Estado para el atlas |
|---|---|
| Alineación y número de torres | Documentados en publicaciones y expediente UNESCO. |
| Arquitectura de la fortaleza y sectores | Planimetría y registros disponibles; estudiar cada fuente antes de definir la reconstrucción. |
| Trayectoria anual del Sol | Fenómeno verificable; requiere modelar fecha, latitud y horizonte con datos medidos. |
| Función de cada edificio y rito | Diferenciar interpretación académica de evidencia material. |
| Modelo 3D CyArk/WMF | Existe documentación 3D; confirmar archivo descargable, atribución y licencia exacta para cada asset. La política reportada incluye restricciones no comerciales. |

**Alcance recomendado:** una escena acotada que incluya las torres, los dos puntos de observación y la cresta; una futura capa temporal que ilustre solsticios y fechas seleccionadas con la posición solar calculada, no presets de luz artística. No reconstruir el complejo de 4.480 ha en detalle en una sola escena.

## Fuentes públicas

- UNESCO, ficha del Complejo Arqueoastronómico de Chankillo: <https://whc.unesco.org/en/list/1624/>
- Expediente de nominación y levantamientos: <https://whc.unesco.org/document/172302>
- Mapas del bien: <https://whc.unesco.org/en/list/1624/maps/>
- Ghezzi y Ruggles, *Chankillo: A 2300-Year-Old Solar Observatory in Coastal Peru*, *Science* 2007: <https://pubmed.ncbi.nlm.nih.gov/17332405/>
- CyArk / World Monuments Fund, proyecto Chankillo: <https://cyark.org/projects/chankillo>
- CyArk, política de uso de datos: <https://cyark.org/data-use-policy>
- SRTM GL1 de 30 m (NASA/USGS, dominio público) vía OpenTopoData: <https://www.opentopodata.org/datasets/srtm/>
- Ministerio de Cultura, hallazgo comunicado en 2025: <https://www.gob.pe/institucion/chankillo/noticias/1303479-ministerio-de-cultura-historico-hallazgo-en-chankillo-redefine-los-origenes-de-la-astronomia-andina>

## Decisión

El paquete de datos 3D de CyArk/WMF no se ha integrado: su licencia y disponibilidad deben verificarse con CyArk, y la política de datos puede excluir usos comerciales. La preview v0.1 se construye desde cero con medidas publicadas (expediente UNESCO y artículos de Ghezzi y Ruggles) y geometría propia; no usa mallas, nubes de puntos ni imágenes oficiales. La noticia de 2025 no se usa como resultado revisado por pares.

## Preview v0.1 (11 de diciembre de 2026)

- Alcance: Trece Torres, Edificio del Observatorio y punto oeste, punto este, Templo Fortificado y Centro Administrativo, con un tramo del Sector 3.
- Documentado: dimensiones totales de torres, observatorios, murallas, plataforma y Templo de los Pilares; eje del sitio; número de puertas; función astronómica del horizonte de torres.
- Inferido: altura individual de cada torre dentro de 2–6 m, altura conservada de muros, plantas internas, posición de puertas, trazado de sectores, vegetación.
- Interpretativo: uso ritual concreto del dispositivo solar.
- QA: desktop headless; hardware real pendiente (#71). `qa: partial`.
- Plan, cobertura y pipeline: `docs/remaster/chankillo/`.
