"""Mailbox shuttles, courier tenders and electric air cabs on out-of-plane lanes."""
from coachwork import *
import airfoil

PAINT='e5e9f1'
HOT='ff3627'
ICE='b7efff'


def nacelle(m,x,y,z,length,scale=1.):
    end=length*.5
    with m.local((x,y,z),scale=(1,scale,scale)):
        shell(m,[(-end,.196,-.228,.207,.033),(-end+.164,.239,-.282,.246,.019),
            (.29*length,.246,-.279,.231,.032),(end,.176,-.189,.166,.025)],IRON,171,'Enamel',.134,4)
        for k in [-1,1]:
            airfoil.shroud(m,end,k)
        for i in [-1,1]:
            for k in range(4):
                m.box((-.271+k*.097,i*.24,.017),(.052,.034,.208),BLACK,135,.012)
            m.box((-.24*length,.236*i,-.103),(.373,.031,.038),HOT,157,.011,'Lamp')
        for j in [end*.476,-end*.41]:
            m.rod((j,0,-.229),(j,0,-.314),.227,BLACK,123,n=15)
            m.hoop((j,0,-.312),.188,.019,BLUE,159,"Lamp",n=18,detail=5)
            for t in range(6):
                with m.local((j,0,-.315),(0,0,t*TAU/6)):
                    m.box((.088,0,0),(.151,.063,.015),STEEL,198)
            m.rod((j,0,-.311),(j,0,-.34),.062,ICE,130,'Lamp',n=12)


BLADE='111a22'


def ventral(m,l,w):
    m.box((-.102,0,-.306),(1.7*l,1.508*w,.367),BLADE,157,.143)
    for k in range(3):
        m.box((-.342,k*.41-.41,-.502),(1.33*l,.082,.095),IRON,194,.031)
    for x in [-.603*l,.533*l]:
        m.box((x,0,-.493),(.413,w*1.498,.123),STEEL,197,.061)
        m.box((x,0,-.563),(.149,w*.87,.019),COOL,130,0,"Lamp")
    m.box((0,0,-.557),(1.04,.916,.134),BLACK,169,.039)
    m.rod((0,0,-.617),(0,0,-.662),.367,IRON,178,n=20)
    m.rod((0,0,-.656),(0,0,-.669),.313,BLACK,173,n=20)
    m.hoop((0,0,-.67),.29,.024,BLUE,153,'Lamp',n=21)
    for j in range(14):
        with m.local((0,0,-.669),(0,0,TAU*j/14)):
            m.box((.18,.033,0),(.196,.042,.026),STEEL,207,.011)
    m.rod((0,0,-.662),(0,0,-.701),.095,ICE,169,'Lamp',n=11)


