"""Small-scale adult portraits for the night market. Local forward is X, the chin is z=0."""
from foundry import *
import random
from math import exp, sqrt

SKINS=['c79573','bf8668','c79370','b47a5e','9d664e']
HAIR=['211f24','211b1a','382724','231e21','18181e']
FIBRE="Raiment"


def soft(m,c,r,color,finish=211,n=16,steps=11):
    m.bulb(c,r,color,finish,FIBRE,n=n,segments=steps)


def shape(m,rows,color,finish=211,n=22):
    m.profile((0,0,0),rows,color,finish,FIBRE,n)


def lock(m,pts,width,c,shine=232):
    # A curved taper along the flowing axis of each lock. Thin highlights at the parting.
    prev=None
    u0=(pts[0][0]*4.13+pts[0][1]*2.81)%1
    # Interpolate through the control points to soften sharp changes at the temple.
    curve=[]
    ctrl=[V(p) for p in pts]
    for i,(a,b) in enumerate(zip(ctrl,ctrl[1:])):
        before=ctrl[max(0,i-1)]
        after=ctrl[min(4,i+2)]
        curve.extend((a,(a+b)*.5625-(before+after)*.0625))
    curve.append(ctrl[-1])
    for i,v in enumerate(curve):
        if i+1<len(curve): axis=curve[i+1]-v
        else: axis=v-curve[i-1]
        axis.normalize()
        normal=V((v.x-.006,v.y,.019))
        normal.normalize()
        u=normal.cross(axis).normalized()
        out=axis.cross(u).normalized()
        width_now=(.13,.59,.84,.97,1.,.866,.692,.351,.046)[i]*width
        ring=m.vertices([v+u*width_now*cos(k*TAU/6)+out*(width_now*.285)*sin(k*TAU/6) for k in range(6)])
        if prev:
            for k in range(6):
                j=(k+1)%6
                a=u0+k*width*1.53
                b=u0+(k+1)*width*1.53
                m.face([prev[k],prev[j],ring[j],ring[k]],c,shine,"Locks",
                       [(a,(i-1)/8),(b,(i-1)/8),(b,i/8),(a,i/8)],True)
        prev=ring


