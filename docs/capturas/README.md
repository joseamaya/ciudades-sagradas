# Capturas

Todas las capturas de esta carpeta corresponden a **Caral Remaster v2** (LOD0/LOD1, seis paradas) salvo que se indique lo contrario.

- `atlas.webp`: catálogo en escritorio (1600×900): línea de tiempo, filtros, tarjetas y mapa.
- `movil-atlas.webp`: catálogo en móvil (390×844 a ×3): portada y línea de tiempo.
- `caral-ficha.webp`: Caral v2 con la ficha abierta.
- `caral-limpio.webp`: Caral v2 sin interfaz (tecla H).
- `caral-atardecer.webp` y `caral-noche.webp`: presets de luz de v2.
- `chavin-noche.webp`: preset Noche en Chavín de Huántar.
- `kiosco.webp`: modo museo a 1920 × 1080.
- `chavin-investigacion.webp`: ficha en investigación.

## Formato

Las capturas y renders de `docs/` se guardan en **WebP** (calidad 82). Los scripts de Blender y `npm run bench` siguen escribiendo PNG/JPG; convierte antes de versionar, por ejemplo:

```bash
cwebp -q 82 -m 6 captura.png -o captura.webp
```

Si no tienes `cwebp`, sirve Pillow: `python3 -c "from PIL import Image; Image.open('captura.png').save('captura.webp', quality=82, method=6)"`.

Las reconstrucciones son artísticas, no fotografías históricas. Las capturas del piloto histórico con texturas de IA fueron retiradas del repositorio.
