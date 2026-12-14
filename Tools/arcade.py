"""After-hours retail. All dimensions in metres. Frames, lofts, glasswork and overhead iron."""
from foundry import *
from streetpaper import bill


def lightboxes():
    m = Foundry('Mural',.31)
    m.box((0,-.292,0),(10.41,.548,20.39),BLACK,169,.063)
    m.box((0,-.084,0),(10.24,.135,20.26),IRON,193,.044)
    m.panel((0,.009,0),10.,20.,'Mural')
    for s in (-1,1):
        m.box((5.129*s,-.036,0),(.154,.219,20.31),ZINC,167,.027)
        m.box((0,-.057,s*10.112),(10.39,.256,.18),STEEL,173,.019)
        for q in [-4,-2,0,2,4]:
            m.box((q,-.48,10.24*s),(.596,.39,.083),IRON,172,.034)
            m.box((q,-.286,10.24*s),(.503,.036,.051),COOL,133,0,'Lamp')
        for q in range(10):
            m.box((s*5.153,.077,q*2.-9.4),(.065,.021,.913),BLUE if s<0 else COOL,91,0,'Lamp')
        m.box((s*4.13,-1.03,0),(.312,.938,20.09),IRON,201)
        for i in range(-5,6):
            m.box((s*4.174,-1.32,1.92*i),(.173,2.38,.176),STEEL,172)
            m.rod((s*4.183,-.6,1.92*i-.87),(s*4.183,-2.14,1.92*i),.068,IRON)
    for q in range(-4,5):
        m.box((q*1.032,-.68,.051),(.104,.249,19.61),STEEL,192)
    for q in range(-7,8):
        m.box((0,-.829,q*1.324),(10.108,.146,.093),IRON,194)
    m.save()
    m = Foundry('Projection',0,False)
    m.panel((0,0,0),10.,20.,'Projection')
    m.save()

    # Steel and laminated glass skyway. The two faces carry different copy at run time.
    m = Foundry('Skyway',.4)
    for h in [-1.884,1.886]:
        m.box((0,0,h),(17.6,4.94,.39),IRON,157,.044)
        m.box((0,0,h+.184),(17.6,4.647,.146),BLACK,109,.04)
    for s in (-1,1):
        m.box((0,s*2,0),(16.98,.45,3.5),GLASS,89)
        for x in range(-8,9):
            m.box((x,s*2.336,0),(.09,.312,3.69),STEEL,210,.024)
            m.box((x,s, -2.19),(.131,2.712,.203),BLACK,180,.011)
        for z in [-1.616,-1.48,.48,1.446]:
            m.box((0,s*2.447,z),(17.19,.177,.083),ZINC,192,.016)
        for x in range(-4,5):
            m.rod((2*x-1,s*2.519,-1.761),(2*x+1,s*2.519,1.761),.074,ZINC,182)
        m.box((0,s*2.477,-1.113),(17.226,.162,.081),COOL,137,0,'Lamp')
        for x in [-6,-2,2,6]:
            m.box((x,s*1.119,-2.261),(2.74,.309,.173),STEEL,192,.036)
            m.box((x,s*1.117,-2.354),(2.58,.264,.055),COOL,174,0,'Lamp')
    m.save()