def hairstyle(m,kind):
    # A joined scalp with a swept part, an irregular fringe, tapered
    # sideburns and a curved drape at the nape on the longer cuts.
    base=HAIR[kind]
    tone=bytes.fromhex(base)
    rng=random.Random(842+kind)
    n=97
    steps=17
    long=kind==2
    flow=[.41,-.15,.26,-.36,.21][kind]
    paths=[]
    for j in range(n):
        a=TAU*j/n
        c,s=cos(a),sin(a)
        fringe=.65+.08*sin(a*2.+.35)
        cut=min(1,max(0,(fringe+.11-c)/.23))
        cut=cut*cut*(3.-2.*cut)
        forehead=.149+.012*cos(5*a+kind)+.007*sin(12*a+.83*kind)
        if kind==1: forehead+=.023
        if long: forehead+=.006*sin(a*5.7)+.012*sin(a*3.)
        bottom=.049+.016*c if not long else -.042-.033*c
        if kind==1: bottom=.065
        if kind==3: bottom+=.011
        tip=(1.-cut)*forehead+cut*bottom+rng.uniform(-.006,.008)
        wave=rng.uniform(-.0047,.003)
        thick=.0023*sin(13*a+kind)+.0011*sin(28*a+kind)
        # Crown and sides are swept separately. Longer hair starts its free
        # fall below the temples, leaving the crown silhouette intact.
        path=[]
        top=.238+.003*cos(3.*a+kind)
        edge=max(.141+.005*sin(a*3.71),tip+.014)
        for h in range(steps+1):
            f=h/steps
            v=min(1.,h/10)
            length=max(0.,(h-10)/7.)
            az=a+flow*(1.-f)**1.24+.049*sin(3.*f+.83*a)*f+f*wave*4.3
            arch=1.5708*v
            z=edge+(top-edge)*cos(arch)+(tip-edge)*length
            z+=.0034*sin(3.*a+kind)*sin(arch*2.)
            radius=sin(.021+arch)*(1.-.024*length*length)
            rx=.111+thick+wave*.478
            ry=.09+thick+wave*.361
            if long:
                rx+=.004*length
                ry+=.01*length
            x=-.014+rx*radius*cos(az)-.006*(1.-c)*f*f
            y=.015*(1.-v)**2+ry*radius*sin(az)
            if long and z<.091:
                x+=.028*sin((.091-z)*9.1)+.003*cos(a*21.+f*4.)
            path.append(V((x,y,z)))
        paths.append(path)
    rings=[m.vertices(path) for path in paths]
    m.face([r[0] for r in rings],base,216,FIBRE)
    for j in range(n):
        a=TAU*j/n
        k=(j+1)%n
        coat=rng.uniform(.78,1.21)
        for i in range(steps):
            shine=coat*(1.-.26*(i/steps)**2+.11*sin(i*.953+a*8.))
            rgb=bytes([int(min(255,b*shine)) for b in tone]).hex()
            m.face([rings[j][i],rings[j][i+1],rings[k][i+1],rings[k][i]],rgb,211,"Locks",
                   [(j/n,i/steps),(j/n,(i+1)/steps),((j+1)/n,(i+1)/steps),((j+1)/n,i/steps)],True)
        # Thin tapered locks at the tips reveal a broken silhouette even
        # when the majority of the head lies in shadow below an umbrella.
        if j%3!=0:
            end=paths[j][-1]
            low=end+V((.003*rng.uniform(-1,1),-.006*sin(a),rng.uniform(-.017,-.003)))
            lock(m,[paths[j][i] for i in (7,11,14,17)]+[low],rng.uniform(.0012,.0037),base,219)
        # Fine raised locks run over the cap and break up its reflected highlight.
        if j%3!=1:
            pts=[]
            side=V((cos(a),sin(a),.19))
            for i in (3,6,9,12,15):
                grit=.0012+.0011*cos(i*2.7+j*1.51)
                pts.append(paths[j][i]+side*grit)
            colour=bytes(min(255,int(b*(.86+.14*sin(a*5.)+.118*cos(j)))) for b in tone).hex()
            lock(m,pts,.00241+.001*sin(j*13.73),colour,224)
    # Hide any visible scalp between the swept side locks and the ear.
    m.profile((0,0,0),[(.053,.037,.061,-.059,0),(.085,.058,.078,-.043,0),
             (.11,.078,.083,-.031,0),(.126,.089,.084,-.019,0),
             (.141,.096,.086,-.012,0),(.162,.101,.084,-.013,0),
             (.186,.09,.074,-.012,0),(.206,.068,.054,-.016,0),(.222,.029,.029,-.016,0)],
              base,202,"Locks",38)
    if long:
        for s in (-1,1):
            for j in range(33):
                f=(j+rng.uniform(-.429,.42))/32
                x=.071-.106*f
                y=s*(.062+.036*sin(f*2.63))
                t=j*.813
                taper=rng.uniform(.008,.031)
                swing=.013*sin(t)+.017*cos(4.34*f)
                pts=[(.052-.082*f,y*.79,.212),(.073-.102*f,y*.987,.146),
                     (x+.016*sin(t),y*1.052,.067),(x+.014+swing*.641,y*.99,-.009+.019*sin(t)),
                     (x+.038+swing,y*.873,-.094+taper+.018*cos(t))]
                lock(m,pts,rng.uniform(.0014,.0056),base,208)


