"""Batch Blender kit generator. Pass groups after -- for a partial build."""
from pathlib import Path
import sys
import os
import random

sys.path.insert(0,str(Path(__file__).resolve().parent))
from foundry import *


def streets():
    for name,colour,alpha in [('Asphalt',BLACK,0),('Paving',IRON,255),('Stripe','ddd9ca',0),('Ochre','feac49',0)]:
        mesh = Foundry(name, .64 if name in ('Asphalt','Paving') else 0)
        if name in ('Asphalt','Paving'):
            mesh.box((0,0,-.21),(8,8,.42),colour,alpha,mat="Road")
        else:
            mesh.quad((0,0,0),X,Y,colour,alpha,mat="Road")
        mesh.save()

    import paving
    paving.kerb(False)
    paving.kerb(True)
    paving.cover()
    paving.bollard()

    mesh = Foundry("Skydome",0,False)
    mesh.bulb((0,0,0),1000,WHITE,255,"Sky",96,48)
    mesh.save()


def signs():
    for name,w,h,depth in [('Blade',1.13,4.65,.27),('Lintel',4.78,.97,.235),('Crest',1.01,1.01,.173)]:
        mesh = Foundry(name,.24)
        mesh.box((0,0,0),(w+.075,depth,h+.075),BLACK,192,.034)
        for s in (-1,1):
            mesh.box((0,s*depth*.49,0),(w+.037,.034,h+.037),STEEL,204,.009)
            mesh.panel((0,s*(depth*.5+.024),0),w,h,name,WHITE,255,back=s<0)
            for k in [-1,1]:
                for j in [-1,1]:
                    mesh.rod((k*(w*.5-.028),s*depth*.5,j*(h*.5-.027)),
                             (k*(w*.5-.028),s*(depth*.5+.029),j*(h*.5-.027)),.012,IRON,n=6)
        if name=='Crest': plates.support(mesh)
        mesh.save()
    mesh = Foundry("Arm",0)
    for z in [-1.72,1.72]:
        mesh.box((0,0,z),(.123,.91,.108),IRON,182,.008)
        mesh.box((0,-.39,z-.17),(.21,.05,.55),STEEL,194,.017)
        mesh.rod((0,-.37,z-.35),(0,.31,z-.044),.037,IRON,n=8)
    mesh.tube([(.04,-.47,1.52),(.09,-.19,1.36),(.11,.026,1.38),(.11,.26,1.53)],.015)
    mesh.save()


def walls():
    mesh = Foundry("RoomsPanel",.37)
    mesh.box((0,-.186,0),(10.,.324,10.),IRON,171)
    mesh.panel((0,0,0),9.95,9.94,"Rooms",BLUE,255,(7.,4.))
    for k in [-1,1]:
        mesh.box((4.91*k,.056,0),(.18,.173,10.),STEEL,196)
        mesh.box((0,.092,4.91*k),(9.94,.271,.18),IRON,177)
    mesh.save()

import architecture
import details
import arcade
import corner
import highrise
import rail
import outskirts
import nighttrain
import tarmac
import glide
import patrons
import kitchen
import plates
import aquarium
import decks
GROUPS = {"street":streets, "signs":signs, "architecture":architecture.build,
          "details":details.build, "walls":walls, "arcade":arcade.build, "corner":corner.build,
          "highrise":highrise.build, "rail":rail.build, "outskirts":outskirts.build,
          "nighttrain":nighttrain.build, "tarmac":tarmac.build, "glide":glide.build,
          "patrons":patrons.build, "kitchen":kitchen.build, "plates":plates.build,
          "aquarium":aquarium.build, "decks":decks.build}


def save_library(families):
    """Arrange local meshes only after their original coordinates have been exported."""
    scene=bpy.context.scene
    bpy.context.view_layer.update()
    cols=14
    rows=sum(ceil(len(group)/cols) for _,group in families)
    row=0
    span=3.5
    for index,(title,group) in enumerate(families):
        collection=bpy.data.collections.new(f"{index+1:02d}  {title}")
        scene.collection.children.link(collection)
        for k,obj in enumerate(sorted(group,key=lambda item:item.name)):
            for parent in list(obj.users_collection):
                parent.objects.unlink(obj)
            collection.objects.link(obj)
            # Display spacing only. Alt-G and Alt-S return any selected part
            # to the district's authored origin and actual metre scale.
            lo=V(tuple(min(p[i] for p in obj.bound_box) for i in range(3)))
            hi=V(tuple(max(p[i] for p in obj.bound_box) for i in range(3)))
            scale=2.68/max(.001,(hi-lo).length)
            obj["generator"]=title
            obj["authored_size_m"]=tuple(hi-lo)
            obj["preview_scale"]=scale
            obj.scale=(scale,)*3
            centre=V(((cols-1)*.5-k%cols,row+k//cols-(rows-1)*.5,0))*span
            obj.location=centre-(lo+hi)*(.5*scale)
        row+=ceil(len(group)/cols)
    note=bpy.data.texts.new("Rain Line  |  Mesh library")
    note.write("One collection per generator. Positions and uniform scales are for inspection.\n"
               "Clear Location and Scale on selected objects to view at full size on their original pivots.\n"
               "Finish contains the vertex tints and parameter masks used by the Unreal materials.\n"
               "The Unreal project supplies the surface graphs, textures, arrangement and animation.\n")
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D': continue
            space=area.spaces.active
            space.shading.color_type='VERTEX'
            space.overlay.show_floor=False
            space.overlay.show_axis_x=False
            space.overlay.show_axis_y=False
            region=space.region_3d
            region.view_perspective='ORTHO'
            region.view_location=(0,0,0)
            region.view_rotation=Euler((.764,0,pi)).to_quaternion()
            region.view_distance=max(cols,rows)*span*1.24
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(FOLDER.parent / "Astra.blend"))


if __name__=="__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else GROUPS
    library = os.getenv("ASTRA_BLEND")=="1"
    families=[]
    for group in groups:
        if library: existing=set(bpy.data.objects.keys())
        random.seed(8237)
        GROUPS[group]()
        if library: families.append((group,[o for o in bpy.data.objects if o.name not in existing]))
    if library:
        save_library(families)
    print("ASTRA_KIT_COMPLETE",flush=True)
