"""Read saved assets through Unreal. No imports, rebakes or saves."""
from pathlib import Path
import json
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
library = u.EditorAssetLibrary
meshes = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)


def assets(folder, kind):
    for item in sorted(library.list_assets("/Game/Astra/" + folder, recursive=False)):
        asset = library.load_asset(item)
        if isinstance(asset, kind):
            yield asset


def inspect():
    sources = {}
    roots = {}
    materials = set()
    slots = 0
    for mesh in assets("Kit", u.StaticMesh):
        name = mesh.get_name()
        settings = meshes.get_nanite_settings(mesh)
        enabled = bool(settings.get_editor_property("enabled"))
        sources[name] = enabled
        target = settings.get_editor_property("target_minimum_residency_in_kb")
        if target:
            assert enabled and target == 512, name
            roots[name] = target
        assigned = mesh.get_editor_property("static_materials")
        assert assigned, name
        for slot in assigned:
            material = slot.get_editor_property("material_interface")
            assert material and material.get_path_name().startswith("/Game/Astra/Surface/"), name
            materials.add(material.get_name())
            slots += 1
    maps = list(assets("Art", u.Texture2D))
    resident = sorted(t.get_name() for t in maps if t.get_editor_property("never_stream"))
    surfaces = {m.get_name(): m for m in assets("Surface", u.Material)}
    assert materials <= set(surfaces)
    assert not surfaces["M_Contact"].get_editor_property("use_translucency_vertex_fog")
    film = library.load_asset("/Game/Astra/Film/LastTrain")
    rate = film.get_display_rate()
    assert film.get_playback_start() == 0 and film.get_playback_end() == 1440
    assert (rate.numerator, rate.denominator) == (24, 1)
    systems = sorted(s.get_name() for s in assets("Weather", u.NiagaraSystem))
    waves = sorted(s.get_name() for s in assets("Sound", u.SoundWave))
    assert (len(sources), sum(sources.values()), len(maps), len(surfaces)) == (175, 155, 23, 56)
    assert len(systems) == 6 and len(waves) == 9
    assert len(resident) == 10 and {"T_Blade", "T_Mural", "T_Menu"} <= set(resident)
    assert {"Motor0", "Shop0", "Ped0", "Cone", "Vend0"} <= set(roots)
    data = dict(meshes=len(sources), nanite_enabled=sum(sources.values()),
                minimum_residency_kib=roots, material_slots=slots, mesh_materials=len(materials),
                materials=len(surfaces), atlases=len(maps), nonstreaming=resident, contact_fog=False,
                niagara=systems, audio=waves, sequence_frames=film.get_playback_end(), fps=rate.numerator)
    (root / "Work" / "imported.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    u.log(f"ASTRA_IMPORTS_OK meshes={len(sources)} resident={len(roots)} slots={slots}")


inspect()
