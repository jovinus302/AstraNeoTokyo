"""Folding marquises. Keep the mouth and projection in step with the PCG drip sockets."""
from foundry import *
import random


def canopy(index):
    m=Foundry("Awning"+str(index),.25)
    wax=["902b26","1e4c51","a46a3d","4e3546","353742","c6bba1"][index]
    patch=["571918","163237","71522f","392334","27252a","853c32"][index]
    seam=["ecc4a1","dfc8a2","ecdebd","cba089","b2bbc8","65392d"][index]
    n=6 if index in (0,3,5) else 7
    width=4.926
    slope=.338 if index%3 else .229
    reach=[1.6,1.31,1.03,1.23,1.55,.986][index]
    lip=-slope*reach
    rnd=random.Random(3641+index)
    count=n*18
    cuts=[(-width*.5+width*i/count,i/count*n) for i in range(count+1)]
    prev=None
    bows=[]
    # Spanning cloth sags between bows. Each strip continues over the front
    # tube into the valance, whose creases follow the same cut lines.
    for j in range(22):
        pts=[]
        for i,(x,u) in enumerate(cuts):
            centre=sin(u*pi)**2
            wrinkle=.0071*sin(u*TAU*4.73+.254*j)+.0038*sin(7.63*x+1.13*j)
            if j<=14:
                t=j/14
                deflect=(.023+.019*sin(x*3.19+index))*centre*sin(pi*t)**.67
                y=reach*t
                z=lip*t+.012-deflect+wrinkle*sin(t*pi)*(.42+.58*centre)
            elif j==15:
                y=reach+.023
                z=lip+.001
            elif j==16:
                y=reach+.031
                z=lip-.03
            else:
                t=(j-16)/5
                edge=.169+(.032 if index in (0,2,4) else .004)*sin(2*pi*u)**2
                z=lip-.03-t*(edge-.03)+wrinkle*.22
                y=reach+.032+(.011*sin(11.43*u+index)+.008*sin(6.73*u)+wrinkle)*t
            pts.append((x,y,z))
        loop=m.vertices(pts)
        if prev:
            for i,(x,u) in enumerate(cuts[:-1]):
                stripe=(index==2 and i%18 in (2,3,4,5)) or (index==5 and i%18 in (11,12,13))
                colour=(patch if index==5 else seam) if stripe else wax
                code=221 if j<=15 else 92
                if i%18==0: code-=49
                m.face([prev[i],prev[i+1],loop[i+1],loop[i]],colour,code,'Sail',
                       [(x0,y+max(0,lip-z)) for x0,y,z in (last[i],last[i+1],pts[i+1],pts[i])],True)
        bows.append([pts[i] for i in range(0,count+1,18)])
        prev,last=loop,pts
    # Folded hem, waterproof stitching and a rolled leading spar.
    m.tube(last,.0051,seam,152,'Sail',n=6)
    m.tube([(x,y+.002,z+.0183) for x,y,z in last],.0025,seam,141,'Sail',n=5)
    m.rod((-2.468,reach-.004,lip-.024),(2.468,reach-.004,lip-.024),.0322,STEEL,174,n=12)
    m.rod((-2.467,.013,-.016),(2.467,.013,-.016),.0366,IRON,179,n=12)
    for i,track in enumerate(zip(*bows)):
        m.tube([(x,y,z+.003) for x,y,z in track[:17]],.005,patch,139,'Sail',n=5)
        m.tube([(x,y,z-.026) for x,y,z in track[:15]],.0146,'626567',176,n=7)
        x=track[0][0]
        m.hoop((x,reach+.031,lip-.069),.01,.0027,'aa906f',197,axis=Y,n=12,detail=4)
        m.rod((x,reach+.017,lip-.069),(x,reach+.034,lip-.069),.0068,'312c27',162,n=8)
    for i in range(n*20):
        x,y,z=rnd.choice(last)
        r=rnd.uniform(.0015,.0049)
        m.bulb((x+rnd.uniform(-.01,.01),y,z-r*.971),(r,r,r*rnd.uniform(1.1,2.47)),'9cc2cb',99,'Glass',6,4)
    for s in [-1,1]:
        x=s*2.294
        m.rod((x,0,-.68),(x,reach-.051,lip-.054),.025,IRON)
        m.rod((x,0,-.039),(x,reach-.051,lip-.054),.018,STEEL)
        m.box((x,-.01,-.364),(.089,.099,.758),IRON,174,.009)
        for z in (-.682,-.06):
            m.rod((x-.062,.053,z),(x+.067,.053,z),.0237,STEEL,192,n=9)
        m.rod((x*.815,.33,-slope*.33-.087),(x*.18,.33,-slope*.33-.087),.025,
              COOL if index%2 else AMBER,161,"Lamp")
        # Slotted housing between the light tube and cloth.
        m.box((x*.493,.313,-slope*.33-.055),(1.548,.094,.036),IRON,211,.007)
        m.tube([(x*.19,.31,-slope*.33-.089),(x*.13,.217,-.164),(x*.09,.088,-.19),
                (x*.081,-.055,-.171)],.0079,'222022',132,n=6)
    m.save()


def canopies():
    for i in range(6): canopy(i)
