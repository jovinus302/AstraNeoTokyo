"""Upper cars. Flight decks, lift ducts, cabin frames and baggage fittings."""
from coachwork import *

GUNMETAL='263341'
RELAY='e87034'
HOT='ff4541'
ICE='94e2ff'
COAT='cdd6dc'


def shroud(m,end,k):
    """The axial rim meets the original light ribbon 8 cm aft of the casing."""
    eye=ICE if k>0 else HOT
    with m.local((k*end,0,-.023),(0,0,0 if k>0 else pi)):
        m.profile((0,0,0),[(-.047,.195),(.021,.198),(.065,.19),(.084,.172),(.084,.144),(.058,.136)],
                  STEEL,188,"Works",n=22,caps=False,axis=X)
        m.rod((.012,0,0),(.061,0,0),.169,BLACK,n=19)
        m.hoop((.082,0,0),.161,.009,eye,187,'Lamp',X,22,5)
        m.hoop((.067,0,0),.112,.013,eye,145,'Lamp',X,20,4)
        m.rod((.047,0,0),(.077,0,0),.062,eye,224,"Lamp",n=16)
        m.rod((.074,0,0),(.087,0,0),.039,COOL if k>0 else 'ffe6bc',229,'Lamp',n=13)
        for j in range(11):
            with m.local(rot=(j*TAU/11,0,0)):
                # The short reflective vane sits in the throat behind two light pipes.
                m.box((.066,.09,-.024),(.012,.062,.018),IRON,174)
                if j%3:
                    m.box((.021,.193,0.),(.072,.018,.044),GUNMETAL,154)
        for xx in (-.174,-.306):
            m.profile((xx,0,-.006),[(0,.278,.237),(.019,.284,.247),(.036,.277,.238)],
                      IRON,197,n=12,caps=False,axis=X)


def pilot(m,x,y,z,role):
    with m.local((x,y,z)):
        # The lower half of the seat drops into the opaque sill.
        m.box((-.135,0,-.179),(.136,.404,.432),BLACK,171,.052)
        m.box((-.154,0,.037),(.093,.242,.148),GUNMETAL,164,.042)
        m.bulb((-.004,0,-.245),(.169,.236,.227),'4e6373',48,"Lamp",n=12,segments=6)
        m.rod((0,0,-.166),(.017,0,-.05),.074,GUNMETAL,n=10)
        m.bulb((.017,0,.005),(.114,.11,.129),COAT if role else 'a7c4d4',49 if role else 44,'Lamp',n=15,segments=9)
        m.bulb((.081,0,.014),(.092,.107,.076),'365d72',46,'Lamp',n=13,segments=7)
        m.tube([(.105,-.105,.027),(.165,-.04,.044),(.167,.041,.044),(.101,.107,.027)],.007,
               '98b9c4',112,'Lamp',n=5)
        for s in [-1,1]:
            m.rod((0,.092*s,0.),(0,.123*s,0.),.047,GUNMETAL,n=9)
            m.rod((-.007,.118*s,.009),(-.007,.129*s,.009),.028,RELAY,47,'Lamp',n=8)
            m.tube([(-.076,.14*s,-.221),(-.012,.129*s,-.076),(.092,.116*s,-.106),(.147,.074*s,-.241)],
                   .023,RELAY,163,n=6)
            m.rod((.018,.173*s,-.151),(.168,.214*s,-.281),.066,GUNMETAL,n=8)
            m.rod((.153,.211*s,-.273),(.367,.091*s,-.184),.057,GUNMETAL,n=8,r2=.047)
            m.bulb((.374,.088*s,-.177),(.052,.042,.049),BLACK,123,'Works',n=8,segments=5)
        m.hoop((.377,0.,-.189),.105,.014,BLACK,186,axis=X,n=14,detail=4)
        m.rod((.371,0.,-.198),(.485,0.,-.277),.037,STEEL,n=8)