def portrait(m,kind,on_duty=False):
    c=SKINS[kind]
    hair=HAIR[kind]
    covered=kind in (1,3)
    # Horizontal scans through the chin, jaw, cheek, eye socket and skull.
    # Sample the front half densely to merge the nose and lips into the skin.
    rows=[(0,.021,.026,.055),(.006,.032,.039,.052),(.014,.051,.051,.032),
          (.024,.061,.056,.021),(.037,.069,.061,.014),(.056,.075,.067,.006),
          (.074,.082,.071,.001),(.085,.088,.074,-.004),(.1,.089,.073,-.01),
          (.113,.091,.073,-.008),(.122,.093,.074,-.006),(.136,.093,.075,-.006),
          (.157,.086,.073,-.004),(.181,.077,.068,-.011),(.199,.066,.053,-.012),
          (.211,.042,.034,-.012),(.217,.018,.016,-.012)]
    levels=sorted(set([r[0] for r in rows]+[j*.002 for j in range(5,70)]))
    def cross(z):
        for i,(a,b) in enumerate(zip(rows,rows[1:])):
            if a[0]<=z<=b[0]:
                # Hermite interpolation keeps the normals smooth across scans.
                before,after=rows[max(0,i-1)],rows[min(len(rows)-1,i+2)]
                dz=b[0]-a[0]
                u=(z-a[0])/dz
                def span(k):
                    lo=dz*(b[k]-before[k])/(b[0]-before[0])
                    hi=dz*(after[k]-a[k])/(after[0]-a[0])
                    return a[k]+u*u*(3-2*u)*(b[k]-a[k])+u*(1-u)*((1-u)*lo-u*hi)
                x,w,d=[span(k) for k in range(1,4)]
                jaw=max(0.,min(1.,(.081-z)/.053))
                return x,w*(1.+jaw*(.072,-.075,-.098,.037,.062)[kind]),d
        return rows[-1][1:]
    def relief(y,z):
        u=abs(y)
        # Each prominence is modelled along the viewing normal in metres.
        def hill(y0,w,z0,h):
            return exp(-((u-y0)/w)**2-((z-z0)/h)**2)
        cheek=.0084*hill(.042,.021,.077,.021)-.0023*hill(.049,.011,.049,.017)
        eye=-.0051*hill(.029,.017,.098,.011)+.0041*hill(.03,.022,.114,.009)
        mid=.005*hill(.011,.026,.041,.021)+.0053*hill(.024,.02,.071,.046)
        lips=.0057*hill(.006,.015,.032,.0039)+.0044*hill(.007,.014,.04,.0031)
        lips-=.0014*hill(.018,.004,.035,.004)+.0018*hill(0,.0028,.051,.009)
        ridge=.0145*hill(0,.009,.086,.025)+.007*hill(0,.011,.073,.014)
        nose=.0104*hill(0,.0089,.066,.0066)+.0082*hill(.0121,.0053,.063,.0061)
        nose-=.0028*hill(.009,.0036,.06,.0027)
        side=.0177+.0098*sin((.064-z)*47.)
        smile=.00186*hill(side+.005,.005,.051,.014)-.00149*hill(side,.0036,.049,.013)
        socket=.00184*hill(.031,.013,.092,.0043)-.0014*hill(.03,.011,.087,.003)
        # Slight asymmetry of mouth and nasolabial fold. Recess the corners.
        cheeks=.00187*hill(.028,.009,.036,.013)-.00157*hill(.021,.004,.036,.003)
        shift=1.+.103*sin(4.91*kind+(1.83 if y>0 else -1.93))
        return cheek+eye+mid+lips+(ridge+nose)*(1.-.102*(kind in (1,2)))+shift*(smile+socket+cheeks)
    def front(y,z):
        rx,ry,dx=cross(z)
        return dx+rx*sqrt(max(0,1.-(y/ry)**2))+relief(y,z)
    tone=bytes.fromhex(c)
    def skin(y,z,gaze):
        # Neutral base. Fine shadowing, pores and stubble come from the
        # scanned-coordinate pigment texture, never from a screen projection.
        u=abs(y)
        def hill(y0,w,z0,h):
            return exp(-((u-y0)/w)**2-((z-z0)/h)**2)*gaze
        flush=hill(.043,.024,.074,.018)+.49*hill(.008,.019,.066,.01)
        eye=.241*hill(.029,.021,.101,.0081)+.16*hill(.008,.015,.059,.0049)
        eye+=.085*hill(.008,.017,.026,.0067)+.139*hill(.048,.056,.119,.022)
        eye+=.116*hill(.032,.062,.014,.013)
        k=.973-eye-.061*(1.-gaze)
        values=[tone[0]*(k+.028*flush),tone[1]*(k-.071*flush),tone[2]*(k-.043*flush)]
        return tuple(max(0,min(int(x),255)) for x in values)+(25+47*kind,)
    before=None
    # Forty-eight columns across the brow and a further twenty around the back.
    angles=[-1.31+2.62*j/48 for j in range(48)]+[1.31+(TAU-2.62)*j/20 for j in range(20)]
    for z in levels:
        pts=[]
        colours=[]
        rx,ry,dx=cross(z)
        for t in angles:
            y=ry*sin(t)
            gaze=min(1.,max(0.,cos(t)*2.2))
            x=dx+rx*cos(t)+gaze*relief(y,z)
            pts.append((x,y,z))
            colours.append(skin(y,z,gaze))
        ring=m.vertices(pts)
        if before:
            for j in range(len(angles)):
                k=(j+1)%len(angles)
                if j<48:
                    uv=[(y/.164+.5,(height+.004)/.228) for y,height in
                        [(prevPts[j][1],prevz),(prevPts[k][1],prevz),(pts[k][1],z),(pts[j][1],z)]]
                    m.face([before[j],before[k],ring[k],ring[j]],c,171,'Complexion',uv,smooth=True)
                    m.rgba[-4:]=[prior[j],prior[k],colours[k],colours[j]]
                else:
                    m.face([before[j],before[k],ring[k],ring[j]],c,171,FIBRE,
                           uv=[(j*.006,prevz),((j+1)*.006,prevz),((j+1)*.006,z),(j*.006,z)],smooth=True)
        else: m.face(ring[::-1],c,173,FIBRE)
        before,prior,prevz,prevPts=ring,colours,z,pts
    m.face(before,c,173,FIBRE)
    for s in [-1,1]:
        soft(m,(-.007,.072*s,.078),(.017,.009,.028),c,172,n=12,steps=8)
        soft(m,(-.006,.081*s,.08),(.011,.0028,.018),'804739',163,n=9,steps=7)
        m.tube([(.009,.081*s,.089),(-.001,.084*s,.1),(-.012,.084*s,.096),
                (-.017,.084*s,.085),(-.012,.084*s,.072)],.0033,c,169,FIBRE,n=6)
        # Recessed almond eyes. Their sloping whites, pupils, lashes and brows
        # all follow the same curved surface instead of staring straight ahead.
        lid=[]
        lower=[]
        fold=[]
        for k in range(15):
            t=k/14
            y=s*(.015+t*.028)
            line=.097+.0022*t+.00046*s+.00031*sin(kind*1.53)
            upper=line+(.00461 if kind!=3 else .0034)*sin(pi*t)
            bottom=line-.00226*sin(pi*t)
            lid.append((front(y,upper)+.00107,y,upper))
            lower.append((front(y,bottom)+.00107,y,bottom))
            fold.append((front(y,upper+.0032)+.00019,y,upper+.0032))
            if k:
                arc=[lid[-2],lower[-2],lower[-1],lid[-1]]
                uv=[(t-1/14,0.),(t-1/14,1.),(t,1.),(t,0.)]
                m.face(m.vertices(arc if s==1 else arc[::-1]),c,231 if s==1 else 21,
                       'Glance',uv if s==1 else uv[::-1],True)
        m.tube(lid,.00103,hair,185,FIBRE,n=5)
        m.tube(lower,.00051,'72463d',173,FIBRE,n=5)
        m.tube(fold,.00062,'77483c',172,FIBRE,n=5)
        brow=[(.012,.111),(.019,.112),(.028,.113),(.036,.114),(.043,.113),(.051,.11)]
        brow=[(y,z+.00042*s+.00141*sin(kind*2.73+y*49.)) for y,z in brow]
        for j in range(13):
            y=.013+j*.00259
            z=.111+.0021*sin(j*.231)+.00048*cos(4.89*j)
            m.rod((front(y,z)+.00039,s*y,z),(front(y+.004,z+.0024)+.00073,s*(y+.004),z+.0024),
                  .00052,hair,199,FIBRE,n=4,r2=.0001)
        for j in range(3):
            m.tube([(front(y,z+.0012*j)+.00037,s*y,z+.0012*j) for y,z in brow],
                   .00107 if j==1 else .00081,hair,202,FIBRE,n=6)
    if not covered:
        for s in (-1,1):
            y=.009*s
            soft(m,(front(y,.06),y,.0602),(.0018,.0031,.00138),'613d31',168,n=8,steps=5)
        seam=[]
        for j in range(-10,11):
            y=j*.00196
            z=.036-.00069*cos(j*.323)+.00058*cos(j*.692)+.00041*(kind==2)*(abs(j)/10)
            seam.append((front(y,z)+.00026,y,z))
        m.tube(seam,.00089,'5e302b',174,FIBRE,n=6)
        if kind in (0,4):
            # Trace the moustache along the upper lip. Taper each short hair.
            rng=random.Random(1341+kind)
            for j in range(132):
                y=rng.uniform(-.022,.022)
                z=.0457-.0036*(abs(y)/.02)**2+rng.uniform(-.001,.0057)
                if abs(y)<.0018 or z<.041: continue
                yy=y*(1.067+rng.random()*.065)
                zz=z-rng.uniform(.00085,.0031)
                m.rod((front(y,z)+.00032,y,z),(front(yy,zz)+.00054,yy,zz),
                      rng.uniform(.00014,.00031),rng.choice(['3a2c24','4e3529','635148']),185,FIBRE,4,.00009)
    else:
        textile='2c343b' if kind==3 else 'babcb9'
        shape(m,[(-.004,.026,.031,.058,0),(.012,.046,.054,.051,0),(.044,.059,.067,.045,0),
            (.062,.06,.068,.05,0),(.079,.049,.064,.054,0),(.086,.031,.027,.068,0)],textile,207,17)
        for s in [-1,1]:
            for z in [.033,.044,.055]:
                m.tube([(.107,.001,z),(.087,.055*s,z+.003),(.054,.067*s,z+.018)],.0018,'868988',202,FIBRE,n=5)
            m.tube([(.047,.068*s,.073),(-.005,.075*s,.101),(-.021,.076*s,.073),
                    (.051,.065*s,.027)],.0019,textile,183,FIBRE,n=6)
    if kind==4:
        m.rod((.094,-.017,.111),(.094,.017,.111),.0024,BLACK,212,n=7)
        for s in [-1,1]:
            m.tube([(.086,.057*s,.109),(.061,.072*s,.108),(-.024,.073*s,.1)],.0028,BLACK,201,n=6)
            m.tube([(.092,.01*s,.109),(.092,.02*s,.115),(.09,.05*s,.116),(.086,.057*s,.11),
                (.084,.054*s,.091),(.09,.041*s,.087),(.092,.023*s,.087),(.092,.011*s,.096)],
                .0025,'202932',215,n=6,loop=True)
    hairstyle(m,kind)
    if kind==4 and not on_duty:
        shape(m,[(.126,.099,.087,-.008,0),(.15,.108,.092,-.007,0),(.185,.099,.091,-.014,0),
                 (.216,.076,.063,-.021,0),(.239,.022,.021,-.018,0)],'47454a',222,21)
        m.hoop((-.001,0,.15),.098,.009,'6f6964',204,FIBRE,n=27,detail=6)
        soft(m,(.095,0,.14),(.067,.082,.007),'403f40',223,n=15,steps=5)
    if kind==1:
        soft(m,(-.117,.0,.144),(.064,.061,.052),hair,217)
        for j in range(27):
            a=TAU*j/27
            root=V((-.112+.026*cos(a),.043*sin(a),.148))
            points=[root,V((-.154+.031*cos(a),.032*sin(a),.116)),
                    V((-.161+.027*cos(a),.013+.028*sin(a),.068)),
                    V((-.165+.021*cos(a),.022+.021*sin(a),.011)),
                    V((-.146+.021*cos(a),.034+.027*sin(a),-.071+.029*cos(a*7.)))]
            lock(m,points,.009,hair,223)
