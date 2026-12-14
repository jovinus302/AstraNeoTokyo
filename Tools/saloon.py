"""Separate transparent, wipeable glazing and an occupied retro-future cabin.

Forward X, driver seated on local +Y. The lower edge of the screen and
both wiper bearings use the datum in RainRoads.cpp.
"""
from faces import *

SEAT='2f3034'
DASH='151b21'
MAT='27222a'
TRIM='6b7580'
MOON='7ba3bc'


def seat(m,x,y,z,rear):
    s=-.073 if rear else .057
    with m.local((x,y,z),(0,-.129+s,0)):
        m.box((0,0,0),(.176,.532,.439),SEAT,79,.079)
        for j in (-.21,.211):
            m.box((.077,j,.012),(.098,.111,.385),MAT,91,.039)
            m.rod((0,.451*j,.187),(0,.451*j,.27),.013,STEEL,197,n=8)
        m.box((0,0,.319),(.155,.308,.173),SEAT,84,.063)
        for j in range(6):
            m.box((.087,0,-.13+.057*j),(.013,.267,.008),'4c4b4b',92,.002)


def chauffeur(m,taxi,height):
    # Seat-to-eye height, shoulder slope, hands cupping both sides of the rim.
    chin=height-.342
    chest=chin-.096
    skin=SKINS[0 if taxi else 3]
    fabric='303844' if taxi else '5a5153'
    y=.382
    with m.local((.216,y,chin),(.0,.067,.033 if taxi else -.07)):
        portrait(m,0 if taxi else 4)
    shape(m,[(chest-.307,.121,.191,.127,y),(chest-.133,.142,.179,.127,y),
             (chest-.04,.141,.213,.102,y),(chest+.011,.123,.198,.123,y),
             (chest+.052,.091,.103,.154,y)],fabric,196,19)
    shape(m,[(chest+.026,.061,.063,.17,y),(chin+.061,.054,.067,.19,y)],skin,172,16)
    shape(m,[(chest+.019,.11,.102,.15,y),(chest+.061,.097,.096,.159,y),
             (chest+.073,.089,.087,.161,y)],'b0a99e',205,18)
    centre=V((.583,y,1.066))
    n=V((.901,0,-.433)).normalized()
    m.hoop(centre,.188,.016,DASH,165,axis=n,n=28,detail=8)
    m.rod(centre,centre+.166*n,.041,BLACK,148,n=10)
    m.rod(centre-.033*n,centre+.017*n,.073,MAT,78,n=14)
    for s in (-1,1):
        shoulder=(.133,y+s*.176,chest-.032)
        elbow=(.282,y+s*.256,.978)
        palm=centre+V((.023,.177*s,.05))
        soft(m,shoulder,(.087,.067,.08),fabric,193,n=11)
        m.rod(shoulder,elbow,.071,fabric,194,FIBRE,14,.057)
        m.rod(elbow,palm,.064,fabric,194,FIBRE,14,.038)
        soft(m,palm,(.044,.031,.048),skin,169,n=11)
        m.rod(centre,centre+V((0,.182*s,0)),.023,IRON,206,n=8)
    m.tube([(.03,.65,chest+.093),(.176,.561,chest+.021),(.267,.337,chest-.109),
            (.271,.164,chest-.241)],.021,BLACK,105,n=7)
    if taxi:
        m.box((.772,-.014,1.079),(.237,.289,.149),DASH,116,.018)
        m.box((.651,-.014,1.08),(.012,.237,.078),'f4904d',78,.003,'Lamp')
        for j in range(5):
            m.box((.646,-.112+.044*j,1.069),(.009,.029,.034),'563322',191)


