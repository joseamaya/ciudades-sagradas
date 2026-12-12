# Áspero — cobertura del preview

Fecha: 11 de diciembre de 2026 (v0.1).
Alcance: **centro urbano monumental** del componente AS-01 (18,75 ha) y su relación inmediata con el litoral. No se modelan las 513,08 ha de la poligonal del complejo ni las 22 zonas una a una.

| Elemento | Evidencia | Detalle | Estado |
|---|---|---|---|
| Emplazamiento litoral | Documentado | Costa de Supe Puerto, a ~500 m del Pacífico, en el valle de Supe, ~30 m s. n. m. Relieve del entorno: SRTM de 30 m. | Terreno |
| Poligonal del componente AS-01 | Documentado / inferido | 18,75 ha y UTM central de la monografía; la forma exacta se aproxima a partir del plano general esquemático. | Terreno |
| Huaca Alta (sector A) | Documentado / inferido | 50,28 m E-O × 39,7 m N-S y 15 m de alto (monografía). Tres niveles de plataformas, escalera central con descanso, muros estructurales de piedra en seco. Planta interna y alturas por nivel inferidas. | High-poly |
| Plaza circular de Huaca Alta | Documentado / inferido | Muro perimetral de 2,60 m. Diámetro no publicado: inferido. | High-poly |
| Huaca de los Ídolos (sector B) | Documentado / inferido | 45 m E-O × 40 m N-S y 13,5 m de alto (monografía). Plaza circular de 16 m de diámetro con monolitos de 1,80 m. Recintos de la cima. | High-poly |
| Huaca de los Sacrificios (sector L) | Documentado / inferido | 34,54 m E-O × 40,09 m N-S y 10,50 m de alto. Escalera principal flanqueada por plataformas, escaleras auxiliares y salón ceremonial con fogón central. | High-poly |
| Plaza Central (sector U) | Documentado / inferido | Sector documentado; forma y medidas inferidas. | High-poly |
| Almacenes (sector I) | Documentado / inferido | 814,39 m². Distribución de recintos inferida. | High-poly |
| Conjunto residencial (sector R) | Documentado / inferido | 28.946,83 m²; unidades R1 (250 m²) y R2 (200 m²). Montículos, recintos y conchales inferidos. | High-poly |
| Sectores menores (F, O, P, Q, T, W) | Inferido | Plataformas y conchales dispuestos según la lectura del plano general. | High-poly |
| Casas circulares y rectangulares menores | Inferido | 12-14 lados, muros bajos de piedra, techos omitidos. No se conservan. | High-poly |
| Vegetación litoral | Inferido | Juncos de humedal y algarrobos, dibujo propio. | Props |
| Conchales domésticos | Documentado / inferido | Desechos marinos documentados en los sectores residenciales; forma y volumen inferidos. | Props |
| Geoglifos lineales | Documentado / interpretativo | Existencia documentada al sureste de Sacrificios; forma no conservada, solo se marca una línea de referencia. | Reference |
| Techos | No conservados | No se reconstruyen. | Fuera de alcance |
| Entierros y ajuares | Documentado | No se modelan. | Fuera de alcance |
| Humedal, playa y mar | Documentado / inferido | Costa y altitud documentadas; la línea exacta de la playa antigua y el humedal son una lectura del SRTM y del contexto actual. | Terreno |

## Límites

- La monografía de 2008 es una publicación de difusión: trae el plano general con escala y las medidas totales de las tres huacas, pero no plantas métricas por edificio. La planta interna, las alturas por plataforma y los recintos son inferidos.
- El plano general es esquemático: la poligonal y la posición relativa de los sectores se aproximan, no se digitalizan como planimetría.
- Las fuentes discrepan en el número de edificios piramidales: la web de la ZAC y la monografía describen siete; el estudio de 2023 habla de cuatro edificios piramidales escalonados y 30 conjuntos arquitectónicos. Se modelan las tres huacas mayores y se documenta la discrepancia.
- No se usan imágenes oficiales ni texturas de IA.
- Sin QA de hardware real: `qa: partial`.
