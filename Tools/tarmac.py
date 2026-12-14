"""A 2 a.m. fleet. Recessed wheel housings, opening seams, trim and hand-set running lamps."""
from coachwork import *
import saloon

BODY='f4f6f9'
CAB='cd983f'
BLADE='0b121b'
CHARCOAL='151d26'
MARK='a59b84'
REAR='ff281d'
HEAD='c8e9ff'


def wheel():
    # Local Y is the axle. Both faces have hub details so a turn never reveals an open shell.
    m = Foundry('Radial',0)
    black='15161b'
    m.profile((0,0,0),[(-.121,.204),(-.121,.248),(-.104,.291),(-.092,.31),(-.073,.317),
                     (.073,.317),(.092,.31),(.104,.291),(.121,.248),(.121,.204)],black,53,n=26,axis=Y)
    for a in [-1,0,1]:
        m.hoop((0,.049*a,0),.314,.0042,'080e13',43,axis=Y,n=28,detail=4)
    for s in [-1,1]:
        m.rod((0,.084*s,0),(0,.126*s,0),.203,CHARCOAL,183,n=27)
        m.rod((0,.126*s,0),(0,.134*s,0),.144,'333c42',171,n=23)
        for radius,thick,col in [(.212,.007,STEEL),(.186,.014,IRON),(.139,.008,BLACK),(.243,.004,'292a32')]:
            m.hoop((0,.129*s,0),radius,thick,col,172,axis=Y,n=26,detail=5)
        for i in range(10):
            with m.local(rot=(0,TAU*i/10,0)):
                m.box((.023,s*.146,.11),(.035,.016,.14),'99a1a5',221,.006)
                m.box((.003,s*.138,.131),(.016,.012,.105),STEEL,174,.003)
                if not i%2: m.rod((0,.142*s,.061),(0,.158*s,.061),.012,STEEL,n=6)
        m.rod((0,s*.136,0),(0,s*.156,0),.077,STEEL,204,n=18)
        m.rod((0,s*.156,0),(0,s*.162,0),.046,BLADE,167,n=15)
    m.save()


def chassis(m,long):
    length = 2.448 if long else 2.32
    m.box((0,0,.377),(length*1.96,1.408,.319),BLADE,118,.087)
    # Sills, bumpers and four continuous rounded wheel arches.
    for sign in [-1,1]:
        m.rod((1.454*sign,-.794,.317),(1.454*sign,.794,.317),.093,IRON,153)
        m.box((sign*(length+1.831)*.5,0,.477),(length-1.831,1.756,.433),BODY,51,.11,'Enamel')
        m.box((sign*(length-.147),0,.272),(.314,1.727,.116),BLADE,163,.043)
        m.box((sign*(length-.072),0,.231),(.221,1.36,.042),STEEL,202,.019)
    m.box((0,0,.483),(2.138,1.817,.417),BODY,51,.068,'Enamel')
    for s in [-1,1]:
        m.box((0,s*.87,.254),(2.064,.117,.116),BLACK,164,.028)
        m.box((0,s*.923,.308),(2.047,.019,.022),STEEL,206,.007)
        for j in [-1,1]:
            xc = 1.454*j
            m.box((xc,.669*s,.465),(.87,.046,.491),BLADE,61)
            # Reveal between the rotating tyre and the sheet metal.
            curve = []
            for k in range(19):
                t = k*pi/18
                curve.append((xc+.367*cos(t),s*.914,.337+.369*sin(t)))
            for k in range(18):
                a,b = curve[k:k+2]
                pts = [a,(a[0],a[1],.724),(b[0],b[1],.724),b]
                if s>0: pts.reverse()
                m.face(m.vertices(pts),BODY,73,'Enamel')
                m.face(m.vertices([a,b,(b[0],s*.678,b[2]),(a[0],s*.678,a[2])]),BLACK,135)
            m.tube(curve,.031,CHARCOAL,155,n=8)
            m.tube([(x,y*1.004,z+.023) for x,y,z in curve],.015,STEEL,202,n=6)
            m.box((xc-.36,s*.831,.233),(.027,.198,.191),BLACK,77,.006)
    return length


