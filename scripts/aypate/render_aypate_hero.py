"""Renderiza la portada de Aypate (public/cities/aypate/hero.jpg) desde la escena high-poly v0.5.

Uso:
  blender --background blender/aypate/aypate_highpoly_v0.5.blend \
    --python scripts/aypate/render_aypate_hero.py -- --out /tmp/aypate_hero.png

Después se guarda como JPEG 1600x900, calidad 86. No modifica ni guarda el .blend: la
cámara, el cielo y la exposición solo existen para este render. El visor dibuja su propio
cielo; aquí el cielo físico sustituye el fondo plano de la escena solo para la portada.
"""
import argparse
import sys

import bpy
from mathutils import Vector

# Vista 3/4 desde el sureste: la Gran Plaza con el ushnu a la derecha, la kallanka y el
# acllawasi detrás y el Cerro Aypate (relieve SRTM) cerrando el fondo al oeste.
CAMERA_POSITION = (230.0, -210.0, 55.0)
CAMERA_TARGET = (-40.0, 0.0, 8.0)
LENS_MM = 28.0
EXPOSURE = -1.2


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--width", type=int, default=1600)
    parser.add_argument("--height", type=int, default=900)
    parser.add_argument("--pos", type=float, nargs=3, default=CAMERA_POSITION)
    parser.add_argument("--target", type=float, nargs=3, default=CAMERA_TARGET)
    parser.add_argument("--lens", type=float, default=LENS_MM)
    parser.add_argument("--samples", type=int, default=0)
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
    mix.inputs[6].default_value = (4.6, 4.6, 4.7, 1.0)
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

    data = bpy.data.cameras.new("CAM-Aypate_HeroV5")
    data.lens = args.lens
    data.clip_end = 6000
    cam = bpy.data.objects.new("CAM-Aypate_HeroV5", data)
    scene.collection.objects.link(cam)
    cam.location = args.pos
    cam.rotation_euler = (Vector(args.target) - Vector(args.pos)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height
    scene.render.resolution_percentage = 100
    if args.samples and scene.render.engine == "CYCLES":
        scene.cycles.samples = args.samples
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = args.out
    bpy.ops.render.render(write_still=True)


main()
