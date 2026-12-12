# Auditoría de ciudades frente al estándar

Fecha: 4 de noviembre de 2026.
Estándar: [`ciudad.md`](./ciudad.md).
QA: [`qa-hardware.md`](./qa-hardware.md).

## Estado

Las cifras de LOD, draw calls y paradas se generan en `docs/metricas.json`; esta tabla conserva solo el veredicto editorial.

| Ciudad | Disponibilidad | Madurez | Evidencia | QA | Cumple | Brecha y siguiente acción |
|---|---|---|---|---|---|---|
| **Caral** | `available` | `released` · v2 | Mixta | `waived` (P2 Android) | **Técnico/visual sí; QA con excepción** | Desktop integrado 1600×900 completo: LOD0/LOD1, flags, offline, standalone y 10 min. Faltan 1080p y móvil. Cerrar o mantener `CARAL-ANDROID-GROUND-001`. |
| **Chavín** | `available` | `preview` · v0.4 | Mixta | `partial` | **Visual/técnico sí; QA móvil pendiente** | Desktop integrado 1600×900 LOD0/LOD1 OK a 60 fps; faltan 1080p y móvil. Dintel/escalera y licencia documentados en `decisiones.md`; kiosco comercial bloqueado por CC BY-NC-SA. |
| **Aypate** | `available` | `preview` · v0.5 | Mixta | `partial` | **Visual/técnico sí; QA pendiente** | Desktop integrado 1600×900 LOD0/LOD1 OK; faltan 1080p y móvil. Cotas finas cerradas como no alcanzables; recintos periféricos diferidos. |
| **Narihualá** | `available` | `preview` · v0.3 | Interpretativa | `partial` | **Parcial; interpretativo** | Se retiraron las escalinatas esquemáticas de v0.2; las rampas documentadas quedan sin dibujar por falta de un plano público que fije su trazado. LOD0 117.420 tris, bajo el objetivo tras retirar geometría no sustentada. QA headless LOD0/LOD1; hardware real, plano de detalle y sectorización 3/4/8 pendientes. |
| **Chan Chan** | `available` | `preview` · v0.4 | Mixta | `partial` | **Visual/técnico sí; QA pendiente** | Preview de Nik An con planta, grosor y altura conservada de los muros medidos en un levantamiento fotogramétrico (CC BY 4.0) y relieve SRTM; LOD0/LOD1, seis paradas. QA headless 1600×900 y 1080p emulado; falta hardware real. Las ciudadelas vecinas son solo contornos de contexto. |
| **Wari** | `available` | `preview` · v0.3 | Mixta | `partial` | **Visual/técnico sí; QA pendiente** | Preview del núcleo monumental sobre relieve SRTM y posiciones de OSM; LOD0/LOD1, seis paradas. QA headless 1600×900 y 1080p emulado; falta hardware real. No representa las 2.000 ha. |
| **Huacas de Moche** | `available` | `preview` · v0.3 | Mixta | `partial` | **Visual/técnico sí; QA pendiente** | Fachada norte de la Luna, plaza, cima, núcleo urbano y Sol conservado; LOD0/LOD1, seis paradas. QA headless 1600×900 y 1080p emulado; falta hardware real. Frisos propios, no iconografía real. Relieve SRTM; orientación de la Luna, Plaza 1, conjuntos urbanos y avenidas del plano general de 2015; plantas de recintos inferidas. |
| **Pachacamac** | `available` | `preview` · v0.4 | Mixta | `partial` | **Visual/técnico sí; QA pendiente** | Núcleo monumental; LOD0/LOD1, seis paradas. QA headless 1600×900 y 1080p emulado; falta hardware real. Relieve SRTM; planta general y trazas simplificadas por edificio del levantamiento de 2020; altura de muros esquemática y plaza hipotética. |
| **Kuélap** | `available` | `preview` · v0.3 | Mixta | `partial` | **Visual/técnico sí; QA pendiente** | Plataforma amurallada sobre relieve SRTM; LOD0/LOD1, seis paradas. QA headless 1600×900 y 1080p emulado; falta hardware real. Contorno, accesos y muro del Pueblo Alto según OpenStreetMap (aproximados); casas en su mayoría inferidas; muralla completa sin el colapso de 2022. |

## Métricas y condiciones

<!-- metrics:auditoria-metricas:start -->
| Ciudad | LOD0 tris / bytes | LOD1 tris / bytes | Texturas | Caché | Fuente |
|---|---|---|---|---|---|
| Caral | 230.800 / 3.277.080 B | 56.332 / 799.260 B | 373,3 / 40 MB VRAM estimada | hash | `npm run validate` + QA |
| Chavín de Huántar | 249.926 / 1.730.124 B | 42.422 / 741.056 B | 136 / 72 MB VRAM estimada | hash | `npm run validate` + QA |
| Chan Chan | 189.036 / 2.258.636 B | 66.117 / 863.548 B | 250,7 / 74,7 MB VRAM estimada | hash | `npm run validate` + QA |
| Wari | 153.516 / 1.754.036 B | 56.474 / 1.070.008 B | 181,3 / 85,3 MB VRAM estimada | hash | `npm run validate` + QA |
| Aypate | 219.160 / 2.114.528 B | 33.342 / 394.772 B | 160 / 80 MB VRAM estimada | hash | `npm run validate` + QA |
| Narihualá | 117.420 / 1.352.368 B | 25.347 / 405.668 B | 96 / 48 MB VRAM estimada | hash | `npm run validate` + QA |
| Huacas de Moche | 153.532 / 2.550.088 B | 45.883 / 768.560 B | 314,7 / 90,7 MB VRAM estimada | hash | `npm run validate` + QA |
| Pachacamac | 159.942 / 2.498.296 B | 58.940 / 1.044.252 B | 320 / 128 MB VRAM estimada | hash | `npm run validate` + QA |
| Kuélap | 205.538 / 1.600.392 B | 74.928 / 860.288 B | 192 / 80 MB VRAM estimada | hash | `npm run validate` + QA |
| Áspero | 161.934 / 637.556 B | 49.241 / 330.360 B | 121,3 / 25,3 MB VRAM estimada | hash | `npm run validate` + QA |
| Chankillo | 185.152 / 1.524.060 B | 55.569 / 532.036 B | 117,3 / 21,3 MB VRAM estimada | hash | `npm run validate` + QA |
<!-- metrics:auditoria-metricas:end -->

