"""Run through the Unreal Python commandlet to build reproducible PBR assets."""
from pathlib import Path
import sys
import unreal as ue

root = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
tools = ue.AssetToolsHelpers.get_asset_tools()
library = ue.EditorAssetLibrary
graph = ue.MaterialEditingLibrary
target = "/Game/Ridge"


def load_file(source):
    path = target + "/" + source.stem
    if not library.does_asset_exist(path):
        task = ue.AssetImportTask()
        task.filename = str(source)
        task.destination_path = target
        task.automated = True
        task.save = True
        tools.import_asset_tasks([task])
    asset = library.load_asset(path)
    if not asset:
        raise RuntimeError(f"Unable to load {path}")
    return asset


def material(name):
    path = target + "/" + name
    if library.does_asset_exist(path):
        asset = library.load_asset(path)
        graph.delete_all_material_expressions(asset)
        return asset
    return tools.create_asset(name, target, ue.Material, ue.MaterialFactoryNew())


def node(mat, kind, x, y):
    return graph.create_material_expression(mat, kind, x, y)


def finish(mat):
    graph.recompile_material(mat)
    library.save_loaded_asset(mat, False)


library.make_directory(target)
for sound in ("wind", "signal", "step"):
    load_file(root.parent / "last-light" / (sound + ".wav"))

snow = material("M_Snow")
for row, (role, compression, sampler, pin) in enumerate([
    ("diff", "TC_DEFAULT", "SAMPLERTYPE_COLOR", "MP_BASE_COLOR"),
    ("nor_dx", "TC_NORMALMAP", "SAMPLERTYPE_NORMAL", "MP_NORMAL"),
    ("rough", "TC_MASKS", "SAMPLERTYPE_MASKS", "MP_ROUGHNESS"),
]):
    texture = load_file(root / "Raw" / f"snow_02_{role}_8k.jpg")
    texture.set_editor_property("compression_settings", getattr(ue.TextureCompressionSettings, compression))
    texture.set_editor_property("srgb", role == "diff")
    texture.set_editor_property("virtual_texture_streaming", False)
    texture.set_editor_property("max_texture_size", 8192)
    library.save_loaded_asset(texture, False)
    sample = node(snow, ue.MaterialExpressionTextureSample, -450, row * 300)
    sample.set_editor_property("texture", texture)
    sample.set_editor_property("sampler_type", getattr(ue.MaterialSamplerType, sampler))
    channel = "R" if role == "rough" else "RGB"
    if not graph.connect_material_property(sample, channel, getattr(ue.MaterialProperty, pin)):
        raise RuntimeError(f"Missing material connection for {role}")
finish(snow)

# Use the installed skill's material builder for photographed local surfaces.
sys.dont_write_bytecode = True
sys.path.insert(0, str(root.parent.parent / "playmason"))
from ue_surface import build


def source_maps(asset, size):
    return {role: f"Raw/{asset}_{role}_{size}.jpg" for role in ("diff", "nor_dx", "rough")}


for surface in [
    {"name": "LodgeTimber", "vertex_tint": True, **source_maps("weathered_brown_planks", "4k")},
    {"name": "SnowboundRock", **source_maps("rock_01", "4k"),
     "overlay": {"tiling": [0.5, 0.5], **{
         role: f"/Game/Ridge/snow_02_{role}_8k" for role in ("diff", "nor_dx", "rough")
     }}},
]:
    name = surface["name"]
    if not library.does_asset_exist(f"/Game/PlayMason/{name}/M_{name}"):
        build(root, surface)

for name, kind in [("M_Fabric", ue.MaterialExpressionVectorParameter),
                   ("M_Alpine", ue.MaterialExpressionVertexColor),
                   ("M_LodgeGlass", ue.MaterialExpressionVertexColor)]:
    mat = material(name)
    color = node(mat, kind, -400, 0)
    if name == "M_Fabric":
        color.set_editor_property("parameter_name", "Tint")
        color.set_editor_property("default_value", ue.LinearColor(1, 1, 1, 1))
    else:
        mat.set_editor_property("two_sided", True)
    graph.connect_material_property(color, "", ue.MaterialProperty.MP_BASE_COLOR)
    if name == "M_LodgeGlass":
        glow = node(mat, ue.MaterialExpressionMultiply, -160, 0)
        glow.set_editor_property("const_b", 1.3)
        graph.connect_material_expressions(color, "", glow, "A")
        graph.connect_material_property(glow, "", ue.MaterialProperty.MP_EMISSIVE_COLOR)
    value = node(mat, ue.MaterialExpressionConstant, -300, 250)
    value.set_editor_property("r", .79)
    graph.connect_material_property(value, "", ue.MaterialProperty.MP_ROUGHNESS)
    finish(mat)
ue.log("LAST LIGHT ASSETS READY")
