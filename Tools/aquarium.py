"""Holographic display for the sky plaza over the market.

Encode undeformed height and circumference for the material's vertex motion.
Both the meridians and their translucent membrane must share the same motion.
"""
from foundry import *
from math import hypot
import random

AQUA='60dbff'
MINT='80fff7'
PINK='ff67ac'
LILAC='ba91ff'
PEARL='ffe5cd'


def exhibit():
    rng=random.Random(891)
    m=Foundry("Aurelia",0,False)

    def skin(ids,kind,colour):
        pts=[m.v[k] for k in ids]
        angle=[atan2(y,x)/TAU for x,y,z in pts]
        if max(angle)-min(angle)>.5:
            angle=[u if u>0 else u+1 for u in angle]
        m.face(ids,colour,255,'Aurelia',[(u+2*kind,z/3.25) for u,(x,y,z) in zip(angle,pts)],smooth=True)
        for i,(x,y,z) in enumerate(pts):
            m.rgba[i-len(pts)]=paint(colour,round(min(1,hypot(x,y)/4.55)*255))

    def thread(pts,radii,colour,kind=1):
        # Three-sided filaments. End caps are deliberately open for light.
        n=3
        previous=None
        normal=(V(pts[1])-V(pts[0])).orthogonal().normalized()
        for j,pt in enumerate(pts):
            axis=(V(pts[min(j+1,len(pts)-1)])-V(pts[max(0,j-1)])).normalized()
            normal=(normal-axis*normal.dot(axis)).normalized()
            v=axis.cross(normal)
            ring=m.vertices([V(pt)+(normal*cos(k*TAU/n)+v*sin(k*TAU/n))*radii[j] for k in range(n)])
            if previous:
                for k in range(n):
                    skin([previous[k-1],previous[k],ring[k],ring[k-1]],kind,colour)
            previous=ring

    def mantle(a,v):
        b=(1.-v)*1.69+.006
        r=4.23*sin(b)**.91*(1.-.018*cos(a*12)*sin(b)**3)
        z=2.886*cos(b)+.345+.259*sin(a*12+.281)*sin(b)**12
        return V((r*cos(a),r*sin(a),z))

    n=120
    # Bell, scalloped edge, second rim and radial combs.
    last=None
    for j in range(25):
        v=j/24
        p=m.vertices([mantle(i*TAU/n,v) for i in range(n)])
        if last:
            for i in range(n):
                skin([last[i-1],last[i],p[i],p[i-1]],0,AQUA)
        last=p
    for j in range(3):
        path=[mantle(i*TAU/n,j*.046) for i in range(n+1)]
        thread(path,[.039 if j==0 else .013]*(n+1),[MINT,PINK,LILAC][j])
    for i in range(36):
        a=i*TAU/36
        path=[]
        for j in range(21):
            v=j/21
            b=a+.023*sin(a*6)*cos(v*pi*2)
            path.append(mantle(b,v))
        thread(path,[(.027 if i%3==0 else .012)*(1.-.77*j/20) for j in range(21)],
               MINT if i%3==0 else LILAC)
    # Internal rosette. Oral folds taper into eight helices below it.
    for i in range(8):
        a=i*TAU/8
        path=[]
        for j in range(31):
            b=TAU*j/30
            p=1.09+.891*cos(b)
            path.append((p*cos(a)-.372*sin(b)*sin(a),p*sin(a)+.372*sin(b)*cos(a),1.872+.44*cos(b)))
        thread(path,[.049]*31,PEARL if i%2 else PINK)
        before=None
        for j in range(53):
            u=j/52
            b=a+1.9*u+.117*sin(u*11.2+a)
            r=.599+.365*sin(u*pi)+.319*sin(a+u*7.921)
            z=1.916-(7.914+.857*cos(a))*u
            w=sin((u*.92+.065)*pi)**.7
            c=V((r*cos(b)-.82*u*u,r*sin(b)-.232*sin(u*6.),z))
            section=[]
            for k in range(5):
                h=(k-2)/2
                section.append(c+V((.267*w*h*cos(b+u*12.),.267*w*h*sin(b+u*12.),
                                    .151*sin(j*.86+k*.607)*abs(h))))
            p=m.vertices(section)
            if before:
                for k in range(4):
                    skin([before[k],p[k],p[k+1],before[k+1]],2,LILAC if i%2 else AQUA)
            before=p
    # Irregular trailing rays. The material advects the tips after each pulse.
    for i in range(33):
        a=i*TAU/33
        start=mantle(a,.017)
        length=rng.uniform(5.6,12.4)
        colour=rng.choice([MINT,AQUA,AQUA,PINK,LILAC,'cdcaff'])
        drift=rng.uniform(.141,.684)
        phase=rng.random()*TAU
        path=[]
        size=[]
        for j in range(39):
            u=j/38
            b=a+.113*sin(7.6*u)*u
            reach=1.-.622*u**.789
            wind=u**1.6
            offset=drift*sin(7.321*u+phase)*u
            path.append(start*reach+V((-1.33*wind+offset,.53*sin(u*4.71+a)*u,
                                      -length*u+.022*sin(b))))
            size.append((.022+.014*(i%5==1))*(1.-.76*u))
        thread(path,size,colour)
    # Small lit points travel with the envelope around the rim.
    for j in range(106):
        a=rng.random()*TAU
        p=mantle(a,rng.uniform(.052,.38))
        p*=rng.uniform(.979,1.024)
        r=rng.uniform(.017,.042)
        side=m.vertices([p+r*x for x in (X,-X,Y,-Y,Z,-Z)])
        for i in [0,1]:
            for k in [2,3]:
                for q in [4,5]: skin([side[i],side[k],side[q]],1,PEARL)
    m.save()


def projector():
    # A pair of wall-mounted optical benches. Face into +Y. The rear
    # trusses reach past the glazing of the two differently recessed towers.
    m=Foundry('SkyLens',.19)
    m.box((0,-1.92,0),(8.721,3.947,1.41),'394450',178,.09)
    for z in (-.774,.774):
        m.box((0,-1.431,z),(9.071,3.843,.117),ZINC,199,.026)
        m.box((0,.455,z),(8.91,.139,.081),COOL,89,mat='Lamp')
        for x in (-3.81,3.81):
            m.rod((x,.143,z),(x,-3.23,z*3.42),.116,IRON,186,n=8)
            m.box((x,-2.829,z*1.932),(.297,2.44,1.865),IRON,182,.041)
    m.panel((0,.072,-.031),5.16,1.067,'Lintel')
    for side in (-1,1):
        m.box((side*3.511,.153,0),(1.251,.771,1.24),BLACK,169,.114)
        for i in range(4):
            m.rod((side*3.51,.504+i*.11,0),(side*3.51,.647+i*.11,0),.56-i*.056,
                  STEEL if i%2 else IRON,217,n=24)
        m.rod((side*3.51,.868,0),(side*3.51,.992,0),.313,AQUA,228,'Lamp',n=32)
        m.hoop((side*3.51,.986,0),.351,.023,COOL,178,'Lamp',axis=Y,n=27,detail=6)
        for j in range(6):
            m.box((side*4.199,.168,(j-2.5)*.158),(.288,.429,.079),ZINC,201,.019)
    m.save()


def build():
    exhibit()
    projector()