def doors(m,s,top=.953,tint=BODY):
    for x in [-1.061,-.137,1.019]:
        m.tube([(x,s*.906,.315),(x-.024,s*.913,.531),(x,s*.927,.782),(x+.015,s*.891,top)],.009,BLADE,158,n=5)
    for x in [-.893,.075]:
        m.box((x,s*.911,top-.117),(.189,.034,.062),BLACK,152,.018)
        m.box((x,s*.933,top-.108),(.172,.031,.036),STEEL,207,.013)
    m.box((0,.923*s,.384),(2.014,.026,.055),IRON,203,.009)
    m.box((0,.937*s,.409),(1.971,.011,.016),ZINC,201,.005)
    m.box((.901,s*.881,top+.067),(.134,.121,.091),BLACK,177,.033)
    m.rod((.901,s*.89,top+.04),(.927,s*1.012,top+.146),.04,CHARCOAL,173,n=9)
    m.bulb((.918,s*1.013,top+.153),(.081,.11,.067),tint,79,'Enamel',n=14,segments=8)
    m.bulb((.874,s*1.023,top+.156),(.026,.094,.052),GLASS,166,'Glass',n=10,segments=6)
    m.bulb((.948,s*1.088,top+.146),(.039,.028,.012),AMBER,126,'Optic' if s<0 else 'Lamp')


def plate(m,x,z):
    s = 1 if x>0 else -1
    m.box((x,0,z),(.042,.438,.206),BLACK,183,.013)
    m.box((x+s*.024,0,z),(.014,.405,.174),'d0d5bd',109,.006)
    m.quad((x+s*.033,0,z),-Y*.381*s,-Z*.153,'c9cfb3',86,'Lintel')
    for k in [-1,1]:
        m.rod((x,.183*k,z+.071),(x+.039*s,.183*k,z+.071),.009,ZINC,n=7)


def ends(m,l,kind):
    level = [.747,.76,.701][kind]
    # Ribbed aluminium radiator in a black reveal.
    m.box((l-.021,0,.588),(.104,1.142,.406),CHARCOAL,197,.048)
    for j in range(6):
        stripe(m,l+.037,0,.436+.052*j,.951,.021,STEEL,199,'Works')
    m.box((l+.032,0,.767),(.06,1.301,.112),BLADE,167,.026)
    stripe(m,l+.063,0,.788,1.229,.017,COOL,152)
    stripe(m,l+.063,0,.756,.313,.031,STEEL,211,'Works')
    for s in (-1,1):
        y=.683*s
        # Draw the wing all the way round the light bucket. The corner of
        # the bonnet tapers inboard before the edge of the glass.
        m.box((l-.158,s*.754,level-.041),(.361,.283,.282),BODY,65,.084,'Enamel')
        m.box((l-.097,s*.735,level-.104),(.249,.321,.106),BLADE,161,.047)
        m.box((l-.051,y,level),(.198,.438,.219),STEEL,187,.067)
        m.box((l-.035,y,level),(.174,.412,.194),BLADE,179,.059)
        m.box((l-.127,s*.899,level-.059),(.167,.024,.029),AMBER,156,.009,'Optic' if s<0 else 'Lamp')
        m.tube([(l-.305,s*.888,level+.046),(l-.124,s*.896,level+.047),
                (l-.043,s*.894,level+.041),(l+.016,s*.879,level+.03)],
                .01,STEEL,204,n=7)
        if kind==0:
            for j in range(2):
                d=(.624+.127*j)*s
                m.rod((l+.043,d,level),(l+.062,d,level),.065,STEEL,213,n=15)
                m.rod((l+.063,d,level),(l+.081,d,level),.053,HEAD,247,'Optic',n=16)
        else:
            stripe(m,l+.049,y,level+.046,.332,.037,HEAD,245,'Optic')
            stripe(m,l+.049,y,level-.019,.271,.027,HEAD,213,'Optic')
        stripe(m,l+.054,.819*s,level-.061,.084,.021,AMBER,164,'Optic' if s<0 else 'Lamp')
        m.box((l-.014,.704*s,.379),(.084,.256,.095),BLADE,149,.038)
        stripe(m,l+.035,.704*s,.396,.146,.018,'fff2c7',147)
        m.box((l-.434,s*.888,.772),(.166,.042,.041),AMBER,122,.013,'Optic' if s<0 else 'Lamp')
        m.box((-l+.141,s*.745,.713),(.324,.269,.333),BODY,66,.091,'Enamel')
        m.box((-l+.047,y,.733),(.213,.39,.276),BLADE,144,.061)
        for j in range(3):
            stripe(m,-l-.069,y,.659+.073*j,.282 if j!=1 else .327,.033,REAR,207 if j!=2 else 159,'Optic')
        stripe(m,-l-.073,y,.854,.179,.027,AMBER,113,'Optic' if s<0 else 'Lamp')
        m.box((-l+.214,s*.855,.802),(.35,.065,.051),REAR,176,.019,'Optic')
        m.box((-l+.235,s*.854,.706),(.286,.056,.036),RED,177,.013,'Lamp')
        m.box((-l+.027,.705*s,.368),(.077,.18,.047),'fa3732',126,.02,'Lamp')
    stripe(m,-l-.048,0,.814,1.331,.026,REAR,172,'Optic')
    stripe(m,-l-.041,0,.361,1.181,.036,STEEL,204,'Works')
    plate(m,l+.055,.47)
    plate(m,-l-.047,.574)


