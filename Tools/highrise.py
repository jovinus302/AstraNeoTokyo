"""Office and residential elevations. Nominal bays use a 20 x 20 x 36 metre envelope."""
from foundry import *
import random


def glazing(m,c,w,h,n,floors,zone,col=COOL):
    m.quad(c,X*w,-Z*h,col,255,"Rooms",(n,floors),(zone,0))


def drum():
    m=Foundry("Office4",.22)
    m.rod((0,0,.012),(0,0,35.971),9.511,'334050',159,n=32)
    for i in range(32):
        with m.local(rot=(0,0,(i+.5)*TAU/32)):
            glazing(m,(0,9.664,18.),1.915,36.,1,10,i,'a7ffff')
            m.box((.939,9.734,18),(.092,.182,36.),STEEL,184)
            for k in range(1,11):
                z=3.6*k-.234
                m.box((0,9.772,z),(1.953,.273,.391),'566876',162)
                m.box((0,9.894,z+.174),(1.976,.121,.068),ZINC,201)
                if i%12<6 and k%5==0:
                    m.box((0,9.924,z-.112),(1.967,.084,.063),'95e6ff',67,0,"Lamp")
            if i%8==0:
                m.box((0,9.861,18.),(.317,.34,36.),IRON,178)
                m.box((0,10.038,18.),(.074,.047,36.),'87d6f7',73,0,"Lamp")
    m.save()

    m=Foundry("Crown3",.166)
    m.profile((0,0,0),[(-.2,9.864),(.68,10.1),(1.22,9.86),(2.104,9.96),(2.361,9.36)],STEEL,184,n=48)
    m.rod((0,0,2.3),(0,0,3.671),7.781,'3a4552',189,n=40)
    m.rod((0,0,3.63),(0,0,7.301),5.616,IRON,152,n=36)
    for h in [.52,1.3,1.88,2.19,3.117]:
        m.hoop((0,0,h),10.017 if h<2.19 else (9.804 if h<3 else 7.772),.071,COOL,86,'Lamp',n=64)
    for j in range(24):
        with m.local(rot=(0,0,j*TAU/24)):
            m.box((0,5.471,5.412),(.223,.54,4.21),IRON,203)
            m.box((0,5.789,6.404),(.093,.124,1.423),BLUE,95,0,"Lamp")
            if j%4==0:
                m.rod((0,9.408,2.348),(0,9.408,3.415),.105,IRON)
                m.bulb((0,9.408,3.498),.127,'f12a1e',192,"Beacon")
    for j in [-1,1]:
        m.box((j*2.66,.01,7.673),(4.127,2.944,.93),BLACK,159,.083)
        m.hoop((j*2.66,0,8.166),1.262,.082,STEEL,n=24)
    m.save()


def brace():
    m=Foundry("Office5",.22)
    # Eight glazed planes across a load-bearing diagrid.
    radius = 9.64
    corner = 3.23
    for side in range(4):
        with m.local(rot=(0,0,side*pi/2)):
            glazing(m,(0,radius,18.),2*(radius-corner),36,6,10,side*10,'ff8465')
            for n in range(7):
                m.box(((n-3)*2.139,radius+.037,18),(.09,.175,36),IRON,176)
            for k in range(10):
                m.box((0,radius+.034,k*3.6+.109),(12.91,.28,.246),IRON,178)
            for k in range(2):
                for s in [-1,1]:
                    x = s*6.3
                    m.rod((x,9.947,k*18),(-x,9.947,k*18+18.),.223,'9099a1',186,n=8)
                    m.rod((x,10.145,k*18),(-x,10.145,k*18+18.),.051,'f9bb81',56,'Lamp',n=6)
                m.rod((0,9.719,k*18+9),(0,10.237,k*18+9),.562,IRON,n=12)
                m.rod((0,10.237,k*18+9),(0,10.316,k*18+9),.27,AMBER,84,'Lamp',n=12)
            with m.local(rot=(0,0,pi/4)):
                offset = (2*radius-corner)*.70710678
                glazing(m,(0,offset,18.),4.61,36.,2,10,6+side*10,ROSE)
                for x in [-2.279,0,2.279]:
                    m.box((x,offset+.069,18),(.268,.354,36),STEEL,201)
                for k in range(11):
                    m.box((0,offset+.114,k*3.6),(4.52,.327,.183),IRON,180)
                m.box((0,offset+.259,18),(.074,.09,36),AMBER,89,0,'Lamp')
    m.box((0,0,18),(18.8,12.796,36.),'283747',124)
    m.box((0,0,18),(12.776,18.87,36.),'283747',124)
    m.save()