def bridge(m,kind,l,w,front,rear,h):
    bus=kind==1
    x=front-.371
    z=h-.206
    pilot(m,x,.346,z,kind)
    if not bus:
        pilot(m,x,-.346,z-.033,0)
    else:
        m.box((x,-.311,z-.254),(.337,.381,.436),BLACK,163,.051)
        m.box((x+.045,-.311,z-.016),(.271,.364,.063),IRON,163,.015)
    # Dash, dim instrument banks and the light reflected in the roof liner.
    m.box((x+.586,0.,z-.226),(.323,1.322,.166),GUNMETAL,117,.039)
    for s in [-1,1]:
        m.box((x+.492,s*.336,z-.117),(.167,.416,.087),BLACK,152,.017)
        for j in range(4):
            c=ICE if j<3 else AMBER
            m.box((x+.406,s*.336+(j-1.5)*.082,z-.11),(.012,.062,.038),c,79-j*7,0,'Lamp')
        m.box((x-.086,s*.457,h-.036),(.49,.056,.024),'ffcd9f',97,.005,"Lamp")
    rail=front-.933
    if bus:
        m.box(((rear+rail)*.5,0.,.759),(rail-rear-.079,1.654*w,.814),GUNMETAL,144,.074)
    if kind==0:
        for s in [-1,1]:
            m.box((rear+.582,.36*s,.62),(.151,.494,.356),BLACK,162,.042)
            m.box((rear+.554,.36*s,.861),(.127,.264,.164),IRON,161,.038)
        m.box((rear+.151,0.,.572),(.216,1.33*w,.088),BLACK,196,.028)
        # Tinted horizontal heater strips across the rear light.
        for j in range(4):
            t=.238+j*.142
            m.rod((rear-.414+.41*t,-.586*w,.451+(h-.51)*t),
                  (rear-.414+.41*t,.586*w,.451+(h-.51)*t),.0038,IRON,154,n=5)
    # Slim metal seals, door pillars and rain channels over the front corners.
    for s in [-1,1]:
        m.tube([(front+.046,s*w*.71,h-.113),(front+.329,s*w*.727,h-.218),
                (.893*l,s*w*.624,.348),(.933*l,s*w*.539,.271)],.026,STEEL,202,n=6)
        m.tube([(front-.037,s*w*.743,h-.082),(front-.411,s*w*.779,h+.018),
                (rear+.497,s*w*.785,h+.068),(rear,s*w*.777,h-.063),
                (rear-.406,s*w*.683,.42)],.027,GUNMETAL,194,n=6)
        m.tube([(rail-.045,s*w*.925,.497),(rail,s*w*.929,.785),(rail+.051,s*w*.766,h+.021)],
               .043,GUNMETAL,173,n=6)
        m.tube([(front-.07,s*w*.892,.452),(front-.055,s*w*.867,h-.239),(front+.046,s*w*.726,h-.12)],
               .049,IRON,162,n=7)
        m.tube([(front-.126,s*w*.88,.479),(front-.043,s*w*.968,.417),(front-.076,s*w*.994,.064),
                (rail-.028,s*w*.999,.063),(rail-.047,s*w*.963,.441)],.012,GUNMETAL,166,n=5)
        m.box((rail+.231,s*w*.987,.303),(.214,.062,.051),STEEL,194,.011)
    # The centre divider and edge of the windscreen meet at the two real shell sections.
    m.rod((front,0.,h-.101),(.89*l,0.,.361),.021,IRON,182,n=7)
    m.rod((.836*l,-.606*w,.413),(.836*l,.606*w,.413),.025,GUNMETAL,156,n=7)


