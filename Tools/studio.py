"""Blender still-life studio for the large LED faces. Everything is constructed here.
CPU-rendered to Work/Studio. These are in-world product photographs, never a background.
"""
from pathlib import Path
import math
from math import pi, sin, cos, sqrt
import random
import sys
import bpy
from mathutils import Vector as V, Euler, Matrix

BASE = Path(__file__).resolve().parents[1]/"Work"/"Studio"
BASE.mkdir(parents=True,exist_ok=True)
TAU=pi*2
rand=random.Random(927)
M={}
Pose=Matrix.Identity(4)


def mat(name,rgb,metal=0.,rough=.28,coat=.23,glass=0.,glow=0.):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    p.inputs['Coat Weight'].default_value=coat
    p.inputs['Coat Roughness'].default_value=.094
    p.inputs['Transmission Weight'].default_value=glass
    p.inputs['IOR'].default_value=1.46
    if glow:
        p.inputs['Emission Color'].default_value=(*rgb,1)
        p.inputs['Emission Strength'].default_value=glow
    M[name]=m
    return m


def finish(key,rot=None,soft=True,bevel=0):
    ob=bpy.context.object
    ob.data.materials.append(M[key])
    if rot: ob.rotation_euler=Euler(rot)
    bpy.context.view_layer.update()
    ob.matrix_world=Pose@ob.matrix_world
    for f in ob.data.polygons: f.use_smooth=soft
    if bevel:
        mod=ob.modifiers.new('Rolled edge','BEVEL')
        mod.width=bevel
        mod.segments=4
        mod.harden_normals=True
        ob.modifiers.new('Facets','WEIGHTED_NORMAL')
    return ob


def rod(p,r,h,k,b=.0,rot=None,n=88):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h,location=p)
    return finish(k,rot,True,b)


def chunk(p,s,k,b=.04,rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p)
    bpy.context.object.dimensions=s
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(k,rot,False,b)


def hoop(p,r,t,k,rot=None):
    bpy.ops.mesh.primitive_torus_add(major_segments=144,minor_segments=19,major_radius=r,minor_radius=t,location=p)
    return finish(k,rot)


def orb(p,scale,k,rot=None,n=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=n,ring_count=int(n/2)+1,location=p)
    bpy.context.object.scale=scale
    return finish(k,rot)


def profile(rows,k,n=121):
    verts=[(r*cos(TAU*j/n),r*sin(TAU*j/n),z) for z,r in rows for j in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rows)-1) for i in range(n)]
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(len(verts)-n,len(verts))))
    mesh=bpy.data.meshes.new(k)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    mesh.materials.append(M[k])
    for f in mesh.polygons: f.use_smooth=True
    ob=bpy.data.objects.new(k,mesh)
    bpy.context.collection.objects.link(ob)
    ob.matrix_world=Pose
    return ob


def area(p,at,energy,col,size,height):
    lamp=bpy.data.lights.new("Softbox",'AREA')
    lamp.energy=energy
    lamp.color=col
    lamp.shape='RECTANGLE'
    lamp.size=size
    lamp.size_y=height
    obj=bpy.data.objects.new('Softbox',lamp)
    bpy.context.collection.objects.link(obj)
    obj.location=p
    obj.rotation_euler=(V(at)-V(p)).to_track_quat('-Z','Y').to_euler()