def residential():
    m=Foundry("Office6",.29)
    m.box((0,0,18.),(16.72,16.72,35.995),'393f48',131)
    for side in range(4):
        with m.local(rot=(0,0,side*TAU/4)):
            glazing(m,(0,8.433,18.),16.881,36.,6,11,side*9,'ffc280')
            for k in range(11):
                z=k*36/11
                m.box((0,9.083,z+.124),(19.98,1.85,.258),'777675',137)
                m.box((0,9.817,z+.521),(19.84,.244,.641),GLASS,123,mat="Glass")
                m.box((0,9.992,z+.879),(19.996,.115,.075),ZINC,204)
                m.box((0,9.924,z+1.231),(19.931,.097,.062),IRON,205)
                for i in range(6):
                    x=(i-2.5)*3.112
                    m.box((x,9.783,z+.735),(.047,.331,1.1),STEEL,196)
                    if (i*3+side*k+k*5)%11<3:
                        m.box((x,8.766,z+.54),(.848,.438,.616),ZINC,147)
                        m.rod((x,8.981,z+.57),(x,9.03,z+.57),.232,BLACK,n=9)
                    if (i*7+k*5+side)%17==1:
                        m.box((x,8.963,z+3.11),(1.073,.116,.047),COOL if k%3 else AMBER,112,0,'Lamp')
                if k%4==3:
                    m.box((0,10.011,z+.123),(19.843,.059,.056),'ffb17c',51,0,'Lamp')
            for x in [-8.581,-4.62,4.62,8.581]:
                m.box((x,9.11,18.),(.273,1.745,36.),'605958',146)
            m.box((9.37,9.337,18.),(.718,.922,36.),IRON,182)
            for k in (-1,1): m.box((9.37+.23*k,9.878,18.),(.08,.34,36.),STEEL,202)
    m.save()


def fin():
    m=Foundry("Office7",.24)
    m.box((0,0,18),(18.77,18.71,36.),BLACK,165)
    for side in range(4):
        with m.local(rot=(0,0,side*pi/2)):
            glazing(m,(0,9.433,18.),18.92,36.,10,9,side*12,'a599ff')
            for j in range(-10,11):
                p=.19 if j%5==0 else .083
                y=9.477+.246*(.5+.5*cos(j*.829))
                m.box((j*.947,y,18.),(p,.981 if j%5==0 else .637,36.),'3e5061',210)
                if (j+side)%6==1:
                    m.box((j*.947,y+.343,18.),(.066,.051,35.93),'73bade',63,0,'Lamp')
            for k in range(9):
                m.box((0,9.582,k*4+.22),(18.88,.282,.35),'5e6263',155)
            m.box((9.757,9.767,18.),(.765,.731,36.02),STEEL,199)
    m.save()


def radiator():
    m=Foundry("Plant0",.118)
    for s in [-1,1]:
        m.box((s*1.173,0,.153),(.276,6.411,.341),STEEL,212,.038)
    m.box((0,0,1.414),(3.34,6.05,2.136),'61605f',196,.098)
    for j in range(3):
        y=1.977*(j-1)
        m.rod((0,y,2.424),(0,y,2.526),.913,BLACK,n=22)
        for k in range(8):
            with m.local((0,y,2.549),(0,0,k*TAU/8)):
                m.box((.49,0,.036),(.697,.22,.044),IRON,143)
        for rad in [.113,.447,.873]:
            m.hoop((0,y,2.634),rad,.032,STEEL,n=22)
        m.rod((0,y,2.565),(0,y,2.765),.181,STEEL,n=16)
    for side in [-1,1]:
        for j in range(13):
            m.box((side*1.668,0,.54+.138*j),(.12,5.761,.067),'2e3c48',209)
        m.box((side*1.666,-2.75,1.879),(.167,.177,.08),AMBER,93,0,"Lamp")
    m.save()

    m=Foundry("Plant1",.10)
    for x in [-1,1]:
        for y in [-1,1]:
            m.box((x*1.23,y*1.24,1.531),(.216,.223,3.06),IRON,189)
            m.rod((x*1.211,-1.229,.637),(x*1.211,1.227,2.915),.085,STEEL)
    m.profile((0,0,2.77),[(0,1.464),(.681,2.021),(4.017,2.021),(4.55,1.152)],'717371',179,n=24)
    for j in range(5):
        m.hoop((0,0,3.564+j*.819),2.029,.048,IRON,n=28)
    m.rod((0,0,7.294),(0,0,7.7),.612,IRON)
    m.tube([(0,0,3.262),(0,0,1.147),(.341,0,.747),(2.456,0,.747),(2.57,0,.39),(2.57,0,0)],.127,STEEL,182)
    m.save()


