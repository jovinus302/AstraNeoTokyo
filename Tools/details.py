"""Small-scale market props, utility furniture, wires and lamps."""
import random
from foundry import *


def condenser():
    m = Foundry("Condenser",.42)
    m.box((0,0,0),(.902,.407,.624),'b4afa1',165,.023)
    m.box((0,.204,0),(.863,.034,.588),'9c9d91',173,.009)
    m.rod((-.136,.221,0),(-.136,.242,0),.249,BLACK,147,n=32)
    for i in range(6):
        with m.local((-.136,.245,0),(0,i*TAU/6,0)):
            m.box((.13,0,0),(.17,.009,.066),IRON,181)
        m.hoop((-.136,.269,0),.041+i*.041,.005,STEEL,191,axis=Y,n=24,detail=5)
    for j in range(4):
        with m.local((-.136,.273,0),(0,j*pi/4,0)):
            m.box((0,0,0),(.49,.012,.013),STEEL,189)
    for j in range(16):
        m.box((.269,.227,-.241+j*.024),(.188,.019,.009),IRON,173)
    m.box((.262,.226,.174),(.182,.019,.067),'653731',103)
    for x in [-.337,.337]:
        m.box((x,0,-.345),(.07,.67,.058),STEEL,201)
        m.rod((x,.216,-.364),(x,-.269,-.655),.026,IRON)
    for j in range(2):
        m.tube([(.446,0,-.16+j*.074),(.571,0,-.16+j*.074),(.60,.018,-.27),
                (.604+j*.061,.091,-.531),(.661+j*.06,.033,-.615),(.702+j*.064,-.29,-.614)],.021,'807970',122)
    m.save()


def vend(index):
    m = Foundry("Vend"+str(index),.47)
    tint = ["be263b","d7d7cb","16558c"][index]
    lamp = ['fff7dc','bdf5ff','c3d8ff'][index]
    m.box((0,0,.93),(.969,.73,1.852),tint,163,.04)
    m.box((0,.369,.978),(.915,.034,1.69),'d5d5cc',138,.014)
    m.box((0,.394,1.317),(.873,.033,.884),lamp,104,.013,"Lamp")
    rnd = random.Random(index+2055)
    for j in range(3):
        z = .912+j*.282
        m.box((0,.452,z),(.866,.116,.049),IRON,193,.006)
        m.box((0,.514,z+.036),(.857,.016,.012),lamp,153,mat="Lamp")
        for i in range(9):
            x = (i-4)*.093
            c = rnd.choice([RED,'187483','f89045','652a41','1ba2a9','497741','f09f27','285398'])
            height = rnd.uniform(.131,.194)
            m.profile((x,.451,z+.043),[(0,.036),(height*.7,.038),(height*.82,.036),(height*.94,.024),(height,.024)],c,73,'Lamp',12)
            m.rod((x,.451,z+.059),(x,.451,z+.118),.039,rnd.choice([BONE,WHITE,'fff2b2']),56,'Lamp',12)
            m.quad((x,.491,z+.095),X*.054,-Z*.065,WHITE,240,'Menu',(.991,.991),(i+.003,j+.003))
            m.rod((x,.451,z+.128),(x,.451,z+.137),.039,c,137,n=10)
            m.rod((x,.451,z+.041+height),(x,.451,z+.054+height),.025,STEEL,n=8)
            m.box((x,.517,z),(.051,.015,.017),rnd.choice([BLUE,ROSE,AMBER]),139,mat='Lamp')
    m.box((0,.396,.561),(.903,.075,.633),tint,129,.015)
    m.box((-.096,.436,.407),(.592,.046,.23),BLACK,218,.022)
    m.box((-.096,.465,.472),(.554,.036,.064),STEEL,198,.009)
    m.box((.294,.446,.654),(.209,.051,.366),IRON,226,.011)
    m.box((.29,.477,.721),(.147,.018,.086),'6efedc',82,mat='Lamp')
    m.rod((.296,.465,.571),(.296,.493,.571),.048,BLACK,191,n=14)
    m.box((-.12,.453,.718),(.482,.059,.179),BLACK,76)
    m.panel((-.12,.484,.718),.47,.161,"Lintel")
    for j in range(8):
        m.box((0,.381,.086+j*.015),(.694,.035,.007),BLACK,171)
    for s in [-1,1]:
        m.box((s*.39,-.053,.018),(.131,.572,.048),BLACK,111)
        m.quad((s*.487,0,.92),Y*(-s*.514),-Z*.578,WHITE,255,"Crest")
    m.save()


