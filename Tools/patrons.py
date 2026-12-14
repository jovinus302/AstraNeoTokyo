"""Five umbrella users. Shoulder, hip, knee and ankle pivots correspond to the runtime rig."""
from faces import *

CLOTH='e2e5e9'
STITCH='b5b7b4'
LEATHER='282627'
SOLE='191c21'
JACKET=105
PANTS=38
FIXED=201
HIP=.887
HAND=V((.264,-.174,1.241))
CENTRE=V((.092,-.047,2.012))


def fold(m,a,b,width,color=CLOTH,code=JACKET):
    m.rod(a,b,width,color,code,FIBRE,n=10)


def palette(m,c,r,code,color=CLOTH,n=19):
    shape(m,[(z,w,d,c[0]+x,c[1]+y) for z,w,d,x,y in r],color,code,n)


def fingers(m,where,kind,closed):
    skin=SKINS[kind]
    # Wrist and knuckles.
    with m.local(where,(.03,-.49 if closed else .157,.02)):
        soft(m,(0,0,.004),(.044,.031,.059),skin,172,n=11,steps=8)
        if closed:
            for j in range(4):
                z=.031-.019*j
                m.tube([(.022,-.009,z),(.045,.011,z),(.037,.033,z),(.017,.046,z-.002)],.0091,skin,175,FIBRE,n=6)
            m.tube([(-.009,.017,.019),(.013,.039,.052),(.043,.017,.034)],.012,skin,176,FIBRE,n=8)
        else:
            for j in range(4):
                x=.025-j*.017
                z=-.099+.009*abs(1-j)
                m.tube([(x,-.003,-.029),(x,-.003,z+.021),(x-.016,-.017,z)],.0085,skin,173,FIBRE,n=7)
            m.tube([(.02,.004,.012),(.054,-.009,-.028),(.058,-.017,-.051)],.012,skin,169,FIBRE,n=7)


