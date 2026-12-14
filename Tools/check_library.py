"""Read back the optional .blend library with Blender in background mode."""
from itertools import combinations
from pathlib import Path
import bpy
from mathutils import Vector

scene=bpy.context.scene
work=Path(bpy.data.filepath).parent
expected={p.stem for p in (work/"Kit").glob("*.astra")}
objects=list(scene.objects)
names={o.name for o in objects}
assert names==expected, sorted(expected^names)
families=set()
centres=[]
for obj in objects:
    assert obj.type=="MESH" and len(obj.users_collection)==1, obj.name
    families.add(obj["generator"])
    assert obj["generator"] in obj.users_collection[0].name
    assert "Finish" in obj.data.color_attributes and "RainUV" in obj.data.uv_layers
    assert abs(obj.scale.x-obj["preview_scale"])<.0001
    span=Vector(obj["authored_size_m"])
    assert span.length>0 and abs(obj.dimensions.length-2.68)<.001, obj.name
    points=[obj.matrix_world@Vector(corner) for corner in obj.bound_box]
    centres.append(sum(points,Vector())/8.)
minimum=min((a-b).length for a,b in combinations(centres,2))
assert minimum>3.499, minimum
print(f"ASTRA_LIBRARY_OK {len(objects)} objects, {len(families)} families, minimum pitch {minimum:.3f} m",flush=True)
