# Chan Chan — dossier de fuentes

**Estado:** preview web v0.4 de Nik An (10 de diciembre de 2026); `available`, `maturity: preview`, `qa: partial`. La ficha documental se conserva como base de evidencia.
**Fecha de consulta de fuentes:** 24 de octubre de 2026.
**Actualizado:** 4 de noviembre de 2026.

## Alcance del piloto

El piloto solo-datos del 31 de octubre de 2026 validó la ficha y la cobertura sin geometría. Se conserva como base de evidencia. El 4 de noviembre de 2026 se inició el preview 3D de **Nik An**, no de las nueve ciudadelas ni de los 20 km² de la ciudad. Ver [`docs/remaster/chan-chan/`](../remaster/chan-chan/README.md).

## Preview 3D v0.1 — Nik An

- Fuente: `blender/chan-chan/chanchan_highpoly_v0.1.blend`.
- LOD0: 156.624 tris / 1.904.164 B; LOD1: 27.192 tris / 533.140 B; 14/13 draw calls; texturas 208/64 MB de VRAM estimada.
- Seis paradas: ingreso y muralla, plaza principal, corredor de peces y aves, audiencias, segunda plaza/depósitos y reservorio.
- La plaza principal se modela con 65 × 75 m; la muralla perimetral con 9 m de altura, base de 5 m y coronamiento de 1,4 m; las audiencias como recintos en U con nichos.
- No se modelan techos, alturas originales completas, policromía ni las nueve ciudadelas.
- Los relieves son geometrías inspiradas en motivos documentados, no una reproducción iconográfica.
- Sin imágenes oficiales ni texturas de IA.

## Preview 3D v0.2 — Nik An

- Fuente: `blender/chan-chan/chanchan_highpoly_v0.2.blend`.
- Corrige la muralla perimetral, que en la v0.1 quedaba flotando a 120–140 m: ahora es una doble muralla de 11,5 y 9 m con talud de derrumbe y un único acceso norte.
- Frisos en relieve de red con peces, peces, aves marinas y olas: motivos documentados en Nik An, dibujo propio y sin color.
- Recintos menores, conjuntos vecinos y litoral son inferidos o esquemáticos.

## Preview 3D v0.3 — Nik An y entorno

- Fuente: `blender/chan-chan/chanchan_highpoly_v0.3.blend`; datos en `scripts/chan-chan/osm_chanchan.py`.
- De OpenStreetMap (ODbL, consulta del 8 de diciembre de 2026): contorno de Nik An («Palacio Amurallado Nik An», ~11,6 ha, eje girado 14,5° al este del norte), el huachaque, doce muros interiores del sector sur y del anexo este, los contornos de nueve ciudadelas (Uhle, Rivero, Chayhuac, Bandelier, Laberinto, Velarde, Tello, Squier y Gran Chimú), 290 muros dentro del polígono de la zona arqueológica, cuatro huacas (Toledo, Las Conchas, El Higo y una sin nombre) y la línea de costa.
- Los contornos de OSM son aproximados y no sustituyen una planimetría arqueológica. Alturas, erosión, distancia entre muros, recintos menores del sur y la plataforma funeraria son inferidos.
- Las coordenadas de la ficha pasan al centro de Nik An (−8,1100, −79,0746); las anteriores (−8,105, −79,075) eran el centro general del sitio.

## Preview 3D v0.4 — planta medida de Nik An

