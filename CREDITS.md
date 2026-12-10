# Créditos y procedencia

## Proyecto

- Dirección, código y reconstrucción: José Amaya.
- Nombre: **Ciudades Sagradas**.
- Código: MIT. Textos y modelos: CC BY 4.0, salvo excepción.

## Caral

- **Geometría:** escena de arte del proyecto Caral, modelada en Blender 5.2.
- **Texturas:** remaster v1 con materiales procedurales en arquitectura, plazas, suelo, arena, roca, vegetación, adobe, totora y madera. LOD0 v2 conserva esos materiales; LOD1 añade atlas horneados desde el high-poly propio y exportados a 1K. Los GLB usan WebP 80 y Draco. Ningún GLB publicado incluye texturas de IA.
- **Portada:** captura del visor v2, proyecto Ciudades Sagradas.
- **Estado de licencia:** los GLB v1 y v2 usan texturas procedurales propias o atlas propio y geometría CC BY 4.0. El piloto histórico con texturas de IA fue retirado del repositorio por licencia pendiente.
- **Fuentes históricas:** UNESCO, ICOMOS, Ministerio de Cultura del Perú, Zona Arqueológica Caral y publicación de Shady Solís et al. (2001). Ver `docs/fuentes/caral.md`.

## Chavín de Huántar

- **Geometría:** preview web v0.3 (pase de escena high-poly v0.7) con LOD0/LOD1; la arquitectura, el terreno y la Portada son propios. El Lanzón deriva del escaneo 3D de CyArk / Google Arts & Culture (Open Heritage), decimado y con material granítico propio; se descartó su textura fotográfica.
- **Versionado:** v0.3 es la versión pública del visor; v0.7 identifica el pase de escena/high-poly, no la versión web.
- **Licencia del Lanzón:** CC BY-NC-SA 4.0; sin uso comercial. Atribución: «Lanzón de Chavín, escaneo 3D de CyArk / Google Arts & Culture; adaptación geométrica del proyecto Ciudades Sagradas». Ver `LICENSE-ASSETS.md`.
- **Fuentes:** UNESCO, ICOMOS, Ministerio de Cultura, Museo Nacional Chavín, MNAAHP, Stanford y CyArk/Google Arts & Culture. Ver `docs/fuentes/chavin.md`.

## Chan Chan

- Ficha documental en preparación. Sin modelo 3D publicado todavía.
- Fuentes: UNESCO, ICOMOS, Proyecto Especial Complejo Arqueológico Chan Chan y Museo de Sitio. Ver `docs/fuentes/chan-chan.md`.

## Wari

- Ficha documental en preparación. Sin modelo 3D publicado todavía.
- Fuentes: Ministerio de Cultura, Museo de Sitio Wari, Metropolitan Museum of Art y bibliografía académica. Ver `docs/fuentes/wari.md`.

## Terceros

- Ninguna imagen de UNESCO, Ministerio de Cultura, ICOMOS o museos se incluye como asset del visor. Se citan como referencia documental.
- Tipografías: fuentes del sistema (Georgia, Times New Roman, sans-serif del sistema). No se distribuyen fuentes externas.
- Three.js: MIT. Ver <https://threejs.org/>.
- Draco (decoder de geometría): Apache 2.0. Ver <https://github.com/google/draco>.
- Contornos del mapa del atlas: Natural Earth 1:50m Admin 0 – Countries, dominio público. Ver <https://www.naturalearthdata.com/>. Se generan con `scripts/tools/build_peru_map.py` en `src/data/peru-map.js`.

## Atribución sugerida

> “Ciudades Sagradas”, José Amaya, CC BY 4.0. Reconstrucción artística basada en fuentes arqueológicas; no es una fotografía histórica.
