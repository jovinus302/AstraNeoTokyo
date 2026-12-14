"""Hand-shaped transport shells in metres. +X is the direction of travel."""
from foundry import *


def shell(m,sections,col,alpha=197,mat='Enamel',fillet=.11,detail=3):
    """A run of chamfered sections (x, half-width, sill, roof, narrower at roof)."""
    prev = None
    for x,w,bottom,top,tuck in sections:
        ry,rz = min(fillet,w*.47),min(fillet,(top-bottom)*.483)
        points=[]
        for side,up,start in [(1,-1,-pi/2),(1,1,0),(-1,1,pi/2),(-1,-1,pi)]:
            cy = side*(w-ry-(tuck if up>0 else 0.))
            cz = top-rz if up>0 else bottom+rz
            for j in range(detail+1):
                a=start+(pi*.5)*j/detail
                points.append(V((x,cy+ry*cos(a),cz+rz*sin(a))))
        ring=m.vertices(points)
        if prev is None:
            m.face(ring[::-1],col,alpha,mat)
        else:
            distance=0.
            for j,a in enumerate(prev):
                k=(j+1)%len(ring)
                v1=distance+(points[k]-points[j]).length
                duv = [(last,distance),(last,v1),(x,v1),(x,distance)]
                m.face((a,prev[k],ring[k],ring[j]),col,alpha,mat,duv,True)
                distance=v1
        prev,last=ring,x
    m.face(prev,col,alpha,mat)


def ribbon(m,path,z,h,side,col,a,mat):
    # Path (x,y,optional delta-z) follows one side of a three-dimensional shell.
    for c,d in zip(path[:-1],path[1:]):
        x1,y1=c[:2]
        x2,y2=d[:2]
        z1,z2=z+(c[2] if len(c)>2 else 0.),z+(d[2] if len(d)>2 else 0.)
        v = [(x1,y1*side,z1+h*.5),(x2,y2*side,z2+h*.5),(x2,y2*side,z2-h*.5),(x1,y1*side,z1-h*.5)]
        if side<0:
            v.reverse()
        m.face(m.vertices(v),col,a,mat,[(x1,0),(x2,0),(x2,h),(x1,h)])


def stripe(m,x,y,z,w,h,col,a,mat='Lamp'):
    m.box((x,y,z),(.021,w,h),col,a,.008,mat)


def beacon(m,x,y,z,u,v,col=RED,level=154):
    m.box((x,y,z),(u,v,.036),IRON,185,.009)
    m.bulb((x,y,z+.029),(u*.455,v*.434,.052),col,level,"Lamp",n=10,segments=6)


def car_window(m,x,y,z,w,h,idx):
    s = 1. if y>0 else -1.
    m.box((x,y,z),(w+.117,.062,h+.113),BLACK,153,.029)
    aperture = round(min(1.,w/(h*2.08))*255)
    m.quad((x,y+s*.037,z),X*(w*s),-Z*h,WHITE,aperture,"Cabin",(1,1),(idx,0))
    for sign in [-1,1]:
        m.box((x,y+s*.049,z+sign*(h*.5+.007)),(w+.024,.017,.026),STEEL,197,.007)


def placard(m,x,y,z,w,h,style="Lintel",color=WHITE):
    side=1. if y>0 else -1.
    m.box((x,y,z),(w+.08,.064,h+.079),BLACK,129,.017)
    m.panel((x,y+side*.038,z),w,h,style,color,255,back=y<0)


def grille(m,x,y,z,span,count,sy=.117,axis=X,base=IRON):
    for j in range(count):
        offset=(j-(count-1)*.5)*span/count
        if axis==X:
            m.box((x+offset,y,z),(.026,sy,.046),base,177,.004)
        else:
            m.box((x,y+offset,z),(sy,.026,.046),base,177,.004)
