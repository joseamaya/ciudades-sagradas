# Kuélap — plan 3D v0.1

Fecha: 8 de diciembre de 2026.
Estado: **preview construido; QA de hardware pendiente**.
Alcance: plataforma amurallada (muralla, tres accesos, Pueblo Bajo, Pueblo Alto, Torreón y Tintero).

## Fuentes y medidas usadas

- Muralla de ~600 m de largo y hasta 20 m de alto ([Ministerio de Cultura](https://kuelap.cultura.pe/)); plataforma de 584 × 110 m (fuente secundaria).
- Tres accesos en embudo, dos al este y uno al oeste (Ministerio de Cultura; fuentes secundarias).
- Pueblo Alto con muro de ~11,5 m; Torreón de ~7 m; ~420 estructuras circulares (dossier).
- Tintero: cono truncado invertido de ~5,5 m de alto y ~13,5–13,7 m de diámetro superior ([Andina](https://andina.pe/ingles/noticia-kuelap-conoce-joya-turistica-de-region-amazonas-hoy-abre-sus-puertas-al-turismo-821234.aspx)).
- Dossier completo: [`docs/fuentes/kuelap.md`](../../fuentes/kuelap.md).

## Pipeline

```bash
blender --background --python scripts/kuelap/build_kuelap_highpoly.py
blender --background blender/kuelap/kuelap_highpoly_v0.1.blend \
  --python scripts/kuelap/build_kuelap_lod.py -- --lod 0 --out-blend blender/kuelap/kuelap_lod0.blend
blender --background blender/kuelap/kuelap_highpoly_v0.1.blend \
  --python scripts/kuelap/build_kuelap_lod.py -- --lod 1 --out-blend blender/kuelap/kuelap_lod1.blend
blender --background blender/kuelap/kuelap_lod0.blend \
  --python scripts/kuelap/export_kuelap_lod.py -- --out public/cities/kuelap/model_lod0.glb
blender --background blender/kuelap/kuelap_lod1.blend \
  --python scripts/kuelap/export_kuelap_lod.py -- --out public/cities/kuelap/model_lod1.glb --max-texture-size 1024
```

- Reutiliza utilidades de `scripts/huacas-de-moche/build_moche_highpoly.py` (heightfields, mallas, rocas) y de Aypate (materiales procedurales, árboles).
- Escala de escena en metros; `city.json` usa `scale: 0.03`.
- La muralla se construye en tramos de 4 m con talud; cada acceso abre un vano de 4 m y un corredor abierto dentro del relleno, que se estrecha de 3,2 m a 0,8 m.
- Aparejo calizo y frisos (rombos, zigzag, cadena y zigzag doble): texturas procedurales propias; sin fotografías.

## Siguiente versión

- Ajustar el contorno y los accesos con una planimetría publicada.
- Más casas, con diámetros medidos; plataformas rectangulares y el Tintero con su cámara interior si hay fuente.
- QA de hardware real (#71).

## Criterios de aceptación

- [x] Dossier, cobertura y plan 3D.
- [x] GLB LOD0/LOD1 con `extras.layer` y Draco.
- [x] Seis paradas y cuatro capas.
- [x] `hero.jpg` propio y `city.json` coherente con el índice.
- [x] `npm run validate`, `npm run build` y `npm run bench`.
- [ ] QA móvil/1080p/kiosco en hardware real.
