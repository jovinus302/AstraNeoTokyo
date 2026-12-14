"""Wet pavement dressing. Scatter small self-contained sets to keep draw submission low."""
from foundry import *
import random


def barriers():
    m = Foundry("Cone",0)
    vinyl='StreetMetal'
    m.box((0,0,.028),(.414,.414,.056),'272931',111,.023,vinyl)
    m.profile((0,0,.056),[(0,.169),(.022,.17),(.031,.149),(.526,.038),(.552,.033),
        (.561,.031),(.566,.026),(.566,.022),(.553,.022)],'da4024',103,vinyl,n=26,caps=False)
    for h in [.21,.36]:
        r=.149-(h-.031)*.225
        m.profile((0,0,.056),[(h,r+.0014),(h+.078,r-.0161)],'eee8db',39,vinyl,26,caps=False)
        m.hoop((0,0,h+.056),r+.0007,.0016,'c0bec0',68,vinyl,n=24,detail=4)
    m.rod((0,0,.601),(0,0,.613),.025,BLACK,83,vinyl,n=18)
    m.hoop((0,0,.075),.167,.012,'2c3035',118,vinyl,n=24)
    for j in range(4):
        with m.local(rot=(0,0,j*pi*.5)):
            m.rod((.157,.157,.055),(.157,.157,.06),.022,'191e24',104,vinyl,n=14)
            m.hoop((.157,.157,.06),.018,.0037,'44494c',125,vinyl,n=13,detail=4)
            m.box((0,.195,.04),(.181,.019,.03),'202632',108,.004,vinyl)
            for k in range(3):
                m.box(((k-1)*.028,.205,.039),(.014,.004,.012),'b8ad94',56,0,vinyl)
    m.save()
    m=Foundry("Marker",.21)
    # Enamel parking pylon on a weighted base, with a circular LED rim and a time panel.
    m.box((0,0,.083),(.53,.63,.163),BLACK,162,.043)
    m.box((0,0,.175),(.413,.461,.115),RUST,162,.03)
    m.rod((0,0,.22),(0,0,2.338),.049,ZINC,177,n=14)
    m.rod((0,-.068,2.291),(0,.068,2.291),.488,IRON,187,n=36)
    m.rod((0,.068,2.291),(0,.079,2.291),.451,'133951',127,n=36)
    m.hoop((0,.084,2.291),.453,.021,RED,178,'Lamp',axis=Y,n=40)
    m.panel((0,.081,2.291),.565,.565,"Crest")
    m.box((0,.057,1.529),(.711,.086,.438),IRON,181,.025)
    m.panel((0,.108,1.529),.669,.388,'Menu',WHITE,191)
    for k in range(4):
        m.rod((0,0,.5+k*.11),(0,0,.554+k*.11),.053,BONE if k%2 else RED,139)
    m.save()


def planters():
    for index in range(3):
        m=Foundry("Fern"+str(index),0)
        rnd = random.Random(95645+index)
        c = ['734a36','414643','706157'][index]
        m.profile((0,0,0),[(0,.139),(.028,.14),(.32,.199),(.326,.218),(.374,.217),(.381,.188)],c,79,n=20)
        m.profile((0,0,.38),[(0,.181),(.021,.093)],'28211a',66,n=14)
        for k in range(7):
            with m.local((0,0,.371),(0,0,k*TAU/7)):
                reach = rnd.uniform(.152,.339)
                height = rnd.uniform(.328,.78)
                pts = [(t*reach, .041*sin(t*4),height*t*(1.48-.58*t)) for t in [n/8 for n in range(9)]]
                m.tube(pts,.006,'575335',74,n=5)
                for s in [-1,1]:
                    for n in range(3,9):
                        with m.local(pts[n],rot=(s*rnd.uniform(.024,.38),rnd.uniform(-.52,.143),s*rnd.uniform(.65,1.38))):
                            a = rnd.uniform(.104,.226)
                            w = rnd.uniform(.018,.047)
                            tint = rnd.choice(['325441','3d582f','4a5732','374c35','404d2e','516842','687038','777543'])
                            top=m.vertices([(0,0,0),(a*.42,.002,.020),(a*.7,.001,.019),(a,0,-.014)])
                            for sign in [-1,1]:
                                edge = m.vertices([(a*.433,w*sign,.009),(a*.769,w*.75*sign,-.003)])
                                for idx in [[top[0],top[1],edge[0]],[top[1],top[2],edge[1],edge[0]],[top[2],top[3],edge[1]]]:
                                    m.face(idx if sign>0 else idx[::-1],tint,127,'Leaf',smooth=True)
                            if rnd.random()<.09:
                                m.bulb((a*.697,.02,.014),.0047,COOL,209,"Works",6,4)
        m.save()


