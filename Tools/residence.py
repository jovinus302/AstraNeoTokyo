"""Perspective room atlas for interior mapping, with an independent foreground.

One unit is a window bay. The virtual eye sits one unit in front of the
front wall. The back wall projects into the middle half of each tile.
"""
from pathlib import Path
from math import cos, sin, pi, sqrt
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ART=Path(__file__).resolve().parents[1]/'Work'/'Art'
N=384
TILE=256
BAYS=8
z0,x0=np.mgrid[:N,:N].astype(np.float32)
u=(x0+.5)/N-.5
v=.5-(z0+.5)/N
edge=np.maximum(np.abs(u),np.abs(v))
t=np.minimum(1.,.5/np.maximum(edge,.001)-1.)
x,z=u*(1.+t),v*(1.+t)
floor=(z<=-.499) & (t<1.)
ceiling=(z>=.499) & (t<1.)
sides=(~floor)&(~ceiling)&(t<1.)
at_wall=np.minimum(.5-np.abs(x),.5-np.abs(z))
trim=np.where(t<1,np.minimum(1.-t,np.maximum(.5-np.abs(x),.5-np.abs(z))),at_wall)
linens=np.array([[1.,.837,.667],[.717,.859,.969],[.962,.702,.506],[.799,.936,.92],
                 [.86,.88,.877],[.989,.931,.822],[.804,.78,.889],[.958,.735,.624]],np.float32)


