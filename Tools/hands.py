"""Bent fingers and articulated grips in the local frame of the utensil or umbrella."""
from faces import *


def digit(m,points,radii,colour,nail,normal,segments=11):
    # A single smooth skin across the knuckle and the joint pads. The bent
    # axis is parallel-transported to keep the nail facing out of the hand.
    points=[V(p) for p in points]
    N=V(normal).normalized()
    rgb=bytes.fromhex(colour)
    prev=None
    for j,(p,r) in enumerate(zip(points,radii)):
        d=(points[min(len(points)-1,j+1)]-points[max(0,j-1)]).normalized()
        t=N.cross(d)
        if t.length_squared<.03: t=d.orthogonal()
        t.normalize()
        N=d.cross(t).normalized()
        ring=m.vertices([p+t*(r*cos(i*TAU/segments))+N*(.889*r*sin(i*TAU/segments)) for i in range(segments)])
        if prev is None: m.face(ring[::-1],colour,169,FIBRE)
        else:
            k=(1.,.96,.889,.93,1.,.969,.928,1.,1.)[min(j,8)]
            tint=bytes(int(b*k) for b in rgb).hex()
            for i in range(segments):
                h=(i+1)%segments
                m.face([prev[i],prev[h],ring[h],ring[i]],tint,171,FIBRE,
                       [(i*.005,j*.011),((i+1)*.005,j*.011),((i+1)*.005,(j+1)*.011),
                        (i*.005,(j+1)*.011)],True)
        prev=ring
    m.face(ring,colour,169,FIBRE)
    # Flattened nail with a tapered margin and a small crescent of keratin.
    D=(points[-1]-points[-3]).normalized()
    B=V(normal).normalized().cross(D).normalized()
    N=D.cross(B).normalized()
    width=radii[-3]*.727
    centre=points[-2]-.42*width*D+N*(radii[-3]*.809)
    r1=None
    for j,(u,w) in enumerate([(-1.,.44),(-.6,.934),(.386,1.),(.71,.829),(.888,.418)]):
        ring=m.vertices([centre+D*(u*width)+B*width*w*t+N*width*(.139-.314*t*t-.187*u*u)
                         for t in (-1.,-.55,0.,.55,1.)])
        if r1:
            for h in range(4):
                m.face([r1[h],ring[h],ring[h+1],r1[h+1]],nail if j!=4 else 'd6b69f',177,FIBRE,smooth=True)
        r1=ring


def grip(m,kind):
    # Shaft on local Z. The thumb closes over the ring of fingers.
    c=SKINS[kind]
    n=['ca907c','cf8d76','d99b84','b37863','aa715e'][kind]
    shape(m,[(-.043,.014,.018,-.022,.0),(-.035,.02,.027,-.021,.0),
             (-.019,.024,.032,-.023,.0),(.019,.022,.033,-.023,0),
             (.032,.019,.031,-.023,.0),(.045,.015,.017,-.026,.0)],c,173,19)
    for i in range(4):
        z=-.0303+i*.0196
        # Index and middle fingertips reach a little further than the others.
        w=(1.034,1.02,.981,.844)[i]
        l=(.001,.002,-.002,-.009)[i]
        digit(m,[(-.022,-.017,z+.004),(-.015,-.026,z+.002),(-.008,-.029,z),
                 (.005,-.029,z),(.017,-.024,z-.001),(.024,-.013,z-.003),
                 (.025,.003,z-.004),(.019,.015+l,z-.006),(.012,.019+l,z-.006),(.009,.02+l,z-.006)],
                 [w*r for r in (.013,.0109,.0114,.0094,.0109,.0096,.0097,.0083,.0062,.0021)],c,n,(.699,.7,.1))
    soft(m,(-.02,.022,-.017),(.027,.017,.031),c,174,n=14,steps=9)
    digit(m,[(-.028,.019,-.006),(-.018,.027,-.02),(-.006,.029,-.03),(.009,.027,-.035),
             (.021,.021,-.036),(.029,.012,-.033),(.03,.006,-.029),(.029,.003,-.027)],
            [.016,.015,.014,.0126,.0129,.0112,.008,.0028],c,n,(.884,.392,-.31),13)


def relaxed(m,kind):
    c=SKINS[kind]
    shape(m,[(-.051,.033,.017,0.,-.002),(-.027,.041,.019,0.,0.),(.011,.039,.023,0.,0.),
             (.037,.033,.022,0.,.0),(.061,.028,.022,0.,0.)],c,172,16)
    for i in range(4):
        x=.0295-i*.0191
        l=(.067,.076,.068,.054)[i]
        digit(m,[(x,.002,-.038),(x,.001,-.046),(x,0,-.056),(x,-.005,-.036-l*.5),
            (x,-.012,-.04-l*.753),(x-.002,-.024,-.038-l*.912),(x-.003,-.03,-.037-l),(x-.003,-.032,-.037-l)],
            [.011,.0104,.0091,.0096,.0085,.0076,.0059,.0019],c,'d29681',(.02,.829,-.5),8)
    digit(m,[(.022,.0,.019),(.037,-.004,-.006),(.049,-.01,-.021),(.056,-.02,-.037),
             (.055,-.032,-.05),(.054,-.039,-.057),(.052,-.042,-.058)],
            [.019,.016,.014,.012,.0114,.0083,.0027],c,'d29681',(1.,0,0),9)