def sedan(kind):
    taxi = kind==0
    m = Foundry("Motor"+str(kind),0)
    l=chassis(m,False)
    shell(m,[(-l,.727,.564,.886,.029),(-2.191,.855,.493,.987,.048),(-1.802,.894,.682,.991,.036),
        (-1.492,.917,.7,.981,.056),(-1.109,.918,.674,.961,.067),(-.588,.917,.638,.949,.066),
        (.774,.918,.638,.942,.066),(1.152,.919,.699,.962,.057),(1.47,.918,.709,.961,.046),
        (1.862,.893,.65,.93,.041),(2.14,.862,.492,.878,.045),(l,.733,.483,.808,.025)],
        BODY,71,'Enamel',.109,5)
    height = 1.586 if taxi else 1.468
    r = -1.305 if taxi else -.994
    f = .568 if taxi else .386
    saloon.enclosure(m,taxi,f,r,height)
    shell(m,[(r-.233,.644,height-.132,height-.091,.004),(r,.716,height-.065,height+.036,.049),
        (-.553,.744,height-.043,height+.076,.051),(f-.191,.704,height-.063,height+.039,.037),
        (f+.052,.656,height-.095,height+.001,.067)],BODY,73,'Enamel',.059,5)
    for s in [-1,1]:
        doors(m,s)
        m.rod((f,s*.666,height-.039),(1.332,s*.791,.943),.044,BLACK,164)
        m.rod((f,s*.692,height-.019),(1.316,s*.816,.969),.024,STEEL,191)
        m.rod((r-.143,s*.691,height-.089),(-1.633,s*.847,.939),.099,BODY,58,'Enamel',11)
        m.rod((r+.181,s*.727,height-.091),(-1.153,s*.849,.93),.041,BLACK,164)
        for k in [-.029,.029]:
            m.rod((-.243+k,s*.729,height-.018),(-.157+k,s*.872,.913),.043,CHARCOAL,167)
        m.tube([(-1.72,s*.84,.961),(-1.031,s*.884,.962),(.681,s*.879,.941),(1.276,s*.836,.962)],
            .022,STEEL,194,n=6)
        m.tube([(r-.224,s*.689,height-.076),(r,s*.71,height-.012),(-.421,s*.743,height+.012),
                    (f-.116,s*.709,height-.008),(f,s*.683,height-.041)],.024,BLACK,174,n=6)
        if taxi:
            path=[(-2.108,.874),(-1.784,.896),(-1.439,.914),(-1.063,.917),(-.251,.922),
                  (1.212,.928),(1.764,.91),(2.036,.886)]
            ribbon(m,path,.791,.072,s,CAB,162,"Enamel")
            ribbon(m,path,.846,.014,s,'feca81',138,"Lamp")
            placard(m,.369,s*.919,.621,.454,.288,"Crest","a79d82")
        else:
            m.box((-.447,s*.712,height+.014),(1.131,.052,.029),STEEL,215,.011)
    if taxi:
        m.box((-.295,0,1.676),(.329,.686,.097),BLADE,196,.042)
        m.box((-.295,0,1.793),(.216,.681,.205),'ffd99f',143,.072,'Lamp')
        for side in [-1,1]:
            m.quad((-.295+.109*side,0,1.795),-Y*.519*side,-Z*.139,'dfc594',203,'Lintel')
            m.box((-.295,side*.341,1.793),(.139,.032,.143),AMBER,174,.013,'Lamp')
    else:
        m.box((-1.87,0,1.028),(.164,1.65,.066),BLACK,162,.032)
    ends(m,l,kind)
    m.save()


