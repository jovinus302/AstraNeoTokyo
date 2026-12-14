"""The facade kit, authored from the pavement datum, in metres."""
import random
from foundry import *
from shelter import canopies
import streetpaper


def shutter(m, x, width, z=1.28, height=2.55, y=-.19):
    m.box((x,y,z),(width,.114,height),'43525b',212,.018)
    for i in range(int(height/.092)):
        m.box((x,y+.064,z-height*.5+.065+.092*i),(width-.02,.029,.012),'747b7e',238)
    m.box((x,y+.075,z-height*.5+.031),(width,.06,.057),STEEL,222)


def counter(m,base,seed):
    rand = random.Random(473+seed)
    with m.local(base):
        m.box((0,-.17,.48),(3.44,.62,.95),'543426',61,.019)
        m.box((0,-.14,.965),(3.53,.78,.065),'ae7744',106,.012,'Timber')
        for i in range(22):
            m.box((i*.153-1.62,.158,.46),(.143,.021,.84),rand.choice([WOOD,'643621','82472e','844833']),67,.003,'Timber')
        m.box((0,.185,.861),(3.28,.019,.027),AMBER,94,mat="Lamp")
        for j in range(2):
            x = -1.35+j*2.56
            # Burners, cylindrical stock kettles with handles and ladles.
            # Enamel range, hob and cast-iron trivet with an open gap for each gas jet.
            m.profile((x,-.11,.998),[(0,.181),(.006,.193),(.016,.195),(.028,.193),(.052,.193),
                      (.072,.202),(.081,.2),(.085,.172),(.09,.168)],'24292c',198,n=28)
            m.hoop((x,-.11,1.022),.193,.0038,STEEL,207,n=27,detail=5)
            m.rod((x,.079,1.038),(x,.115,1.038),.025,BLACK,164,n=14)
            m.rod((x,.114,1.038),(x,.119,1.038),.021,STEEL,226,n=13)
            m.box((x+.001,.122,1.047),(.005,.007,.02),RUST,94,.001)
            for i in range(4):
                with m.local((x,-.11,1.071),rot=(0,0,i*TAU/4+.402)):
                    m.box((.163,0,.019),(.097,.024,.048),'2d3030',169,.006)
                    m.box((.187,0,.003),(.035,.041,.032),'414243',148,.005)
            for i in range(41):
                a=TAU*i/41
                with m.local((x+.155*cos(a),-.11+.155*sin(a),1.085),rot=(0,.6+.29*sin(a*5),a)):
                    m.profile((0,0,0),[(0,.004),(.008,.008),(.016,.006),(.032+.002*sin(a*15),.001)],
                              '4584ff',219,'Kettle',6)
            # Slightly elliptical stockpot, turned under the rim and held by four rivets.
            m.profile((x,-.11,1.11),[(0,.16),(.008,.178),(.021,.193),(.04,.208),(.064,.209),
                      (.266,.213),(.281,.215),(.289,.223),(.298,.224),(.306,.222),
                      (.307,.217),(.296,.211),(.275,.208),(.261,.206)],STEEL,234,n=34,caps=False)
            m.rod((x,-.11,1.375),(x,-.11,1.391),.209,'8a481d' if j==0 else '975b34',73,'Kettle',n=34)
            flakes=random.Random(seed+79*j+3027)
            for n in range(117):
                a=flakes.uniform(0,TAU)
                radius=flakes.uniform(.034,.194)
                c=(x+radius*cos(a),-.11+radius*sin(a),1.391+flakes.uniform(-.001,.001))
                if n<69:
                    r=flakes.uniform(.002,.012)
                    m.bulb(c,(r,r,r*.294),flakes.choice(['cca76e','966139','bb7838']),54,'Kettle',7,4)
                elif n<97:
                    m.hoop(c,flakes.uniform(.004,.008),.00194,flakes.choice(['4b672f','6b7a3d','9caa62']),69,n=8,detail=4)
                else:
                    with m.local(c,rot=(.257,.218,a)):
                        m.box((0,0,0),(.024,.013,.008),flakes.choice(['a17a4e','9d5133','d8b485','314231']),108,.0021)
            m.hoop((x,-.11,1.407),.222,.0053,ZINC,213,n=35)
            m.hoop((x,-.11,1.18),.208,.0023,'8a8f91',201,n=32,detail=5)
            m.hoop((x,-.11,1.162),.208,.0018,'696c71',193,n=32,detail=5)
            for k in (-1,1):
                m.box((x+.211*k,-.11,1.331),(.017,.139,.071),IRON,211,.0068)
                for s in (-1,1):
                    m.rod((x+.213*k,-.11+s*.044,1.33),(x+.244*k,-.11+s*.044,1.338),
                        .011,STEEL,208,n=11)
                    m.bulb((x+.215*k,-.11+s*.063,1.321),(.008,.008,.008),'b8a99b',233,'Works',9,6)
                m.tube([(x+.223*k,-.152,1.339),(x+.261*k,-.18,1.349),(x+.282*k,-.164,1.349),
                        (x+.282*k,-.056,1.349),(x+.261*k,-.04,1.349),(x+.223*k,-.068,1.339)],
                        .0128,BLACK,207,n=9)
                m.box((x+.281*k,-.11,1.349),(.036,.096,.029),'2c2622',164,.009)
            m.tube([(x-.11,-.145,1.358),(x-.15,-.115,1.596),(x-.156,-.126,1.655),(x-.134,-.138,1.664)],.009,ZINC,218)
            m.rod((x+.052,-.239,1.374),(x+.129,-.269,1.587),.014,'583f2c',116)
        for j in range(5):
            x = -.933+j*.406
            with m.local((x,rand.uniform(.041,.099),.998),rot=(0,0,rand.uniform(-.38,.27))):
                if (j+seed)%3==1:
                    # Lacquer trays, water glasses and a chopstick crock.
                    m.box((0,0,.01),(.277,.188,.02),'492a27',107,.008)
                    m.profile((-.076,.019,.021),[(0,.04),(.012,.042),(.118,.051),(.124,.047),(.116,.043)],BONE,87,n=16)
                    m.rod((-.076,.019,.143),(-.076,.019,.144),.041,'3e2520',46,n=12)
                    for n in range(8):
                        a=TAU*n/8
                        m.rod((-.076+.017*cos(a),.019+.017*sin(a),.128),(-.076+.066*cos(a),.019+.046*sin(a),.27+.033*sin(7*a)),.0037,'b18a56',76,n=6)
                    for q in range(2):
                        m.profile((.052,.041-.092*q,.021),[(0,.036),(.018,.038),(.099,.041),(.103,.037)],GLASS,103,'Glass',12)
                    continue
                c = rand.choice([BONE,'a05530','577281','6b342b','e6d4c4'])
                m.profile((0,0,0),[(0,.054),(.014,.056),(.027,.074),(.089,.109),(.115,.121),(.12,.116)],c,116,n=20)
                for z,r in [(.027,.075),(.102,.116),(.112,.121)]:
                    m.hoop((0,0,z),r,.0026,'31526c' if c==BONE else 'dbbc80',126,n=20,detail=4)
                m.rod((0,0,.11),(0,0,.116),.113,'8d4c1e',86,n=18)
                m.bulb((-.031,.025,.119),(.037,.043,.019),'e3d5a1',81,'Works',10,5)
                m.bulb((-.031,.032,.131),(.024,.021,.011),'fdb042',84,'Works',10,5)
                for n in range(13):
                    a=rand.random()*TAU
                    r=rand.uniform(.034,.08)
                    m.box((r*cos(a),r*sin(a),.117+rand.uniform(0,.009)),(.016,.012,.007),rand.choice(['405827','899b3b','d28222','385323']),59)
                with m.local((.033,-.064,.119),rot=(.15,0,-.35)):
                    m.box((0,0,.023),(.084,.005,.072),'29342a',98)
                for n in [-1,1]:
                    m.rod((-.113,.026+n*.005,.131),(.123,.074+n*.008,.129),.0035,'a47442',114,n=6,r2=.005)
            if j in (0,2,4):
                m.box((x,-.032,.953),(.289,.212,.05),'281912',82,.017)
        for j in range(12):
            x,y = rand.uniform(-1.,1.), rand.uniform(-.45,-.16)
            m.profile((x,y,1.0),[(0,.034),(.121,.034),(.16,.019),(.19,.016)],rand.choice([RED,AMBER,BONE,IRON]),124,n=7)
        for x in [-.81,.24,.99]:
            m.rod((x,.575,-.088),(x,.575,.618),.039,STEEL,217)
            m.profile((x,.575,-.102),[(0,.191),(.031,.194),(.041,.171),(.081,.08),(.098,.048)],IRON,211,n=24)
            m.hoop((x,.575,.184),.144,.014,STEEL,198,n=18)
            m.profile((x,.575,.615),[(0,.164),(.041,.206),(.094,.201),(.113,.186)],'8a2b26',84,n=18)