def rubbish():
    for i in range(3):
        m = Foundry("Wash"+str(i),0)
        r = random.Random(1234+91*i)
        for n in range(21):
            with m.local((r.uniform(-1.27,1.306),r.uniform(-.094,.092),r.uniform(.005,.008)),(0,0,r.random()*TAU)):
                if n<15:
                    # Folded leaf blades at the drain.
                    length=r.uniform(.042,.115)
                    w=r.uniform(.011,.034)
                    ids = m.vertices([(-length*.5,0,0),(0,w,.002),(length*.5,0,.011),(0,-w,.003),(0,0,.012)])
                    tint=r.choice(['714327','584831','80633a','4f4230','4a4b34','796c3c'])
                    for j in range(4): m.face([ids[j],ids[4],ids[(j+1)%4]],tint,101)
                elif n<19:
                    m.rod((-.02,0,.005),(.01,0,.005),.0046,BONE,67,n=6)
                    m.rod((.01,0,.005),(.018,0,.005),.0047,'b78358',64,n=6)
                else:
                    m.quad((0,0,.002),X*.072,Y*.119,'acae97',86,'Menu')
        m.save()


def street_bin():
    m=Foundry("Return",.23)
    # Bottles and cans collection box, with hinged top, hand slots and a small service label.
    m.box((0,0,.424),(.624,.587,.843),'335254',147,.043)
    m.box((0,0,.087),(.629,.593,.129),BLACK,134,.019)
    m.box((0,0,.868),(.667,.637,.181),'687877',168,.028)
    for s in [-1,1]:
        m.rod((.144*s,0,.947),(.144*s,0,.966),.115,ZINC,179,n=24)
        m.rod((.144*s,0,.963),(.144*s,0,.968),.082,BLACK,n=24)
        m.box((.314*s,0,.689),(.029,.188,.081),IRON,183,.011)
    m.panel((0,.302,.593),.399,.238,'Menu',WHITE,73)
    for s in [-1,1]: m.box((.26*s,.306,.783),(.059,.043,.179),STEEL,169,.013)
    m.save()


def valance():
    # Weighted, slightly windblown cloth at a food stand.
    for j,c in enumerate(['7a2e21','29314b','c2874e']):
        m=Foundry("Banner"+str(j),0)
        m.rod((0,-.382,0),(0,.891,0),.022,STEEL,n=9)
        for k in range(3):
            y=.149+k*.287
            m.hoop((0,y,0),.046,.006,IRON,131,axis=Y,n=16)
        for side in [-1,1]:
            rows=[]
            count=25
            for v in range(count+1):
                t=v/count
                ids=m.vertices([(side*.007+.058*sin(7*t+u*.114+j)*t+.034*sin(18.*u/12+j)*(.31+t),
                                  .129+.042*cos(t*3.+j)+.678*u/12,
                                  -.041-t*2.51+.026*sin(.7*u)*t) for u in range(13)])
                rows.append(ids)
            for v in range(count):
                for u in range(12):
                    idx = [rows[v][u],rows[v][u+1],rows[v+1][u+1],rows[v+1][u]]
                    uv = [(u/12,v/count),((u+1)/12,v/count),((u+1)/12,(v+1)/count),(u/12,(v+1)/count)]
                    if side>0:
                        idx=idx[::-1]
                        uv=[(1-x,y) for x,y in uv[::-1]]
                    m.face(idx,'f1d9c2',65,"Cloth",uv,smooth=True)
        m.rod((.031,.108,-2.559),(.031,.853,-2.559),.013,c,n=7)
        m.save()


def build():
    barriers()
    planters()
    rubbish()
    street_bin()
    valance()