def setup(index):
    global Pose
    Pose=Matrix.Identity(4)
    M.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.render.threads_mode='FIXED'
    scene.render.threads=10
    scene.render.resolution_x=1024
    scene.render.resolution_y=1360
    scene.render.resolution_percentage=100
    scene.cycles.samples=24
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=7
    scene.cycles.transmission_bounces=5
    scene.cycles.sample_clamp_indirect=12.
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=str(BASE/f"product-{index}.png")
    scene.world=bpy.data.worlds.new("Dark studio")
    scene.world.color=(.028,.04,.07)
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-.32
    bpy.ops.object.camera_add(location=(1.54,-9.5,2.54))
    camera=bpy.context.object
    camera.rotation_euler=(V((0,0,1.92))-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=66
    scene.camera=camera
    mat('silver',(.5,.63,.72),.94,.17)
    mat('champagne',(.72,.413,.112),.92,.197)
    mat('pearl',(.84,.79,.724),.12,.24)
    mat('mica',(.038,.05,.065),.9,.24)
    mat('coal',(.011,.015,.024),.32,.25)
    mat('silicone',(.022,.028,.031),.04,.58,0.)
    mat('glass',(.98,.99,.991),0.,.025,.0,1.)
    mat('ember',(1.,.081,.033),.27,.15,glow=2.15)
    mat('ice',(.029,.853,1.),.21,.13,glow=3.2)
    mat('milk',(.81,.889,1.),.09,.236,glow=1.32)
    mat('orange',(.62,.067,.017),.38,.286,.79)
    mat('blue',(.002,.136,.225),.52,.207,.92)
    mat('lilac',(.37,.18,.56),.41,.153,.64)
    mat('ruby',(.679,.009,.027),.33,.23,.83)
    mat('pink',(.911,.036,.219),.064,.174,.51)
    mat('golden',(1.,.357,.025),0.,.048,.05,.65)
    mat('cyan',(.093,.701,.72),0.,.056,.02,.73)
    mat('rose',(.912,.126,.328),0.,.043,0.,.83)
    mat('satin',(.058,.069,.133),.53,.219,.43)
    chunk((0,0,-.33),(30,30,.18),'satin')
    chunk((0,4,3),(30,.32,20),'coal')
    colors=[((.023,.76,1.),(1.,.015,.25)),((1.,.19,.04),(.23,.38,1.)),
            ((1.,.03,.332),(.07,.44,1.)),((1.,.482,.184),(.058,.24,.9)),
            ((.15,.95,.86),(.763,.18,.91)),((.62,.48,1.),(.11,.75,1.))][index]
    left,right=colors
    area((-3.4,-.4,4.1),(0,0,1.71),427,left,1.05,5)
    area((3.7,1,3.89),(0,0,1.72),678,right,.76,4.6)
    area((-.94,-4.13,6.61),(0,0,1.67),401,(.89,.927,1.),4.11,1.38)
    area((-4.4,-4.61,1.17),(0,0,1.69),179,(.89,.934,1.),.382,3.87)
    area((1.26,-4.08,1.5),(0,0,2.03),159,(.811,.829,1.),.147,4.33)
    area((.36,2.94,1.79),(.12,4.01,1.78),1308,right,2.77,3)
    area((-1.49,2.628,1.59),(-.82,4,2.79),722,left,1.9,1.9)
    return scene


def tonic():
    global Pose
    Pose=Matrix.Translation((.06,0,1.74)) @ Euler((.11,.292,-.32)).to_matrix().to_4x4()
    profile([(-1.53,.628),(-1.5,.696),(-1.43,.719),(-1.331,.738),(-1.16,.757),
             (.569,.757),(.701,.746),(.80,.67),(.97,.411),(1.061,.354),(1.21,.348),(1.32,.367)],'blue')
    for z in [-1.517,-1.36,.67,1.07]:
        hoop((0,0,z),.715 if z<0 else (.752 if z<.9 else .35),.019,'silver')
    rod((0,0,1.338),.398,.21,'mica',.026)
    for j in range(54):
        a=j*TAU/54
        chunk((.396*cos(a),.396*sin(a),1.34),(.018,.012,.155),'silver',.003,(0,0,a))
    rod((0,0,1.433),.411,.066,'silver',.024)
    for j in range(19):
        z=-1.24+j*.041
        hoop((0,0,z),.757,.005,'ice' if j in [0,3,18] else 'silver')
    for j in range(12):
        a=j*TAU/12
        px=.185*cos(a)
        chunk((px,-sqrt(.757**2-px**2),.041+.185*sin(a)),(.076,.019,.21),'milk',.018,(0,pi*.631-a,0))
    hoop((0,-.728,.041),.299,.024,'silver',(pi/2,0,0))
    for i in range(218):
        a=rand.uniform(-pi,.17)
        h=rand.uniform(-1.31,.586)
        r=.011+rand.random()**3*.052
        orb((.749*cos(a),.749*sin(a),h),(r,r,r*rand.uniform(.97,1.66)),'glass',n=12)
    for i in range(28):
        p=(rand.uniform(-2.4,2.4),rand.uniform(-1.,1.8),rand.uniform(-1.74,1.93))
        if abs(p[0])<.97: continue
        k=rand.uniform(.069,.3)
        chunk(p,(k,k,k),'glass',k*.19,(rand.random(),rand.random(),rand.random()))


def chronograph():
    global Pose
    Pose=Matrix.Translation((.09,0,1.87)) @ Euler((1.296,-.21,-.36)).to_matrix().to_4x4()
    for s in [-1,1]:
        for k in range(7):
            y=s*(1.11+.274*k)
            chunk((0,y,-.107-k*.07),(1.31,.267,.295),'mica',.057)
            for x in [-.521,.521]:
                chunk((x,y,-.093-k*.07),(.242,.252,.32),'silver',.04)
            chunk((0,y,-.041-k*.07),(.538,.273,.225),'champagne',.034)
    rod((0,0,0),1.423,.427,'mica',.073)
    hoop((0,0,.181),1.307,.148,'silver')
    hoop((0,0,.291),1.264,.061,'champagne')
    rod((0,0,.211),1.243,.118,'coal',.011)
    for j in range(120):
        a=TAU*j/120
        major=j%10==0
        r=1.082 if major else 1.144
        chunk((r*cos(a),r*sin(a),.308),(.221 if major else .091,.068 if major else .014,.031),
              'milk' if major else 'champagne',.004,(0,0,a))
    for r in [.944,.918,.803,.776,.643,.132]:
        hoop((0,0,.298),r,.009,'champagne')
    for j in range(3):
        a=(j+1)*pi/2.
        x,y=.557*cos(a),.557*sin(a)
        rod((x,y,.325),.288,.034,'mica',.008)
        hoop((x,y,.33),.273,.017,'silver')
        for k in range(16):
            v=k*TAU/16
            chunk((x+.235*cos(v),y+.235*sin(v),.362),(.031,.012,.023),'pearl',.003,(0,0,v))
        chunk((x,y,.377),(.411,.032,.022),'ember',.004,(0,0,a*.85))
    for a,length,key,w in [(2.494,.731,'silver',.078),(.502,.97,'milk',.064),(-.783,1.1,'ember',.026)]:
        chunk((length*.4*cos(a),length*.4*sin(a),.442),(length*1.18,w,.018),key,.006,(0,0,a))
    rod((0,0,.46),.089,.105,'champagne',.018)
    for j in range(33):
        rod((1.394+j*.0067,0,.021),.161+.014*(j%2),.009,'silver',.002,(0,pi/2,0))
    for s in [-1,1]:
        rod((1.356,s*.593,.018),.13,.25,'champagne',.027,(0,pi/2,0))


def fragrance():
    global Pose
    Pose=Matrix.Translation((-.03,0,.02)) @ Euler((.011,0,-.283)).to_matrix().to_4x4()
    chunk((0,0,1.294),(2.04,.954,2.329),'rose',.243)
    chunk((0,0,1.148),(1.82,.746,1.914),'pink',.169)
    chunk((0,-.477,1.379),(.827,.046,.871),'champagne',.054)
    chunk((0,-.512,1.379),(.749,.041,.801),'coal',.025)
    for j in range(9):
        a=TAU*j/9
        chunk((.152*cos(a),-.544,1.382+.152*sin(a)),(.091,.052,.213),'champagne',.021,(0,.69-a,0))
    rod((0,0,2.504),.373,.474,'champagne',.034)
    rod((0,0,2.769),.437,.229,'mica',.037)
    orb((0,0,3.134),(.621,.423,.483),'glass',n=64)
    for j in range(11):
        hoop((0,0,.35+j*.029),.71+j*.017,.009,'champagne')
    for k in range(29):
        a=TAU*k/29
        r=rand.uniform(1.,2.2)
        p=(r*cos(a),r*sin(a),rand.uniform(.047,.804))
        orb(p,(.127,.319,.021),rand.choice(['ruby','pink','pearl']),(rand.random(),rand.random(),a),n=24)


def mechanism():
    global Pose
    Pose=Matrix.Translation((0,0,1.84)) @ Euler((1.09,-.51,.56)).to_matrix().to_4x4()
    rod((0,0,-.22),1.318,1.72,'coal',.11)
    for j in range(25):
        r=1.323+sin(j*.763)*.019
        hoop((0,0,-.916+j*.058),r,.039,'mica' if j%5 else 'silver')
    for j in range(60):
        a=TAU*j/60
        chunk((1.329*cos(a),1.329*sin(a),-.551),(.092,.088,.582),'silicone',.011,(0,0,a))
    for j,r in enumerate([1.359,1.243,1.153,1.006,.902,.873,.779,.581,.499,.394]):
        hoop((0,0,.643+j*.049),r,.059 if j<4 else .038,'ember' if j in [1,6] else 'silver' if j%3 else 'mica')
        rod((0,0,.621+j*.049),r,.064,'coal',.017)
    for j in range(42):
        a=TAU*j/42
        chunk((1.23*cos(a),1.23*sin(a),.783),(.103 if j%3==0 else .058,.019,.014),'pearl',.004,(0,0,a))
    orb((0,0,1.08),(.394,.394,.207),'cyan',n=64)
    hoop((0,0,1.111),.322,.011,'ice')


def audio():
    global Pose
    Pose=Matrix.Translation((0,0,1.704)) @ Euler((.147,-.46,-.894)).to_matrix().to_4x4()
    for s in [-1,1]:
        for i,(x,r,t,key) in enumerate([(.86,.716,.445,'silicone'),(1.144,.697,.178,'silver'),(1.31,.673,.226,'coal'),
                                       (1.413,.598,.125,'blue'),(1.469,.577,.056,'mica')]):
            rod((s*x,0,-.57),r,t,key,.052 if i<3 else .022,(0,pi/2,0))
        hoop((s*1.471,0,-.57),.578,.019,'ice',(0,pi/2,0))
        hoop((s*.71,0,-.57),.528,.195,'silicone',(0,pi/2,0))
        for j in range(5):
            a=j*TAU/5
            chunk((s*1.521,.154*cos(a),-.57+.154*sin(a)),(.031,.071,.222),'silver',.014,(a+.83,0,0))
        chunk((s*1.354,.046,.331),(.174,.414,.846),'mica',.067)
        chunk((s*1.361,.045,.802),(.157,.336,.722),'silver',.054)
    for j in range(57):
        a=pi*j/56
        chunk((1.343*cos(a),0,.841+.994*sin(a)),(.201,.442,.184),'coal',.041,(0,-a,0))
        chunk((1.441*cos(a),0,.841+1.064*sin(a)),(.064,.401,.162),'blue',.024,(0,-a,0))


def halo():
    global Pose
    Pose=Matrix.Translation((0,0,1.86)) @ Euler((1.01,-.473,.39)).to_matrix().to_4x4()
    for i in range(4):
        angle=pi*i/4
        hoop((0,0,0),1.288+.146*i,.082 if i==1 else .056,
             ['champagne','silver','mica','ice'][i],(i*.6,angle,0))
    for j in range(70):
        a=j*TAU/70
        orb((1.288*cos(a),1.288*sin(a),0),(.136,.143,.109),'glass',(0,0,a),n=20)
    orb((0,0,0),(.973,.973,.973),'cyan',n=68)
    orb((0,0,0),(.625,.625,.625),'rose',n=52)
    orb((0,0,0),(.21,.21,.21),'milk',n=36)


if __name__=='__main__':
    entries=[tonic,chronograph,fragrance,mechanism,audio,halo]
    targets=list(map(int,sys.argv[sys.argv.index("--")+1:])) if "--" in sys.argv else range(len(entries))
    for i in targets:
        setup(i)
        entries[i]()
        bpy.ops.render.render(write_still=True)
        print("ASTRA_STUDIO",i,flush=True)