def lantern(index):
    m = Foundry("Lantern"+str(index),0)
    c = ['f26925','ffb74e','f9341b'][index]
    rows = [(-.256,.109),(-.237,.149),(-.19,.181),(-.103,.204),(.093,.204),(.19,.184),(.235,.151),(.254,.116)]
    m.profile((0,0,0),rows,c,117 if index!=2 else 122,"Rice",n=32)
    for j in range(22):
        z = -.221+j*.021
        r = .202 - max(0,abs(z)-.103)*.276
        m.hoop((0,0,z),r+.004,.004,'772516',63,'Lamp',n=23,detail=4)
    for s in [-1,1]:
        m.rod((0,0,s*.244),(0,0,s*.294),.124,'271a1a',132,n=16)
    m.rod((0,0,.28),(0,0,.578),.008,IRON,n=6)
    m.rod((0,0,-.28),(0,0,-.418),.011,RUST,n=6)
    # Small wire emblems pressed onto the forward paper surface.
    m.hoop((0,.204,.02),.083,.008,'4a2321',36,axis=Y,n=24)
    m.tube([(-.064,.207,.026),(-.018,.214,.053),(.064,.206,.046),(.031,.21,-.022),(-.046,.208,-.017)],.009,'5a2622',84)
    m.save()


def pipes():
    m = Foundry("Riser",.11)
    for j in range(4):
        x = .125*j
        r = [.061,.023,.042,.019][j]
        m.rod((x,0,0),(x,0,10.8),r,[IRON,ZINC,RUST,STEEL][j],207)
        for z in [.56,3.41,5.61,8.7,10.31]:
            m.rod((x,0,z),(x,0,z+.109),r+.012,STEEL,192)
    for z in [.516,3.39,5.58,8.65,10.26]:
        m.box((.19,-.064,z),(.71,.101,.076),IRON,211,.01)
    m.box((.156,.086,1.86),(.639,.246,.886),IRON,196,.021)
    for j in range(7):
        m.box((.16,.216,1.549+j*.039),(.512,.03,.018),BLACK,141)
    m.box((.14,.219,2.124),(.434,.036,.107),ZINC,174)
    m.box((.298,.242,2.116),(.049,.015,.049),RED,125,mat="Lamp")
    m.tube([(.139,.018,9.71),(.576,.12,9.71),(.681,.105,9.627),(.681,.071,7.25),(.735,.012,7.199),(.789,-.16,7.12)],.051,IRON,171)
    m.save()
    m = Foundry("PipeBank",0)
    for j in range(4):
        m.rod((-2.502,.071,j*.093),(2.502,.071,j*.093),.039 if j%2 else .024,BLACK if j%2 else IRON,183,n=7)
    for x in (-1.842,.033,1.894):
        m.box((x,.043,.139),(.044,.164,.415),STEEL,204)
    m.save()


