"""Roof service levels. Envelopes use the same 20 m square as the office kit."""
from foundry import *
from math import tan

ALLOY = '738799'
SLATE = '283645'
RUSTED = '756654'
BLUE_GLASS = '79d7ff'
GOLD_GLASS = 'ffc783'
EMBER = 'ff4a37'


def platform(m, z, radius, n=28):
    m.rod((0,0,z-.27),(0,0,z),radius,SLATE,184,n=n)
    for j in range(n):
        with m.local(rot=(0,0,j*TAU/n)):
            m.rod((0,radius-.136,z),(0,radius-.136,z+1.16),.041,ZINC,217,n=6)
            if j%7==0:
                m.rod((0,radius-.136,z+1.16),(0,radius-.136,z+1.376),.082,STEEL,207,n=7)
                m.bulb((0,radius-.136,z+1.41),.108,EMBER,158,'Beacon',n=8,segments=5)
    for h in (.48,1.128):
        m.hoop((0,0,z+h),radius-.136,.046,ALLOY,187,n=n,detail=5)


def gallery(m,z,radius,panes,colour,level,offset=0):
    # Tall unitized glazing. Corners are held between actual aluminium mullions.
    width = radius*2*tan(pi/panes)
    m.rod((0,0,z-.08),(0,0,z+3.41),radius*.978,SLATE,161,n=panes)
    for j in range(panes):
        with m.local(rot=(0,0,(j+.5)*TAU/panes)):
            m.quad((0,radius,z+1.696),X*(width+.011),-Z*3.305,colour,level,'Lounge',(1,1),(j,offset))
            m.box((.5*width,radius+.063,z+1.72),(.127,.318,3.512),ALLOY,206,.029)
            m.box((0,radius+.077,z+2.81),(width,.144,.123),STEEL,198,.021)
            if j%4==0:
                m.box((0,radius+.061,z+.378),(width,.19,.104),GOLD_GLASS,92,0,'Lamp')
    m.profile((0,0,z),[(3.331,radius+.143),(3.538,radius+.427),(3.914,radius+.508),
                        (4.03,radius+.292)],STEEL,203,n=panes)
    m.hoop((0,0,z+3.71),radius+.509,.047,colour,116,'Lamp',n=panes,detail=5)


def lantern():
    # New public floor over the lift core of a round tower. Its curved supports
    # and eccentric crown continue the radial light rings down at the parapet.
    m=Foundry("LanternDeck",.14)
    m.profile((0,0,0),[(-.62,5.394),(1.691,5.816),(2.589,8.014),(2.993,8.606),
                        (3.311,8.666),(3.75,7.893)],SLATE,168,n=40)
    for z,r in [(1.351,5.78),(2.685,8.168),(3.236,8.671)]:
        m.hoop((0,0,z),r,.083,BLUE_GLASS,116,'Lamp',n=48,detail=6)
    for i in range(16):
        with m.local(rot=(0,0,i*TAU/16)):
            m.rod((0,5.1,-.389),(0,8.51,3.037),.136,ALLOY,204,n=8)
            m.rod((0,5.3,-.408),(0,8.69,3.073),.049,GOLD_GLASS,105,'Lamp',n=6)
    gallery(m,3.648,7.939,36,GOLD_GLASS,231)
    gallery(m,7.641,6.63,30,'ffd39c',221,4)
    platform(m,11.776,7.217)
    m.profile((0,0,0),[(11.71,4.94),(12.842,4.248),(13.923,3.703),(14.627,2.064)],IRON,194,n=32)
    m.hoop((0,0,13.771),3.815,.082,GOLD_GLASS,133,'Lamp',n=32)
    # A crescent of stainless wings with a lower return on the lee side.
    rim=[]
    stays=[]
    for i in range(16):
        a=(i+.3)*TAU/16
        h=2.287+10.31*(.5+.5*sin(a))**1.65
        with m.local(rot=(0,0,a)):
            a0=V((0,6.04,11.78))
            b0=V((.515,5.93,11.78+h*.639))
            c0=V((1.294,4.565,11.78+h))
            rim.append(m.transform @ c0)
            stays.append(m.transform @ b0)
            m.tube([a0,b0,c0],.143,ALLOY,211,n=8)
            m.tube([a0-X*.418,b0-X*.406,c0-X*.169],.086,STEEL,195,n=7)
            for start,end in [(a0,b0),(b0,c0)]:
                width = .397 if start==a0 else .311
                pts=[start-X*width,start,end,end-X*width]
                m.face(m.vertices(pts[::-1]),'72929f',187)
                m.face(m.vertices([p-Y*.036 for p in pts]),SLATE,156)
            m.tube([a0+Y*.17,b0+Y*.17,c0+Y*.17],.066,BLUE_GLASS,119,'Lamp',n=7)
            m.rod((.019,3.174,12.613),b0,.061,STEEL,206,n=7)
            if i in (2,4,6):
                m.bulb(c0,.174,EMBER,185,'Beacon',n=9,segments=6)
    m.tube(rim,.101,STEEL,207,n=7,loop=True)
    m.tube([v-Z*.141 for v in rim],.042,'f8ae73',127,'Lamp',n=6,loop=True)
    m.tube(stays,.094,SLATE,209,n=7,loop=True)
    for i in range(0,16,2):
        m.rod(stays[i],rim[i+1],.048,ZINC,192,n=6)
    m.rod((0,0,14.614),(0,0,20.487),.394,SLATE,191,n=12,r2=.118)
    m.bulb((0,0,20.551),.176,RED,183,'Beacon',n=10)
    m.save()


