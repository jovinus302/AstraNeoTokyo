"""Cold drinks under the rain. Cabinet origin and collision follow the PCG bay."""
from foundry import *
import random

DARK='121a21'


def product(m,kind,label):
    tint=['b46c30','153f32','335055','642429','1f4268','446059','522429','653329'][label%8]
    if kind in (0,1):
        h=.136 if kind==1 else .164
        r=.033
        m.profile((0,0,0),[(0,.028),(.006,.033),(.016,r),(h-.016,r),
                  (h-.006,.029),(h-.004,.03),(h,.03)],tint,184,n=14)
        m.rod((0,0,h-.003),(0,0,h+.001),.03,ZINC,205,n=15)
        m.hoop((0,0,h),.03,.0016,STEEL,209,n=14,detail=4)
        m.hoop((0,.006,h+.0012),.006,.0014,IRON,202,n=9,detail=4)
        m.rod((0,0,.002),(0,0,.008),.0332,STEEL,213,n=13)
        lo,hi=.009,h-.011
    else:
        h=.204 if kind==2 else .182
        r=.0334 if kind==2 else .0366
        cap=['427659','d3ceba','be3a2e','7e252b','243b52','d58835','2e4b62'][label%7]
        m.profile((0,0,0),[(0,r*.78),(.005,r),(.012,r+.0011),(.018,r-.001),
                (.036,r),(.101,r),(.129,r-.002),(.134,r),(.144,r),
                (h-.032,.0211),(h-.023,.015),(h-.006,.015)],tint,99,n=14)
        for z in (.011,.018,.024,.135,.141):
            m.rod((0,0,z-.0009),(0,0,z+.0009),r+.001,tint,154,n=12)
        m.rod((0,0,h-.017),(0,0,h+.001),.0178,cap,152,n=11)
        m.rod((0,0,h-.021),(0,0,h-.017),.0179,'dbd4c4',174,n=12)
        lo,hi=.028,.132
    # The product art runs around the curved front. The last 15% of the
    # matching atlas cell is reserved for the tiny illuminated price card.
    prev=None
    for j in range(17):
        u=.009+.982*j/16
        a=3.69*(u-.5)
        x,y=sin(a)*(r+.00105),cos(a)*(r+.00105)
        points=m.vertices([(x,y,hi),(x,y,lo)])
        if prev:
            m.face([prev[0],points[0],points[1],prev[1]],WHITE,173,'Drink',
                   [(label+q,.014+v*.806) for q,v in [(last,0),(u,0),(u,1),(last,1)]],True)
        prev,last=points,u
    m.quad((0,.0449,-.0083),X*.076,-Z*.0156,WHITE,189,'Drink',(.98,.122),(label+.01,.856))


def reader(m):
    with m.local((.295,.446,.654)):
        m.box((0,0,0),(.218,.052,.387),DARK,199,.018)
        m.box((0,.026,0),(.203,.019,.361),'354047',172,.008)
        m.box((0,.04,.113),(.169,.018,.077),BLACK,217,.007)
        m.box((0,.049,.115),(.157,.005,.054),'103239',126,.002,'Lamp')
        # Segments inside the display use tiny hand-designed glyphs.
        for i in range(3):
            m.quad((-.048+.048*i,.053,.116),X*.041,-Z*.039,'75efe2',182,'Drink',
                   (.157,.121),(i*7+.372,.856))
        m.box((-.038,.044,.022),(.099,.027,.071),'171617',145,.01)
        m.box((-.038,.059,.025),(.071,.004,.014),BLACK,197,.001)
        m.box((-.038,.065,.013),(.078,.011,.007),STEEL,201,.002)
        for i in range(5):
            m.box((-.07+.016*i,.062,.044),(.007,.005,.004),'4fe2b4' if i<3 else RUST,147,mat='Lamp')
        m.rod((.051,.038,.022),(.051,.071,.022),.034,STEEL,222,n=22)
        m.rod((.051,.071,.022),(.051,.073,.022),.028,'33383b',209,n=18)
        m.box((.051,.076,.023),(.006,.006,.043),BLACK,121,.0017)
        m.box((-.037,.039,-.092),(.109,.059,.093),DARK,123,.014)
        m.rod((-.037,.067,-.086),(-.037,.073,-.086),.038,BLACK,172,n=16)
        m.hoop((-.037,.073,-.086),.034,.002,'37eec5',99,'Lamp',axis=Y,n=19,detail=4)
        for j in range(3):
            r=.01+j*.0054
            m.tube([(-.046+r*cos(a),.075,-.086+r*sin(a)) for a in (-.88,-.52,-.1,.22,.59,.88)],
                   .0012,'8ca6a4',167,n=4)
        m.rod((.06,.04,-.065),(.06,.061,-.065),.021,BLACK,181,n=16)
        m.box((.065,.061,-.063),(.046,.026,.014),RED,142,.005)
        m.rod((.06,.039,-.124),(.06,.044,-.124),.019,STEEL,215,n=16)
        m.box((.061,.045,-.125),(.004,.004,.024),BLACK,197)
        for s in [-1,1]:
            for j in [-1,1]:
                m.rod((s*.088,.036,j*.166),(s*.088,.04,j*.166),.0047,ZINC,208,n=7)