- Fuente: `blender/chan-chan/chanchan_highpoly_v0.4.blend`; datos en `scripts/chan-chan/geo_chanchan.json`.
- **Levantamiento:** «Palacio Tschudi, Chan Chan, Peru», modelo fotogramétrico de PolarNick239 procesado con unas 2.000 fotos aéreas y 11.000 terrestres de CyArk (Open Heritage 3D, doi:10.26301/4h29-7e80), publicado en Zenodo con licencia CC BY 4.0 (registro 10290503). Se usa solo para medir: no se copia su malla ni su textura.
- **Escala y encaje:** el modelo está en metros. Sus seis esquinas de muralla caen a menos de 2 m de los vértices del contorno de Nik An en OpenStreetMap con un giro de 3,6° y sin cambio de escala, lo que confirma ambas fuentes. Ancho norte ~206 m y largo ~436 m.
- **Medido (documentado):** 735 tramos de muro vectorizados sobre el mapa de alturas (posición, grosor de coronamiento y cota de cima); suelos de cada patio sin muros a 2,5 m; plaza principal de ~64 × 70 m entre caras, con muros de ~4,5 m de espesor y ~5 m de alto, banqueta y rampa al sur; segunda plaza ~1,3 m más alta que la principal; huachaque hundido ~4 m; recinto sureste hundido ~3 m con una plataforma de ~39 × 52 m que se alza ~4 m y tiene hileras de celdas; muralla conservada a ~8 m sobre el terreno exterior.
- **Estado conservado:** las alturas son las actuales, con las restauraciones del sitio (muros de la plaza). No se reconstruye la altura original (9–12 m en la muralla según la literatura).
- **Inferido:** techos, agua y totorales del huachaque, retícula exacta de las celdas de la plataforma y su escalera, posición de los frisos en los muros de la plaza. El corredor de peces y aves y el altarcillo de las versiones anteriores no se identifican de forma inequívoca en la planta medida y no se modelan.
- **Exclusiones:** techos de protección modernos (plataforma, audiencias y anexo), árboles y casetas se excluyen de la vectorización.
- **Relieve:** SRTM 30 m (OpenTopoData, consulta del 10 de diciembre de 2026): Nik An a ~22 m s. n. m., el terreno baja hacia la costa (~5 m) y sube a ~40 m a 2 km al norte.

## Ficha

| Campo | Dato |
|---|---|
| Nombre | Chan Chan Archaeological Zone |
| Cultura | Reino Chimú |
| Período | Siglos IX–XV d. C.; apogeo en el siglo XV |
| Ubicación | Distrito de Huanchaco, Trujillo, La Libertad |
| Coordenadas | 8°06′28″ S, 79°04′29″ O |
| Propiedad UNESCO | 1.414,57 ha |
| Núcleo monumental | ~6 km² |
| Ciudad original | ~20 km² |
| Inscripción | Lista del Patrimonio Mundial, 1986, criterios (i)(iii); en peligro desde 1986 |

## Cronología

- Desarrollo Chimú entre los siglos IX y XV.
- Apogeo en el siglo XV, poco antes de la conquista inca.
- Capital del reino Chimú y ciudad de adobe más grande de América precolombina.
- Inscrita en la Lista del Patrimonio Mundial en 1986 y en la Lista en Peligro el mismo año.

## Arquitectura y urbanismo

- Nueve “ciudadelas” o palacios rectangulares, unidades autónomas amuralladas.
- 32 conjuntos semi-monumentales y cuatro sectores de producción.
- Templos, viviendas, depósitos, audiencias, plazas, reservorios y plataformas funerarias.
- Muros de adobe decorados con relieves geométricos, antropomorfos y zoomorfos.
- Nik An (ex Palacio Tschudi) es el conjunto más conocido y visitable.
- Trazado jerárquico y riguroso; refleja una estrategia política y social.
- Sistema de canales de unos 80 km desde los ríos Moche y Chicama.

## Materiales y técnicas

- Adobe y tierra; muros de gran espesor.
- Relieves en relieve sobre el barro, originalmente policromados.
- Madera, caña, totora y fibras.
- Textiles, metalurgia, talla en madera y producción artesanal.
- Conservación frágil: la lluvia, el agua subterránea y El Niño erosionan el adobe.

## Conservación

- La propiedad está inscrita en la Lista del Patrimonio Mundial y en la Lista en Peligro desde 1986.
- La lluvia, el agua subterránea, El Niño y la erosión del adobe son amenazas documentadas.
- La fragilidad del material exige evitar reconstrucciones visuales cerradas donde no hay evidencia.
- No se copian fotografías oficiales de UNESCO/Mincul/ICOMOS; se citan como referencia.
- El preview v0.1 se limita a Nik An y marca como inferidos los detalles no conservados.