def bicycle():
    m = Foundry("Bicycle",0)
    for x in [-.516,.516]:
        c = (x,0,.327)
        m.hoop(c,.307,.024,BLACK,65,axis=Y,n=32)
        m.hoop(c,.284,.011,ZINC,237,axis=Y,n=32)
        m.rod((x,-.079,.327),(x,.079,.327),.043,STEEL)
        for i in range(22):
            a = i*TAU/22
            m.rod((x,.037*(1 if i%2 else -1),.327),(x+.283*sin(a),0,.327+.283*cos(a)),.0022,STEEL,202,n=4)
    hub=(-.08,0,.294)
    saddle=(-.207,0,.797)
    head=(.342,0,.849)
    front=(.516,0,.327)
    rear=(-.516,0,.327)
    for p,q in [(rear,hub),(rear,saddle),(hub,saddle),(hub,head),(saddle,head),(head,front)]:
        m.rod(p,q,.022,'883d2c',189)
    m.rod(saddle,(-.229,0,.903),.016,STEEL)
    m.bulb((-.22,0,.925),(.149,.089,.033),BLACK,99,'Works',14,6)
    m.rod(head,(.311,0,1.031),.021,STEEL)
    m.tube([(.214,-.263,1.052),(.373,-.244,1.064),(.384,-.14,1.051),(.309,0,1.023),(.381,.135,1.052),(.373,.244,1.064),(.214,.263,1.052)],.017,STEEL,211)
    for s in [-1,1]:
        m.rod((.206,s*.263,1.052),(.307,s*.247,1.06),.023,BLACK)
        m.rod((-.08,.052*s,.294),(-.08+.06*s,.061*s,.294+.109*s),.014,STEEL)
        m.box((-.08+.06*s,.107*s,.294+.109*s),(.085,.123,.021),BLACK,124)
    m.hoop((-.08,.048,.294),.091,.011,STEEL,axis=Y,n=21)
    m.box((-.525,0,.714),(.413,.161,.023),IRON,194)
    for s in [-1,1]:
        m.rod((-.54,s*.029,.335),(-.68,s*.069,.716),.009,STEEL)
    m.box((-.755,0,.708),(.037,.099,.043),RED,68,mat='Lamp')
    m.rod((-.201,0,.35),(-.263,.203,.012),.014,BLACK)
    m.save()