def courier():
    m=Foundry("Motor2",0)
    l=chassis(m,True)
    shell(m,[(-2.451,.793,.431,2.121,.064),(-2.368,.899,.56,2.199,.081),
        (-1.861,.91,.684,2.199,.085),(-1.099,.915,.696,2.199,.088),(-.313,.915,.61,2.196,.082),
        (.375,.923,.671,2.195,.084)],BODY,61,'Enamel',.121,4)
    # Short high cab and a white insulated cargo module with dark sliding-door runners.
    shell(m,[(.394,.911,.66,2.036,.083),(.66,.917,.66,2.053,.104),(1.431,.921,.695,2.021,.134),
        (1.586,.92,.696,1.917,.117),(2.238,.887,.56,1.157,.053),(2.441,.773,.417,.918,.029)],
        BODY,73,'Enamel',.143,6)
    shell(m,[(.613,.89,.937,1.935,.092),(1.456,.901,.938,1.924,.078),
             (1.613,.899,.925,1.89,.079),(2.27,.839,.927,1.127,.0)],
             '203542',78,'Glass',.059,4)
    for s in [-1,1]:
        pts=[(.639,.903*s,1.05),(.639,.811*s,1.892),(1.489,.814*s,1.905),(2.115,.881*s,1.196),(2.131,.899*s,1.051)]
        if s<0: pts.reverse()
        m.face(m.vertices(pts),'203344',66,'Glass')
        m.tube(pts,.026,BLACK,157,n=7,loop=True)
        m.box((1.188,s*.919,.811),(1.405,.052,.298),BODY,81,.019,'Enamel')
        m.bulb((1.832,1.031*s,1.401),(.069,.076,.146),BLADE,168,'Works',n=11,segments=8)
        m.tube([(1.989,s*.875,1.311),(1.864,s*1.048,1.319),(1.838,s*1.063,1.471)],.033,IRON,203)
        m.box((.741,s*.946,.899),(.189,.047,.067),BLACK,201,.019)
        m.box((-.986,.901*s,1.452),(2.544,.068,1.339),STEEL,215,.021)
        m.box((-.973,.935*s,1.473),(2.519,.034,1.251),'abb0aa',174,.011,'Enamel')
        for k in range(8):
            m.box((-2.132+k*.324,.957*s,1.467),(.023,.022,1.213),'7b8583',181,.007)
        placard(m,-.984,.949*s,1.507,2.023,.597,"Lintel","e2d7c7")
        m.box((-1.032,.965*s,.921),(2.327,.039,.062),AMBER,136,.013,'Lamp')
        m.box((.385,.872*s,1.416),(.075,.127,1.424),IRON,198,.031)
        m.rod((.438,.828*s,2.007),(.438,.895*s,1.049),.026,BLACK,169)
        m.rod((-2.478,.761*s,.887),(-2.478,.761*s,2.118),.052,STEEL,192)
        m.box((-2.464,.343*s,1.425),(.053,.667,1.35),BODY,71,.016,'Enamel')
        m.rod((-2.511,.09*s,.901),(-2.511,.09*s,2.058),.028,STEEL,194)
        for z in [1.059,1.736,1.901]:
            m.box((-2.502,.626*s,z),(.049,.288,.075),STEEL,199,.014)
        m.box((-2.462,.811*s,1.777),(.074,.048,.341),REAR,144,.011,'Lamp')
        m.rod((1.557,s*.794,1.954),(2.275,s*.839,1.103),.043,IRON,204)
        m.rod((2.204,s*.621,1.238),(2.164,s*.041,1.233),.02,BLACK,153)
        m.box((-.899,.709*s,2.234),(2.759,.061,.075),STEEL,185,.017)
        beacon(m,.234,s*.666,2.19,.179,.093,AMBER,119)
    m.quad((1.921,0,1.539),Y*1.616,V((-.779,0,.933)),'183447',93,'Glass')
    m.box((.017,0,2.281),(.709,1.223,.247),ZINC,178,.072)
    for h in [2.227,2.28,2.333]:
        stripe(m,.376,0,h,.966,.019,BLACK,116,"Works")
    ends(m,l,2)
    m.save()


def contact():
    # Localised soft occlusion over the wet pavement and dispersing spray behind the driven wheels.
    m=Foundry('Footprint',0,False)
    m.quad((0,0,.009),X*5.88,Y*2.86,WHITE,211,"Contact")
    for x in [-1.454,1.454]:
        for y in [-.81,.81]:
            m.quad((x,y,.012),X*.821,Y*.623,WHITE,117,"Contact")
    m.save()
    m=Foundry('Spume',0,False)
    for side in [-1,1]:
        for ax in [-1.454,1.454]:
            for k in range(3):
                d=1.23+.267*k
                rise=.381+k*.062
                a=V((ax-.038,.837*side,.037))
                b=V((ax-d,side*(.879+.191*k),rise*.466))
                w=V((0,.125*k*side,-rise))
                m.quad((a+b)*.5,b-a,w,'ffad85' if ax<0 else COOL,177,"Spume")
    m.save()


def build():
    contact()
    wheel()
    saloon.brush()
    sedan(0)
    sedan(1)
    courier()