def torso(m,kind):
    loose=kind in (1,4)
    slender=kind in (1,2)
    y=.011 if loose else (-.009 if slender else 0.)
    hem=[.722,.808,.71,.791,.744][kind]
    # A shaped waist and separate metal fasteners, not a rigid barrel.
    rows=[(hem,.183,.215+y,.004,.0),(hem+.037,.184,.217+y,.0,0),
        (.856,.164,.209+y,-.011,0),(.935,.151,.198+y,-.009,0),(.965,.151,.183+y,-.006,0),
        (1.009,.133,.164+y,-.004,0),(1.048,.136,.166+y,-.003,0),
        (1.079,.126,.16+y,.0,0),(1.152,.139,.163+y,.008,0),
        (1.181,.124,.164+y,.018,0),(1.265,.132,.174+y,.022,0),
        (1.344,.139,.182+y,.031,0),(1.389,.136,.196+y,.032,0),
        (1.433,.115,.207+y,.036,0),(1.466,.101,.192+y,.041,0),
        (1.497,.091,.126,.048,0),(1.516,.08,.083,.049,0)]
    shape(m,rows,CLOTH,JACKET,24)
    # Placket follows the jacket surface, including the rumpled waistband.
    for yy in (-.009,.009):
        m.tube([(rx+dx+.003,yy,z) for z,rx,ry,dx,dy in rows if z<1.46],.0047,STITCH,117,FIBRE,n=6)
    for z,rx,ry,x,dy in rows[1:-2:3]:
        m.rod((rx+x,-.011,z),(rx+x+.012,-.011,z),.0083,'9c9691',174,n=8)
    shape(m,[(1.423,.07,.077,.041,0),(1.471,.062,.068,.046,0),
        (1.538,.051,.055,.054,0),(1.604,.06,.061,.063,0)],SKINS[kind],173,15)
    for s in [-1,1]:
        m.tube([(.124,.081*s,1.481),(.147,.101*s,1.412),(.156,.051*s,1.353),(.168,.013*s,1.307)],
            .021,CLOTH,136,FIBRE,n=7)
        m.tube([(.123,.09*s,.876),(.128,.117*s,.943),(.094,.139*s,1.031)],.009,STITCH,132,FIBRE,n=6)
        m.tube([(.025,.203*s,.807),(.032,.171*s,1.103),(.043,.191*s,1.384)],.0047,'9fa5a7',121,FIBRE,n=5)
    # Uneven turn-back collar. The rain hood is bunched over the shoulder blade.
    if loose or kind==3:
        soft(m,(-.07,0,1.417),(.127,.187,.102),CLOTH,118)
        shape(m,[(1.437,.147,.168,.008,0),(1.477,.128,.148,.026,0),
            (1.506,.114,.133,.033,0),(1.524,.121,.124,.028,0),
            (1.55,.099,.111,.046,0)],'acb5b5',121,22)
        for s in [-1,1]:
            m.tube([(.126,.048*s,1.483),(.143,.063*s,1.397),(.157,.039*s,1.278)],
                .0037,'b5b3a9',211,FIBRE,n=6)
            fold(m,(.157,.039*s,1.278),(.157,.039*s,1.261),.005,'aaa59f',204)
    else:
        shape(m,[(1.411,.118,.134,.042,0),(1.462,.119,.111,.055,0),
            (1.494,.101,.101,.048,0),(1.538,.084,.091,.052,0)],'d8d6cb' if kind==0 else '674937',205,21)
        for j in range(3):
            m.hoop((.052,0,1.468+j*.024),.108-j*.006,.016,'30232e' if kind==0 else '834f38',209,FIBRE,n=19)
    # Left shoulder and an elbow bent to keep the umbrella shaft just clear of the cheek.
    palette(m,(0,0),[(1.044,.053,.055,.058,-.218),(1.065,.071,.073,.046,-.216),
        (1.103,.083,.077,.04,-.216),(1.187,.076,.071,.031,-.213),
        (1.211,.081,.078,.022,-.216),(1.271,.074,.076,.023,-.202),
        (1.36,.085,.092,.037,-.194),(1.424,.082,.079,.037,-.177),
        (1.456,.063,.066,.044,-.169),(1.468,.034,.041,.049,-.16)],JACKET,n=16)
    m.profile((.047,-.217,1.102),[(0,.074),(.048,.084),(.073,.077),(.143,.068),
        (.167,.071),(.194,.059),(.207,.057)],CLOTH,JACKET,FIBRE,n=15,axis=(HAND-V((.047,-.217,1.102))))
    fold(m,(.208,-.185,1.205),(.228,-.181,1.218),.054,'8d969b',127)
    fold(m,(.221,-.179,1.212),HAND,.032,SKINS[kind],174)
    fingers(m,HAND,kind,True)


def loadout(m,kind):
    if kind in (1,3):
        h=.405 if kind==1 else .471
        w=.269 if kind==1 else .326
        c='5f453b' if kind==1 else '212935'
        m.box((-.153,0,1.233),(.177,w,h),c,206,.082,FIBRE)
        m.box((-.239,0,1.172),(.077,w-.049,h*.574),'3f3331' if kind==1 else '4a5257',205,.03,FIBRE)
        for s in [-1,1]:
            m.tube([(-.117,.091*s,1.399),(-.033,.115*s,1.486),(.041,.128*s,1.46),
                (.113,.139*s,1.394),(.141,.121*s,1.288),(.117,.113*s,1.153),
                (.064,.157*s,1.062),(-.177,.135*s,1.007)],.018,c,198,FIBRE,n=7)
            m.box((-.247,.093*s,1.317),(.039,.034,.069),BLACK,152,.01)
        m.box((-.28,0,1.21),(.008,.166,.013),'acbcbe',217,.003,FIBRE)
    else:
        # Cross-body satchel. The strap wraps the shoulder and returns behind the coat.
        c=['372e29','494443','81432e','1c3541','25252c'][kind]
        m.tube([(-.111,-.173,.841),(.054,-.181,.91),(.132,-.106,1.063),(.156,-.047,1.184),
             (.159,.048,1.33),(.134,.117,1.408),(.044,.143,1.468),(-.044,.126,1.461),
             (-.109,.087,1.361),(-.135,-.054,1.128),(-.133,-.131,.877)],.017,c,202,FIBRE,n=8)
        with m.local((-.081,-.193,.891),(.022,-.131,.401)):
            m.box((0,0,0),(.316,.103,.218),c,201,.037,FIBRE)
            m.box((0,-.05,.032),(.308,.022,.162),c,216,.011,FIBRE)
            m.box((.026,-.066,-.01),(.061,.009,.041),IRON,194,.003)
            m.box((-.088,-.065,-.006),(.061,.008,.019),ZINC,197,.003)


