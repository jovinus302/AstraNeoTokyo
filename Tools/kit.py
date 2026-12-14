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

    mesh = Foundry("Kerb",0)
    # Four-metre stone kerb with tactile paving, gutter strip and covers.
    for i in range(5):
        mesh.box((i*.8-1.6,.015,.054),(.797,.204,.167),'888885',99,.014)
        mesh.box((i*.8-1.6,.21,.004),(.796,.178,.018),'484b51',181,.004)
    for i in range(13):
        x = (i-6)*4/13
        mesh.box((x,-.36,.134),(.303,.30,.015),'c49342',101,.003)
        for k in range(4):
            mesh.box((x,-.459+k*.066,.145),(.248,.027,.009),'d09d45',118,.003)
    mesh.box((1.09,.321,.009),(.57,.302,.025),BLACK,147,.009)
    for i in range(18):
        mesh.box((.84+.029*i,.32,.024),(.014,.282,.015),'5b5e61',221)
    for dy in (-.13,.13,0):
        mesh.box((1.09,.32+dy,.028),(.548,.016,.016),'51565b',218)
    mesh.save()

    mesh = Foundry("Manhole",0)
    mesh.rod((0,0,-.05),(0,0,.007),.372,'27292b',194,n=48)
    for radius,width in [(.365,.008),(.321,.011),(.31,.004),(.112,.006),(.091,.004)]:
        mesh.hoop((0,0,.008),radius,width,STEEL,n=48)
    for j in range(28):
        with mesh.local(rot=(0,0,j*TAU/28)):
            for k in range(3):
                mesh.box((0,.145+.064*k,.01),(.016,.043,.011),'55545a',217)
    mesh.save()

    mesh = Foundry("Bollard",.28)
    mesh.profile((0,0,0),[(0,.097),(.018,.1),(.04,.072),(.704,.067),(.748,.057),(.76,.021)],IRON,207,n=20)
    for z in [.55,.62]:
        mesh.rod((0,0,z),(0,0,z+.046),.069,'ffd78d',41,"Lamp",n=20)
    mesh.save()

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
GROUPS = {"street":streets, "signs":signs, "architecture":architecture.build,
          "details":details.build, "walls":walls, "arcade":arcade.build, "corner":corner.build,
          "highrise":highrise.build, "rail":rail.build, "outskirts":outskirts.build,
          "nighttrain":nighttrain.build, "tarmac":tarmac.build, "glide":glide.build,
          "patrons":patrons.build}
if __name__=="__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else GROUPS
    for group in groups:
        random.seed(8237)
        GROUPS[group]()
    if os.getenv("ASTRA_BLEND")=="1":
        bpy.ops.wm.save_as_mainfile(filepath=str(FOLDER.parent / "Astra.blend"))
    print("ASTRA_KIT_COMPLETE",flush=True)
