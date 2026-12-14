"""Seams, linings and luggage on the walkers. Metres in the coat's local frame."""
from faces import *

FABRIC='e2e5e9'
STITCH='a79882'
WEB='4b4441'
PACIFIC='373e46'


def hood(m,kind):
    # Each ellipse is offset over the one below. Pinched folds turn inward
    # around the collar. The open part of the hood has a dark backing.
    rows=[(1.362,.045,.074,-.113),(1.382,.074,.121,-.108),(1.41,.094,.162,-.091),
          (1.429,.101,.178,-.083),(1.446,.094,.173,-.082),(1.464,.102,.183,-.078),
          (1.482,.093,.171,-.072),(1.49,.087,.164,-.071),(1.484,.081,.159,-.072),
          (1.459,.087,.148,-.072),(1.438,.049,.129,-.061),(1.431,.028,.074,-.042)]
    n=44
    profile=[]
    for i,(z,rx,ry,x) in enumerate(rows):
        ring=[]
        for k in range(n):
            a=k*TAU/n
            side=cos(a)
            fold=.0067*sin(7.*a+i*.294+kind)+.0031*cos(11.*a-i*.594)
            bias=.013*sin(4.*a+.894*kind)+.0071*sin(8.*a+i*.164)
            drop=.073*min(0.,side)+.019*abs(sin(a))-.019*max(0.,side)
            ring.append(V((x+(rx+fold)*side,.011+(ry+fold)*sin(a),z+drop+bias)))
        points=m.vertices(ring)
        if i:
            for j in range(n):
                k=(j+1)%n
                ink='484958' if i>8 else ('b0b2b1' if i in (4,8) else FABRIC)
                m.face([prev[j],prev[k],points[k],points[j]],ink,118,FIBRE,
                       [(j/n,r),((j+1)/n,r),((j+1)/n,z),(j/n,z)],True)
        else:
            m.face(points[::-1],FABRIC,116,FIBRE)
        prev,r=points,z
        profile.append(ring)
    m.face(points,'2b2e32',204,FIBRE)
    m.tube(profile[7],.0046,'989798',115,FIBRE,6,True)
    m.tube(profile[3],.0027,'676969',115,FIBRE,5,True)
    m.tube([row[n//2]-X*.0021 for row in profile[:8]],.0033,'828486',118,FIBRE,5)
    # A short flat tab and stud at the lowest part of the hood.
    back=profile[5][n//2]
    m.box(back-X*.006-Z*.006,(.015,.029,.048),PACIFIC,196,.004,FIBRE)
    m.rod(back-X*.011,back-X*.017,.0064,STEEL,185,n=8)
    for s in [-1,1]:
        m.tube([(-.071,s*.158,1.411),(-.083,s*.123,1.35),(-.099,s*.079,1.313),
                (-.127,s*.025,1.305),(-.132,0.,1.305)],.0034,'767a80',119,FIBRE,n=5)
        m.tube([(-.051,s*.161,1.379),(-.022,s*.219,1.405),(.006,s*.253,1.393)],
               .0038,'afc2bc',185,FIBRE,n=6)


def webbing(m,bends,colour,width=.032):
    # Sweep a rectangular section along the carrier's back and over the shoulder.
    # The second vector is the body normal. It keeps the edges on the cloth.
    pair=([],[])
    length=0.
    for i,(p,axis) in enumerate(bends):
        pos=V(p)
        ahead=V(bends[min(i+1,len(bends)-1)][0])-V(bends[max(0,i-1)][0])
        right=V(axis).cross(ahead).normalized()*(width*.5)
        normal=ahead.cross(right).normalized()*.0036
        pair[0].append(pos+normal+right*.826)
        pair[1].append(pos+normal-right*.826)
        ring=m.vertices([pos+right+normal,pos-right+normal,pos-right-normal,pos+right-normal])
        if i:
            amount=length+(pos-V(bends[i-1][0])).length
            for j in range(4):
                k=(j+1)%4
                m.face([prev[j],prev[k],ring[k],ring[j]],colour,199,FIBRE,
                       [(0,length),(width,length),(width,amount),(0,amount)],True)
            length=amount
        else:
            m.face(ring[::-1],colour,199,FIBRE)
        prev=ring
    m.face(prev,colour,199,FIBRE)
    for path in pair: m.tube(path,.00117,'897a68',207,FIBRE,n=4)


def satchel(m,kind):
    leather={0:'49352c',2:'78402f',4:'343a46'}[kind]
    trim={0:'88745c',2:'b67957',4:'787774'}[kind]
    origin=V((-.078,-.221,.887))
    angles=(.017,-.131,.391)
    rotation=Euler(angles).to_matrix()
    anchor=lambda s: origin+rotation@V((s*.147,-.007,.123))
    with m.local(origin,angles):
        m.box((0,0,0),(.329,.114,.211),leather,214,.042,FIBRE)
        m.box((0,-.049,.028),(.314,.034,.164),leather,213,.014,FIBRE)
        m.box((0,-.011,.102),(.285,.073,.028),WEB,206,.013,FIBRE)
        # Seams along the gusset, drain eyelet, zip, keeper, flap and push lock.
        for s in [-1,1]:
            x=.161*s
            m.tube([(x,-.014,.069),(x,-.022,-.039),(.139*s,-.031,-.094),(.107*s,-.041,-.105),
                    (.063*s,-.048,-.105),(0,-.049,-.105)],.0027,trim,209,FIBRE,n=5)
            m.tube([(.149*s,-.064,.082),(.153*s,-.064,-.025),(.137*s,-.064,-.051),
                    (.045*s,-.065,-.053),(0,-.066,-.052)],.0021,trim,201,FIBRE,n=5)
            m.rod((x,-.002,-.041),(x+.004*s,-.002,-.041),.0067,'c2a477',182,n=9)
            m.rod((x+.003*s,-.002,-.041),(x+.005*s,-.002,-.041),.0041,BLACK,142,n=7)
            m.box((.15*s,-.005,.065),(.021,.038,.081),WEB,210,.007,FIBRE)
            m.hoop((.147*s,-.007,.108),.017,.0034,'b9a27d',191,axis=X,n=14,detail=5)
        m.tube([(-.158,.009,.056),(-.142,.009,.094),(-.12,.009,.116),(.119,.009,.116),
                (.143,.009,.09),(.157,.009,.041)],.0038,IRON,182,n=6)
        m.rod((-.109,.009,.119),(-.129,.022,.112),.0048,STEEL,199,n=7)
        m.box((-.151,.016,.102),(.041,.018,.007),ZINC,178,.002)
        m.box((.016,-.066,-.019),(.049,.013,.092),WEB,218,.006,FIBRE)
        m.box((.016,-.075,-.023),(.042,.012,.03),ZINC,197,.004)
        m.box((.016,-.081,-.025),(.029,.004,.019),IRON,183,.001)
        m.box((-.092,-.066,.029),(.063,.004,.026),'b8b6a3',202,.002,FIBRE)
        for j in range(5):
            m.box((-.112+j*.009,-.069,.029),(.004,.002,.008+.004*(j%3)),leather,214,0,FIBRE)
        # Two contrasting loops on the rear of the gusset are visible from the street.
        m.box((-.163,.004,.024),(.007,.05,.047),WEB,222,.003,FIBRE)
        m.box((-.168,.004,.026),(.005,.041,.017),'b88959',203,.002,FIBRE)
    webbing(m,[(anchor(-1),-X),((-.211,-.212,1.039),-X-Y),
               ((-.166,-.119,1.122),-X-Y),((-.149,-.042,1.205),-X),
               ((-.126,.007,1.255),-X),((-.109,.062,1.31),-X),
               ((-.083,.102,1.366),-X),((-.058,.123,1.433),-X+Z),
               ((-.012,.132,1.471),Z-X*.3),((.04,.137,1.491),Z),
               ((.115,.132,1.461),X+Z),((.156,.107,1.432),X+Y*.67),
               ((.181,.084,1.404),X+Y*.374),((.199,.052,1.352),X),
               ((.196,.029,1.321),X),((.178,-.016,1.27),X),
               ((.152,-.079,1.191),X-Y*.42),((.126,-.13,1.116),X-Y),
               ((.095,-.168,1.069),-Y),(anchor(1),-Y)],leather,.037)
    with m.local((-.16,-.099,1.14),(.76,-.34,.331)):
        m.box((-.003,0.,0.),(.012,.053,.041),IRON,177,.004)
        m.box((-.009,0.,.0),(.008,.038,.019),leather,201,.002,FIBRE)
        m.box((-.015,0.,.017),(.006,.049,.008),'bb9c78',176,.002)