def utilities():
    m = Foundry("Pole",.35)
    m.rod((0,0,0),(0,0,11.72),.143,'656260',79,n=14,r2=.093)
    for z in (1.35,4.52,5.71,7.19,8.684,10.374,11.414):
        m.rod((0,0,z),(0,0,z+.181),.143,IRON,169)
    for z in [8.75,10.41,11.49]:
        m.box((0,0,z),(.14,2.44,.109),STEEL,177,.016)
        for s in [-1,1]:
            m.rod((0,0,z-.584),(0,s*.827,z),.025,IRON,154,n=7)
            for j in range(3):
                y=s*(.432+j*.321)
                m.rod((0,y,z+.049),(0,y,z+.29),.041,ZINC,116,n=9)
                for k in range(3):
                    m.rod((0,y,z+.095+k*.066),(0,y,z+.119+k*.066),.071,ZINC,112,n=9)
    m.box((0,-.333,7.087),(.452,.487,1.199),IRON,185,.031)
    m.rod((0,.406,6.724),(0,.406,7.661),.262,STEEL,175,n=20)
    for j in range(6):
        m.hoop((0,.406,6.773+j*.135),.261,.019,IRON,n=16)
    for j in range(4):
        m.tube([(.122,.272,7.697),(.245,.181,7.934),(.26,-.243,8.08+j*.099),(.018,-.371,7.69)],.019,BLACK)
    for j in range(11):
        with m.local((0,0,.73+j*.126),(0,0,j*1.614)):
            m.quad((0,.145,0),X*.138,-Z*(.051+.011*(j%5)),'b4aa96',138,'Menu',(.987,.987),(j+.004,j%3+.004))
    m.box((.178,0,1.429),(.121,.374,.753),'343538',139,.011)
    m.save()

    m = Foundry("Wires",0)
    rnd = random.Random(7034)
    for i in range(9):
        drop = rnd.uniform(.53,1.89)
        y = (-1 if i%2 else 1)*(.403+.33*(i%3))
        z = [9.015,10.67,11.772][i//3]
        verts = [(18*t,y+.191*sin(pi*t+i*.65),z-4*t*(1-t)*drop) for t in [k/24 for k in range(25)]]
        m.tube(verts,.019 if i%3 else .036,BLACK,129,n=5)
    m.save()

    m = Foundry("Span",0)
    for j in range(4):
        d = .719+j*.092
        m.tube([(15*t,j*.086+.067*sin(pi*t),-4*t*(1-t)*d) for t in [k/22 for k in range(23)]],.018,BLACK,n=6)
    for x in [2.52,6.54,10.9]:
        q = x/15
        m.box((x,.169,-4*q*(1-q)*.91),(.084,.375,.364),STEEL,137)
    m.save()

    m = Foundry("StreetLamp",.3)
    m.profile((0,0,0),[(0,.19),(.115,.179),(.274,.102),(5.773,.06)],IRON,194,n=14)
    m.tube([(0,0,5.713),(0,.063,5.95),(0,.274,6.19),(0,.669,6.37),(0,1.472,6.43)],.065,IRON,212,n=12)
    m.box((0,1.794,6.401),(.491,1.021,.171),IRON,213,.047)
    m.box((0,1.799,6.295),(.428,.904,.067),COOL,201,.017,"Lamp")
    for k in range(6):
        m.box((0,1.449+k*.14,6.26),(.445,.011,.013),STEEL,195)
    m.save()

    m = Foundry("Guard",0)
    for x in [-1.24,0,1.24]:
        m.rod((x,0,.031),(x,0,.827),.049,IRON,192)
        m.rod((x,0,.691),(x,0,.774),.052,'f5bb60',61,"Lamp")
        m.box((x,0,.056),(.18,.166,.079),STEEL,181,.016)
    for z in [.268,.641]:
        m.rod((-1.25,0,z),(1.25,0,z),.037,STEEL,221)
    m.save()


def stalls():
    m = Foundry("Board",.18)
    with m.local((0,0,.624),(-.17,0,0)):
        m.box((0,0,0),(.584,.071,1.032),WOOD,117,.016)
        m.panel((0,.037,.095),.508,.538,"Menu",'efe6d2',138)
        m.panel((0,.039,-.292),.508,.139,"Lintel","ad9a86")
        for s in [-1,1]:
            m.box((s*.283,0,-.067),(.047,.088,1.129),WOOD,85,.009)
            m.rod((s*.257,0,.491),(s*.257,-.49,-.518),.026,WOOD,117)
    m.save()

    m = Foundry("Crates",0)
    for k in range(3):
        with m.local((-.38 if k==0 else .23,0,.269 if k==2 else 0),(0,0,.11*k)):
            c = ['32575d','936b34','893f2b'][k]
            m.box((0,0,.127),(.557,.392,.247),c,93,.018)
            for s in [-1,1]:
                for j in range(6):
                    m.box((j*.092-.23,s*.201,.127),(.012,.025,.234),c,104)
                m.box((0,s*.202,.182),(.153,.022,.041),BLACK,83)
            for z in [.024,.214,.243]:
                m.box((0,0,z),(.576,.421,.021),c,113)
            if k==2:
                for j in range(6):
                    m.rod((j*.081-.235,.051,.25),(j*.081-.235,.051,.396),.036,'39604a',161,n=8)
    m.save()

    m = Foundry("Scaffold",0)
    for y in [0.,1.16]:
        for x in [-2.34,0,2.34]:
            m.rod((x,y,0),(x,y,14.57),.041,STEEL,194,n=8)
        for k in range(6):
            z = k*2.213+1.853
            m.rod((-2.408,y,z),(2.408,y,z),.035,STEEL,n=7)
            if y:
                for x in [-2.32,0]:
                    m.rod((x,y,z),(x+2.32,y,z+2.213),.027,STEEL,n=7)
                    m.rod((x+2.32,y,z),(x,y,z+2.213),.027,IRON,n=7)
    for j in range(5):
        m.box((0,.58,2.171+j*2.213),(4.781,1.197,.062),IRON,149)
        m.box((0,1.18,2.22+j*2.213),(4.755,.023,.124),'b07d36',98)
    m.save()


def build():
    for index in range(3):
        vend(index)
        lantern(index)
    condenser()
    pipes()
    bicycle()
    utilities()
    stalls()
