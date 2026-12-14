"""Additional invented handbill and badge artwork for the first block."""
from letterpress import *

NIGHT = "#101722"
SHADE = "#17273b"
TEA = "#f7ddac"
MILK = "#fff4ce"
SODA = "#80f8ec"
BRINE = "#145569"
VERMILION = "#ef462b"
ORCHID = "#fe6ea3"
SAFFRON = "#ffc04e"
INDIGO = "#374365"
PALETTE = [
    ("#ece6d0","#213251","#ae3528"),(NIGHT,TEA,VERMILION),
    ("#104848",SODA,"#fdc26b"),("#132232","#c8f2fa","#ff6c69"),
    ("#932d2d",MILK,"#ffb741"),(TEA,"#6b2921",VERMILION),
    ("#231422",ORCHID,SAFFRON),("#337891",MILK,"#ffe17c"),
    ("#225452","#fbf4ca","#ffa962"),("#341f26","#f58946",MILK),
    ("#132033","#41dcfb","#fcecc2"),("#172336","#f4c259","#f7506b"),
    ("#d2d0b2","#3c3a34","#b72629"),("#b52845",MILK,"#ffb6b2"),
    ("#221d30","#c9bcff","#45d7fa"),("#132833","#faf2db","#5bafae")]


def mark(d,x,y,size,ink,accent,base,key):
    def p(u,v):
        return x+u*size,y+v*size
    def leaf(points,c=ink):
        d.polygon([p(*q) for q in points],fill=c)
    def ring(cx,cy,r,c=ink,w=.052):
        d.ellipse([p(cx-r,cy-r),p(cx+r,cy+r)],outline=c,width=round(w*size))
    def bead(cx,cy,r,c=ink):
        d.ellipse([p(cx-r,cy-r),p(cx+r,cy+r)],fill=c)
    def cord(points,c=ink,w=.052):
        d.line([p(*q) for q in points],fill=c,width=max(1,round(w*size)),joint="curve")

    design = key%12
    if design==0:
        # Folded heron and rising moon
        bead(.29,-.33,.397,accent)
        leaf([(-.98,-.625),(-.247,-.42),(.027,.053),(.203,-.211),(.624,-.075),
              (.31,-.016),(.23,.456),(-.68,.711),(-.389,.308)])
        leaf([(-.38,.292),(-.08,.13),(-.63,-.825),(-.593,-.056)],base)
        leaf([(.081,.163),(-.765,.1),(-.326,.426)],accent)
        bead(.274,-.108,.029,base)
    elif design==1:
        # Kettle and vapour, screen-printed in two colours
        leaf([(-.776,-.139),(.773,-.139),(.59,.362),(.28,.555),(.293,.65),
              (-.287,.65),(-.3,.563),(-.603,.345)])
        for index in range(4):
            cord([(-.779+.028*index,.061+index*.046),(.76-.028*index,.061+index*.046)],
                 (base,accent,accent,base)[index],.047)
        for i in [-1,0,1]:
            cord([(.284*i+.065*sin(t*.23),-.816+t*.018) for t in range(30)],accent,.079)
        cord([(-.501,-.114),(.768,-.338)],base,.027)
    elif design==2:
        # Tide charts
        for j in range(6):
            yy=-.47+j*.183
            cord([(-.781+i*.024,yy+.11*sin((i/65)*TAU+.18*j)) for i in range(66)],
                 accent if j in (2,3) else ink,.095)
        ring(0,0,.954,ink,.031)
    elif design==3:
        # Two fabrics in opposing sweeps
        for i in range(3):
            r=.866-i*.17
            def arc(t): return (r*cos(t),r*sin(t))
            cord([arc(1.61*j/11-2.4) for j in range(20)],ink,.105)
            cord([arc(1.61*j/11+.748) for j in range(20)],accent,.105)
        bead(.005,.0,.28,ink)
        leaf([(-.004,-.24),(.14,0),(-.004,.191),(-.14,.02)],base)
    elif design==4:
        # Lantern on a wire
        cord([(-.872,-.49),(.854,-.76)],accent,.063)
        leaf([(-.261,-.707),(.248,-.707),(.249,-.518),(-.253,-.518)])
        for k in range(7):
            v=k*.148-.492
            w=.538*sqrt(1.-(v/.647)**2)
            cord([(-w,v),(w,v)],ink,.117)
        cord([(0,.44),(0,.777)],accent,.062)
        cord([(-.169,.837),(.175,.837)],accent,.051)
    elif design==5:
        # Concentric shell segments
        for i in range(9):
            a=(i-4)*.277
            sz=.961-.018*abs(i-4)
            leaf([(.124*sin(a),.53-.124*cos(a)),(sz*sin(a-.117),.303-sz*cos(a-.117)),
                  ((sz+.068)*sin(a),.303-(sz+.068)*cos(a)),(sz*sin(a+.117),.303-sz*cos(a+.117))],
                 accent if i in (1,4,7) else ink)
        bead(0,.554,.103)
        cord([(-.375,.68),(.375,.68)],ink,.071)
    elif design==6:
        # Carp passing two rising bubbles
        ring(-.49,-.536,.103,ink,.038)
        ring(-.246,-.78,.081,accent,.041)
        leaf([(-.914,.149),(-.623,-.162),(-.284,-.347),(.154,-.298),(.513,-.047),(.833,-.519),(.721,-.066),
              (.878,.434),(.479,.195),(.017,.383),(-.316,.406),(-.724,.311)])
        bead(-.555,.047,.063,base)
        for j in range(3):
            a=-.217+.181*j
            cord([(a,-.337+j*.061),(a+.109,-.07),(a+.058,.175),(a-.042,.383-j*.029)],base,.032)
        leaf([(-.33,.076),(.158,.33),(-.087,.648)],accent)
    elif design==7:
        # Stepped tower seen through an ellipse
        for j in range(6):
            h=(.4,.19,.087,.034,.088,.154)[j]
            yy=-.517+j*.227
            d.rectangle([p(-h-.115,yy),p(h+.115,yy+.118)],fill=ink if j!=2 else accent)
        cord([(0,-.894),(0,.725)],accent,.036)
        cord([(.824*cos(a),.313*sin(a)-.37*cos(a)) for a in np.linspace(0,TAU,72)],ink,.042)
    elif design==8:
        # Broad leaf sitting in a painted arch
        leaf([(-.592,.526),(-.679,-.067),(-.436,-.398),(.106,-.615),(.689,-.597),
              (.626,-.067),(.321,.299),(-.154,.542)])
        cord([(-.689,.647),(-.396,.244),(.49,-.401)],base,.071)
        cord([(-.661,.78),(-.447,.386),(.164,-.127)],accent,.044)
        cord([(.81*cos(a),.81*sin(a)) for a in np.linspace(-2.95,1.481,57)],accent,.054)
    elif design==9:
        for i in range(22):
            a=TAU*i/22
            c,s=cos(a),sin(a)
            d0=.267+.119*sin(a*3.)
            r=.756+.171*sin(a*3.25)
            cord([(d0*c,d0*s),(r*c,r*s)],ink if i%3 else accent,.079)
        bead(.0,.0,.133,accent)
    elif design==10:
        # Layered dumplings and embossed folds
        for j in range(3):
            withx=(-.377,.38,.0)[j]
            yy=(-.273,-.273,.337)[j]
            leaf([(withx+.342*cos(a),yy+.25*sin(a)) for a in np.linspace(0,TAU,30)],ink if j!=1 else accent)
            for i in (-1,0,1):
                u=withx+i*.114
                cord([(u+.029,yy-.173),(u-.023,yy-.083),(u+.008,yy+.034)],base,.041)
    else:
        # Edge-lit theatre entrance in perspective
        for i in range(4):
            sx=.792-.18*i
            cord([(-sx,.746),(-sx,-sx*.88),(.75*sx,-sx),(.97*sx,-sx*.78),(.97*sx,.746)],
                 ink if i%2 else accent,.085)
        cord([(-.177,-.111),(.172,-.111),(.199,.759)],ink,.052)


