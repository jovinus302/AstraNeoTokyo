"""Read-only collision check for the advertised route and the two-ring street grid."""
from pathlib import Path
import json
import math
import unreal as u

ROOT = Path(u.Paths.project_dir()).resolve()
LEVEL = "/Game/Maps/RainLine"
# Metres. +X points up the market towards the railway, +Y to the player's right.
LOOP = [(-24, -1.7), (-24, -5.75), (0, -5.75), (0, -32), (34, -32),
        (34, -5.75), (30.64, -5.75), (30.64, 5.75), (-24, 5.75), (-24, -1.7)]
BARRIERS = {
    "guard": ((-22, -1.7), (-22, -5.75)),
    "building": ((-11, -5.75), (-11, -12)),
    "rail_pier": ((34, -8), (42, -8)),
    "district_edge": ((200, 0), (206, 0)),
}


def grid():
    # The train runs down X=40. The passable line follows the pavement-side gap.
    for y in range(-160, 161, 32):
        yield (-201, y), (201, y)
    for x in range(-200, 201, 40):
        line = 34 if x == 40 else x
        yield (line, -186), (line, 186)


def inspect():
    editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
    if editor.get_editor_world().get_path_name().partition(".")[0] != LEVEL:
        assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(LEVEL)
    world = editor.get_editor_world()
    actors = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
    city, = [a for a in actors if isinstance(a, u.RainDistrict)]
    origin, = [a for a in actors if isinstance(a, u.PlayerStart)]
    assert city.get_editor_property("district_rings") == 2, "This route needs two rings"
    start = origin.get_actor_location()
    assert math.dist((start.x / 100, start.y / 100), LOOP[0]) < .001
    walker = u.get_default_object(u.RainWalker)
    capsule = walker.get_editor_property("capsule_component")
    height = capsule.get_unscaled_capsule_half_height()
    radius = capsule.get_unscaled_capsule_radius()
    profile = capsule.get_collision_profile_name()
    step = walker.get_editor_property("character_movement").get_editor_property("max_step_height")
    assert str(profile) == "Pawn" and 0 < radius < height
    params = (profile, False, [origin], u.DrawDebugTrace.NONE, True)

    def pos(p, z):
        return u.Vector(p[0] * 100., p[1] * 100., z)

    def sweep(a, b, r):
        # Keep the capsule 2 cm above the highest kerb. Ground samples separately
        # test support, step height and surface normal, including the road edges.
        z = height + 15.
        return u.SystemLibrary.capsule_trace_single_by_profile(world, pos(a, z), pos(b, z), r, height, *params)

    def segment(a, b):
        distance = math.dist(a, b)
        assert sweep(a, b, radius) is None, ("Blocked", a, b)
        wider = sweep(a, b, radius + 20.) is None
        n = math.ceil(distance / .25)
        heights = []
        for i in range(n + 1):
            p = tuple(v + (w - v) * i / n for v, w in zip(a, b))
            result = u.SystemLibrary.line_trace_single_by_profile(world, pos(p, 120.), pos(p, -20.), *params)
            assert result is not None, ("No ground", p)
            # FHitResult tuple starts with blocking, initial overlap, time, distance,
            # location, impact point, normal and impact normal.
            hit = result.to_tuple()
            ground = round(hit[5].z, 2)
            assert hit[0] and not hit[1] and hit[7].z > .99 and -.01 <= ground <= 13.01, (p, ground)
            heights.append(ground)
        largest = max(abs(y - x) for x, y in zip(heights, heights[1:]))
        assert largest <= step, (a, b, largest)
        return dict(start_m=a, end_m=b, length_m=round(distance, 2), samples=len(heights),
                    min_cm=min(heights), max_cm=max(heights), max_step_cm=largest, wider_clear=wider)

    controls = {}
    for name, (a, b) in BARRIERS.items():
        result = sweep(a, b, radius)
        assert result is not None, ("Missed control", name)
        hit = result.to_tuple()
        assert hit[0] and not hit[1] and 0 < hit[3] < 100 * math.dist(a, b), (name, hit)
        controls[name] = dict(start_m=a, end_m=b, stopped_after_m=round(hit[3] / 100., 3))

    def measure(edges):
        rows = [segment(a, b) for a, b in edges]
        return dict(length_m=round(sum(r["length_m"] for r in rows), 2),
                    floor_samples=sum(r["samples"] for r in rows),
                    wider_clear=sum(r["wider_clear"] for r in rows), segments=rows)

    report = dict(map=LEVEL, seed=city.get_editor_property("city_seed"),
                  boxes=len(city.get_components_by_class(u.BoxComponent)), profile=str(profile),
                  radius_cm=radius, half_height_cm=height, max_step_cm=step, wider_radius_cm=radius + 20.,
                  blocked_controls=controls, market=measure(zip(LOOP, LOOP[1:])), district=measure(grid()),
                  scope="Static collision sweeps above the kerbs and ground samples at most 25 cm apart. "
                        "Does not simulate locomotion, traffic or uncollidable props.")
    (ROOT / "Work" / "walk.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    u.log(f"ASTRA_WALK_OK loop={report['market']['length_m']} grid={report['district']['length_m']}")


inspect()
