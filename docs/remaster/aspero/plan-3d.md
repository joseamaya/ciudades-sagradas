# Áspero — plan 3D

Pipeline de la escena v0.1. La fuente versionada es `blender/aspero/aspero_highpoly_v0.1.blend`; los LOD se regeneran con `scripts/aspero/` y no se versionan.

```bash
blender --background --python scripts/aspero/build_aspero_highpoly.py
blender --background blender/aspero/aspero_highpoly_v0.1.blend \
  --python scripts/aspero/build_aspero_lod.py -- --lod 0 --out-blend blender/aspero/aspero_lod0.blend
blender --background blender/aspero/aspero_highpoly_v0.1.blend \
  --python scripts/aspero/build_aspero_lod.py -- --lod 1 --out-blend blender/aspero/aspero_lod1.blend
blender --background blender/aspero/aspero_lod0.blend \
  --python scripts/aspero/export_aspero_lod.py -- --out public/cities/aspero/model_lod0.glb
blender --background blender/aspero/aspero_lod1.blend \
  --python scripts/aspero/export_aspero_lod.py -- --out public/cities/aspero/model_lod1.glb --max-texture-size 1024
```

## v0.1 (11 de diciembre de 2026): centro monumental y litoral

- **Sistema de coordenadas:** x al este, y al norte, z en metros sobre la terraza del sitio (SRTM ~27 m s. n. m. en el centro). WGS84 de ancla: 10°48′52″ S, 77°44′31″ O (Scientific Reports 2023); UTM central PSAD56 zona 18: 8.804.117,86 N, 200.758,21 E (monografía 2008).
- **Terreno:** SRTM GL1 de 30 m (±1.050 m) y 180 m (±3,6 km) vía OpenTopoData, en `scripts/aspero/srtm_aspero.json`. Bajo el sitio se aplana con una transición suave; fuera de él se usa el SRTM. El mar es un plano a la cota de playa.
- **Plano general:** esquemático, con escala gráfica de 0–300 m. Se usa para la posición relativa de los sectores (Áspero alto, Áspero bajo, plazas, almacenes, conjunto residencial), no como planimetría métrica.
- **Escaleras:** la escalera central se coloca en la fachada que mira a la plaza (documentada para Huaca Alta e Ídolos); el lado exacto es inferido.
- **Edificios mayores:** Huaca Alta (50,28 × 39,7 m; 15 m), Huaca de los Ídolos (45 × 40 m; 13,5 m) y Huaca de los Sacrificios (34,54 × 40,09 m; 10,5 m), con plataformas escalonadas, escaleras y recintos de cima. Las medidas totales son documentadas; la planta interna, inferida.
- **Plazas circulares:** 16 m de diámetro en Ídolos (documentado) con monolitos de 1,80 m; la de Huaca Alta se infiere (muro de 2,60 m documentado).
- **Casas y sectores:** 110 casas menores y plataformas de los sectores F, O, P, Q, T y W; el conjunto residencial R con siete montículos y conchales. Todo inferido a partir de las áreas documentadas.
- **Presupuesto:** high-poly y LOD0 161.934 tris; LOD1 49.241 tris. GLB LOD0 637.312 B; LOD1 330.344 B (Draco, WebP 80; texturas de LOD1 a 512 px como máximo).
- **Límites:**
  - No hay plantas métricas por edificio: la forma de cada huaca es una lectura de sus medidas totales, de los esquemas de componentes y de las descripciones textuales.
  - La posición relativa de los sectores se aproxima del plano general; la poligonal de 18,75 ha es una forma inferida.
  - No se reconstruyen techos ni alturas originales no conservadas.
  - Sin QA de hardware real.
