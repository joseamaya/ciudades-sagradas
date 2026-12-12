# Chankillo — plan 3D

Pipeline de la escena v0.1. La fuente versionada es `blender/chankillo/chankillo_highpoly_v0.1.blend`; los LOD se regeneran con `scripts/chankillo/` y no se versionan.

```bash
blender --background --python scripts/chankillo/build_chankillo_highpoly.py
blender --background blender/chankillo/chankillo_highpoly_v0.1.blend \
  --python scripts/chankillo/build_chankillo_lod.py -- --lod 0 --out-blend blender/chankillo/chankillo_lod0.blend
blender --background blender/chankillo/chankillo_highpoly_v0.1.blend \
  --python scripts/chankillo/build_chankillo_lod.py -- --lod 1 --out-blend blender/chankillo/chankillo_lod1.blend
blender --background blender/chankillo/chankillo_lod0.blend \
  --python scripts/chankillo/export_chankillo_lod.py -- --out public/cities/chankillo/model_lod0.glb
blender --background blender/chankillo/chankillo_lod1.blend \
  --python scripts/chankillo/export_chankillo_lod.py -- --out public/cities/chankillo/model_lod1.glb --max-texture-size 512
```

## v0.1 (11 de diciembre de 2026): núcleo monumental y horizonte solar

- **Sistema de coordenadas:** x al este, y al norte, z en metros sobre la cresta de las torres (SRTM ~306 m s. n. m. en el ancla). WGS84 de ancla: 9°33′24″ S, 78°14′09″ O; UTM 17S: 803.325 E, 8.942.566 N (expediente).
- **Terreno:** SRTM GL1 de 30 m (±1.050 m) y 180 m (±3.600 m) vía OpenTopoData, en `scripts/chankillo/srtm_chankillo.json`. La cresta de las torres se perfila localmente con una rampa suave sur-norte para que las alturas documentadas de 2–6 m compensen el descenso de la colina, como describe el expediente.
- **Distribución:** torres en el origen; Observatorio Oeste a 235 m y azimut 299° (documentado); punto Este espejo (documentado); Templo Fortificado 450 m más al WNW sobre el mismo eje (posición inferida); Centro Administrativo al ESE sobre el eje (posición inferida).
- **Trece Torres:** dimensiones por torre dentro de los rangos publicados (largo 11–13 m, ancho 6–9 m, área 75–125 m²), separación constante de 4,9 m, giro progresivo de las torres 11–13, dos escalinatas embutidas por torre y cumbre plana. La hilera resultante mide ~215 m.
- **Templo Fortificado:** elipse exterior ajustada a los 851 m de perímetro y 55.134 m² (≈316 × 223 m), muralla 2 concéntrica, muralla 3 reteniendo la plataforma de 2.915 m², Templo de los Pilares de 51,6 × 38,7 m, dos recintos circulares gemelos y nueve puertas con corredor y dinteles de madera.
- **Presupuesto:** high-poly y LOD0 185.152 tris; LOD1 55.569 tris. GLB LOD0 1.524.060 B; LOD1 532.036 B (Draco, WebP 80; texturas de LOD1 a 512 px como máximo).
- **Límites:**
  - No hay plantas métricas por edificio en las fuentes consultadas: la forma de cada estructura es una lectura de sus medidas totales y de las descripciones.
  - La altura individual de cada torre no está publicada: se asigna dentro de 2–6 m para compensar la cresta.
  - La posición de las nueve puertas se reparte de forma inferida (el número es documentado).
  - El SRTM no resuelve la topografía fina: el punto Este aparece ~80 m más bajo que el Oeste, frente a la «elevación similar» del expediente. Se declara.
  - No se reconstruyen techos ni alturas originales no conservadas.
  - Sin QA de hardware real.
