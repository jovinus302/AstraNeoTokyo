"""Original screen-printed lantern sleeves and water-stained street paper."""
from afterhours import mark, PALETTE
from letterpress import (Image, ImageDraw, glyph, line_of_type, atlas,
                         np, random, pi, cos, sin)


def sleeve(i):
    """Ink and vermilion stamp masks on one half of the lampshade."""
    img=Image.new("RGB",(1024,1024),0)
    d=ImageDraw.Draw(img)
    ink=(255,0,0)
    lacquer=(0,255,0)
    unpainted=(0,0,0)
    # Narrow paper panels alternate full-height inscriptions and round seals.
    if i%4==0:
        for j in range(2):
            glyph(d,(508-11*j,357+j*306),294,ink,1479+92*i+j,.119,2)
        for j in range(2):
            d.line((303-9*j,204,303-9*j,826),fill=ink,width=5)
        line_of_type(d,(714,242),(714,559),5,49,ink,429+i,.124,2)
        d.rounded_rectangle((668,638,772,785),9,fill=lacquer)
        line_of_type(d,(719,647),(719,769),2,49,unpainted,491+i,.106,1)
    elif i%4==1:
        d.ellipse((266,241,765,762),outline=ink,width=21)
        d.ellipse((298,271,732,727),outline=ink,width=6)
        mark(d,515,492,197,ink,lacquer,unpainted,(7*i+3+i//12*4)%12)
        line_of_type(d,(374,820),(641,820),3,69,ink,i+141,.099,1)
    elif i%4==2:
        for j in range(5):
            d.arc((211+22*j,186+36*j,808-22*j,842-36*j),-55,71,fill=ink,width=10-2*j)
            d.arc((211+22*j,186+36*j,808-22*j,842-36*j),125,256,fill=ink,width=10-2*j)
        glyph(d,(510,499),321,ink,6313+57*i,.134,2)
        mark(d,512,249,69,lacquer,ink,unpainted,i+5)
        line_of_type(d,(401,775),(610,775),3,58,ink,529+i,.108,1)
    else:
        for y in (232,759):
            d.line((259,y,762,y),fill=ink,width=15)
            d.line((271,y+21,753,y+21),fill=ink,width=5)
        mark(d,507,449,181,ink,lacquer,unpainted,i+1+i//12*5)
        line_of_type(d,(317,673),(714,673),5,69,ink,731+i,.105,2)
    rng=np.random.default_rng(2187+i)
    arr=np.asarray(img,dtype='float32')
    fibre=rng.uniform(.955,1.035,(1024,1024,1))
    for j in range(53):
        x,y=rng.integers(260,759),rng.integers(215,816)
        fibre[y:y+rng.integers(1,12),x:x+rng.integers(1,8)]*=.21
    return Image.fromarray((arr*fibre).clip(0,255).astype('uint8')).resize((512,512),Image.Resampling.LANCZOS)


def notice(i):
    """Screen prints, service permits, circular labels and night-fair handbills."""
    r=random.Random(28042+i)
    base,dark,light=PALETTE[(i*5+i//7)%16]
    buff=r.choice(('#f8ecd1','#ead4aa','#e2e2d8','#f4e1c1','#bacfd0'))
    if i%7 in (0,2,4): base,dark,light=buff,r.choice(('#203045','#2c221b','#1b3f40')),'#bd3321'
    img=Image.new("RGB",(512,512),base)
    d=ImageDraw.Draw(img)
    k=i*161803
    kind=i%7
    if kind==0:
        d.rectangle((13,14,498,480),outline=dark,width=7)
        d.rectangle((21,21,491,134),fill=dark)
        line_of_type(d,(54,74),(451,74),5,61,base,k,.108,1)
        for j in range(6):
            line_of_type(d,(46,176+j*41),(425,176+j*41),10+j%3,27,dark,k+18+j,.122,0)
            d.line((38,192+j*41,477,192+j*41),fill=dark,width=1)
        d.ellipse((351,331,476,456),outline=light,width=8)
        glyph(d,(412,396),86,light,k+371,.125,2)
    elif kind in (1,6):
        d.rectangle((14,14,498,498),outline=dark,width=7)
        d.ellipse((69,18,433,382),outline=light,width=14)
        mark(d,251,194,158,dark,light,base,i//2+6)
        d.rectangle((24,396,488,489),fill=dark)
        line_of_type(d,(72,444),(440,444),5,57,base,k,.124,1)
    elif kind==2:
        d.rectangle((18,18,493,493),outline=dark,width=7)
        for y in (28,408):
            for j in range(9):
                x=35+j*48
                d.polygon(((x+21,y),(x+46,y),(x+27,y+73),(x+1,y+73)),fill=light)
        d.ellipse((57,121,317,381),outline=light,width=19)
        mark(d,183,247,103,dark,light,base,(7+i)%12)
        for j in range(2):
            line_of_type(d,(362+71*j,112),(362+71*j,369),4,54,dark,k+j,.117,2)
    elif kind==3:
        # Hand-inked two-colour fireworks over little rooflines.
        for j in range(14):
            x=42*j
            h=r.randrange(175,344)
            d.rectangle((x,h,x+39,396),fill=light if j%4 else dark)
            for y in range(h+13,375,23):
                for t in (9,21,33):
                    if r.random()<.429: d.rectangle((x+t-3,y,x+t+3,y+11),fill=base)
        for x,y,n,rad,c in [(173,117,28,113,dark),(362,228,14,78,light)]:
            for j in range(n):
                a=j*pi*2/n+.034
                t=r.uniform(.46,.812)
                d.line((x+rad*t*cos(a),y+rad*t*sin(a),x+rad*cos(a),y+rad*sin(a)),fill=c,width=6)
        line_of_type(d,(78,446),(448,446),4,81,dark,k,.108,2)
    elif kind==4:
        mark(d,382,161,110,dark,light,base,i)
        line_of_type(d,(140,43),(140,465),3,125,dark,k,.102,2)
        for j in range(4):
            line_of_type(d,(234,303+45*j),(476,303+45*j),6,29,dark,k+17+j,.122)
    else:
        for z in [0,1,2]:
            d.rounded_rectangle((24,28+156*z,484,165+156*z),13,outline=dark,width=7)
            glyph(d,(92,91+156*z),94,light,k+z,.107,1)
            line_of_type(d,(175,78+156*z),(435,78+156*z),5,47,dark,k+12*z,.119)
            line_of_type(d,(177,128+156*z),(441,128+156*z),9,24,dark,k+40*z,.096,1)
    # A misaligned second impression, dry roller and scraped adhesive at the edges.
    arr=np.asarray(img,dtype='float32')
    rng=np.random.default_rng(122073+i)
    arr[:,:,0]=np.roll(arr[:,:,0],r.choice((1,2,3,-1)),axis=1)
    grain=rng.normal(1.,.063,(512,512,1))
    paper=np.array([204.,191.,161.])
    for j in range(45):
        x,y=r.randrange(511),r.randrange(511)
        if j<25: x=r.choice([r.randrange(18),r.randrange(490,511)])
        selection=arr[y:y+r.randint(1,62),x:x+r.randint(1,12)]
        selection[:]=selection*.314+paper*.686
    return Image.fromarray((arr*grain).clip(0,255).astype("uint8")).resize((256,256),Image.Resampling.LANCZOS)


if __name__=="__main__":
    atlas("T_Sleeve_Data",4,4,sleeve)
    atlas("T_Notice",8,8,notice)
