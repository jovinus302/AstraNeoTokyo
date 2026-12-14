"""Folded paper lanterns, steel hangers and printed notices. All lengths in metres."""
from foundry import *
import random


def lamp(index):
    m=Foundry("Lantern"+str(index),0)
    # The two halves share one continuous stencil across all the pleats.
    # Each valley is darker and narrower where the paper folds over the frame.
    # Paprika drum, ivory globe and long red festival sleeve.
    tint,height,waist,end,exponent,folds=[
        ('ff682f',.243,.197,.113,3.73,22),
        ('ffd088',.216,.216,.097,2.01,19),
        ('ff4929',.263,.171,.107,4.68,24)
    ][index]
    n=36
    previous=None
    for i in range(folds*2+1):
        t=i/(folds*2)
        z=height*(2*t-1)
        r=end+(waist-end)*(1-abs(2*t-1)**exponent)**.54
        r-=.0034*(i%2)
        ring=[]
        for j in range(n):
            a=j*TAU/n
            # Short patches of strain at the vertical glue seams.
            radius=r+.00082*sin(7*a+4*t)+.00048*cos(13*a+33*t)
            ring.append((cos(a)*radius,sin(a)*radius,z+.00076*cos(5*a+t*7)))
        current=m.vertices(ring)
        if previous:
            for j in range(n):
                k=(j+1)%n
                u=j*2/n
                v=1.-t
                ds=2/n
                dt=.5/folds
                m.face([previous[j],previous[k],current[k],current[j]],tint,folds,"Rice",
                       [(u,v+dt),(u+ds,v+dt),(u+ds,v),(u,v)],True)
        previous=current
    # Turned lacquer caps, beaded lips, bronze tacks and twisted tie.
    for s in (-1,1):
        z=s*height
        m.rod((0,0,z-.009*s),(0,0,z+.033*s),end+.012,'2d1819',145,n=32)
        m.hoop((0,0,z+.025*s),end+.011,.004,'89442d',177,n=28)
        m.hoop((0,0,z-.004*s),end+.011,.005,'bd8351',126,n=28)
        for k in range(8):
            q=(k+.5)*pi/4
            m.rod((end*cos(q),end*sin(q),z+.011*s),
                  ((end+.015)*cos(q),(end+.015)*sin(q),z+.011*s),.0042,'c59266',163,n=6)
    # Same attachment point for all three silhouettes.
    m.tube([(-end*.75,0,height+.03),(0,0,.389),(end*.75,0,height+.03)],.0047,IRON,n=7)
    m.rod((0,0,.372),(0,0,.571),.0067,'35241c',108,n=7)
    m.hoop((0,0,.39),.019,.0035,'b47e4c',162,axis=Y,n=12,detail=5)
    m.box((0,0,.56),(.041,.042,.033),IRON,158,.005)
    m.rod((0,0,-height-.032),(0,0,-height-.066),.019,'7c3428',147,n=10)
    for j in range(11):
        a=TAU*j/11
        m.rod((.008*cos(a),.008*sin(a),-height-.064),
              (.026*cos(a)+.008,.019*sin(a),-height-.124+.009*sin(a*4)),.0037,'b14d26',72,n=5)
    m.save()


def hangers(m):
    h=2.586
    m.rod((-2.16,1.102,h),(.93,1.102,h),.018,'655349',153,n=10)
    for x in (-2.022,.765):
        m.box((x,.051,h),(.077,.094,.169),IRON,164,.009)
        m.rod((x,.066,h),(x,1.128,h),.014,IRON,176,n=10)
        m.rod((x,.04,h-.087),(x,.676,h),.009,IRON,n=7)
        m.rod((x-.027,1.102,h),(x+.027,1.102,h),.026,'968472',173,n=9)


