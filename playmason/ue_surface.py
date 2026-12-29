"""Create opaque Unreal materials from local PBR sets in the editor commandlet."""
from pathlib import Path
import json
import math
import re
import unreal as ue


MAPS = (
    ("diff", "TC_DEFAULT", "SAMPLERTYPE_COLOR", "MP_BASE_COLOR", "RGB"),
    ("nor_dx", "TC_NORMALMAP", "SAMPLERTYPE_NORMAL", "MP_NORMAL", "RGB"),
    ("rough", "TC_MASKS", "SAMPLERTYPE_MASKS", "MP_ROUGHNESS", "R"),
)


def build(project, config):
    library = ue.EditorAssetLibrary
    tools = ue.AssetToolsHelpers.get_asset_tools()
    graph = ue.MaterialEditingLibrary
    name = config["name"]
    if not re.fullmatch("[A-Za-z][A-Za-z0-9_]+", name):
        raise ValueError("Use a simple material name")
    folder = "/Game/PlayMason/" + name
    path = folder + "/M_" + name
    layers = [config]
    if "overlay" in config:
        layers.append(config["overlay"])
    sources = []
    for layer in layers:
        tiling = layer.get("tiling", [1, 1])
        if not isinstance(tiling, list) or len(tiling) != 2 or any(
                type(value) not in (int, float) or not math.isfinite(value) or value <= 0
                for value in tiling):
            raise ValueError("Tiling requires two positive numbers")
        sources.append({role: layer[role] if layer[role].startswith("/Game/") else
                        (project / layer[role]).resolve(strict=True) for role, *_ in MAPS})
    stems = [source.stem for layer in sources for source in layer.values() if isinstance(source, Path)]
    if any(not re.fullmatch("[A-Za-z0-9_]+", stem) for stem in stems):
        raise ValueError("Use letters, numbers or underscores in texture filenames")
    if len(set(stem.casefold() for stem in [*stems, "M_" + name])) != len(stems) + 1:
        raise ValueError("Use distinct texture and material names")
    if any(library.does_asset_exist(asset) for asset in [path, *(folder + "/" + stem for stem in stems)]):
        raise ValueError(f"Choose a fresh material name to preserve existing assets in {folder}")
    for source in (source for layer in sources for source in layer.values() if isinstance(source, str)):
        if not isinstance(library.load_asset(source), ue.Texture2D):
            raise ValueError(f"Expected an existing Texture2D at {source}")
    library.make_directory(folder)
    mat = tools.create_asset("M_" + name, folder, ue.Material, ue.MaterialFactoryNew())
    if not mat:
        raise RuntimeError(f"Could not create {path}")

    def node(kind, x, y):
        return graph.create_material_expression(mat, kind, x, y)

    def connect(source, channel, destination, pin):
        if not graph.connect_material_expressions(source, channel, destination, pin):
            raise RuntimeError(f"Could not connect {pin} on {destination.get_name()}")

    samples = []
    imported = []
    for index, (layer, files) in enumerate(zip(layers, sources)):
        y = index * 920
        uv = node(ue.MaterialExpressionTextureCoordinate, -1380, y)
        u, v = layer.get("tiling", [1, 1])
        uv.set_editor_property("u_tiling", u)
        uv.set_editor_property("v_tiling", v)
        layer_samples = {}
        for row, (role, compression, sampler, _, _) in enumerate(MAPS):
            source = files[role]
            if isinstance(source, str):
                texture = library.load_asset(source)
            else:
                task = ue.AssetImportTask()
                task.filename = str(source)
                task.destination_path = folder
                task.automated = True
                tools.import_asset_tasks([task])
                texture = library.load_asset(folder + "/" + source.stem)
                if not isinstance(texture, ue.Texture2D):
                    raise RuntimeError(f"Expected a Texture2D for {source}")
                texture.set_editor_property("compression_settings", getattr(ue.TextureCompressionSettings, compression))
                texture.set_editor_property("srgb", role == "diff")
                texture.set_editor_property("virtual_texture_streaming", False)
                texture.set_editor_property("max_texture_size", 8192)
                imported.append(texture)
            sample = node(ue.MaterialExpressionTextureSample, -1030, y + row * 300)
            sample.set_editor_property("texture", texture)
            sample.set_editor_property("sampler_type", getattr(ue.MaterialSamplerType, sampler))
            # The first texture sample input is UVs in the UE 5.8 editor.
            connect(uv, "", sample, "")
            layer_samples[role] = sample
        samples.append(layer_samples)
    vertex = node(ue.MaterialExpressionVertexColor, -730, -230) if (
        len(layers) > 1 or config.get("vertex_tint")) else None
    for row, (role, _, _, pin, channel) in enumerate(MAPS):
        result = samples[0][role]
        if role == "diff" and config.get("vertex_tint"):
            multiply = node(ue.MaterialExpressionMultiply, -690, 0)
            connect(result, "RGB", multiply, "A")
            connect(vertex, "", multiply, "B")
            result, channel = multiply, ""
        if len(layers) > 1:
            blend = node(ue.MaterialExpressionLinearInterpolate, -350, row * 300)
            connect(result, channel, blend, "A")
            connect(samples[1][role], "R" if role == "rough" else "RGB", blend, "B")
            connect(vertex, "A", blend, "Alpha")
            result, channel = blend, ""
        if not graph.connect_material_property(result, channel, getattr(ue.MaterialProperty, pin)):
            raise RuntimeError(f"Missing material output for {role}")
    graph.recompile_material(mat)
    for texture in imported:
        if not library.save_loaded_asset(texture, False):
            raise RuntimeError(f"Could not save {texture.get_path_name()}")
    if not library.save_loaded_asset(mat, False):
        raise RuntimeError(f"Could not save {path}")
    ue.log("PlayMason material ready " + path)
    return mat


if __name__ == "__main__":
    root = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
    config = json.loads((root / "playmason.surface.json").read_text(encoding="utf-8-sig"))
    for surface in config["surfaces"] if "surfaces" in config else [config]:
        build(root, surface)
