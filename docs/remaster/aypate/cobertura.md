# Cobertura objetivo — Aypate

Fecha: 28 de octubre de 2026.
Estado: **preview web v0.5 con high-poly; entorno con relieve SRTM; escala contrastada con el plano de 2013; QA de hardware pendiente**.
Estándar: **centro representativo**.

| Elemento | Evidencia | Nivel objetivo | Estado | Nota |
|---|---|---|---|---|
| Plaza Inca trapezoidal | Documentado | Hero | High-poly | Planicie del cerro; organiza el conjunto |
| Ushnu | Documentado | Hero | High-poly | Tres plataformas sobrepuestas |
| Kallanka | Documentado | Hero | High-poly | Edificio alargado; fachada con accesos |
| Acllawasi | Documentado | Hero | High-poly | Recintos alrededor de patio |
| Palacio | Documentado | Fondo | High-poly | Detrás de la kallanka |
| Colcas | Documentado | Fondo | High-poly | Almacenes al norte, junto al camino |
| Andenes | Documentado | Fondo | High-poly | Terrazas agrícolas |
| Cima del cerro | Documentado | Fondo | Diferido | Plataformas ceremoniales |
| Templo del Sol | Documentado | Fondo | Diferido | Plataformas escalonadas |
| Baño / fuente ritual | Documentado | Hero parcial | High-poly | Rocas labradas y hornacinas |
| Puerta monumental | Documentado | Hero | Referencia; no integrada | Modelo Sketchfab CC BY; no integrado en v0.4 |
| Qhapaq Ñan | Documentado | Hero parcial | High-poly | Camino de ~8 m y ramal de ~6 m |
| Kanchas de control | Documentado | Fondo | High-poly | Asociadas al camino alternativo |
| Bosque de neblina | Documentado/inferido | Fondo | High-poly | Ambiente, no inventario botánico |
| Techos y cubiertas | No conservado | No reconstruir | Diferido | Sin evidencia |
| Planta completa y cotas | Documentado / parcial | Gate | Cierre de conjunto cerrado; cotas finas no alcanzables con fuente pública | `cotas.md`; memoria de 36 sectores no pública |

## Huecos de evidencia

| Hueco | Decisión |
|---|---|
| Planta de todos los recintos periféricos | Búsqueda 2026 sin plano de detalle; no modelar; señalizar en la ficha como diferido |
| Alturas originales | No inventar; usar vacíos |
| Función exacta de cada recinto | Marcar como interpretada |
| Atribución a un gobernante | Reportada, no cerrada |
| Límites de las 156–200 ha | Modelar solo núcleo y contexto |

## Auditoría del plano de 2013

La v0.4 conserva el desajuste macro corregido en v0.3 y ajusta la escala: ushnu de 30 × 30 m con terraza superior de 20,7 × 23,7 m, kallanka de 115 × 12 m, acllawasi en cuatro canchas y meseta de ~500 × 300 m. Ver `escala.md` y `auditoria-plano-2013.md`.

## Criterio de aceptación

- [x] Ficha y fuentes.
- [x] Plano general localizado: levantamiento de 2013 publicado en Campos 2017; no copiado al repositorio.
- [x] Cierre de cotas de conjunto en `cotas.md`; cotas finas y memoria de 36 sectores pendientes.
- [x] High-poly v0.4 generado y revisado.
- [x] v0.5: marco georreferenciado (plano de 2013 + OSM) y entorno SRTM; meseta y andenes sin reabrir (ver `highpoly-v0.5.md`).
- [x] Ushnu, kallanka, acllawasi y plaza legibles en la posición macro del plano, con escala corregida.
- [x] Sin techos ni recintos inventados.
- [x] Licencias y atribuciones.
- [x] LOD0/LOD1 y preview web; QA de hardware pendiente.
