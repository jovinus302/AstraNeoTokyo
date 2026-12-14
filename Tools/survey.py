"""Project loaded tower caps at the end of Last Train. No asset modifications."""
from pathlib import Path
from math import cos, radians, sin
import json
import sys
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
sys.path.insert(0,str(root/"Tools"))
from sequence import trajectory

actors = u.get_editor_subsystem(u.EditorActorSubsystem)
editor = u.get_editor_subsystem(u.LevelEditorSubsystem)
level = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
if not level or level.get_name()!="RainLine":
    assert editor.load_level("/Game/Maps/RainLine")
district, = [a for a in actors.get_all_level_actors() if isinstance(a,u.RainDistrict)]

def screen(p, t=59.5):
    x,y,z,pitch,yaw,roll,mm = trajectory(t)
    assert abs(roll)<.001
    cp,sp,cy,sy = cos(radians(pitch)),sin(radians(pitch)),cos(radians(yaw)),sin(radians(yaw))
    ahead = (p.x-x)*cy+(p.y-y)*sy
    right = (p.y-y)*cy-(p.x-x)*sy
    depth = ahead*cp+(p.z-z)*sp
    vertical = (p.z-z)*cp-ahead*sp
    if depth < .2:
        return None
    sx = .5+right*mm/(depth*36)
    sy = .5-vertical*mm/(depth*20.25)
    if not (-.25<sx<1.25 and -.25<sy<1.25):
        return None
    return [round(sx*1920),round(sy*1080),round(depth,1)]

rows = []
for batch in district.get_components_by_class(u.InstancedStaticMeshComponent):
    name = batch.get_editor_property("static_mesh").get_name()
    if not name.startswith(("Crown","Mast","Uplink","Spire","LanternDeck","Exchange","Upper")): continue
    for i in range(batch.get_instance_count()):
        f = batch.get_instance_transform(i,True)
        p = u.Vector(f.translation.x*.01,f.translation.y*.01,f.translation.z*.01)
        q = f.scale3d
        row = dict(mesh=name,origin=[round(n,3) for n in [p.x,p.y,p.z]],scale=[round(n,3) for n in [q.x,q.y,q.z]])
        row["pixels"] = screen(p)
        rows.append(row)
out = root/"Work"/"survey.json"
out.write_text(json.dumps(rows,indent=2)+"\n",encoding="utf-8")
u.log(f"ASTRA_SURVEY {len(rows)} caps written to {out}")