def vend(index):
    m=Foundry("Vend"+str(index),.47)
    tint=["b82436","cacac0","125486"][index]
    lamp=['fff7dd','d3f7ff','d5e5ff'][index]
    rnd=random.Random(index+2055)
    m.box((0,-.018,.936),(.969,.712,1.828),tint,174,.041)
    m.box((0,.345,.974),(.949,.088,1.731),DARK,164,.021)
    m.box((0,.371,.977),(.943,.073,1.719),tint,168,.019)
    m.box((0,.404,1.332),(.904,.078,.93),'b2b3a6',119,.016)
    m.box((0,.436,1.329),(.855,.026,.88),lamp,103,.009,'Lamp')
    # The display is recessed within a rubber gasket. The product wraps
    # receive a little illuminated fill from the bottom and the rear wall.
    for s in (-1,1):
        m.box((s*.451,.469,1.334),(.053,.142,.949),tint,151,.014)
        m.box((s*.428,.523,1.335),(.022,.044,.9),STEEL,188,.008)
        m.box((s*.412,.535,1.338),(.013,.013,.911),DARK,195,.0041)
        for i in (-1,0,1):
            m.rod((s*.447,.538,1.327+i*.389),(s*.447,.544,1.327+i*.389),.0067,'b8b6ab',218,n=8)
    m.box((0,.479,1.801),(.949,.155,.081),tint,167,.013)
    m.box((0,.47,1.759),(.862,.096,.021),lamp,167,.006,'Lamp')
    m.box((0,.469,1.727),(.861,.093,.022),IRON,193,.005)
    for j in range(3):
        z=.927+j*.274
        m.box((0,.482,z-.012),(.849,.141,.052),DARK,172,.007)
        m.box((0,.554,z-.02),(.845,.016,.031),'849398',211,.006)
        m.box((0,.515,z+.023),(.839,.017,.006),lamp,151,mat='Lamp')
        for i in range(9):
            x=(i-4)*.0916
            label=rnd.randrange(32)
            with m.local((x,.482,z+.023)):
                product(m,rnd.choice((0,1,2,2,2,3)),label)
            m.box((x,.565,z-.018),(.072,.015,.024),BLACK,202,.006)
            c=['8ed9e8','86e6f8','ff7055','83c5e5','e36845'][label%5]
            m.box((x,.574,z-.016),(.053,.011,.011),c,127,.004,'Lamp')
            m.rod((x+.029,.574,z-.017),(x+.029,.576,z-.017),.0034,c,178,'Lamp',6)
    m.box((0,.429,.586),(.934,.087,.626),tint,153,.019)
    # Service door, label, change return, damped hatch and compressor louvres.
    m.box((-.108,.471,.412),(.599,.058,.222),DARK,212,.019)
    m.box((-.108,.504,.416),(.561,.021,.179),'363739',178,.007)
    m.box((-.108,.519,.459),(.56,.025,.081),'8f9493',211,.009)
    m.box((-.108,.534,.43),(.568,.016,.009),'c3c2b7',182,.003)
    m.box((-.108,.523,.36),(.556,.027,.056),'25282b',148,.008)
    m.rod((-.385,.544,.349),(.163,.544,.349),.008,STEEL,219,n=9)
    m.box((-.119,.473,.681),(.564,.036,.204),'1a1919',148,.012)
    m.panel((-.119,.493,.681),.549,.176,"Lintel")
    m.box((.334,.497,.351),(.153,.027,.078),DARK,143,.011)
    m.box((.334,.518,.335),(.147,.044,.018),STEEL,192,.003)
    reader(m)
    for j in range(8):
        m.box((0,.392,.117+j*.015),(.746,.038,.007),BLACK,171)
    for s in [-1,1]:
        m.box((s*.39,-.063,.025),(.127,.596,.049),DARK,113,.008)
        m.quad((s*.486,0,.918),Y*(-s*.52),-Z*.572,WHITE,255,'Crest')
        m.quad((s*.487,.174,.347),Y*(-s*.202),-Z*.18,WHITE,210,'Menu',(.976,.977),(3.01,.011))
        for z in [.37,1.47]:
            m.box((s*.469,.323,z),(.032,.061,.133),STEEL,169,.008)
    # Rubber cover over the top seam deflects the drips from above.
    m.box((0,.349,1.851),(.947,.301,.018),DARK,139,.006)
    m.tube([(-.407,-.337,.174),(-.408,-.396,.104),(-.416,-.448,.067),
            (-.413,-.486,.231)],.0129,BLACK,116,n=7)
    m.save()
    # Translucency needs its own six-triangle, conventional mesh.
    if index==0:
        window=Foundry('CasePane',0,False)
        for j in range(3):
            window.panel((0,.536,.927+j*.274+.14),.824,.232,'CaseGlass',WHITE,219)
        window.save()
