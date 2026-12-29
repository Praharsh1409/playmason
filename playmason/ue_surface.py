"""Run inside the UE Python commandlet. Build an opaque material from a local PBR set."""
from pathlib import Path
import json
import re
import unreal as ue


def build(project, config):
    library = ue.EditorAssetLibrary
    tools = ue.AssetToolsHelpers.get_asset_tools()
    graph = ue.MaterialEditingLibrary
    name = config["name"]
    if not re.fullmatch("[A-Za-z][A-Za-z0-9_]+", name):
        raise ValueError("Use a simple material name")
    folder = "/Game/PlayMason/" + name
    maps = [
        ("diff", "TC_DEFAULT", "SAMPLERTYPE_COLOR", "MP_BASE_COLOR"),
        ("nor_dx", "TC_NORMALMAP", "SAMPLERTYPE_NORMAL", "MP_NORMAL"),
        ("rough", "TC_MASKS", "SAMPLERTYPE_MASKS", "MP_ROUGHNESS"),
    ]
    sources = {role: (project / config[role]).resolve(strict=True) for role, *_ in maps}
    if len({path.stem.casefold() for path in sources.values()}) != len(sources):
        raise ValueError("Use distinct texture names")
    path = folder + "/M_" + name
    if library.does_asset_exist(path):
        raise ValueError(f"Choose a new name to preserve {path}")
    library.make_directory(folder)
    textures = {}
    for role, compression, _, _ in maps:
        source = sources[role]
        task = ue.AssetImportTask()
        task.filename = str(source)
        task.destination_path = folder
        task.automated = True
        task.save = True
        if library.does_asset_exist(folder + "/" + source.stem):
            raise ValueError(f"Texture exists. Choose a fresh material name for {source}")
        tools.import_asset_tasks([task])
        texture = library.load_asset(folder + "/" + source.stem)
        if not texture:
            raise RuntimeError(f"Import failed for {source}")
        texture.set_editor_property("compression_settings", getattr(ue.TextureCompressionSettings, compression))
        texture.set_editor_property("srgb", role == "diff")
        texture.set_editor_property("virtual_texture_streaming", False)
        texture.set_editor_property("max_texture_size", 8192)
        library.save_loaded_asset(texture, False)
        textures[role] = texture
    mat = tools.create_asset("M_" + name, folder, ue.Material, ue.MaterialFactoryNew())
    for row, (role, _, sampler, pin) in enumerate(maps):
        sample = graph.create_material_expression(mat, ue.MaterialExpressionTextureSample, -450, row * 300)
        sample.set_editor_property("texture", textures[role])
        sample.set_editor_property("sampler_type", getattr(ue.MaterialSamplerType, sampler))
        channel = "R" if role == "rough" else "RGB"
        if not graph.connect_material_property(sample, channel, getattr(ue.MaterialProperty, pin)):
            raise RuntimeError(f"Missing connection for {role}")
    graph.recompile_material(mat)
    if not library.save_loaded_asset(mat, False):
        raise RuntimeError(f"Could not save {path}")
    ue.log("PlayMason material ready " + path)


if __name__ == "__main__":
    root = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
    build(root, json.loads((root / "playmason.surface.json").read_text(encoding="utf-8-sig")))