def service(m,kind,l,w,y,z,arm):
    # Roof luggage rails and the vent ribs make each service distinguishable from above.
    if kind==0:
        m.box((-.631,0,1.098),(1.523,1.125,.112),GUNMETAL,184,.04)
        m.box((-.631,0,1.154),(1.373,.987,.065),IRON,194,.032)
        grille(m,-.639,0,1.185,1.127,11,.714,base=BLACK)
        stripe(m,-1.417,0,1.098,.592,.051,AMBER,163)
        for s in [-1,1]:
            m.tube([(-1.667,.519*s,.991),(-1.41,.564*s,1.151),(-.421,.555*s,1.151),(.642,.541*s,1.066)],
                   .021,STEEL,183,n=7)
            m.rod((.119,.479*s,1.081),(.609,.456*s,1.059),.014,ICE,150,'Lamp',n=6)
        m.box((-1.418,0,.931),(.091,1.322,.039),BLACK,186,.013)
        m.rod((-1.779,-.201,.986),(-1.789,-.201,1.337),.014,IRON,173,n=7,r2=.006)
    elif kind==1:
        for s in [-1,1]:
            m.box((-.407,s*.578,1.491),(2.87,.061,.077),GUNMETAL,176,.017)
            m.box((-.407,s*.578,1.535),(2.481,.041,.012),ICE,118,0,"Lamp")
            m.box((-3.107,s*.591,1.353),(.616,.196,.138),IRON,183,.054)
            m.box((1.697,s*.639,1.356),(.533,.186,.109),IRON,183,.032)
        m.rod((-2.684,-.449,1.282),(-2.702,-.449,1.668),.017,STEEL,n=7,r2=.008)
    else:
        m.box((-2.849,0,.997),(.116,1.758,.987),IRON,188,.053)
        for s in [-1,1]:
            m.box((-2.914,.415*s,1.01),(.052,.791,.881),'798996',173,.026)
            m.rod((-2.958,.216*s,.626),(-2.958,.216*s,1.346),.026,STEEL,171,n=8)
            m.box((-2.974,.601*s,1.273),(.052,.237,.049),AMBER,134,.01,'Lamp')
            m.rod((-.08,s*.81,1.598),(-2.692,s*.81,1.598),.031,STEEL,n=8)
            m.box((-.292,s*.693,1.619),(.211,.092,.036),ICE,148,0,'Lamp')
    # Articulated-looking knuckles, slotted access covers and cable loops at the wing roots.
    for s in [-1,1]:
        for k in [-1,1]:
            x=arm*k
            m.rod((x,w*.764*s,z+.036),(x,(y-.165)*s,z+.036),.139,IRON,185,n=12)
            m.rod((x,y*s,z+.203),(x,y*s,z+.268),.144,GUNMETAL,178,n=12)
            m.hoop((x,y*s,z+.27),.114,.011,STEEL,189,n=18,detail=4)
            m.rod((x,y*s,z+.259),(x,y*s,z+.278),.064,ICE,127,'Lamp',n=12)
            for d in [-1,1]:
                m.box((x+.362*d,y*s,z+.224),(.269,.265,.044),BLACK,163,.016)
                for j in range(3):
                    m.box((x+.362*d+(j-1)*.068,y*s,z+.249),(.036,.24,.019),IRON,176)
            m.tube([(x-.189,w*.93*s,z+.117),(x-.225,(w+.105)*s,z+.183),
                    (x-.258,(y-.216)*s,z+.134),(x-.228,(y-.14)*s,z+.108)],.028,RELAY,175,n=6)
            m.box((x+.29,w*.984*s,z+.13),(.109,.126,.081),RELAY,176,.017)
        m.rod((.426*l,s*w*.896,.337),(.669*l,s*w*.861,.313),.026,STEEL,187,n=7)
        for t in range(3):
            m.box((.513*l+.088*t,s*w*.866,.287),(.043,.045,.095),AMBER if t==1 else BONE,168,.011)
        m.rod((-l*.818,s*w*.701,.54),(-l*.932,s*w*.892,.927),.014,ICE,117,'Lamp',n=6)
    # A projecting belly rail, insulated hose and alternating side markers.
    for s in [-1,1]:
        m.tube([(-l*.749,s*w*.619,-.371),(-.521*l,s*w*.694,-.517),(.539*l,s*w*.687,-.517),
                (.751*l,s*w*.649,-.324)],.028,IRON,172,n=6)
        m.box((0,s*w*.669,-.519),(.549,.074,.032),RELAY,179,.009)
        m.rod((-.117*l,s*w*.714,-.516),(.31*l,s*w*.714,-.516),.013,ICE,113,'Lamp',n=6)