def enclosure(m,taxi,f,r,height):
    # Lower the trim around the real aperture. The interior stays part
    # of the opaque Nanite shell. Only the panes use translucency.
    shade=Foundry('Windscreen'+str(0 if taxi else 1),0,False)
    h=height-.048
    for s in (-1,1):
        for x,level,rear in [(-.164,height-.551,False),(-1.042,height-.583,True)]:
            seat(m,x,.381*s,level,rear)
        m.box((-.181,.786*s,.95),(1.808,.109,.122),MAT,105,.044)
        m.box((.074,.735*s,.997),(.31,.069,.034),TRIM,187,.011)
        m.tube([(.749,.68*s,1.003),(.817,.681*s,1.033),(.956,.693*s,1.021)],.016,TRIM,174)
        m.box((.094,.623*s,height-.072),(.286,.063,.058),IRON,136,.015)
    m.box((-.367,0,.969),(1.529,1.354,.069),MAT,103,.027)
    m.box((.935,0,.976),(.678,1.493,.102),DASH,114,.042)
    m.box((.827,.376,1.038),(.193,.435,.088),SEAT,148,.032)
    m.box((.747,.376,1.051),(.046,.39,.041),MOON,122,.012,'Lamp')
    m.box((-.29,0,height-.069),(.217,.304,.058),DASH,103,.013)
    m.box((-.29,0,height-.101),(.141,.201,.026),'ffd4a1',42,.007,'Lamp')
    m.rod((f-.05,0,h), (f+.024,0,h-.117),.013,BLACK,n=7)
    m.box((f+.022,0,h-.139),(.054,.289,.082),BLACK,177,.019)
    m.box((f-.008,0,h-.139),(.009,.269,.063),MOON,192,.003)
    m.box((-1.343,0,.982),(.506,1.456,.099),SEAT,98,.04)
    m.box((-1.479,0,1.041),(.123,.439,.03),'ff4124',116,.009,'Lamp')
    chauffeur(m,taxi,height)

    def pane(fn,rows,cols,reverse,code):
        a=None
        for j in range(rows+1):
            v=j/rows
            p=shade.vertices([fn(i/cols,v) for i in range(cols+1)])
            if a is not None:
                for i in range(cols):
                    inds=[a[i],a[i+1],p[i+1],p[i]]
                    uv=[(i/cols,v-1/rows),((i+1)/cols,v-1/rows),((i+1)/cols,v),(i/cols,v)]
                    if reverse:
                        inds.reverse()
                        uv.reverse()
                    shade.face(inds,WHITE,code,"AutoPane",uv,True)
            a=p
    def fore(u,v):
        k=u*2.-1.
        bow=(1.-k*k)
        return (1.32+(f-1.32)*v+.018*bow,(.793-.121*v)*k,.971+(h-.971)*v+.009*bow)
    def aft(u,v):
        k=u*2.-1.
        bow=1.-k*k
        return (-1.739+(1.739+r-.187)*v-.031*bow,(.803-.119*v)*k,.949+(h-.059-.949)*v+.017*bow)
    pane(fore,8,18,False,32 if taxi else 61)
    pane(aft,5,10,True,105)
    # Thin demister traces, seals, header rails and lower cowl.
    for j in range(1,9):
        m.tube([aft(k/8,j/9) for k in range(9)],.0018,'8e6044',167,n=4)
    for fn in [fore,aft]:
        for side in (0,1):
            m.tube([fn(k/12,side) for k in range(13)],.029,DASH,155,n=7)
            m.tube([fn(side,k/8) for k in range(9)],.028,BLACK,155,n=7)
    for s in (-1,1):
        def sidepane(u,v):
            start=-1.667+v*(1.667+r-.164)
            end=1.327+v*(f-1.327)
            x=start+u*(end-start)
            k=1.-(2*u-1.)**2
            y=(.815+.064*k)*(1.-v)+(.685+.041*k)*v
            z=.951+v*(h-.97+.034*k-.035*(1.-u)**5)
            return x,s*y,z
        pane(sidepane,5,16,s>0,188)
        for j in (0,1):
            m.tube([sidepane(k/16,j) for k in range(17)],.021,BLACK,158,n=8)
        for i in [0,1]:
            m.tube([sidepane(i,k/8) for k in range(9)],.023,SEAT,144,n=7)
    shade.save()


def brush():
    # X runs along the wiping arm. Z is the normal out of the glass.
    m=Foundry('Wiper',0)
    m.rod((0,0,-.02),(0,0,.026),.027,BLACK,163,n=9)
    m.tube([(0,0,.019),(.059,.004,.039),(.134,.006,.037),(.43,0,.028)],
           .009,DASH,166,n=7)
    m.box((.43,0,.023),(.061,.027,.024),IRON,187,.006)
    m.tube([(.159,0,.006),(.313,0,.019),(.482,0,.021),(.697,0,.008)],.008,SEAT,194)
    m.box((.428,0,-.003),(.553,.013,.022),BLACK,91,.004)
    m.save()