def umbrella(m,kind):
    axis=(CENTRE-HAND).normalized()
    start=HAND-axis*.142
    # Grip, hooked handle and ferrule. Grip lies between index and thumb.
    m.rod(start,CENTRE,.0058,STEEL,206,n=9)
    m.rod(start,HAND+axis*.094,.0145,'392c25',183,FIBRE,n=12)
    m.tube([start, start+V((0,0,-.032)), start+V((-.017,0,-.052)),start+V((-.053,0,-.05)),
            start+V((-.072,0,-.028)),start+V((-.07,0,0))],.012,'41302a',211,FIBRE,n=9)
    m.rod(HAND+axis*.082,HAND+axis*.094,.016,STEEL,208,n=12)
    m.rod(CENTRE-axis*.291,CENTRE-axis*.213,.017,BLACK,173,n=10)
    m.rod(CENTRE-axis*.036,CENTRE+axis*.057,.013,CHARCOAL,204,n=10,r2=.009)
    ribs=10 if kind in (0,2) else 8
    radius=[.611,.549,.581,.628,.607][kind]
    offset=kind*.611
    # Keep the metal stretchers in the Nanite body. Thin transparent vinyl is a separate skin.
    plastic=kind in (1,4)
    cloth=Foundry("PVC"+str(kind),0,False) if plastic else m
    if plastic:
        cloth.transform=m.transform.copy()
    def canopy(p,t):
        # Preserve the apex and a short scallop between ribs. The near edge shields the forehead.
        v=t*TAU/ribs+offset
        sag=sin(pi*(t%1.))
        r=radius*p*(1.-.056*p*p*sag)
        x,y=cos(v)*r,sin(v)*r
        drop=.079*p+.196*p*p*p-.034*p*p*sag
        return CENTRE+V((x,y,.097*x-.057*y-drop))
    for i in range(ribs):
        ridge=[canopy(p,i)-Z*.004 for p in (0.,.23,.42,.6,.77,.898,1.)]
        m.tube(ridge,.0036,IRON,186,n=6)
        m.rod(CENTRE-axis*.274,ridge[2],.003,STEEL,191,n=6)
        m.rod(ridge[-1]-.009*Z,ridge[-1]+.01*Z,.0068,ZINC,197,n=7)
        spans=[0.,.16,.349,.519,.677,.812,.917,.989,1.]
        grid=[]
        for r in spans:
            grid.append(cloth.vertices([canopy(r,i+k/5.) for k in range(6)]))
        for j in range(len(spans)-1):
            r,rr=spans[j:j+2]
            a,b=grid[j:j+2]
            for q in range(5):
                u=(i+q/5.)
                tint=235 if j==len(spans)-2 else (164 if i%2 else 184)
                corners=[a[q],b[q],b[q+1]] if not j else [a[q],b[q],b[q+1],a[q+1]]
                cloth.face(corners,WHITE,tint,"Vinyl" if plastic else "Parasol",[(u,r),(u,rr),(u+.2,rr),(u+.2,r)][:len(corners)],True)
        m.tube([canopy(1.,i+k/5.) for k in range(6)],.0033,'b1b4b4',114,FIBRE,n=5)
    if plastic:
        cloth.save()
    soft(m,CENTRE+Z*.005,(.036,.036,.015),BLACK,221,n=9,steps=4)


CHARCOAL='262d35'


def person(kind):
    m=Foundry('Ped'+str(kind),0)
    with m.local((0,0,-HIP)):
        torso(m,kind)
        loadout(m,kind)
        with m.local((.078,0,1.533),(.001,.054+.009*kind,.07-.03*kind),(.97,.976,1.)):
            portrait(m,kind)
        umbrella(m,kind)
    m.save()


