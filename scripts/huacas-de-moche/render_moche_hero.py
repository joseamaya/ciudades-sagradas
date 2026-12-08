"""Renderiza la portada de Huacas de Moche (hero.jpg) desde la escena v0.2.

Uso:
  blender --background blender/huacas-de-moche/moche_highpoly_v0.2.blend \
    --python scripts/huacas-de-moche/render_moche_hero.py -- /tmp/moche_hero.png

Después se guarda como JPEG 1600x900 calidad 86 en public/cities/huacas-de-moche/hero.jpg.
Usa la cámara CAM-Moche_Hero, oculta la huella de referencia del Sol y aplica el
look AgX de contraste medio-alto. No guarda el .blend.
"""

import sys

import bpy

EXPOSURE = -0.25
LOOK = "AgX - Medium High Contrast"


def main():
    out = sys.argv[sys.argv.index("--") + 1]
    scene = bpy.context.scene
    scene.camera = bpy.data.objects["CAM-Moche_Hero"]
    for obj in bpy.data.objects:
        if obj.get("layer") == "reference" and "Footprint" in obj.name:
            obj.hide_render = True
    scene.view_settings.look = LOOK
    scene.view_settings.exposure = EXPOSURE
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("MOCHE_HERO_OK", out)


if __name__ == "__main__":
    main()
