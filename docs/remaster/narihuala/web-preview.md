# Narihualá — preview web v0.3

Fecha: 11 de diciembre de 2026.
Estado: **preview interpretativo; no reconstrucción final**.
Modelo: `public/cities/narihuala/model_lod0.glb` y `model_lod1.glb`.
Fuente: `blender/narihuala/narihuala_highpoly_v0.3.blend`.

## Qué se integró

- LOD0: **117.420 tris**; LOD1: **25.347 tris**. LOD0 queda bajo el umbral orientativo de 150.000 tris tras retirar detalle geométrico no documentado.
- Tamaños, texturas y draw calls: `docs/metricas.json`; verificar después de cada export.
- QA headless Chromium 1600×900, ambos LOD: [`resultados v0.3`](../../qa/resultados/narihuala-v03-desktop-2026-12-11/README.md). No certifica GPU real.
- Seis paradas: valle, montículo oeste, plaza, accesos, montículo este y mirador.
- Capas: arquitectura tallán, valle y bosque seco, detalles, escala humana y capilla republicana (`later`, apagada).
- `scale: 0.08`; caché por hash generada en build.
- `lighting` es un override opcional de `fill`, `hemiIntensity` y `envIntensity`; solo se aplica a esta ciudad y no cambia el preset global.

## Vista actual v0.3

### Hero

![Hero v0.3](../../../public/cities/narihuala/hero.jpg)

Las capturas de montículo oeste, plaza y montículo este de este directorio corresponden a v0.2; se conservan como registro histórico y muestran las escalinatas que v0.3 retiró.

## Lectura

- El montículo este y la capilla se apoyan en SIGRID 2018.
- El montículo oeste, la plaza y los accesos son inferencias explícitas; el terreno se recorta localmente para exponer el oeste. La v0.3 retira las escalinatas esquemáticas; las rampas documentadas no se dibujan porque su trazado no está publicado.
- La capilla no se muestra en el hero; está en `later`.
- No se asigna la numeración I–III.

## Límites

- No es un plano arqueológico; el cierre de cotas finas sigue abierto.
- No hay QA en hardware real.
- No se copiaron ortofotos ni imágenes oficiales; sin texturas de IA.
- El preview no debe presentarse como reconstrucción final.
