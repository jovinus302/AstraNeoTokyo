"""Enamel medallions, bowed lightboxes and tiered cinema marquees."""
from foundry import *


def outline(w,h,r,detail):
    # A clockwise path when projected into (X,Z), outward normal +Y.
    pts=[]
    for j in range(4):
        dx=(1 if j in (0,3) else -1)*(w*.5-r)
        dz=(1 if j in (2,3) else -1)*(h*.5-r)
        for k in range(detail+1):
            t=(j+k/detail)*pi*.5
            pts.append((dx+r*cos(t),dz-r*sin(t)))
    return pts


def cabinet(m,path,depth,colour):
    p=m.vertices([(x,-depth*.5,z) for x,z in path])
    q=m.vertices([(x,depth*.5,z) for x,z in path])
    m.face(p[::-1],colour,198)
    m.face(q,colour,198)
    for i in range(len(path)):
        m.face([p[i-1],p[i],q[i],q[i-1]],colour,197,smooth=True)


def front(m,path,w,h,offset,mat="Tavern",edge=STEEL,r=.015):
    for s in (-1,1):
        pts=[(s*x,s*offset,z) for x,z in path]
        m.face(m.vertices(pts),WHITE,255,mat,[(.5+x/w,.5-z/h) for x,z in path])
        m.tube(pts,r,edge,207,n=6,loop=True)


def coin():
    m=Foundry("CrestCoin",.29)
    def circle(radius):
        return [(radius*cos(i*TAU/48),-radius*sin(i*TAU/48)) for i in range(48)]
    cabinet(m,circle(.566),.195,'43414a')
    front(m,circle(.55),1.1,1.1,.102,'Badge',ZINC,.022)
    m.hoop((0,0,0),.563,.012,STEEL,217,axis=Y,n=48,detail=6)
    support(m)
    m.save()


def support(m):
    # Installed at yaw -90, +X runs toward the shop from its sign.
    for s in (-1,1):
        m.box((.858,0,s*.166),(.859,.079,.057),IRON,188,.008)
        m.rod((1.169,0,s*.166),(.48,0,s*.24),.017,ZINC,n=8)
    m.box((1.201,0,0),(.126,.174,.596),IRON,201,.008)
    m.tube([(1.184,.064,-.09),(1.056,.085,-.236),(.831,.13,-.309),
            (.569,.101,-.285),(.461,.073,-.205)],.013,BLACK,127,n=8)


def arc():
    m=Foundry("BladeArc",.2)
    w,h=1.142,4.614
    cabinet(m,outline(w+.11,h+.09,.559,9),.278,'4d545a')
    front(m,outline(w,h,.513,9),w,h,.144,'Tavern','b19260',.029)
    m.tube([(x,0,z) for x,z in outline(w+.138,h+.122,.584,9)],.026,BLACK,177,n=6,loop=True)
    for s in (-1,1):
        for z in (-1.79,0,1.79):
            m.box((s*.624,0,z),(.042,.305,.114),STEEL,194,.009)
            m.rod((s*.636,0,z),(s*.654,0,z),.028,IRON,n=6)
    m.save()


def marquee():
    m=Foundry("BladeStep",.25)
    w,h=1.034,4.285
    m.box((0,0,0),(1.191,.295,4.421),'40302e',181,.052)
    for s in (-1,1):
        m.box((0,s*.15,0),(1.09,.045,4.329),ZINC,186,.009)
        m.panel((0,s*.175,0),w,h,"Tavern",WHITE,255,back=s<0)
        for j in range(3):
            m.box((0,0,s*(2.196+.081*j)),(1.243-j*.189,.38,.072),STEEL,205,.01)
            m.box((0,0,s*(2.238+.081*j)),(1.171-j*.189,.352,.037),AMBER,116,mat='Lamp')
        m.box((s*.603,0,0),(.094,.363,4.278),'80543d',179,.021)
        for j in range(18):
            z=-2.008+j*.237
            m.rod((s*.606,-.2,z),(s*.606,.2,z),.037,'ffcc87',92+j%4*7,'Lamp',n=7)
    m.save()


def build():
    coin()
    arc()
    marquee()