def tops():
    m=Foundry("Crown4",.186)
    m.box((0,0,.769),(19.306,19.28,1.558),'393f46',147)
    m.box((0,0,2.43),(17.574,17.547,2.43),IRON,202,.068)
    m.box((0,0,4.027),(13.811,13.81,2.228),BLACK,142)
    for j in range(4):
        with m.local(rot=(0,0,j*pi/2)):
            for n in range(6):
                m.box((0,8.841,1.671+n*.31),(17.628,.387,.128),STEEL,182)
            for n in [-1,1]:
                m.rod((n*8.872,8.907,1.72),(n*3.14,3.11,14.73),.238,STEEL,168,n=8)
                m.rod((n*9.015,9.031,1.67),(n*3.237,3.24,14.81),.071,BLUE,118,"Lamp",n=6)
    for h in [7.,11.,14.54]:
        size=8.873-(h-1.7)*.444
        m.box((0,0,h),(size*2,size*2,.207),IRON,182)
    m.hoop((0,0,14.798),2.691,.132,ROSE,146,"Lamp",n=24)
    m.save()
    m=Foundry("Crown5",.147)
    m.box((0,0,.64),(20.07,20.08,1.322),IRON,172,.063)
    for side in range(4):
        with m.local(rot=(0,0,side*pi/2)):
            m.box((0,9.975,1.487),(20.06,.23,.808),STEEL,204,.022)
            m.box((.86,10.125,.884),(17.991,.081,.182),'64b3d4',77,0,'Lamp')
            for j in range(11): m.rod(((j-5)*1.82,9.871,1.793),((j-5)*1.82,9.871,2.907),.037,IRON,n=6)
            for z in [2.129,2.912]:
                m.rod((-9.938,9.879,z),(9.941,9.879,z),.043,ZINC,n=7)
            m.bulb((9.87,9.872,2.938),.133,RED,176,"Beacon")
    m.box((-3.185,-2.115,3.702),(8.072,9.42,4.91),'444953',135,.061)
    for i in range(6):
        m.box((-3.161,2.636,2.152+i*.527),(7.431,.26,.212),STEEL,198)
    m.box((.873,5.276,1.871),(10.772,.791,1.194),ZINC,189,.122)
    m.save()

    m=Foundry("Spire",0)
    m.profile((0,0,0),[(0,2.04),(4.189,1.664),(5.089,.911),(18.61,.791),(21.949,.411),(28.571,.241)],IRON,196,n=14)
    for j in [-1,1]:
        for k in [-1,1]:
            m.rod((j*4.194,k*4.321,.018),(0,0,12.12),.132,STEEL,192,n=8,r2=.089)
            m.rod((j*2.473,k*2.57,8.418),(j*1.346,k*1.394,21.7),.087,STEEL,192,n=8)
            m.bulb((j*1.342,k*1.391,21.743),.151,RED,159,'Beacon',n=9)
    for i in range(3):
        z=8.396+i*4.624
        m.rod((0,0,z),(0,0,z+.27),3.-i*.48,IRON,n=20)
        m.hoop((0,0,z+.126),3.-i*.48,.09,COOL if i else RED,142,'Lamp',n=22)
    m.rod((0,0,28.564),(0,0,31.197),.158,STEEL,197)
    m.bulb((0,0,31.261),.308,'ff2113',214,"Beacon")
    m.save()


