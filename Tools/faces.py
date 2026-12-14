"""Small-scale adult portraits for the night market. Local forward is X, the chin is z=0."""
from foundry import *
import random
from math import exp, sqrt

SKINS=['c79573','bf8668','c79370','b47a5e','9d664e']
HAIR=['211f24','211b1a','382724','231e21','18181e']
FIBRE="Raiment"


def soft(m,c,r,color,finish=211,n=16,steps=11):
    m.bulb(c,r,color,finish,FIBRE,n=n,segments=steps)


def shape(m,rows,color,finish=211,n=22):
    m.profile((0,0,0),rows,color,finish,FIBRE,n)


def lock(m,pts,width,c,shine=232):
    # A curved taper along the flowing axis of each lock. Thin highlights at the parting.
    prev=None
    for i,point in enumerate(pts):
        v=V(point)
        if i+1<len(pts): axis=V(pts[i+1])-v
        else: axis=v-V(pts[i-1])
        axis.normalize()
        normal=V((v.x-.006,v.y,.019))
        normal.normalize()
        u=normal.cross(axis).normalized()
        out=axis.cross(u).normalized()
        width_now=(.24,.89,1.,.589,.027)[i]*width
        ring=m.vertices([v+u*width_now*cos(k*TAU/6)+out*(width_now*.608)*sin(k*TAU/6) for k in range(6)])
        if prev:
            for k in range(6):
                j=(k+1)%6
                m.face([prev[k],prev[j],ring[j],ring[k]],c,shine,FIBRE,smooth=True)
        prev=ring


