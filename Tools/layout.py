"""Bake a fresh seeded city into the presentation level without accumulating old actors."""
import os


def build(u, editor, actors):
    path = "/Game/Maps/RainLine"
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    if not world or world.get_path_name().split(".")[0] != path:
        assert editor.load_level(path), path
    for actor in actors.get_all_level_actors():
        if any(str(tag) == "AstraBake" for tag in actor.tags):
            assert actors.destroy_actor(actor)
    def spawn(cls,label,pos=(0.,0.,0.),rot=(0.,0.,0.)):
        a = actors.spawn_actor_from_class(cls,u.Vector(*pos),u.Rotator(*rot))
        assert a, label
        a.tags = [u.Name("AstraBake")]
        a.set_actor_label(label)
        return a
    seed = int(os.getenv("ASTRA_SEED","620431"))
    rings = int(os.getenv("ASTRA_RINGS","0"))
    u.log(f"Astra build seed {seed} radius {rings}")
    district = spawn(u.RainDistrict,"Rain Line | Bazaar")
    count = district.bake(seed,rings)
    assert count > 0, "Invalid asset references, existing bake or ring count"
    spawn(u.RainLight,"Rain Line | 02.00")
    spawn(u.PlayerStart,"Rain Line | Street",(-2400.,-170.,99.),(0.,0.,2.))
    if hasattr(editor,"get_active_viewport_config_key"):
        editor.set_level_viewport_camera_info(u.Vector(-2400.,-170.,142.),u.Rotator(0.,4.,2.),editor.get_active_viewport_config_key())
    assert sum(1 for actor in actors.get_all_level_actors() if isinstance(actor,u.RainDistrict)) == 1
    assert editor.save_current_level()
    u.log(f"Astra world saved {count} placements")
