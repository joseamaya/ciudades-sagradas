# Wari — dossier de fuentes

**Estado:** preview web v0.2 del núcleo monumental; `available`, `maturity: preview`, `qa: partial`. La ficha documental se conserva como base de evidencia.
**Fecha de consulta de fuentes:** 24 de octubre de 2026.
**Actualizado:** 8 de diciembre de 2026.

## Alcance del piloto

El piloto solo-datos del 31 de octubre de 2026 validó la ficha sin geometría. Se conserva como base de evidencia. El 4 de noviembre de 2026 se inició el preview 3D del **núcleo monumental**, no de las 2.000 ha del sitio. Ver [`docs/remaster/wari/`](../remaster/wari/README.md).

## Preview 3D v0.3 — núcleo monumental

- Fuente: `blender/wari/wari_highpoly_v0.3.blend` (`scripts/wari/build_wari_highpoly_v0_3.py`), con `scripts/wari/osm_wari.py` y `scripts/wari/srtm_wari.json`.
- Relieve: SRTM GL1 de 30 m (NASA/USGS, dominio público), consultado vía OpenTopoData el 8 de diciembre de 2026.
- OpenStreetMap (ODbL, misma fecha): puntos de Vegachayoc Moqo, Monqachayoc, dos mausoleos y la piedra «astronómica o de sacrificio»; tres estructuras circulares (`historic=ruins`); cuatro murallas y dos muros; contornos de 16 cubiertas modernas sobre áreas excavadas. OSM no nombra el sector de las murallas; esa atribución no se publica.
- Las fichas técnicas del Ministerio de Cultura consultadas (sector B y ficha general) dan solo una coordenada UTM de referencia (zona 18 S) y ubican Sullu Cruz, Capillapata, Vegachayoc Moqo, Monqachayoc, Moraduchayoc y Cheqo Huasi en la parte baja del complejo, sin posiciones por sector. Capillapata y Cheqo Huasi siguen sin posición documentada.
- Coordenadas de la ficha: −13,0600, −74,1995 (núcleo entre Vegachayoc Moqo y Monqachayoc); las anteriores (−13,063, −74,205) caían ~0,7 km al suroeste.

## Preview 3D v0.2 — núcleo monumental

- Fuente: `blender/wari/wari_highpoly_v0.2.blend` (`scripts/wari/build_wari_highpoly_v0_2.py`).
- LOD0: 173.494 tris / 1.700.908 B; LOD1: 63.275 tris / 1.060.420 B; 15/14 draw calls.
- Todos los sectores asentados sobre el terreno; muros de pirca con derrumbe; enlucido blanco y banda roja solo en caras interiores.
- Plaza con patio hundido y conjuntos de patios con galerías: inferidos. Templo en D con nichos y altar; Capillapata con muros transversales; Monqachayoc como recinto hundido con mausoleo de losas (profundidad interpretativa); Cheqo Huasi con galerías de dos niveles.
- Barrios: 34 recintos de pirca inferidos, no un plano.
- Sin imágenes oficiales ni texturas de IA.

## Preview 3D v0.1 — núcleo monumental

- Fuente: `blender/wari/wari_highpoly_v0.1.blend`.
- LOD0: 158.216 tris / 1.794.588 B; LOD1: 26.224 tris / 677.480 B; 15/13 draw calls; texturas 176/80 MB de VRAM estimada.
- Seis paradas: núcleo monumental, templo en D de Vegachayoc Moqo, plaza y patio hundido, Capillapata, Monqachayoc y Cheqo Huasi.
- Capillapata: muros dobles de 8–12 m, base ~3 m y coronamiento 0,8–1,2 m; se modela un segmento de 360 m.
- Monqachayoc: patio hundido y mausoleo en corte interpretativo; no se reconstruye el interior ni la profundidad exacta.
- No se modelan las 2.000 ha, los barrios completos ni el trazado urbano cerrado.
- Sin imágenes oficiales ni texturas de IA.

## Ficha

| Campo | Dato |
|---|---|
| Nombre | Complejo Arqueológico Wari (Huari) |
| Cultura | Wari |
| Período | 600–1100 d. C. |
| Ubicación | Pacaycasa, provincia de Huamanga, Ayacucho |
| Coordenadas | 13°03′47″ S, 74°12′18″ O (aproximadas) |
| Altitud | 2600–2900 m s. n. m. |
| Extensión | ~2.000 ha (algunas fuentes: 2.200 ha) |
| Protección | Patrimonio Cultural de la Nación; no figura en la Lista del Patrimonio Mundial |

## Cronología

- Fundación hacia 400 d. C.; expansión y apogeo entre 600 y 1000 d. C.
- Colapso y abandono hacia 1000–1100 d. C.
- Capital del primer imperio andino y uno de los mayores centros urbanos del Perú prehispánico.
- Su influencia alcanzó la costa y la sierra central y sur.