def shelf(m,x,y,width,light,rnd,kitchen=False):
    if kitchen:
        # Planked backing absorbs light behind the steam. Warm valances below
        # the shelves still pick out the cast glass and paper labels.
        m.box((x,y-.131,1.43),(width,.084,2.30),'633e31',85,mat='Timber')
        for j in range(19):
            m.box((x-width*.5+(j+.5)*width/19,y-.084,1.43),(width/19-.007,.015,2.3),
                  ('714d39','5e3931','492f27','724a35')[j%4],98,.002,'Timber')
    else:
        m.box((x,y-.131,1.43),(width,.084,2.30),light,44,mat='Lamp')
    for k in range(4):
        z = .503+k*.45
        m.box((x,y,z),(width,.31,.052),IRON,168,.009)
        m.box((x,y+.12,z-.023),(width*.95,.015,.025),light,91 if kitchen else 112,mat="Lamp")
        count = int(width/.138)
        for j in range(count):
            if rnd.random()<.095: continue
            px = x - width*.50 + (j+.5)*width/count
            h = rnd.uniform(.126,.327)
            col = rnd.choice(['47555d','956530','732637','355e4f','2c4e80','e39044','f3db86',RED,BONE])
            if j%3:
                m.profile((px,y,z+.028),[(0,.047),(.008,.052),(h*.63,.052),(h*.71,.046),(h*.83,.024),(h,.023)],col,148,n=12)
                m.rod((px,y,z+h+.015),(px,y,z+h+.041),.025,BLACK if j%4 else ZINC,185,n=9)
                m.rod((px,y,z+h*.25),(px,y,z+h*.64),.053,BONE,106,n=12)
                m.quad((px,y+.054,z+h*.443),X*.076,-Z*(h*.33),WHITE,175,'Menu',(.982,.991),(j+.008,k+.003))
            else:
                m.box((px,y+.05,z+.028+h*.5),(.107,.14,h),col,88,.004)
                m.quad((px,y+.122,z+.021+h*.548),X*.099,-Z*(h*.79),WHITE,171,"Menu",(.986,.982),(j+.007,k+.007))