def crest(i):
    bg,fg,hi=PALETTE[(i*5+i//12*3)%16]
    # Circular cases mask the corners of these square plates.
    img=Image.new("RGB",(1024,1024),bg)
    d=ImageDraw.Draw(img)
    d.ellipse((35,35,989,989),outline=hi,width=18)
    if i%3!=1:
        d.ellipse((63,63,961,961),outline=fg,width=6)
        mark(d,512,512,414,fg,hi,bg,i)
    else:
        mark(d,512,468,341,fg,hi,bg,i)
        line_of_type(d,(327,800),(697,800),4,74,fg,i+173,.097,1)
    return img.resize((512,512),Image.Resampling.LANCZOS)


def late(i):
    w,h=384,1536
    base,ink,hi=PALETTE[(i*11+i//4*3)%16]
    rnd=random.Random(45199+i)
    img=Image.new("RGB",(w,h),base)
    d=ImageDraw.Draw(img)
    design=(i*7+i//8)%7
    def line(x,a,b,n,s,c,k=0,weight=.089,style=0):
        line_of_type(d,(x,a),(x,b),n,s,c,i*173+k+761,weight,style)
    def strip(y,c,sz=33):
        line_of_type(d,(32,y),(352,y),9,sz,c,1880+i+y,.071)
    def box(x,y,u,v,c):
        d.rectangle((x,y,u,v),fill=c)
    def reeds(x,a,b,c):
        for y in range(a,b,23):
            box(x-2,y,x+2,y+13,c)
    if design==0:
        d.rounded_rectangle((13,16,w-13,h-16),radius=138,outline=hi,width=5)
        d.rounded_rectangle((26,30,w-26,h-30),radius=130,outline=ink,width=9)
        mark(d,192,228,146,ink,hi,base,i)
        for n in range(3):
            y=530+n*322
            glyph(d,(190,y),235,ink,1153+i*37+n,.13,2)
            d.ellipse((307,y+46,333,y+72),fill=hi)
        strip(1363,hi,26)
        d.ellipse((177,1432,207,1462),fill=ink)
    elif design==1:
        box(0,0,w,319,hi)
        mark(d,192,153,158,base,ink,hi,i+2)
        line(196,357,1260,4,199,ink,0,.111,1)
        box(19,1296,365,1511,ink)
        strip(1348,base)
        strip(1405,base,26)
        strip(1463,base,23)
        for x in (28,355):reeds(x,338,1260,hi)
    elif design==2:
        box(14,112,372,126,hi)
        strip(66,ink,29)
        line(94,157,1238,12,74,hi,4,.118)
        line(227,133,1264,5,185,ink,7,.132,2)
        mark(d,192,1374,147,ink,hi,base,i)
    elif design==3:
        for j in range(3):
            y=225+j*476
            d.rounded_rectangle((26,y-186,358,y+176),49,outline=hi,width=11)
            glyph(d,(192,y),244,ink,1083+i+j*23,.099,1)
            strip(y+212,ink,26)
            box(5,y+244,w-5,y+256,hi)
    elif design==4:
        for j in range(3):
            x=197+int(63*sin(i+j*1.58))
            y=266+j*393
            rad=118+j*12
            d.ellipse((x-rad,y-rad,x+rad,y+rad),fill=ink if j!=1 else hi)
            glyph(d,(x,y),1.262*rad,base,i*19+933+j,.132,2)
        mark(d,192,1371,131,hi,ink,base,i+4)
        for x in (18,w-18): reeds(x,21,1493,ink)
    elif design==5:
        mark(d,192,209,193,hi,ink,base,i+7)
        box(31,426,w-31,433,ink)
        n=rnd.randint(3,5)
        line(192,462,1328,n,min(252,782//n),ink,2,.148,2)
        box(17,1348,w-17,1506,hi)
        strip(1398,base)
        strip(1460,base,28)
    else:
        for j in range(2):
            y=673*j
            d.ellipse((42,46+y,342,352+y),outline=ink,width=9)
            mark(d,192,199+y,139,hi,ink,base,i+5*j)
            line_of_type(d,(32,469+y),(352,469+y),2,145,ink,i*19+j*25,.125,2)
            strip(609+y,hi,27)
        d.rounded_rectangle((35,1368,w-35,1493),21,fill=ink)
        strip(1428,base)
    pixels=np.asarray(img,dtype=np.float32)
    v,u=np.ogrid[0:h,0:w]
    edge=np.minimum(np.minimum(v,h-v),np.minimum(u,w-u))
    dust=.94+.038*np.cos(u*.031+v*.003)+.021*np.cos(v*.046+i)+.026*np.sin(v*.174+u*.008)
    dust*=1.-.43*np.exp(-edge/24)
    for _ in range(18):
        x=rnd.randrange(w)
        top=rnd.randrange(h)
        end=min(h,top+rnd.randrange(15,184))
        dust[top:end,x:x+rnd.randint(1,4)]*=rnd.uniform(.61,1.1)
    return Image.fromarray(np.clip(pixels*dust[:,:,None],0,255).astype("uint8")).resize((256,1024),Image.Resampling.LANCZOS)


if __name__=="__main__":
    atlas("T_Tavern",16,4,late)
    atlas("T_Badge",4,8,crest)