def tile(num):
    rng=random.Random(53961+num*617)
    noise=np.random.default_rng(8188+64*num)
    design=num%8
    dye=linens[(num//8+design*3)%8]
    # Broad pools of light, contact falloff and a soft near shadow at the frame.
    left=rng.uniform(-.35,.35)
    power=rng.uniform(.83,1.13)
    radiance=52.+131./(1.+4.7*(x-left)**2+2.8*(t-.583)**2+2.73*(z-.395)**2)
    radiance*=np.where(ceiling,1.1,np.where(floor,.486,np.where(sides,.858,1.)))
    radiance*=1.-.26*np.exp(-np.maximum(trim,0)*12.)
    radiance*=.785+.215*np.minimum(1.,t*5.9)
    radiance+=noise.normal(0,1.95,(N,N))
    if num%3:
        radiance-=floor*(np.mod(x*8.,1.)<.039)*9.7
        radiance-=floor*(np.mod(t*3.+np.floor(x*8.)*.487,1.)<.027)*6.4
    if design in (1,3,4,7):
        radiance-=ceiling*(np.mod(t*4.,1.)<.022)*26.
        radiance-=ceiling*(np.mod(x*5.,1.)<.024)*21.
    bg=Image.fromarray(np.clip(radiance[:,:,None]*dye[None,None,:]*power,0,255).astype('uint8'))
    pen=ImageDraw.Draw(bg)
    def col(a,hue=(1.,1.,1.)):
        return tuple(int(max(0,min(255,v*k*a))) for k,v in zip(hue,dye))
    def p(x,y,z):
        return (round(N*(.5+x/(1+y))),round(N*(.5-z/(1+y))))
    def plane(pts,c):
        pen.polygon([p(*pt) for pt in pts],fill=c)
    def front(x,y,z,w,h,c):
        plane([(x,y,z),(x+w,y,z),(x+w,y,z+h),(x,y,z+h)],c)
    def box(x,y,z,w,d,h,c):
        if x>0 or x+w<0:
            ax=x if x>0 else x+w
            plane([(ax,y,z),(ax,y+d,z),(ax,y+d,z+h),(ax,y,z+h)],tuple(int(a*.76) for a in c))
        k=z+h if z+h<0 else z
        plane([(x,y,k),(x+w,y,k),(x+w,y+d,k),(x,y+d,k)],
              tuple(min(255,int(a*(1.27 if k==z+h else .535))) for a in c))
        front(x,y,z,w,h,c)
    # Baseboards, HVAC grilles, reveals, wall trim, recessed downlights.
    for s in (-1,1):
        plane([(.5*s,.04,-.499),(.5*s,1.,-.499),(.5*s,1.,-.449),(.5*s,.04,-.449)],col(58))
        plane([(.5*s,.02,.499),(.5*s,1.,.499),(.5*s,1.,.468),(.5*s,.02,.468)],col(111))
        if num%4!=1:
            y=.39 if s<0 else .267
            h=.037
            for j in range(2):
                k=y+j*.383
                ax=.246*s
                plane([(ax-h,k,.489),(ax+h,k,.489),(ax+h,k+.26,.489),(ax-h,k+.26,.489)],col(96))
                plane([(ax-h*.77,k+.01,.481),(ax+h*.77,k+.01,.481),
                       (ax+h*.77,k+.24,.481),(ax-h*.77,k+.24,.481)],col(313))
        else:
            # Distant pendant lamps at two depths.
            y=.654 if s<0 else .36
            ax=.257*s
            front(ax,y,.268,.006,.225,col(42))
            plane([(ax-.032,y,.3),(ax+.032,y,.3),(ax+.073,y,.223),(ax-.073,y,.223)],col(83))
            front(ax-.07,y,.218,.14,.016,col(327))
    front(-.5,1.,-.499,1.,.051,col(54))
    # Rear wall and shelves. This is actual perspective geometry on the atlas,
    # so the side walls and ceiling are useful even in grazing-angle views.
    if design in (0,1,5,7):
        width=.794 if design==1 else rng.uniform(.307,.49)
        ax=-.47 if num//8%2 else .469-width
        box(ax,.813,-.487,width,.184,.753,col(42,(.98,.83,.7)))
        for j in range(5):
            h=-.468+j*.147
            box(ax+.009,.803,h,width-.018,.022,.013,col(86))
            cursor=ax+.019
            while cursor<ax+width-.061:
                size=rng.uniform(.011,.047)
                colour=col(rng.uniform(49,172),rng.choice([(1.,.54,.48),(.48,.55,1.),(.68,.96,.88),(.97,.929,.7)]))
                top=rng.uniform(.069,.13)
                if j<=1 and rng.random()<.34:
                    size=.097
                    top=.092
                    colour=col(126)
                front(cursor,.786,h+.014,size,top,colour)
                front(cursor+.001,.781,h+.034,size-.003,.005,col(63))
                cursor+=size+.003
        if width<.66:
            offset=.106 if ax<0 else -.396
            front(offset,.99,-.08,.296,.352,col(36))
            front(offset+.01,.988,-.064,.276,.326,col(110,(.733,.874,1.)))
            for j in range(6):
                front(offset+.027+.036*j,.987,-.053,.028,rng.uniform(.015,.189),col(rng.randrange(51,114)))
    elif design in (2,6):
        side=-.477 if num%3 else .102
        box(side,.826,-.5,.379,.168,.893,col(91,(.917,.814,.723)))
        front(side+.189,.814,-.5,.007,.896,col(39))
        for ax in (.166,.213):
            front(side+ax,.799,-.094,.006,.084,col(161))
        x1=-.39 if side>0 else -.078
        front(x1,.989,-.356,.38,.62,col(67))
        front(x1+.027,.984,-.334,.336,.578,col(141,(.78,.946,1.17)))
        for j in range(4):
            front(x1+.013,.972,-.177+j*.102,.36,.005,col(112))
        box(x1,.714,-.5,.39,.24,.209,col(128))
        box(x1+.025,.665,-.31,.34,.298,.048,col(193))
        for j in range(2):
            box(x1+.033+j*.177,.757,-.268,.141,.129,.062,col(181))
    else:
        front(-.422,.986,-.129,.853,.476,col(59))
        front(-.409,.976,-.119,.826,.455,col(183))
        for j in range(15):
            ax=rng.uniform(-.369,.226)
            z1=rng.uniform(-.094,.295)
            front(ax,.966,z1,rng.uniform(.012,.123),.009,col(91,(.45,.83,1.)))
        box(-.459,.755,-.488,.91,.243,.196,col(94))
        box(-.474,.719,-.301,.941,.275,.037,col(54))
        for ax in [-.313,.128]:
            box(ax,.873,-.278,.173,.101,.108,col(164))
    # A side window, doorway or tall wall panel visible during the lift.
    s=(-1 if num%2 else 1)
    y=.189+rng.random()*.32
    for i in range(3):
        ax=s*(.499-i*.005)
        d=.35-i*.024
        bottom=-.445+.025*i
        top=.262-.021*i
        plane([(ax,y,bottom),(ax,y+d,bottom),(ax,y+d,top),(ax,y,top)],
              col([63,146,85 if design<3 else 119][i]))
        y+=.012
    bg=bg.filter(ImageFilter.GaussianBlur(.69))
    # Independent front plane. The alpha stays zero outside the silhouettes.
    fg=Image.new('RGBA',(N,N),(28,26,25,0))
    pen=ImageDraw.Draw(fg)
    def q(x,z):
        return (round(N*(x+.5)),round(N*(.5-z)))
    def circle(x,z,w,h,colour):
        pen.ellipse([q(x-w,z+h),q(x+w,z-h)],fill=colour)
    def rect(x,z,w,h,colour):
        pen.rectangle([q(x,z+h),q(x+w,z)],fill=colour)
    def poly(pts,c):
        pen.polygon([q(*pt) for pt in pts],fill=c)
    def line(pts,c,r):
        pen.line([q(*pt) for pt in pts],fill=c,width=max(1,int(r*N)),joint='curve')
    def plant(x,z,size):
        rect(x-size*.31,z,.62*size,.49*size,col(62))
        rect(x-size*.35,z+.442*size,.7*size,.107*size,col(87))
        for i in range(14):
            dx=rng.uniform(-.62,.62)*size
            h=rng.uniform(.48,1.73)*size-abs(dx)*.364
            dark=col(rng.randint(43,84),(.55,1.,.67))
            line([(x,z+.471*size),(x+dx*.4,z+h*.83),(x+dx,z+h)],dark,.0063)
            poly([(x+dx*.41,z+h*.66),(x+dx-size*.138,z+h*.97),(x+dx*1.18,z+h*1.162),
                  (x+dx+size*.126,z+h*.93)],dark)
    def figure(x,z,s):
        body=col(44,(.913,.9,1.09))
        hair=col(28)
        head=col(80,(1.,.766,.69))
        x+=s*.039
        z+=.27
        rect(x-.028,z-.114,.054,.076,head)
        circle(x,z-.015,.04,.054,head)
        circle(x+s*.019,z,.042,.053,hair)
        circle(x+.044*s,z-.034,.016,.031,hair)
        circle(x-.039*s,z-.024,.007,.008,head)
        poly([(x-.069,z-.115),(x-.024,z-.083),(x+.024,z-.081),(x+.072,z-.113),
              (x+.091,z-.32),(x-.059,z-.32)],body)
        line([(x+.044*s,z-.114),(x+.018*s,z-.236),(x-.084*s,z-.253)],col(54),.052)
        circle(x-.092*s,z-.248,.029,.017,head)
    y=-.322+rng.uniform(.005,.069)
    if num%3==0 or design in (0,3):
        # Table, monitors, cables and desk lamp.
        ax=rng.uniform(-.383,-.344)
        rect(ax,y-.023,.797,.023,col(52))
        for dx in (.01,.734): rect(ax+dx,-.5,.026,.49+y,col(56))
        if num//8%2==1 or design==0: figure(.077,y+.025,1)
        else:
            rect(.071,-.5,.034,.27,col(42))
            circle(.083,-.21,.091,.118,col(63))
        rect(-.21,y,.016,.117,col(41))
        rect(-.318,y+.091,.227,.127,col(33))
        if num%5==3:
            rect(-.31,y+.098,.208,.108,col(195,(.386,.891,1.38)))
        rect(-.26,y,.107,.013,col(61))
        rect(-.051,y,.029,.047,col(126))
        line([(.31,y),(.213,y+.163),(.284,y+.286)],col(66),.012)
        circle(.283,y+.273,.052,.023,col(49))
        rect(.24,y+.259,.076,.009,col(294))
        plant(-.373,y,.085)
    elif design in (2,6):
        plant(.318,-.5,.274)
        rect(-.43,-.5,.349,.29,col(65))
        for j in range(3):
            rect(-.422,-.485+j*.089,.321,.078,col(87))
            rect(-.302,-.447+j*.089,.098,.012,col(44))
    else:
        if num%4==1: figure(-.269,-.169,-1)
        rect(-.444,-.5,.883,.233,col(69))
        for j in range(7):
            w=rng.uniform(.042,.096)
            h=rng.uniform(.046,.164)
            rect(-.396+j*.109,-.266,w,h,col(rng.randrange(46,127)))
        plant(.283,-.269,.122)
    # Dark irregular folds or an open drape at one jamb.
    if num%6 in (0,1,3):
        side=-1 if num%2 else 1
        for j in range(rng.randrange(5,10)):
            x1=side*(.5-j*.016)
            a=rng.uniform(.014,.023)
            poly([(x1-a,.5),(x1+a,.5),(x1+.01,-.46),(x1-.016,-.45)],
                 col(rng.randint(58,114),(.931,.899,.896)))
    return bg,fg


def generate():
    out=Image.new('RGB',(TILE*BAYS,)*2)
    near=Image.new('RGBA',out.size)
    for i in range(BAYS*BAYS):
        bg,fg=tile(i)
        at=(TILE*(i%BAYS),TILE*(i//BAYS))
        out.paste(bg.resize((TILE,TILE),Image.Resampling.LANCZOS),at)
        near.paste(fg.resize((TILE,TILE),Image.Resampling.LANCZOS),at)
    ART.mkdir(exist_ok=True,parents=True)
    out.save(ART/'T_Suite.png')
    near.save(ART/'T_Tenant.png')
    sample=Image.new('RGB',(TILE*4, TILE*3))
    for j,i in enumerate([0,3,14,25,31,32,37,42,43,50,57,61]):
        x,y=TILE*(i%BAYS),TILE*(i//BAYS)
        frame=out.crop((x,y,x+TILE,y+TILE))
        prop=near.crop((x,y,x+TILE,y+TILE)).resize((187,187),Image.Resampling.LANCZOS)
        frame.paste(prop,(34,34),prop.getchannel('A'))
        sample.paste(frame,(TILE*(j%4),TILE*(j//4)))
    sample.save(ART.parent/'Suites.jpg',quality=94)
    print('ASTRA_ROOMS',BAYS*BAYS,out.size)


if __name__=='__main__':
    generate()