def exchange():
    # The exchange roof replaces a generic box. Louvres, a sloped clerestory,
    # glazing and pipe galleries distinguish it from an empty mechanical floor.
    m=Foundry("Exchange",.23)
    m.box((0,0,.79),(20.139,20.083,1.616),SLATE,156,.14)
    m.box((0,0,4.114),(16.303,16.314,5.411),SLATE,179,.197)
    for j in range(4):
        with m.local(rot=(0,0,j*pi/2)):
            m.box((0,9.993,1.412),(20.07,.24,.238),STEEL,201)
            m.box((1.142,10.137,1.431),(17.618,.091,.104),'ffd696',106,0,'Lamp')
            m.quad((0,8.206,4.152),X*16.164,-Z*4.063,'95dbff',196,'Lounge',(7,1),(j*8,1))
            for i in range(8):
                m.box((-8.105+i*2.309,8.314,4.127),(.162,.451,4.814),ALLOY,202)
            for k in range(3):
                m.box((0,8.486,5.811+k*.282),(16.679,.267,.126),STEEL,177)
            m.box((0,8.688,6.694),(17.361,.153,.098),ROSE,118,0,'Lamp')
            m.box((0,8.32,6.516),(17.456,.586,.634),IRON,176,.063)
            for x in [-9.476,9.476]:
                m.rod((x,9.673,1.581),(x,9.673,3.138),.087,ALLOY,193,n=8)
                m.bulb((x,9.673,3.192),.173,RED,169,'Beacon',n=8)
            for z in [1.98,2.687]:
                m.rod((-9.729,9.725,z),(9.704,9.725,z),.055,STEEL,n=7)
    m.box((0,0,6.846),(17.66,17.66,.359),IRON,187,.062)
    m.box((1.714,-.627,8.792),(8.292,11.113,3.631),SLATE,167,.061)
    # Clear the louvers with a framed plinth for a communications mast.
    for x in [-1.419,4.841]:
        for y in [-3.81,3.753]:
            m.box((x,y,11.62),(.226,.24,2.439),ALLOY,199)
    m.box((1.714,0,12.861),(7.532,8.119,.341),IRON,198,.073)
    for s in [-1,1]:
        for j in range(8):
            m.box((1.714+s*4.223,-.644,7.417+j*.366),(.166,10.781,.174),ALLOY,202)
        m.rod((-7.104,6.742*s,7.029),(-7.104,6.742*s,13.),.093,STEEL,211,n=7)
        m.rod((-7.104,6.742*s,13.),(-3.619,4.441*s,7.029),.049,ZINC,203,n=6)
        m.rod((-7.09,6.739*s,11.69),(-7.09,6.739*s,13.),.157,BLUE_GLASS,129,'Lamp',n=7)
        m.box((1.971,s*5.629,11.152),(7.091,.869,1.279),BLACK,148,.041)
    for k in range(6):
        with m.local((1.782,-4.163+k*1.361,10.6),(0,.245,0)):
            m.box((0,0,.996),(7.263,1.194,.071),GLASS,111,.016,'Glass')
            m.box((0,.643,1.031),(7.513,.116,.118),STEEL,213)
            m.box((0,.644,1.107),(6.845,.047,.034),COOL,86,0,'Lamp')
    for k in range(3):
        m.tube([(-5.832,7.47-k*.381,7.124),(-2.731,7.47-k*.381,7.124),(-1.998,6.785-k*.381,7.124),
                (-1.966,5.424,7.124+k*.113)],.173,ALLOY,191,n=9)
    m.save()


def mast():
    # A paired radar and repeater assembly on its own lifting cradle.
    m=Foundry('Mast0',.08)
    m.box((0,0,.45),(6.86,6.61,.97),IRON,167,.117)
    for side in (-1,1):
        x=side*2.361
        height=23.511+side*3.616
        m.rod((x,0,.681),(x,0,height),.641,IRON,164,n=10,r2=.182)
        for j in (-1,1):
            m.rod((.21,j*2.942,.73),(x,0,height*.637),.092,ALLOY,203,n=7)
            for n in range(5):
                z=n*2.949+.96
                m.rod((x,j*1.296,z),(x,-j*1.296,z+2.949),.063,STEEL,194,n=6)
            m.rod((x,j*1.296,.71),(x,j*1.296,15.884),.078,ZINC,192,n=7)
        for z in [4.8,10.431,15.714]:
            platform_half=1.796
            m.box((x,0,z),(1.971,platform_half*2,.254),STEEL,185,.043)
            m.box((x+side,0,z),(.071,platform_half*2,.12),GOLD_GLASS,127,0,'Lamp')
        m.rod((x,0,height),(x,0,height+6.842),.117,ZINC,197,n=7)
        m.bulb((x,0,height+6.936),.266,EMBER,207,'Beacon',n=9)
        m.box((x,0,height-2.731),(.72,.731,2.842),RUSTED,169,.037)
        m.box((x+.38*side,0,height-2.659),(.107,.731,2.824),EMBER,119,0,'Lamp')
        with m.local((x,1.312*side,12.922),(-.384*side,0,.31*side)):
            m.rod((0,-1.42*side,-.619),(0,.266*side,0),.298,IRON,161)
            m.profile((0,0,0),[(-.238,1.301),(-.19,1.777),(.126,2.219),(.384,2.323)],
                      ZINC,172,n=22,axis=Y*side)
            for i in range(3):
                with m.local(rot=(0,TAU*i/3,0)):
                    m.rod((0,side*.384,2.196),(0,side*1.591,0),.048,STEEL,173,n=6)
            m.bulb((0,side*1.652,0),.231,'c2834b',122,'Lamp',n=9)
    for j in range(5):
        m.rod((-2.37,0,2.741+j*3.134),(2.37,0,3.61+j*2.83),.139,ALLOY,209,n=7)
    m.save()


def build():
    lantern()
    exchange()
    mast()
