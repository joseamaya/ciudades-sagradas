# Estado del proyecto

Actualizado: 7 de diciembre de 2026.

El estándar de ciudad publicada está en [`docs/estandares/ciudad.md`](./estandares/ciudad.md); la auditoría en [`docs/estandares/auditoria-ciudades.md`](./estandares/auditoria-ciudades.md); el protocolo de QA en [`docs/estandares/qa-hardware.md`](./estandares/qa-hardware.md).

## Semántica de estado

Cada ciudad declara cuatro ejes independientes:

| Campo | Valores | Significado |
|---|---|---|
| `availability` | `available`, `research` | Hay modelo navegable o solo ficha documental. |
| `maturity` | `research`, `blockout`, `preview`, `released` | Grado de cierre de la ciudad. `version` indica la entrega. |
| `evidence` | `documented`, `mixed`, `interpretive`, `not-applicable` | Nivel general de evidencia de la reconstrucción. |
| `qa` | `passed`, `partial`, `pending`, `waived`, `not-applicable` | Estado de la QA en hardware real. |

Cada parada del recorrido declara además `evidence`: `documented`, `inferred`, `interpretive` o `mixed`. La UI lo muestra con etiquetas discretas y una leyenda.

## Estado actual

<!-- metrics:estado-status:start -->
| Ciudad | Disponibilidad | Madurez | Evidencia | QA |
|---|---|---|---|---|
| Caral | `available` | `released` · v2 | Mixta | `waived` (P2 Android) |
| Chavín de Huántar | `available` | `preview` · v0.4 | Mixta | `partial` |
| Chan Chan | `available` | `preview` · v0.4 | Mixta | `partial` |
| Wari | `available` | `preview` · v0.3 | Mixta | `partial` |
| Aypate | `available` | `preview` · v0.5 | Mixta | `partial` |
| Narihualá | `available` | `preview` · v0.3 | Interpretativa | `partial` |
| Huacas de Moche | `available` | `preview` · v0.3 | Mixta | `partial` |
| Pachacamac | `available` | `preview` · v0.4 | Mixta | `partial` |
| Kuélap | `available` | `preview` · v0.4 | Mixta | `partial` |
| Áspero | `available` | `preview` · v0.1 | Mixta | `partial` |
| Chankillo | `available` | `preview` · v0.1 | Mixta | `partial` |
| El Brujo | `research` | `research` | No aplica | No aplica |
| Túcume | `research` | `research` | No aplica | No aplica |
| Marcahuamachuco | `research` | `research` | No aplica | No aplica |
<!-- metrics:estado-status:end -->

## Hecho