def arm():
    m=Foundry("Sleeve",0)
    shape(m,[(-.566,.044,.041,.079,.01),(-.553,.059,.055,.074,.011),
        (-.509,.062,.057,.067,.012),(-.469,.069,.061,.049,.009),
        (-.452,.068,.064,.04,.007),(-.415,.063,.063,.029,.01),
        (-.347,.073,.065,.007,.013),(-.327,.068,.065,-.004,.017),
        (-.313,.074,.069,-.016,.022),(-.269,.076,.074,-.019,.027),
        (-.233,.071,.069,-.018,.02),(-.157,.084,.074,-.013,.013),
        (-.04,.088,.079,-.002,.0),(.013,.079,.077,.005,0),
        (.048,.057,.052,.012,-.017),(.057,.03,.029,.017,-.026)],CLOTH,JACKET,17)
    fold(m,(.082,.009,-.578),(.092,.009,-.608),.032,SKINS[1],173)
    fold(m,(.071,.01,-.542),(.079,.01,-.574),.054,'a0a2a8',122)
    fingers(m,(.086,.013,-.633),1,False)
    for k in range(3):
        m.rod((.034,.059,-.482+k*.027),(.034,.076,-.482+k*.027),.0076,IRON,157,n=7)
    m.save()


def gait():
    m=Foundry('Trouser',0)
    shape(m,[(-.476,.043,.043,.008,0),(-.441,.062,.066,.0,0),
        (-.4,.076,.072,0,0),(-.366,.072,.074,.0,0),(-.337,.079,.072,.004,0),
        (-.287,.079,.082,.003,0),(-.195,.083,.078,.0,0),(-.135,.078,.074,-.005,0),
        (-.071,.071,.068,-.004,0),(.024,.058,.061,-.008,0),(.064,.043,.056,-.008,0)],
        CLOTH,PANTS,16)
    for s in [-1,1]:
        m.tube([(-.01,.06*s,0),(-.006,.074*s,-.135),(.004,.076*s,-.293),(.008,.071*s,-.419)],.0021,STITCH,59,FIBRE,n=4)
    m.save()
    m=Foundry('Calf',0)
    shape(m,[(-.449,.062,.053,.006,0),(-.433,.067,.061,.012,0),
        (-.411,.069,.064,.01,0),(-.389,.064,.06,.002,0),(-.374,.059,.057,-.004,0),
        (-.302,.057,.057,-.006,0),(-.222,.064,.06,-.01,0),(-.136,.079,.069,-.011,0),
        (-.083,.074,.067,-.01,0),(-.039,.072,.066,.0,0),(.004,.071,.063,.0,0),
        (.032,.059,.061,.0,0)],CLOTH,PANTS,15)
    for s in [-1,1]:
        m.tube([(0,.065*s,-.014),(-.007,.067*s,-.131),(-.012,.058*s,-.265),(.006,.061*s,-.42)],.0023,STITCH,62,FIBRE,n=4)
    m.save()
    m=Foundry('Shoe',0)
    shape(m,[(-.101,.096,.049,.073,0),(-.099,.122,.054,.056,0),(-.094,.142,.06,.052,0),
        (-.079,.141,.061,.051,0),(-.072,.133,.057,.053,0)],SOLE,207,22)
    shape(m,[(-.075,.132,.057,.05,0),(-.067,.139,.06,.05,0),(-.042,.132,.058,.048,0),
        (-.022,.101,.057,.02,0),(-.009,.071,.059,.001,0),(.013,.064,.056,-.003,0),
        (.023,.059,.058,.001,0)],LEATHER,236,22)
    for j in range(4):
        x=.049+j*.015
        m.rod((x,.031,-.007-j*.006),(x,-.031,-.007-j*.006),.0032,'515054',179,n=6)
    m.box((-.03,0,-.09),(.11,.095,.024),SOLE,93,.007)
    m.save()
    m=Foundry("Shoeprint",0,False)
    m.quad((.042,0,.006),X*.564,Y*.317,WHITE,91,"Contact")
    m.save()


def build():
    for kind in range(5):
        person(kind)
    arm()
    gait()