def portrait(m,kind):
    c=SKINS[kind]
    hair=HAIR[kind]
    long=kind in (1,2)
    covered=kind in (1,3)
    # Chin, jawline, cheek, eye socket, forehead and cranium. Contract the front at the brows.
    rows=[(0,.023,.025,.058,0),(.009,.04,.041,.045,0),(.023,.058,.052,.029,0),
        (.053,.076,.066,.009,0),(.071,.085,.072,.001,0),(.086,.088,.074,-.002,0),
        (.104,.089,.073,-.008,0),(.117,.092,.073,-.006,0),(.137,.092,.074,-.006,0),
        (.157,.086,.073,-.004,0),(.181,.077,.068,-.011,0),(.199,.066,.053,-.012,0),
        (.211,.042,.034,-.012,0),(.217,.018,.016,-.012,0)]
    before=None
    for z,rx,ry,dx,dy in rows:
        pts=[]
        for j in range(26):
            t=TAU*j/26
            x=dx+rx*cos(t)
            y=dy+ry*sin(t)
            if x>.017:
                x+=.009*exp(-((abs(y)-.046)/.021)**2-((z-.079)/.026)**2)
                x-=.0053*exp(-((abs(y)-.028)/.016)**2-((z-.102)/.011)**2)
                x+=.0045*exp(-((abs(y)-.025)/.025)**2-((z-.12)/.008)**2)
            pts.append((x,y,z))
        ring=m.vertices(pts)
        if before:
            for j in range(26):
                k=(j+1)%26
                m.face([before[j],before[k],ring[k],ring[j]],c,173,FIBRE,smooth=True)
        else: m.face(ring[::-1],c,173,FIBRE)
        before=ring
    m.face(before,c,173,FIBRE)
    for s in [-1,1]:
        soft(m,(-.007,.072*s,.078),(.017,.009,.028),c,172,n=10,steps=8)
        soft(m,(-.006,.081*s,.08),(.011,.0028,.018),'825548',163,n=8,steps=6)
        # Socket under the brow, eyelid fold and dark iris. Slightly lowered gaze in the rain.
        soft(m,(.0731,.030*s,.1),(.0066,.015,.0044),'765348',166,n=10,steps=6)
        soft(m,(.0776,.029*s,.0998),(.0038,.0112,.0031),'8e7769',175,n=9,steps=6)
        soft(m,(.0812,.027*s,.0996),(.002,.0042,.0044),'281e1c',193,n=10,steps=6)
        m.tube([(.081,.016*s,.102),(.079,.027*s,.105),(.073,.041*s,.104),(.069,.046*s,.101)],
            .00161,hair,181,FIBRE,n=5)
        m.tube([(.088,.014*s,.116),(.084,.025*s,.119),(.079,.038*s,.119),(.067,.053*s,.115)],
            .00327,hair,218,FIBRE,n=7)
    if not covered:
        shape(m,[(.057,.006,.009,.092,0),(.063,.012,.012,.093,0),(.07,.015,.01,.093,0),(.087,.012,.009,.086,0),
            (.1,.009,.008,.081,0),(.117,.005,.009,.079,0)],c,172,14)
        for s in [-1,1]:
            soft(m,(.09,.011*s,.064),(.008,.008,.006),c,168,n=9,steps=6)
            soft(m,(.096,.009*s,.059),(.004,.003,.002),'6d4337',168,n=8,steps=5)
        soft(m,(.084,.0,.038),(.005,.018,.004),'98584d',177,n=11,steps=6)
        soft(m,(.084,0,.033),(.006,.016,.004),'a46253',177,n=11,steps=6)
        m.tube([(.084,-.018,.035),(.089,0,.0365),(.084,.018,.035)],.0012,'5f372f',177,FIBRE,n=5)
    else:
        textile='2c343b' if kind==3 else 'babcb9'
        shape(m,[(-.004,.026,.031,.058,0),(.012,.046,.054,.051,0),(.044,.059,.067,.045,0),
            (.062,.06,.068,.05,0),(.079,.049,.064,.054,0),(.086,.031,.027,.068,0)],textile,207,17)
        for s in [-1,1]:
            for z in [.033,.044,.055]:
                m.tube([(.107,.001,z),(.087,.055*s,z+.003),(.054,.067*s,z+.018)],.0018,'868988',202,FIBRE,n=5)
            m.tube([(.047,.068*s,.073),(-.005,.075*s,.101),(-.021,.076*s,.073),
                    (.051,.065*s,.027)],.0019,textile,183,FIBRE,n=6)
    if kind==4:
        m.rod((.094,-.017,.111),(.094,.017,.111),.0024,BLACK,212,n=7)
        for s in [-1,1]:
            m.tube([(.086,.057*s,.109),(.061,.072*s,.108),(-.024,.073*s,.1)],.0028,BLACK,201,n=6)
            m.tube([(.092,.01*s,.109),(.092,.02*s,.115),(.09,.05*s,.116),(.086,.057*s,.11),
                (.084,.054*s,.091),(.09,.041*s,.087),(.092,.023*s,.087),(.092,.011*s,.096)],
                .0025,'202932',215,n=6,loop=True)
    # Crown, nape, temples and individually swept strands.
    shape(m,[(.053,.036,.058,-.06,0),(.084,.061,.074,-.044,0),(.117,.083,.079,-.026,0),
        (.143,.098,.081,-.014,0),(.164,.107,.085,-.011,0),(.19,.104,.08,-.012,0),
        (.211,.08,.068,-.014,0),(.23,.041,.037,-.014,0),(.234,.018,.013,-.012,0)],hair,247,22)
    rand=random.Random(242+kind)
    for j in range(29):
        a=j*TAU/29+rand.uniform(-.04,.04)
        ca,sa=cos(a),sin(a)
        length=rand.uniform(.027,.062) if ca>.64 else rand.uniform(.091,.133)
        if long and ca<.46:
            length+=.127 if kind==2 else .041
        end=.18-length
        p=[(.007+.022*ca,.022*sa+.02,.219),(-.006+.078*ca,.065*sa,.209),
            (-.014+.103*cos(a-.131),.083*sin(a-.131),.173),
            (-.008+.097*cos(a-.239),.084*sin(a-.239),.152-.575*length),
            (-.01+.084*cos(a-.312),.079*sin(a-.312),end)]
        lock(m,p,rand.uniform(.011,.018),hair if j%4 else ('2e2422' if kind!=2 else '483021'))
    if kind==4:
        shape(m,[(.126,.099,.087,-.008,0),(.15,.108,.092,-.007,0),(.185,.099,.091,-.014,0),
                 (.216,.076,.063,-.021,0),(.239,.022,.021,-.018,0)],'47454a',222,21)
        m.hoop((-.001,0,.15),.098,.009,'6f6964',204,FIBRE,n=27,detail=6)
        soft(m,(.095,0,.14),(.067,.082,.007),'403f40',223,n=15,steps=5)
    if kind==1:
        soft(m,(-.117,.0,.144),(.064,.061,.052),hair,217)
        m.rod((-.129,0,.122),(-.159,.019,-.061),.032,hair,219,FIBRE,n=11,r2=.012)
