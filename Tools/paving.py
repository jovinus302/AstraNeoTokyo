"""The narrow strip between the shop and the carriageway. Metres, road on +Y."""
from foundry import *
import random

STONE = 'Granite'
PAD = 'c3963d'
STAIR = 'ddb862'


def tactile(m, x, y, variation, studs, turn=False):
    # Interlocking yellow paving, one row of domes at a change of direction.
    with m.local((x,y,.134),rot=(0,0,pi/2 if turn else 0)):
        m.box((0,0,0),(.3023,.3023,.015),variation.choice([PAD,'b98e3e','ce9946',PAD]),128,.003,STONE)
        if studs:
            for i in range(-2,3):
                for j in range(-2,3):
                    m.profile((i*.059,j*.059,.007),[(0,.014),(.007,.011),(.008,.009)],STAIR,137,STONE,9)
        else:
            for j in range(4):
                m.box((0,-.099+j*.066,.011),(.248,.027,.01),STAIR,133,.004,STONE)


def kerb(crossing):
    m = Foundry("KerbEnd" if crossing else "Kerb",0)
    src = random.Random(6322)
    for i in range(5):
        x=i*.8-1.6
        colour=src.choice(['85807a','787778','8e8b88','827f7c','898989'])
        depth=(.009,.014,.006,.012,.017)[i]
        m.box((x,.015,.052),(.793,.204,.169),colour,91,depth,'Kerbstone')
        m.box((x,.216,.004),(.792,.184,.018),'4b4c51',98,.005,'Kerbstone')
        m.box((x,.124,.031),(.798,.014,.041),'383936',92,.003,'Kerbstone')
        m.box((x-.396,.01,.048),(.016,.202,.167),'323535',114,.004,'Kerbstone')
        if i in (0,2):
            # Narrow drain cut, rusted mouth and pins at the bottom of the kerb.
            for a in (-.049,0,.049):
                m.box((x-.106+a,.118,.069),(.039,.009,.021),'2c3033',81,.004,'Kerbstone')
                m.box((x-.106+a,.122,.069),(.032,.003,.015),'151a1d',97,.001,'Kerbstone')
            for a in (-.088,.088):
                m.rod((x-.106+a,.115,.07),(x-.106+a,.123,.07),.006,'756354',193,STONE,n=7)
        if i in (1,4):
            # Old orange alignment paint around two joints.
            m.box((x+.311,.079,.135),(.027,.057,.005),'cd7751',134,.001,STONE)
    for i in range(13):
        x=(i-6)*4/13
        tactile(m,x,-1.26,src,crossing and abs(i-6)<=1)
    if crossing:
        for j in (1,2):
            tactile(m,0,-1.26+4*j/13,src,False,True)
        for i in (-2,-1,0,1,2):
            tactile(m,4*i/13,-1.26+12/13,src,True)
    # Wet flanged grating, cast surround, dark reveal, centre brace and four bolts.
    m.box((1.09,.317,.008),(.614,.356,.017),'232528',193,.006,STONE)
    m.box((1.09,.322,.014),(.569,.308,.007),'070b0f',87,.003,STONE)
    for i in range(18):
        m.box((.84+.029*i,.32,.022),(.013,.294,.012),'696864',208,.003,STONE)
    for dy in (-.149,.149,0):
        m.box((1.09,.32+dy,.024),(.557,.016,.012),'5c5953',219,.003,STONE)
    for end in (-1,1):
        m.box((1.09+.28*end,.32,.021),(.047,.335,.02),'646567',211,.005,STONE)
        for dyd in (-.101,.101):
            m.rod((1.09+.28*end,.32+dyd,.029),(1.09+.28*end,.32+dyd,.033),.011,IRON,197,n=6)
    m.save()


def cover():
    # The little wave-and-disc seal is raised from the drain cover casting.
    m=Foundry("Manhole",0)
    m.rod((0,0,-.03),(0,0,.006),.397,'2d3131',84,STONE,n=52)
    m.rod((0,0,.006),(0,0,.008),.374,'39393a',212,STONE,n=52)
    m.hoop((0,0,.008),.334,.012,BLACK,67,STONE,n=52)
    for radius,width in [(.365,.006),(.321,.008),(.31,.004),(.112,.006),(.091,.004)]:
        m.hoop((0,0,.009),radius,width,STEEL,207,STONE,n=52)
    for j in range(32):
        with m.local(rot=(0,0,j*TAU/32)):
            for k in range(3):
                if j%8==0 and k==2: continue
                with m.local((0,.144+.061*k,.01),(0,0,(-1 if k%2 else 1)*.334)):
                    m.box((0,0,0),(.014+.004*k,.043,.011),'777478',214,.003,STONE)
            if not j%8:
                m.box((0,.274,.008),(.036,.056,.009),'211f20',115,.004,STONE)
                m.rod((0,.274,.011),(0,.274,.015),.014,'988c7c',204,STONE,n=6)
    m.hoop((.016,.031,.012),.024,.005,'9a958d',205,STONE,n=21)
    for i in (0,1):
        m.tube([(.065-.13*k/12,-.018-.021*i+.011*sin(k*.561),.011) for k in range(13)],.005,ZINC,212,STONE,n=6)
    m.save()


def bolt_down(m,x,y,base,r=.091):
    m.rod((x,y,base-.012),(x,y,base+.014),r*1.48,'363739',196,STONE,n=18)
    for i in range(4):
        u=x+r*1.2*sin(pi*.5*i+.785)
        v=y+r*1.2*cos(pi*.5*i+.785)
        m.rod((u,v,base+.014),(u,v,base+.026),.012,STEEL,203,n=6)


def bollard():
    m=Foundry("Bollard",.28)
    bolt_down(m,0,0,.005)
    m.profile((0,0,0),[(0,.097),(.024,.1),(.047,.072),(.691,.067),(.728,.06),(.758,.036),(.76,.015)],IRON,196,'StreetMetal',n=22)
    for z in [.062,.179,.523,.697]:
        m.hoop((0,0,z),.069,.005,'998f86',193,STONE,n=22)
    for z in [.55,.62]:
        m.rod((0,0,z),(0,0,z+.046),.069,'ffd797',49,"StreetMetal",n=22)
    m.box((.000,.072,.404),(.039,.016,.093),'2f3947',164,.005)
    m.panel((0,.081,.408),.036,.084,"Menu",WHITE,189)
    m.save()