def ribbon():
    # Curved light ribbon made from discrete instrumented LED tiles.
    m=Foundry("Ribbon0",0)
    for i in range(32):
        with m.local(rot=(0,0,(i+.5)*TAU/32)):
            m.box((0,10.182,0),(2.021,.695,3.721),'1c2631',158)
            m.quad((0,10.542,0),X*2.101,-Z*3.347,WHITE,255,'Ticker',(.125,1),(i/8,0))
            m.box((.998,10.537,0),(.074,.103,3.643),IRON,178)
            for s in [-1,1]:
                m.box((0,10.511,s*1.785),(2.087,.156,.119),STEEL,173)
                m.box((0,10.601,s*1.811),(2.075,.029,.047),COOL,99,0,'Lamp')
    m.save()
    m=Foundry("Ribbon1",.126)
    for i in range(4):
        with m.local(rot=(0,0,i*pi/2)):
            m.box((0,10.034,0),(20.421,.668,3.623),IRON,193,.032)
            m.quad((0,10.391,0),X*20.641,-Z*3.23,WHITE,241,'Ticker',(1.28,1),(i*1.28,0))
            for s in [-1,1]:
                m.box((s*10.266,10.313,0),(.214,.331,3.765),STEEL,178)
                m.box((0,10.407,1.677*s),(20.919,.211,.121),BLACK,132)
                m.box((0,10.522,1.691*s),(20.802,.041,.059),AMBER,84,0,"Lamp")
    m.save()

    m=Foundry("Uplink0",.11)
    m.box((0,0,.238),(11.238,1.176,.671),BLACK,182)
    m.box((0,.056,2.265),(11.313,.813,3.991),IRON,171,.063)
    m.panel((-3.725,.477,2.258),3.713,3.71,'Crest')
    m.panel((1.911,.476,2.259),7.203,2.103,'Lintel')
    for x in [-5.27,-1.817,1.9,5.27]:
        m.rod((x,-.314,3.815),(x,-2.409,.053),.097,STEEL,n=8)
        m.rod((x,.493,0),(x,-2.527,.089),.099,IRON,n=8)
        m.bulb((x,.017,4.311),.086,RED,198,"Beacon")
    m.save()


def distant():
    # The background has a separate, analytic louvre and window shader. No costly room atlas.
    for index in range(4):
        m=Foundry("Distant"+str(index),0)
        col=[BLUE,AMBER,'93dcbe',ROSE][index]
        levels = [[(0,154.,9.96),(154.,180.,8.11)],
                  [(0,111.,9.966),(111.,156.,8.06),(156.,180.,5.52)],
                  [(0,180.,9.75)],[(0,167.,9.82),(167.,180.,7.461)]][index]
        for low,high,radius in levels:
            for k in range(4):
                with m.local(rot=(0,0,k*pi/2)):
                    count = round(radius*1.29)
                    m.quad((0,radius,(low+high)*.5),X*radius*2.,-Z*(high-low),col,255,"CityFar",
                           (count,round((high-low)/3.46)),(19*k,low))
            m.quad((0,0,high),X*radius*2.,Y*radius*2.,'313d48',174)
        if index==0:
            m.box((3.119,.5,183.1),(5.271,9.413,6.27),IRON,175)
            m.box((3.02,0.,187.218),(.842,.926,3.015),STEEL,198)
            m.box((3.02,0.,189.061),(.519,.518,.772),RED,136,0,'Lamp')
        elif index==1:
            for s in [-1,1]:
                m.box((s*3.84,0,185.21),(.629,.641,10.813),IRON,187)
                m.box((s*3.84,0,190.945),(.578,.564,.709),RED,211,0,'Beacon')
        elif index==2:
            for k in range(4):
                with m.local(rot=(0,0,k*pi/2)):
                    m.box((0,9.729,178.147),(19.613,.266,.567),COOL,116,0,'Lamp')
            m.box((0,0,181.67),(13.223,14.094,3.47),IRON,184)
        else:
            m.box((0,0,186.637),(.683,.687,13.312),IRON,186)
            m.box((0,0,193.65),(.56,.56,1.221),RED,156,0,"Beacon")
        m.save()
    m=Foundry("FogBank",0,False)
    m.panel((0,0,0),180.,87.,"Cloud")
    m.save()


def build():
    drum()
    brace()
    residential()
    fin()
    radiator()
    tops()
    ribbon()
    distant()