def craft(kind,l,w,y,level,arm):
    m=Foundry('Shuttle'+str(kind),0)
    bus=kind==1
    cargo=kind==2
    front=.52*l if bus else .405*l
    rear=-.811*l if bus else -.64*l
    height=1.243 if bus else .958
    shell(m,[(-l,.64*w,-.15,.44,.011),(-.84*l,.98*w,-.379,.541,.091),
        (-.397*l,w,-.433,.593,.111),(front,w,-.341,.537,.057),
        (.812*l,.868*w,-.278,.411,.124),(l,.486*w,-.156,.276,.117)],
        PAINT,73,"Enamel",.214,6)
    # The canopy travels with the hull even when a wake shortens in a bank.
    pane=Foundry('ShuttlePane'+str(kind),0,False)
    shell(pane,[(rear-.411,.691*w,.365,.448,.058),(rear,.909*w,.391,height-.061,.181),
        (rear+.496,.933*w,.351,height+.058,.155),(front-.36,.909*w,.343,height+.013,.191),
        (front,.89*w,.361,height-.114,.187),(.893*l,.622*w,.214,.352,.114)],
        '204155',96,"AirGlass",.101,4)
    pane.save()
    airfoil.bridge(m,kind,l,w,front,rear,height)
    shell(m,[(rear-.066,.476*w,height-.106,height-.037,.004),(rear+.375,.756*w,height-.009,height+.134,.117),
             (front-.318,.736*w,height-.084,height+.079,.11),(front+.037,.526*w,height-.131,height-.042,.013)],
             PAINT,88,"Enamel",.071,4)
    if bus:
        m.box((-.356,0,1.397),(3.155,1.191,.236),STEEL,217,.091)
        grille(m,-.563,0,1.517,2.237,17,.877)
        m.box((front+.104,0,1.186),(.314,1.169,.272),IRON,182,.054)
        m.quad((front+.263,0,1.194),-Y*1.066,-Z*.213,WHITE,217,'Lintel')
    if cargo:
        m.box((-1.314,0,.989),(3.136,w*1.92,1.217),'acb7af',195,.172,'Enamel')
        for k in range(6):
            m.box((-2.572+.491*k,0,1.58),(.093,w*1.691,.089),IRON,168,.031)
    for s in [-1,1]:
        if bus:
            for j in range(5):
                car_window(m,-3.022+j*1.218,.888*w*s,.827,1.041,.57,j*3+(1 if s>0 else 0))
        elif cargo:
            placard(m,-1.396,.971*w*s,1.028,2.335,.843,"Lintel")
            for x in [-2.681,.067]:
                m.box((x,w*.973*s,1.039),(.079,.091,1.161),STEEL,176,.022)
        else:
            m.rod((-.216,w*.878*s,.427),(-.39,w*.672*s,1.032),.056,BLACK,149)
            placard(m,-.761,w*.987*s,.268,1.169,.33,"Lintel","d1d1c9")
        m.tube([(front-.116,w*.714*s,height),(.51*l,.817*w*s,.784),(.918*l,w*.624*s,.318)],.031,IRON,172,n=7)
        m.tube([(-l*.782,w*.951*s,.41),(rear+.598,w*.969*s,.422),(front-.274,w*.961*s,.422),
                (l*.789,w*.816*s,.321)],.025,STEEL,202,n=6)
        # A keel above and split lifting arms beneath the cabin.
        m.rod((-l*.786,w*.629*s,.292),(-l*.936,w*.897*s,.957),.107,IRON,n=9,r2=.061)
        beacon(m,-.927*l,.908*w*s,.957,.179,.124,HOT,195)
        for k in [-1,1]:
            x=k*arm
            m.box((x,w*.978*s,level),(.845,2.16*(y-w+.082),.214),CHARCOAL,191,.065)
            m.rod((x+.309,w*.729*s,-.145),(x-.161,y*s,level-.072),.089,STEEL,201)
            nacelle(m,x,y*s,level,1.92 if bus else 1.434,1.04 if bus else 1.)
        m.box((-.13,w*s,-.044),(1.38*l,.04,.057),ICE if s<0 else AMBER,157,.014,'Lamp')
        m.box((.117*l,w*.886*s,.19),(.871,.14,.314),BLADE,161,.053)
        for k in range(4):
            m.box((.117*l+(k-1.5)*.165,w*.976*s,.181),(.093,.031,.186),STEEL,185,.009)
        m.bulb((l*.934,s*w*.517,.072),(.212,.187,.096),ICE,237,'Lamp')
        m.bulb((-l+.028,w*.517*s,.103),(.111,.151,.097),HOT,251,'Lamp')
        m.rod((-l*.918,w*.786*s,.243),(-l*.359,w*.99*s,.227),.025,AMBER,149,'Lamp')
        m.rod((l*.686,w*.934*s,.203),(l*.922,w*.636*s,.167),.023,ICE,184,'Lamp')
    airfoil.service(m,kind,l,w,y,level,arm)
    ventral(m,l,w)
    m.box((-l,0,.122),(.097,1.17*w,.448),BLACK,169,.043)
    for k in range(3):
        stripe(m,-l-.059,0,.007+.098*k,w*.977,.042,HOT,207 if k!=1 else 133)
    stripe(m,l+.014,0,.082,.894*w,.079,ICE,222)
    m.save()

    m=Foundry('Wake'+str(kind),0,False)
    for s in [-1,1]:
        # Two crossed sheets avoid the paper-thin edge of a fixed ribbon.
        for x,offset,z,width,d,c,a in [(-arm-(1.025 if bus else .797),y*s,level-.026,.496,12.91,HOT,255),
                                        (-l-.067,.517*w*s,.107,.272,5.21,'ffc78a',201),
                                        (arm-.53,y*s,level-.314,.317,7.33,'3cbdff',136)]:
            for axis in [Y,Z]:
                m.quad((x-d*.5,offset,z),-X*d,axis*width,c,a,'Wake')
    m.save()


CHARCOAL='35424c'


def spotlight():
    # Pivot at the trunnion. The barrel, gimbal and lens need to read even when the beam fades.
    m=Foundry('SearchBase',0)
    m.profile((0,0,0),[(0,.781),(.253,.781),(.361,.527),(1.189,.354),(1.229,.648),(1.393,.682)],IRON,202,n=21)
    for k in range(2):
        m.hoop((0,0,.863+k*.228),.487,.046,AMBER if k else STEEL,144,'Lamp' if k else 'Works',n=24)
    for s in [-1,1]:
        m.box((0,s*.563,1.704),(.364,.149,.966),STEEL,189,.049)
        m.rod((0,s*.374,2.076),(0,s*.731,2.076),.231,IRON,216,n=16)
    m.save()
    m=Foundry('SearchHead',0)
    m.profile((0,0,0),[(-.82,.34),(-.72,.41),(.537,.473),(.648,.52),(.875,.506)],CHARCOAL,183,n=24,axis=X)
    for j in range(6):
        m.hoop((-.651+.129*j,0,0),.427,.029,IRON,211,axis=X,n=19)
    m.hoop((.874,0,0),.471,.053,STEEL,219,axis=X,n=19)
    m.rod((.84,0,0),(.896,0,0),.427,ICE,249,'Lamp',n=22)
    m.save()
    m=Foundry('Shaft',0,False)
    for rise,radius,length,a in [(.405,6.917,103.338,161),(.34,3.529,88.261,107)]:
        # UV.x follows distance to the projector. Thin depth-tested shells approximate
        # forward scatter outside the finite volumetric grid.
        rings=[]
        n=180
        for x,r in [(0.,rise),(length,radius)]:
            rings.append(m.vertices([(x,r*cos(k*TAU/n),r*sin(k*TAU/n)) for k in range(n)]))
        for j in range(n):
            k=(j+1)%n
            f=(rings[0][j],rings[0][k],rings[1][k],rings[1][j])
            m.face(f,COOL,a,"Shaft",[(0,j/n),(0,(j+1)/n),(1,(j+1)/n),(1,j/n)],True)
    m.save()


def build():
    craft(0,2.992,.982,1.334,-.086,1.784)
    craft(1,4.671,1.147,1.625,-.073,2.836)
    craft(2,3.295,1.043,1.473,-.123,2.131)
    spotlight()
