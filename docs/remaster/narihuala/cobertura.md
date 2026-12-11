# Cobertura objetivo — Narihualá

Fecha: 28 de octubre de 2026.
Estado: **preview interpretativo v0.3; no estándar cerrado**.
Estándar: **conjunto representativo**.

| Elemento | Evidencia | Nivel objetivo | Estado | Nota |
|---|---|---|---|---|
| Montículo este | Documentado / visible | Hero | High-poly | Lado este; capilla en `later`; sin número de sector |
| Montículo oeste | Documentado / inferido | Hero | High-poly | Lado oeste; cubierto por el museo; sin número de sector |
| Zona media | Documentado / inferido | Hero | High-poly | Recintos, patios y corredores; sin número de sector |
| Plaza de 60 × 40 m | Documentado / inferido | Hero | High-poly | Plataforma apoyada y recorte local; 2.400 m² |
| Accesos y corredores | Documentado / inferido | Hero parcial | High-poly | Rampas documentadas en Sector II, pero omitidas al no existir trazado/cotas públicos; escalinatas esquemáticas de v0.2 retiradas |
| Muros de adobe | Documentado | Base visual | High-poly | 1,10–1,20 m de ancho; adobe 60 × 30 × 10 cm; sector I reporta 1,60 m |
| Rellenos de arena | Documentado / inferido | Fondo | High-poly | Volumetría de plataformas |
| Capilla de la Inmaculada Concepción | Documentado | Capa posterior | High-poly | Republicana; `later`, fuera del hero |
| Museo de Sitio | Documentado | Fuera de alcance | Ficha | Infraestructura contemporánea |
| Alturas originales | No conservado | No reconstruir | Diferido | Sin evidencia suficiente |
| Techos y cubiertas | No conservado | No reconstruir | Diferido | Sin evidencia |
| Valle del Piura / bosque seco | Documentado/inferido | Fondo | Ficha | Contexto, no inventario botánico |

## Huecos de evidencia

| Hueco | Decisión |
|---|---|
| Alturas de plataformas | No inventar; usar vacíos y cortes |
| Techos y cubiertas | No reconstruir |
| Función precisa de cada recinto | Marcar como interpretada |
| Capital religiosa tallán | Interpretada, no cerrada |
| Límites del sitio | 62.959,36 m² y 1.014,38 m de perímetro según RVM 2023 |
| Planta de sectores | Búsqueda 4 nov 2026: sin plano público; RVM solo aprueba plano perimétrico; fuentes discrepan entre 3, 4 y 8 sectores. SIGRID no separa sectores. Preview interpretativo, sin etiquetas I–III. |

## Criterio de aceptación

- [x] Ficha y fuentes.
- [ ] Planta arqueológica de sectores; bloqueada: no hay plano público y la RVM solo aprueba el plano perimétrico. Envolvente legal en `planta-cotas.md`; falta solicitar el expediente.
- [x] Blockout y high-poly v0.3 interpretativos.
- [x] Dos montículos, plaza y accesos legibles; sectores I–III no asignados.
- [x] Capilla documentada; `later` si se incluye.
- [x] Sin techos ni recintos interiores inventados; alturas de conjunto desde DTM.
- [x] LOD0/LOD1 exportados.
- [ ] LOD0 dentro del objetivo de 150.000–250.000 tris: v0.3 queda en 117.420 tras retirar geometría no sustentada. No añadir detalle especulativo solo para alcanzar el presupuesto.
- [ ] QA de hardware.
- [x] Rampas documentadas descritas; no se les asigna geometría ni posición sin planimetría.