- Triángulos, bytes y tablas: `npm run docs:metrics` genera `docs/metricas.json` desde los GLB y los informes QA. No editar las tablas a mano.
- Draw calls y VRAM: cámara inicial, 1600×900, Chrome headless/SwiftShader. No son FPS de hardware real.
- Caral usa atlas horneado en LOD1; las demás no. No generalizar esa cifra de VRAM.
- La caché es global y se genera en build a partir del hash de assets, no por ciudad.

## Lectura

- **Caral** es la referencia técnica y de cierre. Cumple el estándar con una excepción P2 aceptada; su contenido no se reabre.
- **Chavín** cumple calidad visual y técnica para preview, pero su QA de hardware sigue abierta y el Lanzón tiene licencia CC BY-NC-SA.
- **Aypate** cumple el gate visual/técnico con el layout y la escala de la v0.4, que la v0.5 conserva sobre un entorno con relieve SRTM; el desktop integrado 1600×900 ya pasó LOD0/LOD1. Faltan QA móvil/1080p. Cotas finas cerradas como no alcanzables; recintos periféricos diferidos. No se reabre geometría.
- **Narihualá** es un preview interpretativo; el desktop integrado 1600×900 ya pasó LOD0/LOD1. No se eleva artificialmente al nivel de Caral ni se inventan sectores, rampas o alturas.
- **Chan Chan** abre el preview de Nik An: arquitectura de adobe, plaza, audiencias, depósitos, huachaque y plataforma funeraria, con la planta medida en un levantamiento desde la v0.4. No representa las nueve ciudadelas.
- **Wari** abre el preview de su núcleo monumental: D-temples, Capillapata, Monqachayoc y Cheqo Huasi. No representa los barrios periféricos ni las 2.000 ha.
- **Huacas de Moche** abre el preview de la Huaca de la Luna, un tramo del núcleo urbano y la Huaca del Sol conservada. Los frisos son motivos propios; el volumen perdido del Sol no se reconstruye.
- **Pachacamac** abre el preview del núcleo monumental. La planta general y las trazas por edificio se leen del levantamiento de 2020; las alturas y espesores de muro son esquemáticos y la Plaza de los Peregrinos sigue siendo una identificación hipotética.
- **Kuélap** abre el preview de la plataforma amurallada. Medidas documentadas de la muralla, el Tintero, el Torreón y el muro del Pueblo Alto; contorno, accesos y casas inferidos.

## Orden de trabajo

1. **QA de hardware:** desktop 1600×900 ya auditado; móvil/1080p/kiosco siguen pendientes. No hay dispositivo móvil disponible, así que no se certifican por emulación.
2. **Caral:** cerrar o mantener la excepción Android con evidencia.
3. **Chavín:** QA móvil/1080p; dintel/escalera y licencia documentados en `decisiones.md`; no abrir kiosco comercial con el GLB actual.
4. **Aypate:** cotas finas cerradas como no alcanzables con fuente pública; recintos periféricos diferidos, sin rehacer el layout.
5. **Narihualá:** plano arqueológico de sectores y cotas finas. Búsqueda 2026 sin plano público; la RVM solo aprueba el plano perimétrico y la sectorización 3/4/8 está en conflicto. No etiquetar sectores; solicitar el expediente técnico.
6. **Chan Chan:** preview v0.4 de Nik An con planta, alturas conservadas y suelos medidos en un levantamiento fotogramétrico; entorno de OSM sobre SRTM; QA móvil/1080p pendiente. No modelar el interior de las otras ciudadelas sin fuentes y presupuesto.
7. **Wari:** preview v0.3 del núcleo monumental construido; QA móvil/1080p pendiente. No ampliar a los 2.000 ha sin fuentes y presupuesto.
8. **Huacas de Moche:** preview v0.3 sobre relieve SRTM, con la planta del plano general de 2015; QA móvil/1080p pendiente. No reconstruir el volumen perdido del Sol.
9. **Pachacamac:** preview v0.4 sobre relieve SRTM, con planta general y trazas simplificadas por edificio del levantamiento con dron de 2020 (georreferenciado sobre OSM). Pendiente: QA de hardware y contraste de detalle con nuevas planimetrías.
10. **Kuélap:** preview v0.3 sobre relieve SRTM, con contorno y accesos de OpenStreetMap; contrastar con una planimetría publicada y QA móvil/1080p.

## Criterio de actualización

Esta tabla se actualiza en el mismo PR que cambie el estado, la evidencia, las métricas o la QA de una ciudad. Una fila no puede decir “cumple” si falta un gate del estándar. Un preview no se presenta como reconstrucción final.
