"""Outer blocks, night road works and high-level links."""
from foundry import *


def causeway():
    # A glazed gallery in a triangulated frame. The cross-braces sit outside the wind baffles.
    m=Foundry("AeroLink",.217)
    m.box((0,0,.263),(20.02,4.24,.626),'38435a',148,.069)
    m.box((0,0,2.429),(20.01,3.665,3.821),BLACK,189)
    m.box((0,0,4.442),(19.99,4.193,.374),ZINC,186,.031)
    for k in (-1,1):
        m.panel((0,1.849*k,2.397),19.956,3.69,"Rooms",'9acbdf',218,(9,1),back=k<0)
        for z in [.586,3.943]:
            m.box((0,2.068*k,z),(20.02,.221,.371),STEEL,184,.017)
            m.box((0,2.192*k,z-.103),(20.029,.033,.059),AMBER if z>1 else BLUE,105,0,'Lamp')
        for i in range(9):
            x=-10.+2.5*i
            m.box((x,k*1.913,2.476),(.116,.209,3.88),IRON,211,.009)
            if i<8:
                z1,z2 = (.669,3.839) if i%2 else (3.839,.669)
                m.rod((x,k*2.03,z1),(x+2.5,k*2.03,z2),.156,'6d828f',188,n=7)
            if i%2:
                m.box((x,k*1.02,-.106),(1.634,.347,.173),IRON,144)
                m.box((x,k*1.02,-.194),(1.59,.244,.036),COOL,116,0,"Lamp")
        for i in [-1,1]:
            m.bulb((i*8.921,1.996*k,4.769),.179,RED,175,"Beacon")
    for i in range(19):
        x=1.051*(i-9)
        m.box((x,.281,4.654),(.096,3.485,.134),IRON,178)
    for s in (-1,1):
        m.box((0,1.965*s,4.635),(20.,.197,.184),IRON,149)
        m.box((0,1.741*s,-.136),(20.,.411,.296),IRON,171)
    m.save()


def works():
    m=Foundry("Overrun",0,False)
    m.quad((0,0,-.08),X*4080,Y*4080,IRON,255,"Outskirts")
    m.save()
    m=Foundry("Embankment",.185)
    m.box((0,0,4.904),(31.545,44.412,9.831),'424657',126)
    m.box((0,0,10.48),(30.446,43.26,1.256),'4f5961',151)
    for k in range(4):
        w,d = (30.91,22.291) if k%2==0 else (43.783,15.917)
        with m.local(rot=(0,0,k*pi/2)):
            m.panel((0,d,4.986),w,8.823,"CityFar",AMBER,127,(round(w/2.3),3))
            m.box((0,d,3.441),(w+.391,.672,.415),IRON,177)
            m.box((0,d+.431,3.393),(w*.844,.168,.162),AMBER if k%2 else BLUE,111,0,"Lamp")
            m.box((0,d,9.612),(w,.392,.533),IRON,169)
            m.box((0,d-.514,10.97),(w-.977,.27,.811),STEEL,183)
    m.save()
    m=Foundry("WorksFence",.117)
    m.box((0,0,.216),(3.896,.592,.431),'6f7375',86,.072)
    m.box((0,0,.661),(3.912,.353,.744),'898881',94,.05)
    m.box((0,0,1.074),(3.894,.419,.171),AMBER,146,.023)
    for i in range(9):
        x=-1.726+i*.431
        with m.local((x,0,.731),(0,.464,0)):
            m.box((0,0,0),(.185,.372,.584),'433b3a',133)
    for i in (-1,1):
        x=i*1.04
        m.rod((x,0,1.13),(x,0,1.373),.062,STEEL,172)
        m.rod((x,0,1.369),(x,0,1.451),.141,BLACK,173)
        m.profile((x,0,1.451),[(0,.105),(.152,.093),(.17,.071)],'ff952b',172,"Beacon")
        m.box((x,.219,.199),(.466,.161,.173),BONE,186)
    m.save()

    m=Foundry("TrafficArch",.095)
    for s in [-1,1]:
        for y in [-.434,.434]:
            m.rod((s*5.87,y,0),(s*5.87,y,6.392),.101,STEEL,185)
            m.rod((-5.87,y,6.36),(5.87,y,6.36),.092,IRON,184)
            m.rod((-5.87,y,5.551),(5.87,y,5.551),.092,IRON,184)
            m.box((s*5.87,y,.612),(.336,.356,1.223),IRON,168,.034)
        for i in range(10):
            a = .423 if i%2 else -.423
            m.rod((s*5.87,a,.873+i*.544),(s*5.87,-a,1.417+i*.544),.046,STEEL,n=6)
        for i in range(16):
            z1,z2 = (5.551,6.36) if i%2 else (6.36,5.551)
            m.rod((-5.87+i*.73375,s*.434,z1),(-5.87+(i+1)*.73375,s*.434,z2),.042,IRON,n=6)
    m.box((0,.543,5.782),(8.73,.473,2.163),BLACK,119,.047)
    m.panel((.973,.795,5.791),6.574,1.734,"Lintel")
    m.panel((-3.315,.796,5.791),1.83,1.827,"Crest")
    for i in range(4):
        x=(i-1.5)*2.649
        m.rod((x,.07,5.369),(x,1.239,5.38),.047,IRON,n=7)
        m.box((x,1.157,5.477),(.723,.281,.113),IRON,164,.027)
        m.box((x,1.155,5.404),(.661,.233,.066),AMBER,136,0,"Lamp")
    m.save()


def silhouettes():
    m=Foundry("Distant4",0)
    for i in range(16):
        with m.local(rot=(0,0,(i+.5)*TAU/16)):
            m.quad((0,9.775,83.3),X*3.89,-Z*166.6,BLUE,255,"CityFar",(2,47),(i*2,0))
            m.box((1.894,9.773,83.31),(.123,.181,166.637),IRON,178)
            if i%4==3:
                m.box((1.806,9.89,117.6),(.145,.173,90.088),BLUE,62,0,"Lamp")
    m.profile((0,0,166.),[(0,10.),(.48,10.126),(1.45,9.98),(1.51,6.034),(9.19,6.034),(13.12,4.057)],IRON,174,n=24)
    for z in [166.61,167.33]:
        m.hoop((0,0,z),10.034,.08,BLUE,93,'Lamp',n=24,detail=5)
    m.rod((-.41,1.23,179.),(-.41,1.23,193.793),.264,IRON,n=6)
    m.box((-.41,1.23,194.036),(.552,.548,.712),RED,151,0,"Beacon")
    m.save()

    m=Foundry("Distant5",0)
    for k in range(4):
        with m.local(rot=(0,0,k*pi/2)):
            m.quad((0,9.852,79.02),X*19.704,-Z*158.04,AMBER,255,"CityFar",(11,46),(k*13,0))
    for i in range(10):
        x=(i-4.5)*1.978
        h=1.067+i*2.357
        m.box((x,0,157.819+h*.5),(2.,19.738,h),'394a5b',141)
        m.box((x,0,157.852+h),(2.01,19.893,.21),IRON,194)
        if i%3==0:
            m.box((x,0,158.063+h),(.181,19.914,.217),AMBER,117,0,"Lamp")
        for n in (-1,1):
            if i in (2,6,9):
                m.box((x,n*9.896,76.329+h*.5),(.238,.277,153.276+h),STEEL,188)
    for y in [-8.68,8.68]:
        m.box((8.683,y,180.331),(.41,.424,4.989),IRON,177)
        m.box((8.683,y,183.173),(.614,.608,.696),RED,204,0,"Beacon")
    m.save()


def build():
    causeway()
    works()
    silhouettes()
