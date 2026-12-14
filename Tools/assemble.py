"""Build assets inside the Unreal editor. See README for invocation and partial rebuild flags."""
from pathlib import Path
import os
import sys
import unreal as u

ROOT = Path(u.Paths.project_dir()).resolve()
TOOLS = ROOT / "Tools"
WORK = ROOT / "Work"
sys.path.insert(0, str(TOOLS))
ASSETS = u.EditorAssetLibrary
ART = u.AstraArt
EDITOR = u.get_editor_subsystem(u.LevelEditorSubsystem)
ACTORS = u.get_editor_subsystem(u.EditorActorSubsystem)
STEPS = set(os.getenv("ASTRA_STEPS", "art,surface,kit,level").split(","))
ONLY = set(filter(None, os.getenv("ASTRA_ONLY", "").split(",")))


def selected(name):
    return not ONLY or name in ONLY


def textures():
    imports = []
    for file in sorted((WORK / "Art").glob("T_*.png")):
        if not selected(file.stem):
            continue
        task = u.AssetImportTask()
        task.filename = str(file)
        task.destination_path = "/Game/Astra/Art"
        task.destination_name = file.stem
        task.automated = True
        task.replace_existing = True
        task.replace_existing_settings = True
        task.save = False
        imports.append(task)
    assert imports
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks(imports)
    for task in imports:
        name = Path(task.filename).stem
        tex = ASSETS.load_asset("/Game/Astra/Art/" + name)
        assert tex, name
        raw = name.endswith("_Data")
        tex.set_editor_property("compression_settings", u.TextureCompressionSettings.TC_DEFAULT)
        tex.set_editor_property("srgb", not raw)
        tex.set_editor_property("never_stream", False)
        assert ASSETS.save_loaded_asset(tex, False), name
        u.log(f"Astra art {name} {tex.blueprint_get_size_x()} x {tex.blueprint_get_size_y()}")


def surfaces():
    from surfaces import MATERIALS
    for name, (mode, samples, shader) in MATERIALS.items():
        if selected(name):
            assert ART.make_surface(name, shader.strip(), samples, mode), name


def kit():
    for file in sorted((WORK / "Kit").glob("*.astra")):
        if selected(file.stem):
            assert ART.import_kit(str(file)), file.name


def level():
    import layout
    layout.build(u, EDITOR, ACTORS)


def sequence():
    import sequence as film
    film.build(u, EDITOR, ACTORS)


for step in ("art", "surface", "kit", "weather", "level", "sequence"):
    if step in STEPS:
        u.log("ASTRA_BEGIN " + step)
        if step == "weather":
            import weather
            weather.build(u)
        else:
            {"art": textures, "surface": surfaces, "kit": kit,
             "level": level, "sequence": sequence}[step]()
        u.log("ASTRA_END " + step)
ART.finish_art()
u.log("ASTRA_ASSEMBLED")