def bill(m,c,width,height,page,tilt=0.,wear=157,bend=.0):
    # The bottom two corners can lift away from a wet surface.
    with m.local(c,(0,tilt,0)):
        u=(page%8)+.007
        v=(page//8)+.007
        if not bend:
            m.quad((0,0,0),X*width,-Z*height,WHITE,wear,'Notice',(.986,.986),(u,v))
            return
        last=None
        for j,t in enumerate((0.,.77,.93,1.)):
            p=m.vertices([((s-.5)*width,bend*max(0,(t-.77)/.23)**2*(.29+.71*s),
                            (.5-t)*height) for s in (0,1)])
            if last:
                v2=v+.986*t
                m.face([last[0],last[1],p[1],p[0]],WHITE,wear,'Notice',
                       [(u,v1),(u+.986,v1),(u+.986,v2),(u,v2)])
            last=p
            v1=v+.986*t


def joinery(m,shop):
    # Tiny tenancy labels are concentrated around the door jamb and fuse box.
    r=random.Random(4921+shop*421)
    sign=-1 if shop%2 else 1
    x=sign*2.405
    z=.588+r.uniform(.01,.39)
    for j in range(r.randint(4,9)):
        width=r.uniform(.069,.12)
        height=r.uniform(.046,.174)
        bill(m,(x+r.uniform(-.019,.014),.16+j*.0006,z),width,height,r.randrange(64),
             r.uniform(-.18,.16),r.randint(66,181),.004 if j%4==2 else .0)
        z+=height+r.uniform(.004,.036)
    bill(m,(-sign*(2.292-.087),.269,1.737),.177,.112,r.randrange(64),.018,142)
    # Vent door, service hours and inspection tags at the shuttered shop.
    if shop==4:
        for i in range(3):
            bill(m,(1.429+i*.19,-.028+i*.001,1.514+.018*i),.175,.211,37+8*i,.034*i,168,.007)
        bill(m,(1.956,-.025,1.981),.23,.254,14,.038,127)
    if shop in (1,3,6):
        for i in range(3):
            bill(m,(-1.717+.222*i,.0003+i*.001,.326),.206,.185,r.randrange(64),.047*i,134)
        bill(m,(-.219,-.058,1.87),.262,.284,r.randrange(64),-.042,182,.009)


def around(m,radius,z,w,h,angle,twist,slot,worn):
    """Ink on thin arcs, instead of flat planes floating above a round post."""
    pieces=7
    rows=(0.,.5,1.)
    u=(slot%8)+.008
    v=(slot//8)+.008
    for k,t in enumerate(rows):
        points=[]
        for i in range(pieces+1):
            a=angle+(i/pieces-.5)*w/radius+(t-.5)*h*twist/radius
            lift=(.5-i/pieces)*w*twist
            points.append((radius*cos(a),radius*sin(a),z+(.5-t)*h+lift))
        ring=m.vertices(points)
        if k:
            for i in range(pieces):
                u0=u+(1-i/pieces)*.984
                u1=u+(1-(i+1)/pieces)*.984
                v1=v+t*.984
                v0=v1-.492
                m.face([ring[i],ring[i+1],prev[i+1],prev[i]],WHITE,worn,'Notice',
                       [(u0,v1),(u1,v1),(u1,v0),(u0,v0)],True)
        prev=ring


def pole(m):
    r=random.Random(105)
    # The main pole tapers to 93 mm at 11.72 m. Fit the sleeve to the local radius.
    for j in range(39):
        z=r.uniform(.662,2.152)
        a=r.uniform(.944,5.886)
        if 1.294<z<1.551: z+=.284
        radius=.143-(.05/11.72)*z+.0022+.00012*j
        around(m,radius,z,r.uniform(.068,.239),r.uniform(.039,.137),a,r.uniform(-.224,.224),
               r.randrange(64),r.randrange(68,203))
    for j in (0,1):
        z=1.04+j*.783
        m.hoop((0,0,z),.142,.006,'a38d74',177,n=21,detail=5)
    # A replaceable access panel with a lock and weatherproof feed.
    m.box((.243,0,1.428),(.019,.327,.709),'60605d',167,.007)
    for j in (-1,1):
        m.rod((.252,-.154,1.41+j*.224),(.252,-.154,1.5+j*.224),.016,STEEL,174,n=10)
    for z in (1.168,1.196,1.224,1.252):
        m.box((.257,.002,z),(.017,.237,.013),IRON,192,.004)
    with m.local((.255,.015,1.537),(0,0,-pi/2)):
        bill(m,(0,0,0),.239,.265,16,.014,182,.004)
        bill(m,(-.048,.004,-.176),.129,.071,35,-.042,120,.002)
        m.rod((-.108,-.014,.192),(-.108,.008,.192),.012,ZINC,203,n=10)
    m.tube([(.18,.124,1.06),(.183,.127,.992),(.223,.133,.87),(.198,.133,.783),
            (.078,.11,.723),(.034,.129,.797)],.012,BLACK,n=7)