def neon(index):
    m = Foundry("Marquee"+str(index),.23)
    # Enamel disk with a bent glass return on each side and offset feed wires.
    m.rod((0,-.118,0),(0,.118,0),1.059,'272127' if index!=1 else '072d3a',170,n=48)
    for z in [-.5,.5]:
        m.box((-1.43,0,z),(1.17,.102,.105),STEEL,182,.02)
        m.box((-1.974,0,z),(.128,.34,.377),IRON,173,.017)
    m.tube([(-.919,0,-.382),(-1.092,0,-.647),(-1.372,0,-.683),(-1.741,0,-.423),(-2.11,.008,-.622)],.019)
    for side in [-1,1]:
        with m.local(rot=(0,0,pi if side<0 else 0)):
            body = ['ff2921','23ebff','fd9d31'][index]
            edge = ['ffaf54','ff3676','fff3b7'][index]
            m.hoop((0,.094,0),1.027,.038,STEEL,197,axis=Y,n=48)
            m.hoop((0,.149,0),.953,.026,body,187,'Neon',axis=Y,n=56)
            def bend(points,tint=body,thickness=.032,loop=False):
                m.tube([(x,.169,z) for x,z in points],thickness,tint,211,'Neon',n=7,loop=loop)
                for x,z in points[::max(2,len(points)//3)]:
                    m.rod((x,.106,z),(x,.153,z),.018,'281f22',119,n=6)
            if index==0: # A cut bowl and vapor
                for x in [-.304,0,.304]:
                    bend([(x+.044*sin(t*6.),.128+t*(.542-abs(x)*.369)) for t in [j/14 for j in range(15)]],edge,.027)
                bend([(-.718,-.019),(.71,-.019),(.66,-.178),(.491,-.39),(.223,-.525),(-.237,-.525),(-.526,-.37),(-.692,-.147)],body,.038,True)
                bend([(-.321,-.618),(.32,-.618)],edge)
            elif index==1: # Heron
                bend([(-.737,.334),(-.064,.065),(.23,.497),(.674,.57),(.457,.338),(.265,.27),(.082,-.279),(-.329,-.606),(-.197,-.24)],body,.036,True)
                bend([(-.511,.665),(.014,.378),(-.021,.235),(-.524,.51)],edge,.025)
                bend([(.267,-.412),(.649,-.284),(.386,-.62)],edge,.026)
            else: # Windmill
                for j in range(5):
                    with m.local(rot=(0,j*TAU/5,0)):
                        bend([(.067,.196),(.417,.641),(.078,.782),(-.149,.412)],body,.029,True)
                m.hoop((0,.184,0),.124,.03,edge,215,'Neon',axis=Y)
    m.save()


def crossing():
    m = Foundry("Signal",.24)
    # X points along the arm. The leading lens is visible from +Y.
    m.profile((0,0,0),[(0,.256),(.097,.241),(.164,.152),(1.08,.148),(1.19,.108),(5.981,.071)],'434c55',197,n=14)
    m.rod((0,0,5.48),(3.17,0,5.48),.073,STEEL,182,n=10)
    m.rod((0,0,5.916),(2.712,0,5.492),.024,STEEL,174,n=8)
    m.box((2.288,.063,5.137),(1.68,.274,.63),BLACK,141,.073)
    m.box((2.288,.211,5.137),(1.629,.073,.594),IRON,181,.031)
    for i,col in enumerate(['28ffbc','ffb937','ff1c16']):
        x = 1.778+.512*i
        m.rod((x,.229,5.137),(x,.286,5.137),.214,BLACK,104,n=20)
        m.rod((x,.286,5.137),(x,.304,5.137),.17,col,71+i*72,'Signal',n=24)
        for k in range(10):
            with m.local((x,.359,5.137),(0,(k-4.5)*pi/10,0)):
                m.box((0,0,.205),(.068,.317,.021),BLACK,140)
    m.box((.742,0,5.039),(.979,.207,.982),STEEL,180,.033)
    m.panel((.742,.115,5.039),.94,.942,'Crest')
    m.box((0,.179,1.218),(.244,.219,.419),RUST,112,.032)
    m.bulb((0,.29,1.239),.055,AMBER,127)
    for z in [1.914,2.027,3.856,4.274,5.818]:
        m.rod((0,0,z),(0,0,z+.053),.143,ZINC)
    m.save()

    m = Foundry('Strand',0)
    # A bowed braid, two strings and a longer, dark swaged wire.
    for i,h in enumerate([.86,1.002,1.271]):
        m.tube([(15*t,-i*.091+.039*sin(t*11.),-4.*t*(1-t)*h) for t in [k/38 for k in range(39)]],.014 if i else .037,BLACK,132,n=7)
    for i in range(15):
        t = (i+.5)/15
        z = -4.*t*(1-t)*.86
        m.rod((15*t,0,z+.034),(15*t,0,z-.444),.021,BLACK,142,n=7)
        m.box((15*t,-.062,z),(.066,.249,.103),IRON,194)
    m.save()

    m=Foundry('AdRack',0)
    m.box((0,-.04,0),(.902,.082,1.279),IRON,174,.024)
    m.box((0,.017,0),(.84,.057,1.219),BONE,78,.007)
    for i in range(3):
        for j in range(3):
            # Neighbourhood notices have pinned tops and loose bottom corners.
            x=-.257+i*.251+.016*cos(3*i+j)
            z=-.38+j*.378+.018*sin(i+2*j)
            t=(i-1)*.074+(j-1)*.061
            bill(m,(x,.052+.006*j,z),.229+.026*sin(i+j),.337+.024*cos(i-j),11*i+7*j,t,164,.022)
            m.rod((x,.054+.006*j,z+.133),(x,.069+.006*j,z+.133),.009,RUST,141,n=8)
    for j in range(6):
        bill(m,(.393-j*.152,.08,-.56+.043*cos(2*j)),.142,.079,8*j+12,.153*cos(j),124,.007)
    m.save()


def build():
    lightboxes()
    crossing()
    for i in range(3):
        neon(i)