def shop(index):
    """Nominal bay is 5 m wide by 4.25 m, plus a recessed commercial interior."""
    m = Foundry("Shop"+str(index),.49)
    rnd = random.Random(5901+index)
    trim = [WOOD,'2c4956','87443b','c8b4a0','535965','382c2b','243245','946357'][index]
    wall = ['4c3428','1f313c','605154','574c43','252f3c','423634','43535e','463233'][index]
    light = [AMBER,'c8ebf2','ffa363','ffd8a6','b3d8ff','ff7841','78c5ff','ffb669'][index]
    # Cast backing, set-back entrance and metal threshold.
    m.box((0,-1.43,2.12),(5,.25,4.24),wall,77)
    m.box((0,-.67,.048),(5,1.42,.096),IRON,133,.012)
    m.box((0,-.75,2.843),(4.75,1.61,.11),trim,109)
    m.box((0,-.50,3.51),(5,1.18,1.38),wall,121,.023)
    for sign in [-1,1]:
        m.box((2.407*sign,-.61,1.46),(.184,1.46,2.92),trim,143,.013,'Timber' if index in (0,2,5,7) else 'Works')
        m.box((2.404*sign,.126,1.52),(.126,.065,3.04),IRON,186,.009)
        m.box((2.401*sign,.17,.246),(.17,.073,.479),STEEL,194,.005)
        m.box((sign*2.38,.16,3.671),(.144,.17,1.04),IRON,194,.013)
    m.box((0,.11,4.118),(5.01,.21,.156),IRON,192,.014)
    for z in [2.67,2.79]:
        m.box((0,-.046,z),(4.77,.186,.094),trim,173,.015)
    for x in [-1.61,0,1.61]:
        m.box((x,-.544,2.748),(1.37,.129,.059),light,132,mat="Lamp")

    if index in (0,5,7):
        door = 1.914
        m.box((door,-.20,1.34),(.781,.144,2.65),trim,93)
        m.box((door,-.105,1.55),(.67,.051,1.95),light,56,mat="Lamp")
        for i in range(7):
            m.box((1.63+.092*i,-.058,1.53),(.037,.042,1.97),WOOD,86)
        for z in (.56,1.06,1.96,2.49):
            m.box((door,-.044,z),(.69,.062,.026),trim,115)
        m.box((1.504,-.22,1.33),(.119,.297,2.69),trim,97)
        # Backlit bottle rack and open kitchen.
        shelf(m,-.422,-1.01,3.74,light,rnd,True)
        m.rod((-2.31,-.608,2.554),(1.46,-.608,2.554),.015,STEEL,209)
        for j in range(6):
            px=-1.984+.396*j+.261*(j//2)
            blade=(j+index)%3
            stop=2.177+.096*sin(3*j)+.051*blade
            m.tube([(px,-.625,2.488),(px,-.628,2.565),(px,-.596,2.573),
                    (px,-.586,2.508),(px,-.61,2.48)],.005,STEEL,194,n=6)
            m.rod((px,-.61,2.49),(px,-.616,stop),.009,STEEL,176,n=8)
            m.rod((px,-.61,2.47),(px,-.612,2.331),.018,'633622',86,n=8)
            if blade==1:
                m.box((px,-.616,stop-.036),(.083,.009,.102),ZINC,191,.004)
            else:
                with m.local((px,-.619,stop-.05),(-pi*.5,.1*j,.26*j)):
                    m.profile((0,0,0),[(-.035,.025),(-.026,.044),(-.014,.059),(.008,.064),
                              (.012,.062),(-.009,.059),(-.024,.041),(-.026,.021)],
                              'a36f46' if blade else STEEL,198,n=16)
                    m.hoop((0,0,.009),.064,.003,STEEL,212,n=16,detail=5)
        counter(m,(-.43,.13,.101),index)
        for j in range(9):
            x = -2.12+j*.416
            h = rnd.uniform(.344,.597)
            with m.local((x,.053,2.615), (rnd.uniform(-.16,.07),.03*sin(j),0)):
                m.box((0,0,-h*.5),(.407,.03,h),trim,43,.007)
                if j%3:
                    m.quad((0,.016,-h*.45),X*.307,-Z*(h*.55),'dfbd89',57,'Menu',(.986,.981),(j+.006,index+.009))
                m.box((0,.018,-h+.066),(.398,.009,.015),BONE,52)
                if j%3==0:
                    m.hoop((0,.017,-h*.48),.103,.012,BONE,86,axis=Y,n=16)
                    m.box((0,.029,-h*.48),(.056,.015,.056),light,89)
        m.rod((-2.33,.133,2.63),(1.44,.133,2.63),.021,STEEL)
    elif index in (1,3,6):
        # Florid fluorescent shop. Gaps between mullions expose the stocked wall.
        shelf(m,-1.14,-.932,2.25,light,rnd)
        shelf(m,1.15,-.932,2.26,light,rnd)
        m.box((0,-.215,.26),(4.588,.403,.42),trim,166,.02)
        m.box((0,.015,.472),(4.59,.056,.041),STEEL,212)
        for j in range(6):
            x = -2.266+j*.905
            m.box((x,-.056,1.54),(.061,.117,2.25),STEEL,217,.008)
            if j<5 and j in (1,2):
                m.box((x+.451,-.083,.975),(.858,.034,1.064),GLASS,77,mat='Glass')
                m.panel((x+.451,-.059,1.086),.565,.602,"Menu",'e7e2c9',177)
                m.box((x+.45,.004,1.508),(.89,.05,.061),IRON,202)
                m.rod((x+.739,.048,.79),(x+.739,.048,1.219),.019,ZINC)
            if j<5:
                m.box((x+.447,-.054,2.433),(.876,.13,.397),light,65,mat="Lamp")
        for z in [.571,2.204]:
            m.box((0,.094,z),(4.63,.041,.064),light,139,mat="Lamp")
    elif index==2:
        shutter(m,1.069,2.31)
        m.box((-1.239,-.289,1.325),(2.053,.171,2.615),trim,117)
        for i in range(3):
            x = -1.912+i*.662
            m.box((x,-.19,1.596),(.567,.09,1.753),light,71,mat="Lamp")
            for k in range(5):
                m.box((x-.219+k*.108,-.102,1.606),(.016,.055,1.8),WOOD,110)
            for k in range(8):
                m.box((x,-.067,.75+k*.24),(.622,.028,.023),WOOD,145,mat='Timber')
    else:
        shutter(m,-.71,3.1)
        m.box((1.63,-.165,1.31),(1.33,.132,2.555),IRON,178,.01)
        m.box((1.63,-.065,1.684),(1.071,.066,1.099),GLASS,54,mat='Glass')
        for j in range(12):
            m.box((1.63,-.066,.29+.042*j),(1.01,.067,.014),BLACK,201)
        m.box((1.018,.026,1.33),(.03,.15,.298),ZINC,208)
        m.box((1.67,-.062,2.429),(.777,.055,.071),COOL,128,mat='Lamp')
    # Electrical looms, rain drip and utility meter.
    side = 1 if index%2 else -1
    x = side*2.292
    m.rod((x,.183,.022),(x,.183,4.213),.052,'615c53',215,n=12)
    for z in [.278,1.753,2.89,3.78]:
        m.rod((x,.183,z),(x,.183,z+.082),.067,STEEL,213,n=12)
    m.box((x-side*.087,.173,1.82),(.248,.189,.394),IRON,211,.014)
    m.box((x-side*.087,.271,1.88),(.19,.019,.131),BLACK,78)
    m.box((x-side*.105,.286,1.90),(.14,.021,.041),'98ffe5',37,mat='Lamp')
    for i in range(3):
        m.tube([(x-side*.15,.17,1.62),(x-side*.12,.26,1.485-.07*i),
                (x,.214,1.431-.09*i),(x+side*.026,.17,1.361-.07*i)],.009,BLACK)
    streetpaper.joinery(m,index)
    if index in (0,5,7):
        streetpaper.hangers(m)
    m.save()


def soffits():
    # Three 5 m by 3.6 m secondary storey modules with real returns and balcony structure.
    for index,col in enumerate(['6f6b66','343c50','854f43']):
        m = Foundry("Floor"+str(index),.48)
        m.box((0,-.36,1.8),(5,.57,3.6),col,107)
        m.box((0,-.103,.23),(5,.494,.46),IRON,134,.012)
        m.box((0,.02,.62),(4.984,.207,.348),col,106,.018)
        m.box((0,.052,3.21),(4.988,.236,.704),col,99,.009)
        m.box((0,.039,3.551),(4.99,.438,.107),STEEL,179,.009)
        for s in [-1,1]:
            m.box((s*2.389,0,1.71),(.204,.347,3.431),IRON,141,.013)
        m.panel((0,.009,1.811),4.60,2.093,"Rooms",col,255,(3,1))
        for x in [-2.288,-.763,.763,2.288]:
            m.box((x,.051,1.817),(.071,.173,2.097),IRON,172,.005)
        m.box((0,.104,2.536),(4.66,.076,.04),STEEL,189)
        if index!=1:
            m.box((0,.48,.32),(4.984,1.206,.16),col,141,.013)
            for k in range(25):
                m.box(((k-12)*.203,1.024,.825),(.025,.033,.98),STEEL if index==0 else BLACK,203)
            for h in [.473,1.269]:
                m.box((0,1.026,h),(4.957,.06,.059),IRON,211,.005)
            for s in [-1,1]:
                m.box((s*2.46,.584,.831),(.045,.981,.936),IRON,175)
        else:
            for k in range(8):
                m.box(((k-3.5)*.646,.127,1.713),(.029,.32,3.57),STEEL,203,.005)
            m.box((0,.168,3.15),(4.705,.062,.043),COOL,67,mat='Lamp')
        m.save()


def towers():
    # A slab of offices. Stacks can vary and step in without stretching all floors to the same height.
    for index,col in enumerate(['314053','384456','574f49','2e393c']):
        m = Foundry("Office"+str(index),.21)
        width = 20.
        levels = 10
        height = 36.
        m.box((0,0,height*.5),(width-.51,width-.51,height),col,119)
        for side in range(4):
            with m.local(rot=(0,0,side*pi/2)):
                n = (9,7,11,8)[index]
                m.panel((0,9.797,height*.5),19.605,height,"Rooms",[BLUE,COOL,AMBER,ROSE][index],255,(n,levels))
                for k in range(n+1):
                    x = -9.802+19.604*k/n
                    beam = .208 if k%3==0 or index==2 else .086
                    m.box((x,9.856,height*.5),(beam,.334,height),col,159)
                for k in range(1,levels+1):
                    z = k*3.6-.19
                    m.box((0,9.864,z),(19.93,.227,.44 if index!=1 else .228),col,184)
                    if index==1:
                        m.box((0,9.987,z+.149),(19.97,.144,.051),'747a80',209)
                if index==0:
                    for x in [-9.73,-5.48,9.73]:
                        m.box((x,10.03,18),(.247,.31,36),'3b4958',156)
                    m.box((-9.623,10.208,18),(.048,.034,35.85),'99d7ff',45,mat='Lamp')
                if index==2:
                    for x in [-6.23,6.23]:
                        m.box((x,9.998,18),(1.04,.442,36),col,136)
                        for j in range(4):
                            m.box((x+(j-1.5)*.261,10.232,18),(.056,.111,36),IRON,171)
                if index==3:
                    m.box((0,9.99,18),(3.79,.394,36),col,173)
                    for x in [-1.98,1.98]:
                        m.box((x,10.183,18),(.11,.109,36),'be4e42',71,mat='Lamp')
                m.box((9.812,9.84,18),(.39,.381,36),IRON,175)
        m.save()

    m = Foundry("Mass",.32)
    m.box((0,0,.5),(1,1,1),'333c4a',139)
    m.save()
    m = Foundry("Distant",0)
    for side in range(4):
        with m.local(rot=(0,0,side*pi/2)):
            m.panel((0,10.,90.),20.,180.,"Rooms","5c97b7",255,(9,48))
    m.box((0,0,180.08),(20.,20.,.17),IRON,122)
    m.box((0,0,184.44),(14.,12.,9.0),BLACK,111)
    m.box((1,2,190.22),(1,1,5.),IRON,175)
    m.box((1,2,193.),(.47,.47,.53),RED,174,mat='Lamp')
    m.save()

    for index in range(3):
        m = Foundry("Crown"+str(index),.25)
        colour = [BLUE,ROSE,AMBER][index]
        m.box((0,0,1.15),(20.2,20.2,2.36),IRON,168,.071)
        m.box((0,0,4.177),(15.1,13.77,4.54),GLASS,176,.079)
        for j in range(4):
            with m.local(rot=(0,0,j*pi/2)):
                for z in [1.89,2.162]:
                    m.box((0,10.121,z),(20.251,.12,.087),colour,102,mat='Lamp')
                m.box((9.71,9.71,2.513),(.51,.51,.51),BLACK,125)
                m.rod((9.71,9.71,2.738),(9.71,9.71,3.051),.213,RED,195,"Lamp")
                for k in range(6):
                    m.box((0,7.658,3.15+.441*k),(13.67,.467,.171),STEEL,178)
        if index!=1:
            for k in range(4):
                m.box((-3.53+(k%2)*7.,-3.03+(k//2)*6.,7.38),(5.5,4.83,1.85),IRON,205,.089)
                m.rod((-3.53+(k%2)*7.,-3.03+(k//2)*6.,8.28),(-3.53+(k%2)*7.,-3.03+(k//2)*6.,8.74),1.91,BLACK,151,n=32)
        else:
            m.box((0,0,10.11),(10.,9.,8.),BLACK,155,.07)
            for j in range(4):
                with m.local(rot=(0,0,j*pi/2)):
                    m.box((0,5.214,11.89),(10.465,.61,4.9),GLASS,169,.039)
                    for k in range(7):
                        m.box((0,5.536,10.1+k*.613),(10.18,.067,.104),colour,79,mat='Lamp')
        m.save()

    m = Foundry("Aerial",0)
    for j in range(3):
        with m.local(rot=(0,0,j*TAU/3)):
            m.rod((0,1.76,0),(0,.295,19.6),.111,STEEL,209,n=8,r2=.054)
            for i in range(9):
                r = 1.76-1.46*i/9
                r2 = 1.76-1.46*(i+1)/9
                m.rod((0,r,i*2.17),(.866*r2,-.5*r2,(i+1)*2.17),.061,IRON,n=6)
    m.rod((0,0,0),(0,0,24.7),.39,STEEL,r2=.109)
    for z in (9.,16.,19.37,24.8):
        m.rod((0,0,z),(0,0,z+.325),.208,RED,215,"Lamp")
    m.save()


def build():
    for i in range(8):
        shop(i)
    canopies()
    soffits()
    towers()
