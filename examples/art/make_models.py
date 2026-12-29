"""Build original Last Light meshes in Blender. Pass the output directory after --."""
import math
import random
import sys
from pathlib import Path

import bpy

out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
out.mkdir(parents=True, exist_ok=True)
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)


def paint(code):
    material = bpy.data.materials.get(code)
    if material is None:
        material = bpy.data.materials.new(code)
        material.use_nodes = True
        surface = material.node_tree.nodes.get("Principled BSDF")
        rgb = [(int(code[i:i+2], 16) / 255) ** 2.2 for i in (0, 2, 4)]
        surface.inputs["Base Color"].default_value = rgb + [1]
        surface.inputs["Roughness"].default_value = .86
    bpy.context.object.data.materials.append(material)
    return bpy.context.object


def box(location, size, color, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = paint(color)
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        edge = obj.modifiers.new("soft edge", "BEVEL")
        edge.width = bevel
        edge.segments = 2
    return obj


def cone(location, radius, top, height, color, sides=9):
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=radius, radius2=top,
                                   depth=height, location=location)
    return paint(color)


def export(name):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    bpy.ops.export_scene.gltf(filepath=str(out / (name + ".glb")), export_format="GLB")
    bpy.ops.object.delete()


snow = "deeafa"
wood = "411b12"
dark = "050d19"
gold = "ff7005"
cone((0, 0, 1.45), .19, .06, 4, wood)
for i in range(6):
    radius = 1.4 - i * .19
    z = 1.6 + i * .72
    for height, scale, color in [(0, 1, "052023"), (.23, .96, snow)]:
        branch = cone((0, 0, z + height), radius * scale, .035, 2.1, color)
        for point in branch.data.vertices:
            if point.co.z < 0:
                point.co.z += random.uniform(-.2, .2)
        branch.rotation_euler.z = i * 1.7
export("fir")

box((0, 0, 1.4), (5, 4, 3.4), wood)
for side in [-1, 1]:
    for height, color in [(0, dark), (.16, snow)]:
        roof = box((side * 1.45, 0, 3.66 + height), (3.5, 4.9, .22), color)
        roof.rotation_euler.y = .52 * side
    for sign in [-1, 1]:
        box((side * 1.5, sign * 2.02, 1.7), (1.16, .12, 1.16), "ff9a25")
        box((side * 1.5, sign * 2.1, 1.7), (.08, .12, 1.16), dark)
        box((side * 1.5, sign * 2.1, 1.7), (1.16, .12, .08), dark)
        box((0, sign * 2.02, 1.2), (1.05, .15, 2.4), "872411")
    box((side * 2.51, 0, 1.7), (.1, 1.6, 1.16), "ff9a25")
    for i in range(10):
        box((0, side * 2.01, 2.94 + i * .15), (5 - .5 * i, .12, .17), wood)
box((1.8, .9, 4.25), (.55, .58, 2.1), dark)
export("hut")

for name, jacket in [("ranger", "fa2504"), ("climber", "06b6cd")]:
    box((0, 0, 1.04), (.63, .45, .77), jacket, .12)
    box((0, 0, 1.54), (.46, .48, .48), dark, .16)
    box((0, -.205, 1.59), (.43, .12, .17), "438da8", .05)
    box((0, 0, 1.77), (.55, .56, .24), gold, .1)
    box((0, .27, 1.07), (.5, .25, .68), dark, .08)
    box((0, .41, 1.08), (.11, .02, .3), snow)
    box((0, .41, 1.08), (.3, .02, .11), snow)
    export(name)
    box((0, 0, -.24), (.23, .3, .67), jacket, .085)
    box((0, 0, -.57), (.2, .26, .23), dark, .07)
    export(name + "_arm")
box((0, 0, -.29), (.235, .295, .69), "091426", .055)
box((0, -.07, -.66), (.26, .42, .22), dark, .045)
export("boot")