- El catálogo distingue tipologías de sitio (ciudad, asentamiento urbano, centro ceremonial, santuario, observatorio, complejo funerario, entre otras) y combina filtros por tipo y región; ya no presenta todas las entradas como ciudades.
- Las once escenas navegables enlazan cada parada a fuentes concretas mediante `sourceIds`. La evidencia de parada admite `mixed` cuando una forma documentada incluye detalles inferidos o interpretativos. Tres candidaturas (El Brujo, Túcume y Marcahuamachuco) siguen como fichas `research`, sin modelos.
- Repositorio independiente con Vite + Three.js.
- OpenCode configurado con MCP de Blender y skills MIT en `.agents/skills/`.
- **Caral Remaster v2** es la referencia técnica. Contenido cerrado como ciudad representativa: volúmenes y sectores principales, high-poly en Pirámide Mayor, Plaza Mayor, Anfiteatro y Altar Circular. No es un inventario 1:1 de los 32 edificios públicos.
- **Chavín** tiene preview web v0.3 con pase de valle v0.7: LOD0 de 249.942 tris y LOD1 de 42.842 tris medidos por accessors; 19/16 draw calls; seis paradas; Mosna ~30 m abajo, Wacheqsa al norte y confluencia al noreste; Lanzón derivado del escaneo CyArk/Google Arts & Culture (CC BY-NC-SA 4.0). v0.3 es la versión pública del visor; v0.7 identifica el pase de escena, no la versión web. El blockout v0.5, el texturizado UV v0.2 y la Portada v0.2 quedan como base de revisión; el terreno es procedural.
- **Chavín v0.4** (9 de diciembre de 2026, pase de escena v0.8): la planta se ajusta al plano PE-330 (cuatro puntos UTM) y a OpenStreetMap. El conjunto está girado 13,8°; la Plaza Circular y el Templo Antiguo se desplazan 16 m al oeste, la Plaza Cuadrada pasa a su posición real (~55 m más al este, 50 × 50 m) y se añaden las plataformas Norte y Sur de PE-330. El valle procedural y las crestas se sustituyen por el relieve SRTM y los ríos de OSM; el encajonamiento de ~26 m es inferido. Informe en [`remaster/chavin/highpoly-v0.8.md`](./remaster/chavin/highpoly-v0.8.md).
- **Chavín** recibió un pase de iluminación el 5 de noviembre de 2026: luces de galería para el Lanzón, luces de fachada y vano para la Portada y override de mañana. Sin cambios de GLB ni hashes. Informe en [`qa/revision-iluminacion-chavin-2026-11-05.md`](./qa/revision-iluminacion-chavin-2026-11-05.md).
- **Aypate** tiene preview web v0.5 (9 dic 2026): mismo layout que la v0.4, marco georreferenciado con el plano de 2013 y OSM, entorno con relieve SRTM y cota ≈2.820 m; LOD0 de 219.160 tris y LOD1 de 33.342 tris; 15/15 draw calls; seis paradas; layout macro y escala contrastados con el plano de 2013. Cierre de cotas de conjunto documentado; cotas finas cerradas como no alcanzables con fuente pública. Desktop integrado 1600×900 con LOD0/LOD1 a ~58–60 fps (v0.4); QA headless v0.5 en [`qa/resultados/aypate-v05-desktop-2026-12-09/`](./qa/resultados/aypate-v05-desktop-2026-12-09/README.md); QA móvil/1080p pendiente.
- **Aypate** recibió un pase de atmósfera el 5 de noviembre de 2026: reencuadre de la Plaza Inca, niebla `8–65` y override de mañana. Sin cambios de GLB ni hashes. Informe en [`qa/revision-atmosfera-aypate-2026-11-05.md`](./qa/revision-atmosfera-aypate-2026-11-05.md).
- **Narihualá v0.3** retira las escalinatas esquemáticas de la v0.2. Las rampas se documentan en el sector II, pero no se dibujan mientras falte un plano que establezca su trazado y cotas. LOD0 queda bajo el umbral orientativo de 150.000 tris tras retirar geometría no sustentada; LOD1 permanece dentro de objetivo. La sectorización I–III no se asigna. QA móvil/1080p y plano de sectores pendientes.
- LOD0/LOD1 con Draco, override `?lod=0/1` y fallback por dispositivo. Caral conserva el fallback v1.
- Ciclo de sombras estático: la shadow map se actualiza al cargar, cambiar hora o capas, no en cada frame.
- Materiales: culling en superficies sólidas; doble cara genérica para vegetación, textiles, fuego y agua; agua sin `KHR_materials_transmission`.
- Cielos y entornos PMREM cacheados por hora del día.
- Suelo configurable por ciudad (`ground`): Caral y Narihualá conservan el plano de arena; Chavín y Aypate lo desactivan.
- Niebla configurable por ciudad (`fog`): Chavín y Aypate tienen rangos propios para el valle y el bosque de montaña.
- Capas resueltas por `extras.layer`; clasificador genérico por tokens para el fallback v1 legado. Sin nombres de ciudad en el código del visor.
- Evidencia por parada y estado general visibles en catálogo y ficha.
- PWA con caché offline del modelo cargado; sin precarga forzada de otros modelos.
- Service worker: network-first con timeout de 3,5 s, caída a caché y solo respuestas `200`; las peticiones `Range`/`206` no se cachean.
- Manifiesto PWA `standalone`/`any`, iconos 192/512 y safe-area en móvil.
- Modo kiosco `?kiosk=1` y `?debug=1` con métricas en vivo e informe QA copiable (GPU, WebGL, PWA, flags y errores). `window.__ciudadesSagradas` solo se expone con `?debug=1`, `?qa=1` o en desarrollo.
- Benchmark reproducible `scripts/bench.mjs` (Chrome/CDP + SwiftShader) para LOD0, LOD1, móvil, fallback y offline.
- Revisión Playwright en Chromium desktop/mobile y Firefox desktop: rutas, LOD0/LOD1, paradas, luces, capas, consola, offline, kiosco y selección automática de LOD. Sin errores de consola. WebKit quedó bloqueado por dependencias del host. Informe en `docs/qa/revision-playwright.md`.
- Validación ampliada: estados, evidencia, coherencia índice/ficha, cabecera y nodos GLB, capas `extras.layer`, rangos de LOD, hashes y tamaños del registro.
- Desde el 7 de diciembre de 2026, `index.json` y cada `city.json` se validan contra JSON Schema (`schemas/`): campos obligatorios, tipos, rangos, enumerados y reglas del estándar (seis paradas, `version` según `maturity`, fichas en investigación sin modelo). Un campo mal escrito o no declarado hace fallar `validate`; un campo nuevo del visor debe declararse también en el esquema.
- Auditoría de calidad desktop del 31 de octubre de 2026: consistencia de caché `v38`, accesibilidad del panel/canvas, movimiento reducido, estado recuperable ante fallo de GLB y regresión Chromium/Firefox. Informe en [`qa/auditoria-calidad-desktop-2026-10-31.md`](./qa/auditoria-calidad-desktop-2026-10-31.md).
- CI y GitHub Pages en verde; caché del service worker generada por hash en build.
- Build con un único decoder Draco en `public/draco/`; `check-dist` verifica que no se emita la copia duplicada de three.
- Listeners de ciudad y audio de kiosco ligados a un `AbortController`; al cambiar de ruta se limpian. “Reintentar” reabre la ciudad sin recargar la página.
- El visor dibuja bajo demanda: cámara, vuelo, hora, capas, resize, carga y cambios de controles invalidan; la escena quieta no renderiza. `?debug` muestra “reposo” y el último FPS; el benchmark fuerza render continuo.
- El preset Noche sube la luz lunar y el relleno para que la arquitectura sea legible; captura de Caral actualizada y captura de Chavín añadida en `docs/capturas/`.
- Scripts Blender organizados por ciudad (`scripts/<ciudad>/`) y utilidades en `scripts/tools/`; dependencias actualizadas a three 0.187, Vite 8.4 y Playwright 1.65. Dependabot propone las actualizaciones de npm y de GitHub Actions.
- Piloto histórico con texturas de IA retirado del repositorio.
- **Chan Chan** abre el preview 3D v0.1 de Nik An: `available`, `maturity: preview`, `qa: partial`; LOD0/LOD1, seis paradas, cuatro capas y QA desktop. Informe en [`remaster/chan-chan/`](./remaster/chan-chan/README.md).
- **Wari** abre el preview 3D v0.1 del núcleo monumental: `available`, `maturity: preview`, `qa: partial`; LOD0/LOD1, seis paradas, cuatro capas y QA desktop. No figura en la Lista del Patrimonio Mundial. Informe en [`remaster/wari/`](./remaster/wari/README.md).
- El visor 3D se carga bajo demanda: el catálogo no descarga Three.js/CityViewer.
- El 7 de diciembre de 2026 se añaden tres **fichas documentales en investigación**, sin modelo 3D: Pachacamac, Kuélap y Huacas de Moche. Cada una tiene dossier en `docs/fuentes/` con datos marcados como documentados, inferidos o interpretativos, fuentes https verificadas y un alcance recomendado para un futuro preview. El atlas pasa a nueve ciudades, seis con modelo.
- Sin WebGL 2, la ficha lo explica (“<Ciudad> necesita WebGL 2”) y no descarga el visor: la ficha, el recorrido y el regreso al atlas siguen disponibles. Cubierto por `tests/qa/no-webgl.spec.js`.
- **Huacas de Moche** pasa de ficha a preview 3D v0.1 (7 de diciembre de 2026): `available`, `maturity: preview`, `qa: partial`; LOD0/LOD1, seis paradas, cuatro capas y QA desktop headless. Fachada norte del Templo Viejo con frisos procedurales propios, plaza, patio superior, núcleo urbano y Huaca del Sol conservada, sin reconstruir el volumen perdido. El atlas queda con nueve ciudades, siete con modelo. Informe en [`remaster/huacas-de-moche/`](./remaster/huacas-de-moche/README.md).
- **Pachacamac** pasa de ficha a preview 3D v0.1 (7 de diciembre de 2026): núcleo monumental con Templo del Sol, Templo Viejo, Templo Pintado, Plaza de los Peregrinos, Acllawasi, murallas y una pirámide con rampa; seis paradas, cuatro capas, LOD0/LOD1 y QA desktop headless. Posiciones relativas inferidas. El atlas queda con nueve ciudades, ocho con modelo. Informe en [`remaster/pachacamac/`](./remaster/pachacamac/README.md).
- **Kuélap** pasa de ficha a preview 3D v0.1 (8 de diciembre de 2026): plataforma amurallada con muralla, tres accesos en embudo, Pueblo Bajo con casas circulares y frisos, Pueblo Alto, Torreón y Tintero; seis paradas, cuatro capas, LOD0/LOD1 y QA desktop headless. Contorno, accesos y casas inferidos; muralla completa, sin el colapso de 2022. Las nueve ciudades del atlas tienen modelo. Informe en [`remaster/kuelap/`](./remaster/kuelap/README.md).
- **Áspero v0.1** (11 de diciembre de 2026): pasa de ficha a preview 3D del centro monumental de la ciudad pesquera de la civilización Caral-Supe, sobre el SRTM de 30 m del litoral de Supe Puerto. Modela las tres huacas mayores con sus medidas documentadas (Huaca Alta 50,28 × 39,7 m y 15 m; Ídolos 45 × 40 m y 13,5 m; Sacrificios 34,54 × 40,09 m y 10,5 m), las plazas circulares, la Plaza Central, los almacenes y el conjunto residencial. La monografía de 2008 aporta el plano general con escala, la UTM central y las medidas totales; la planta interna, las casas y los montículos son inferidos. LOD0 161.934 tris, LOD1 49.241. QA en [`qa/resultados/aspero-v01-desktop-2026-12-11/`](./qa/resultados/aspero-v01-desktop-2026-12-11/README.md).
- **Chankillo v0.1** (11 de diciembre de 2026): pasa de ficha a preview 3D del conjunto arqueoastronómico del valle de Casma: Trece Torres (75–125 m², 2–6 m de alto, separación de 4,7–5,1 m), Edificio del Observatorio con corredor de 40 m y abertura sin puerta a 235 m de las torres, punto de observación este, Templo Fortificado (55.134 m², 851 m de perímetro, murallas de 5,5–6,5 m de espesor y hasta 8 m) y Centro Administrativo, sobre el SRTM de 30 m. Las dimensiones son documentadas (expediente UNESCO; Ghezzi y Ruggles); las alturas conservadas, plantas internas y puertas son inferidas. LOD0 185.152 tris, LOD1 55.569. QA en [`qa/resultados/chankillo-v01-desktop-2026-12-11/`](./qa/resultados/chankillo-v01-desktop-2026-12-11/README.md).
- **Kuélap v0.4** (11 de diciembre de 2026): se añaden los edificios mayores del plano oficial del circuito cultural —Castillo (27 × 9 m, altar de tres plataformas), Kallanca, Plataforma Circular junto al Templo Mayor, cinco estructuras con frisos y la estructura más grande—, se corrige el campo de casas a 300 con diámetros de 7–12 m y muros de hasta 4 m, y los frisos dejan de repartirse al azar. Posiciones leídas del plano (esquemático, sin escala) con ±10–20 m; orientaciones y plantas inferidas. LOD0 205.538 tris, LOD1 74.928. QA en [`qa/resultados/kuelap-v04-desktop-2026-12-11/`](./qa/resultados/kuelap-v04-desktop-2026-12-11/README.md).
- **Kuélap v0.3** (9 de diciembre de 2026): el terreno fuera de la muralla pasa al SRTM de 30 m; la cresta real queda bajo el contorno OSM, la loma norte baja ~70 m frente a la v0.2 y la ladera oeste cae ~350 m hacia el Utcubamba. Planta y cámaras sin cambios; LOD0 188.658 tris, LOD1 70.169. QA en [`qa/resultados/kuelap-v03-desktop-2026-12-09/`](./qa/resultados/kuelap-v03-desktop-2026-12-09/README.md).
- **Kuélap v0.2** (8 de diciembre de 2026): contorno de la muralla, muro del Pueblo Alto, corredores de los tres accesos, Torreón, Tintero, 19 casas circulares y la cumbre al norte desde OpenStreetMap (ODbL). La plataforma deja el huso simétrico de la v0.1 y gana el ensanche oeste; los accesos entran en perpendicular a la muralla en sus posiciones de OSM; el Pueblo Alto sigue el muro interior; la cresta sube al norte y hay más árboles. Corrige las coordenadas de la ficha (−6,4177, −77,9238), que caían a ~1 km del sitio. Informe en [`remaster/kuelap/plan-3d.md`](./remaster/kuelap/plan-3d.md).
- **Huacas de Moche v0.3** (10 de diciembre de 2026): relieve SRTM de 30 m con cota absoluta: Cerro Blanco (~360 m) y la llanura (30–50 m) reales, con explanadas bajo la Luna y su plaza (43 m) y bajo el Sol. La planta sigue el plano general del complejo publicado por Castillo, Uceda y March (BIFEA 2015), georreferenciado por su cuadrícula UTM: la fachada norte de la Luna mira a N30°E, la Plaza 1 se alarga ~170 m al norte-noreste, el núcleo urbano pasa a los conjuntos excavados (CA5, CA7–CA35, CA42, CA39/43) con la orientación de su retícula y se trazan las avenidas 1, 2 y 3. El contorno OSM del Sol coincide con el plano a ≤10 m. LOD0 153.532 tris, LOD1 45.883. QA en [`qa/resultados/huacas-de-moche-v03-desktop-2026-12-10/`](./qa/resultados/huacas-de-moche-v03-desktop-2026-12-10/README.md).
- **Huacas de Moche v0.2** (8 de diciembre de 2026): contorno conservado de la Huaca del Sol, contorno del complejo, cumbre de Cerro Blanco y curso del río Moche desde OpenStreetMap (ODbL); el Sol pasa al noroeste de la Luna y girado según su contorno. Cerro Blanco mayor con la Luna a su pie, campiña de Moche con chacras hacia el río, terreno pintado a escala de sitio, frisos atenuados, sin estrado blanco ni postes de referencia, y núcleo urbano con recintos de tamaño y conservación variables. Portada nueva con `scripts/huacas-de-moche/render_moche_hero.py`. Informe en [`remaster/huacas-de-moche/plan-3d.md`](./remaster/huacas-de-moche/plan-3d.md).
- **Pachacamac v0.4** (11 de diciembre de 2026): se añaden trazas simplificadas de las planimetrías por edificio del levantamiento de 2020 (Templo del Sol, Templo Pintado, Templo Viejo, Acllawasi y pirámides con rampa 1 y 2). Se retiran murales, hornacinas, escalinata, recintos, patios y rampas no sustentados por la fuente; las alturas de muro quedan marcadas como esquemáticas porque la planimetría no incluye alzados. LOD0 159.942 tris, LOD1 58.940. QA en [`qa/resultados/pachacamac-v04-desktop-2026-12-11/`](./qa/resultados/pachacamac-v04-desktop-2026-12-11/README.md).
- **Pachacamac v0.3** (9 de diciembre de 2026): relieve SRTM de 30 m con explanadas bajo los edificios y cota absoluta (mar a 0 m). La planimetría general del levantamiento con dron del Ministerio de Cultura (2020) se georreferenció sobre el contorno OSM del sitio (residuo ~7 m): los edificios pasan a la retícula del santuario, girada 22–30° (el Templo del Sol, 40°); el Templo Viejo se mueve ~160 m al sur, a su montículo real; la Plaza de los Peregrinos pasa al patio con doble hilera de pilares del plano; calles y tramos de muralla siguen el plano. Cimas según el MDE del levantamiento (Sol 88 m, Viejo 61 m, Pintado 48 m). LOD0 188.106 tris, LOD1 56.651. QA en [`qa/resultados/pachacamac-v03-desktop-2026-12-09/`](./qa/resultados/pachacamac-v03-desktop-2026-12-09/README.md).
- **Pachacamac v0.2** (8 de diciembre de 2026): costa, río Lurín y posiciones de templos, Acllawasi y pirámides con rampa 1 y 2 desde marcadores de OpenStreetMap (ODbL); el Acllawasi pasa al noroeste. Promontorio del Templo del Sol más marcado con zócalo de piedra, colores atenuados, terreno con chacras del valle y mar solo al suroeste, segunda pirámide con rampa y Conjunto de Adobitos. Informe en [`remaster/pachacamac/plan-3d.md`](./remaster/pachacamac/plan-3d.md).
- **Portada de Chavín** (8 de diciembre de 2026): la vista cenital sin cielo se sustituye por un render 3/4 desde el sureste con la Portada de las Falcónidas, las plazas y la sierra, generado con `scripts/chavin/render_chavin_hero.py`. No cambia el modelo ni la ficha.
- **Wari v0.2** (8 de diciembre de 2026): corrige la plaza flotante, las terrazas enterradas y Capillapata a cota plana de la v0.1; asienta todos los sectores sobre el terreno, rehace los muros como pirca con derrumbe y añade plaza con patio hundido, conjuntos de patios con galerías, templo en D con plataforma, recinto hundido de Monqachayoc, galerías de dos niveles en Cheqo Huasi, terrazas con canal y 34 recintos de barrio inferidos. Informe en [`remaster/wari/plan-3d.md`](./remaster/wari/plan-3d.md).
- **Wari v0.3** (8 de diciembre de 2026): relieve real SRTM de 30 m (la meseta sube al este y cae en quebradas al oeste y al norte); templo en D de Vegachayoc Moqo con el lado recto al norte sobre la estructura circular de OpenStreetMap, Monqachayoc junto al mausoleo mapeado, murallas y áreas excavadas de OSM; sectores inferidos reubicados y tramo inventado de Capillapata retirado. Informe en [`remaster/wari/plan-3d.md`](./remaster/wari/plan-3d.md#v03-8-de-diciembre-de-2026).
- **Chan Chan v0.2** (8 de diciembre de 2026): corrige la muralla perimetral de la v0.1, que quedaba flotando a 120–140 m, y la rehace como doble muralla con talud y acceso norte; añade frisos de red, peces, aves marinas y olas (dibujo propio, sin color), más depósitos y recintos menores, conjuntos vecinos y litoral esquemáticos. Informe en [`remaster/chan-chan/plan-3d.md`](./remaster/chan-chan/plan-3d.md).
- **Chan Chan v0.4** (10 de diciembre de 2026): la planta interior de Nik An deja de ser una lectura de conjunto y se mide sobre un levantamiento fotogramétrico publicado (CC BY 4.0, fotos de CyArk): 735 tramos de muro con posición, grosor y altura conservada, suelos de cada patio, plaza principal de ~64 × 70 m con frisos, audiencias, depósitos del anexo este, huachaque hundido ~4 m y plataforma funeraria. El levantamiento encaja en el contorno OSM a < 2 m. Muralla con su altura conservada (~8 m) y entorno sobre relieve SRTM. Informe en [`remaster/chan-chan/plan-3d.md`](./remaster/chan-chan/plan-3d.md#v04-10-de-diciembre-de-2026).
- **Chan Chan v0.3** (8 de diciembre de 2026): la doble muralla sigue el contorno de Nik An de OpenStreetMap (~206 × 436 m, la v0.2 era un rectángulo de 200 × 296 m); añade el gran huachaque, los muros del sector sur y del anexo este, un suelo a nivel 0 que corrige las salas flotantes de la v0.2, los contornos de las nueve ciudadelas vecinas, muros mapeados, cuatro huacas y la costa en su posición real. Informe en [`remaster/chan-chan/plan-3d.md`](./remaster/chan-chan/plan-3d.md#v03-8-de-diciembre-de-2026).
- Tarjetas para compartir: `index.html` declara Open Graph y Twitter (`summary_large_image`) con la portada de Caral y URL canónica de GitHub Pages. Las rutas `#/ciudad/...` comparten la misma tarjeta porque los rastreadores ignoran el hash.
- CI ejecuta un smoke rápido de 24 pruebas en cada PR. El deploy de Pages ejecuta `validate` + smoke completo antes de publicar: 47 pruebas con accesibilidad, cámara, ciclo de vida y fallback del visor. El nightly corre dos jobs en paralelo: Chromium desktop + mobile (~55 min) y Firefox (~8 min). Firefox corre bajo Xvfb con WebGL por software (Mesa llvmpipe), así que desde el 6 de diciembre de 2026 ejecuta las pruebas del visor 3D en lugar de saltarlas; `QA_REQUIRE_WEBGL=1` hace fallar cualquier prueba que se quede sin WebGL. `cities.spec.js` emula movimiento reducido para que los vuelos de cámara sobre LOD0 en SwiftShader no agoten el tiempo de los clics.

## Visor 3D y code-splitting

El antiguo chunk único de 664 kB se separa en tres piezas:

| Chunk | Peso | Gzip |
|---|---:|---:|
| `viewer` | 20,1 kB | 7,2 kB |
| `three-addons` | 73,9 kB | 20,3 kB |
| `three` | 571,6 kB | 141,5 kB |
| Entrada `index` | 27,6 kB | 10,0 kB |

- `three` queda en caché entre despliegues: cambiar el código del visor no invalida el vendor.
- El catálogo precarga los chunks al pasar el ratón o enfocar una tarjeta (`pointerenter`, `focus`, `touchstart`).
- Límite de aviso del build: 700 kB. Three es el grueso y ya no comparte chunk con el código propio.
- Bench SwiftShader antes/después: `desktop-lod1` 12,9 s → 2,0–2,8 s; `desktop-lod0` 30,2 s → 19,9–25,5 s; `mobile-auto` 1,1 s → 1,7–4,9 s. La varianza del renderizador software no permite concluir mejoras fiables de primer render; la decisión se basa en la separación app/vendor, la caché y la precarga.

## Métricas comparables

<!-- metrics:estado-metricas:start -->
| Ciudad | LOD0 tris / bytes | LOD1 tris / bytes | Draw calls LOD0/LOD1 | Paradas | Caché |
|---|---|---|---:|---:|---|
| Caral | 230.800 / 3.277.080 B | 56.332 / 799.260 B | 45 / 31 | 6 | hash |
| Chavín de Huántar | 249.926 / 1.730.124 B | 42.422 / 741.056 B | 19 / 16 | 6 | hash |
| Chan Chan | 189.036 / 2.258.636 B | 66.117 / 863.548 B | 13 / 11 | 6 | hash |
| Wari | 153.516 / 1.754.036 B | 56.474 / 1.070.008 B | 17 / 13 | 6 | hash |
| Aypate | 219.160 / 2.114.528 B | 33.342 / 394.772 B | 17 / 15 | 6 | hash |
| Narihualá | 117.420 / 1.352.368 B | 25.347 / 405.668 B | 14 / 13 | 6 | hash |
| Huacas de Moche | 153.532 / 2.550.088 B | 45.883 / 768.560 B | 18 / 15 | 6 | hash |
| Pachacamac | 159.942 / 2.498.296 B | 58.940 / 1.044.252 B | 17 / 16 | 6 | hash |
| Kuélap | 205.538 / 1.600.392 B | 74.928 / 860.288 B | 13 / 12 | 6 | hash |
| Áspero | 161.934 / 637.556 B | 49.241 / 330.360 B | 18 / 14 | 6 | hash |
| Chankillo | 185.152 / 1.524.060 B | 55.569 / 532.036 B | 14 / 13 | 6 | hash |
<!-- metrics:estado-metricas:end -->

- Tablas y cifras: `npm run docs:metrics` genera `docs/metricas.json` desde `index.json`, `city.json`, los GLB y los informes QA. No editar las tablas a mano.
- Triángulos y bytes: medición de accessors GLB en `npm run validate`. Los informes de exportación pueden variar en ±1 triángulo por triangulación/degenerados; la tabla usa el conteo reproducible del validador.
- Draw calls: cámara inicial, 1600×900, Chrome headless/SwiftShader, según los informes de cada preview. No mezclar con FPS de hardware.
- Caral: LOD1 usa atlas 512 y ~40 MB de VRAM estimada. LOD0 ~373 MB. El detalle de Caral está más abajo.
- Chavín, Aypate y Narihualá usan 2K/1K según sus informes; no se declara una cifra de VRAM si no está medida.
- Ejecución de referencia de `npm run bench` (31 de octubre de 2026): Caral 44/31, Chavín 19/16, Aypate 15/15 y Narihualá 14/13 draw calls; sin errores de consola en cargas normales. Los únicos warnings son los fallos deliberados al bloquear LOD0 para probar el fallback. Siguen siendo datos de SwiftShader, no FPS de hardware real.
- QA de hardware: desktop Intel RPL-S (Chrome 139/Linux, 1600×900) completado para Caral, Chavín, Aypate y Narihualá en LOD0/LOD1, a ~58–60 fps. Caral pasó flags, offline, standalone y sesión de 10 min con heap estable. Faltan 1080p real, Android/iPhone y kiosco. Registro en `docs/qa/resultados/desktop-2026-10-30/` y `docs/qa/resultados/chavin-v07-desktop-2026-10-31/`.
- Revisión Playwright desktop (5 nov): 84/84 en Chromium 1600×900, 32/32 en Firefox y 4/4 en 1080p emulado para Chan Chan/Wari; 0 errores. Chan Chan/Wari siguen sin QA de GPU física. Informe en `docs/qa/revision-playwright-desktop-2026-11-05.md`.

## Caral v2 — detalle

Apéndice específico de Caral. Las métricas comparables y el resto de tablas se generan en `docs/metricas.json`.

| Elemento | LOD0 | LOD1 | v1 fallback |
|---|---:|---:|---:|
| Triángulos | 230.800 | 56.332 | 55.944 |
| Primitivas Three.js | 65 | 38 | 554 |
| Draw calls en régimen estable* | 44 | 31 | 342 |
| GLB con Draco | 3.277.080 B | 799.260 B | 4.778.308 B (sin Draco) |
| Materiales / imágenes | 21 / 31 | 23 / 30 | 20 / 31 |
| Texturas decodificadas estimadas** | 373 MB | 40 MB | 373 MB |
| Shadow map | 2048² escritorio | 1024² móvil | 2048² escritorio |

\* Cámara inicial, 1600×900, Chrome headless/SwiftShader; sombras cacheadas. Al refrescar sombras se suman los casters: **100 draw calls** en LOD0 y **60** en LOD1, solo en el frame de actualización.
\** Estimación RGBA8 + mipmaps; no es el peso de descarga.

- La carga local terminó en ~1,2–1,7 s de respuesta de red y ~6–7 s hasta el primer render en SwiftShader; en GPU real el primer render baja de forma importante. El dato de FPS de SwiftShader no representa hardware real.
- Fallback verificado: LOD0 → LOD1 → v1 en escritorio; LOD1 → v1 → LOD0 en móvil.
- Offline verificado con la caché por hash del build y `?nosw=1` como escape de QA.

## Pendiente

1. **QA de hardware real:** desktop integrado 1600×900 completado para las cuatro ciudades iniciales; Chan Chan y Wari tienen QA headless, no hardware real. 1080p, Android/iPhone, GPU dedicada y kiosco siguen pendientes. **No hay dispositivo móvil disponible**, así que móvil/1080p real quedan bloqueados por hardware y no se certifican con emulación. Ver [`qa-hardware.md`](./estandares/qa-hardware.md) y [`qa/README.md`](./qa/README.md).
2. **Caral Android P2:** `CARAL-ANDROID-GROUND-001`; falta aislar con `?noground=1`/`?noshadows=1` y datos del dispositivo. No bloquea el resto del atlas.
3. **Chavín:** QA móvil/1080p del pase v0.8. Iluminación del Lanzón y la Portada resuelta el 5 de noviembre de 2026. Dintel/escalera y licencia del Lanzón documentados en `docs/remaster/chavin/decisiones.md`; no abrir kiosco comercial con el GLB actual.
4. **Aypate:** cotas finas cerradas como no alcanzables con fuente pública (4 nov 2026); atmósfera de la Plaza Inca resuelta (5 nov 2026); recintos periféricos señalizados en la ficha y diferidos. No reabrir el layout de la v0.4. v0.5 (9 dic 2026): marco georreferenciado con el plano de 2013 y OSM, entorno SRTM y cota ≈2.820 m sin tocar el layout; queda diferido ajustar la meseta este y los andenes al SRTM.
5. **Narihualá:** plano arqueológico de sectores y cotas finas. Búsqueda del 4 de noviembre de 2026: sin plano público; la RVM solo aprueba el plano perimétrico y las fuentes discrepan entre 3, 4 y 8 sectores. Mantener el preview interpretativo y no etiquetar sectores; solicitar el expediente técnico. Las rampas documentadas se describen pero no se dibujan hasta resolver planta y cotas.
6. **Chan Chan:** preview v0.4 de Nik An con planta medida; QA de hardware pendiente. Las ciudadelas vecinas solo aparecen como contornos de contexto.
7. **Wari:** preview v0.3 del núcleo monumental construido; QA de hardware pendiente. No se amplía a los barrios periféricos ni a las 2.000 ha.
8. **Huacas de Moche:** preview v0.3 sobre relieve SRTM, con la planta del plano general de 2015 (Luna, Plaza 1, conjuntos urbanos y avenidas); QA de hardware pendiente. No se reconstruye el volumen perdido del Sol ni la iconografía real de los frisos.
9. **Pachacamac:** preview v0.4 sobre relieve SRTM, con planta general y trazas simplificadas por edificio del levantamiento con dron de 2020 (georreferenciado sobre OSM); QA de hardware pendiente.
10. **Kuélap:** preview v0.4 sobre relieve SRTM, con contorno y accesos de OpenStreetMap y los edificios del plano esquemático del circuito cultural; QA de hardware pendiente.
11. **Áspero:** preview v0.1 del centro monumental sobre el litoral de Supe Puerto, con las tres huacas mayores, plazas circulares, almacenes y sectores residenciales; QA de hardware pendiente. La planta interna de las huacas es inferida.
12. **Chankillo:** preview v0.1 del núcleo monumental del valle de Casma, con las Trece Torres, los dos puntos de observación, el Templo Fortificado y el Centro Administrativo; QA de hardware pendiente. El SRTM no resuelve la topografía fina del núcleo.
13. **Kiosco y narración:** congelados hasta cerrar QA de hardware.

### Decisión sobre Chan Chan y Wari 3D (actualizada el 4 de noviembre de 2026)

**Se construyen dos previews, no dos releases.** Chan Chan entra primero con **Nik An v0.1** y Wari después con su **núcleo monumental**. La decisión anterior de no abrir geometría queda superada.

- Chan Chan v0.1: `available`, `preview`, `qa: partial`; LOD0 156.624 tris, LOD1 27.192 tris, seis paradas.
- Wari v0.1: `available`, `preview`, `qa: partial`; LOD0 158.216 tris, LOD1 26.224 tris, seis paradas.
- Ninguna se publica como `released` hasta cerrar la QA de hardware (#71): móvil, 1080p real y kiosco.
- No se modelan las nueve ciudadelas de Chan Chan ni las 2.000 ha de Wari; se modela un núcleo legible y se marca el resto como fuera de alcance.

## Limitaciones conocidas

- Caral v2 está publicado; `model.glb` v1 se conserva como fallback y rollback, pero tiene 342 draw calls en la vista inicial y ~782 al refrescar sombras.
- LOD1 de Caral no conecta AO ni mapa de roughness: usa base color, normal, roughness constante 0,85 y normal 0,35. El AO no está incluido en los GLB.
- LOD1 de Caral usa texturas 512 y ~40 MB estimados de VRAM. El AO sigue fuera del GLB y la roughness es constante.
- La escala **0,08** está validada como diorama web; la escala métrica 1.0 queda fuera de esta entrega.
- No se implementó LOD dinámico por distancia: la selección es por dispositivo/capacidad. No se justifica todavía.
- No se modelaron los 20 cubículos del Anfiteatro de Caral por falta de una planta publicada suficiente.
- La diferencia de altura norte/sur del Mayor sigue pendiente de sección o DEM.
- No hay 32/32 edificios públicos individuales de alta fidelidad en Caral: la cobertura es representativa.
- El parpadeo de suelo en Android persiste; es una incidencia P2 abierta, no un fallo resuelto.
- Chavín usa relieve SRTM con encajonamiento de cauces inferido; las huellas de los edificios siguen inferidas y la Portada conserva relieves interpretativos; no es una reconstrucción final.
- Aypate no reconstruye techos, alturas perdidas ni todos los recintos periféricos.
- Chan Chan v0.1 es un preview de Nik An; no representa las nueve ciudadelas ni la ciudad completa. Techos, alturas, policromía y relieves son inferidos o interpretativos.
- Wari v0.1 es un preview del núcleo monumental; no representa las 2.000 ha ni los barrios periféricos. El corte de Monqachayoc es interpretativo.
- Narihualá no tiene plano arqueológico de sectores; su sectorización I–III no se asigna. La v0.3 deja sin dibujar las rampas documentadas, al no haber una planta pública que fije su trazado.
- Wari no está en la Lista del Patrimonio Mundial; su ficha se basa en Ministerio de Cultura y academia.
- La caché del service worker no usa LRU: el catálogo actual carga hasta las nueve ciudades con modelo × LOD0/LOD1 más el fallback v1 de Caral (≈19 modelos). Se añadirá poda si crece el catálogo.

## Próximo paso recomendado

Mantener la calidad desktop ya auditada y no declarar `released` mientras móvil/1080p/kiosco sigan sin evidencia. Chan Chan y Wari v0.1 ya están construidos. No reabrir geometría en Caral ni Aypate sin una fuente nueva; en Narihualá la v0.3 corrige escalinatas no sustentadas usando la evidencia existente y conserva las rampas sin ubicar hasta conseguir planimetría. Chavín se reabrió en diciembre de 2026 para georreferenciar la planta y el relieve.
