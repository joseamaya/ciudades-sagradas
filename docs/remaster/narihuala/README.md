# Narihualá — remaster

Estado: **preview web v0.3 interpretativo; no reconstrucción final**.
Fuente: `blender/narihuala/narihuala_highpoly_v0.3.blend`.
LOD0/LOD1: ver métricas canónicas generadas desde los GLB. Draw calls de hardware pendientes.
Caché por hash generada en build.

Apoyos: plataformas macizas hasta terreno o plataforma inferior; plaza y montículo oeste con recorte local y transición. Luz de relleno específica para que las caras este no queden negras.

Narihualá es un conjunto monumental de adobe en Catacaos, ocupado también durante períodos Chimú e Inca. La escena representa dos montículos y una plaza de 60 × 40 m, sin asignar sectores I–III. Las rampas se mencionan en las fuentes, pero no se dibujan porque no hay una planta pública que determine su trazado. La capilla republicana se trata como añadido posterior.

## Documentos

- `plan.md`: alcance, presupuesto, recorrido, riesgos y gate.
- `planta-cotas.md`: envolvente legal, SIGRID y límites de la planta.
- `planta-interpretativa.md`: qué es visible, qué es inferido y qué no se modela.
- `cobertura.md`: elementos documentados, inferidos y diferidos.
- `referencias.md`: fuentes, licencias y criterios de imagen.
- `web-preview.md`: assets, métricas, QA y límites.
- Dossier de fuentes: [`../../fuentes/narihuala.md`](../../fuentes/narihuala.md).

## Vistas

### High-poly

![High-poly de Narihualá v0.3](../../../public/cities/narihuala/hero.jpg)

### Capturas históricas de v0.2

Las siguientes vistas son del blockout previo y aún muestran las escalinatas que v0.3 retiró. Se conservan como historial, no como prueba de la geometría actual.

### Montículo oeste

![Montículo oeste](web-preview-west.webp)

### Plaza central

![Plaza](web-preview-plaza.webp)

### Montículo este

![Montículo este](web-preview-east.webp)

## Límites

- El montículo este y la capilla se apoyan en SIGRID 2018; el montículo oeste y la plaza son inferencias.
- No hay plano arqueológico de sectores; la numeración I–III no se asigna. Búsqueda del 4 nov 2026: la RVM solo aprueba el plano perimétrico y las fuentes discrepan entre 3, 4 y 8 sectores; falta solicitar el expediente técnico.
- La v0.3 retira las escalinatas esquemáticas. Las rampas están documentadas en Sector II, pero su trazado y cotas no se publicaron y quedan fuera de la geometría.
- No se reconstruyen techos, alturas originales ni recintos interiores.
- La capilla va en `later`, apagada por defecto.
- Desktop integrado 1600×900: LOD0/LOD1 OK. Quedan QA móvil/1080p y el plano arqueológico de sectores.