## Paisaje y economía

- Costa desértica del valle de Moche.
- Agricultura intensiva con irrigación; pesca y recursos marinos.
- Producción textil, metalúrgica y de madera.
- La ciudad dependía de un delicado equilibrio entre agua, suelo y clima.

## Evidencia y certeza

| Tema | Estado | Nota |
|---|---|---|
| Nueve ciudadelas y trazado | Documentado | Planos y excavaciones. |
| Relieves y muros | Documentado | Conservados in situ. |
| Alturas originales de muros | Inferido | A partir de bases y derrumbes. |
| Techos y cubiertas | Inferido | Materiales perecederos. |
| Colores originales | Parcial | Restos de pintura. |
| Población y densidad | Interpretativo | Estimaciones variables. |
| Uso de cada recinto | Documentado/interpretado | Audiencias, depósitos, ritual. |

## Fuentes públicas

- UNESCO, *Chan Chan Archaeological Zone*, n.º 366: <https://whc.unesco.org/en/list/366/>
- UNESCO, documentos, evaluación ICOMOS 1986 y misión 2007: <https://whc.unesco.org/en/list/366/documents/>
- ICOMOS, evaluación 1986: <https://whc.unesco.org/document/153276>
- UNESCO, misión reactiva 2007: <https://whc.unesco.org/document/8954>
- Proyecto Especial Complejo Arqueológico Chan Chan: <https://chanchan.gob.pe/>
- Ministerio de Cultura, Museo de Sitio de Chan Chan: <https://museos.cultura.pe/museos/museo-de-sitio-de-chan-chan>
- UNESCO, mapa de la propiedad (2013): <https://whc.unesco.org/document/126941>
- Mincetur / Plan COPESCO, Conjunto Nik An: <https://www.gob.pe/institucion/uicet/noticias/791282-plan-copesco-nacional-entrega-terreno-para-inicio-de-obras-en-el-conjunto-nik-an-del-complejo-arqueologico-de-chan-chan>
- Narváez, *Chan Chan: chronology and stratigraphic contents*, Andean Past: <https://journals.maine.edu/andean_past/article/download/2677/2673>
- DDC La Libertad, *Chan Chan: esplendor y legado*: <https://ddclalibertad.gob.pe/transparencia/pdf/LibroChanChanEsplendorlegado.pdf>
- OpenStreetMap, contornos de Nik An, ciudadelas, muros, huacas y costa (© colaboradores de OpenStreetMap, ODbL): <https://www.openstreetmap.org/#map=16/-8.1100/-79.0746>
- PolarNick239, *Palacio Tschudi, Chan Chan, Peru* (modelo fotogramétrico, CC BY 4.0): <https://zenodo.org/records/10290503>
- CyArk / Open Heritage 3D, fotografías del Palacio Tschudi: <https://doi.org/10.26301/4h29-7e80>
- SRTM 30 m vía OpenTopoData: <https://www.opentopodata.org/datasets/srtm/>

## Notas de reconstrucción

- Prioridad: escala de las ciudadelas, muros, plazas y relieve.
- El adobe se modela con variación de color y erosión; no como plástico uniforme.
- Los relieves se inspiran en motivos documentados; no se inventan figuras.
- Los techos y cubiertas son hipótesis; se muestran como estructura ligera.
- La luz costera, el polvo y la humedad son parte del ambiente.
- Se evita la imagen de “ciudad perdida” selvática: Chan Chan es desierto costero.

## Imágenes y licencias

- No se incluyen fotografías oficiales de UNESCO/Mincul/ICOMOS en el repositorio.
- Las imágenes de referencia se consultan en línea y se citan; para publicar se requiere permiso o una alternativa CC0/CC BY.
- La ficha no usa imágenes como textura ni como prueba de un estado reconstruido.
