"""Renderiza la portada de Chavín (public/cities/chavin/hero.jpg) desde la escena high-poly v0.7.

Uso:
  blender --background blender/chavin/chavin_highpoly_v0.7.blend \
    --python scripts/chavin/render_chavin_hero.py -- --out /tmp/chavin_hero.png

Después se guarda como JPEG 1600x900, calidad 86. No modifica ni guarda el .blend: la
cámara, el cielo y la exposición solo existen para este render. El visor dibuja su propio
cielo; aquí el cielo físico sustituye el fondo plano de la escena solo para la portada.
"""
import argparse
import sys

import bpy
from mathutils import Vector

# Vista 3/4 desde el sureste: Edificio A con la Portada de las Falcónidas, la Plaza Mayor
# en primer plano, la Plaza Circular y el Edificio D, y la sierra al fondo.
CAMERA_POSITION = (130.0, -85.0, 26.0)
CAMERA_TARGET = (15.0, 35.0, 11.0)
LENS_MM = 30.0
EXPOSURE = -1.2


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--width", type=int, default=1600)
    parser.add_argument("--height", type=int, default=900)
    return parser.parse_args(argv)


def setup_sky(scene):
    tree = scene.world.node_tree
    nodes, links = tree.nodes, tree.links
    background = next(n for n in nodes if n.type == "BACKGROUND")
    sky = nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    # Bajo el horizonte, bruma clara en lugar del suelo oscuro del cielo físico.
    coords = nodes.new("ShaderNodeTexCoord")
    split = nodes.new("ShaderNodeSeparateXYZ")
    ramp = nodes.new("ShaderNodeMapRange")
    ramp.inputs[1].default_value = -0.02
    ramp.inputs[2].default_value = 0.04
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (2.2, 2.3, 2.4, 1.0)
    links.new(coords.outputs["Generated"], split.inputs[0])
    links.new(split.outputs[2], ramp.inputs[0])
    links.new(ramp.outputs[0], mix.inputs[0])
    links.new(sky.outputs[0], mix.inputs[7])
    links.new(mix.outputs[2], background.inputs["Color"])
    background.inputs["Strength"].default_value = 0.16


def main():
    args = parse_args()
    scene = bpy.context.scene
    setup_sky(scene)
    scene.view_settings.exposure = EXPOSURE
    scene.view_settings.look = "AgX - Medium High Contrast"

    data = bpy.data.cameras.new("CAM-Chavin_HeroV2")
    data.lens = LENS_MM
    data.clip_end = 6000
    cam = bpy.data.objects.new("CAM-Chavin_HeroV2", data)
    scene.collection.objects.link(cam)
    cam.location = CAMERA_POSITION
    cam.rotation_euler = (Vector(CAMERA_TARGET) - Vector(CAMERA_POSITION)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = args.out
    bpy.ops.render.render(write_still=True)


main()