## Arquitectura y urbanismo

- Extensos barrios y recintos de piedra, con plazas, patios y galerías.
- Templos en forma de D, característicos de Wari.
- Sectores conocidos: Vegachayoc Moqo, Capillapata, Monqachayoc, Cheqo Huasi, Sullu Cruz.
- Muros de piedra con revoque y pintura; se reportan paredes blancas y rojas y murales.
- Sistemas de almacenamiento, canales y control del agua.
- Trazado complejo, no ortogonal; la organización urbana aún se discute.
- Tumbas y galerías subterráneas; muchas fueron saqueadas.

## Materiales y técnicas

- Piedra labrada y mampostería.
- Mortero de barro y revoques.
- Pintura mural y policromía.
- Cerámica polícroma, textiles, metalurgia y talla.
- Arquitectura de élite y barrios de producción.

## Conservación y protección

- Wari es Patrimonio Cultural de la Nación; **no figura en la Lista del Patrimonio Mundial**.
- El Ministerio de Cultura reporta acciones de conservación y recuperación del complejo (2022 y 2025).
- Las tumbas y galerías subterráneas fueron saqueadas en distintos momentos; muchos contextos se perdieron.
- No se reconstruyen vacíos, alturas o trazados como hechos cerrados.

## Paisaje y economía

- Sierra de Ayacucho, entre quebradas y alturas.
- Agricultura, pastoreo, producción artesanal y redes de intercambio.
- Wari articuló un territorio imperial con centros administrativos y caminos.
- El agua y el control de pisos ecológicos fueron claves.

## Evidencia y certeza

| Tema | Estado | Nota |
|---|---|---|
| Sectores monumentales | Documentado | Excavaciones y planos. |
| Templos en D | Documentado | Arquitectura diagnóstica Wari. |
| Trazado urbano completo | Discutido | Extensión y organización en revisión. |
| Alturas originales | Inferido | Muros y derrumbes. |
| Techos y cubiertas | Inferido | Materiales perecederos. |
| Colores y murales | Parcial | Restos de pintura y fuentes. |
| Población | Interpretativo | Estimaciones variables. |

## Fuentes públicas

- Ministerio de Cultura, Museo de Sitio Wari: <https://museos.cultura.pe/museos/museo-de-sitio-wari>
- Ministerio de Cultura, acciones en el Complejo Arqueológico Wari (2025): <https://www.gob.pe/institucion/cultura/noticias/1307463-ministerio-de-cultura-rinde-homenaje-a-luis-guillermo-lumbreras-y-anuncia-acciones-de-recuperacion-del-patrimonio-en-ayacucho>
- Ministerio de Cultura, proyecto de conservación de Wari (2022): <https://www.gob.pe/institucion/cultura/noticias/641571-ayacucho-ministerio-de-cultura-impulsa-proyecto-para-mejorar-y-conservar-el-complejo-arqueologico-wari>
- The Metropolitan Museum of Art, *Wari Imperial Art*: <https://www.metmuseum.org/essays/wari-imperial-art>
- Ochatoma Paravicino, J. y Cabrera Romero, M., *El área sagrada de Wari* (referencia bibliográfica).
- Isbell, W. H., estudios sobre Wari y el Horizonte Medio (referencia bibliográfica).
- Revistas IPGH, artículo open access sobre urbanización Wari: <https://www.revistasipgh.org/index.php/rearam/article/download/6051/6812>
- Mincetur, ficha de inventario 1125: <https://consultasenlinea.mincetur.gob.pe/fichaInventario/index.aspx?cod_Ficha=1125>
- Ministerio de Cultura, hallazgos en Vegachayuq Moqo y Monqachayuq (2015): <https://www.gob.pe/institucion/cultura/noticias/48289-importantes-hallazgos-en-complejo-arqueologico-wari>
- Guía práctica de viaje, Ayacucho–Wari (PROMPERÚ/Mincul): <https://cdn.www.gob.pe/uploads/document/file/5534841/4924195-ayacucho_gppv_espanol.pdf>

## Notas de reconstrucción

- Prioridad: núcleo monumental y relación con la sierra; no todo el sitio.
- El trazado completo es una hipótesis: se modela lo documentado y se marca lo inferido.
- Los templos en D y las galerías son los elementos visuales clave.
- Revoques blancos y rojos, murales y piedra vista definen la paleta.
- No se inventan edificios, torres ni iconografías.
- Se evita la imagen de ciudad inca: Wari es anterior y distinto.

## Imágenes y licencias

- No se incluyen fotografías oficiales de Ministerio de Cultura, museos o academia en el repositorio.
- Las imágenes de referencia se consultan en línea y se citan; para publicar se requiere permiso o una alternativa CC0/CC BY.
- La ficha no usa imágenes como textura ni como prueba de un estado reconstruido.
