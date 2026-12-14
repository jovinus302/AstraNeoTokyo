"""Art direction, layout and typesetting for the Blender campaign and shop ephemera."""
from letterpress import *
import sys
from PIL import ImageChops

STUDIO=ROOT/"Work"/"Studio"


def spectrum(w,h,colours,x=.3):
    yy,xx=np.ogrid[:h,:w]
    t=np.clip(yy/(h-1) + x*(xx/(w-1)-.5),0.,1.)
    colors=np.array([list(bytes.fromhex(c[1:])) for c in colours])
    idx=np.linspace(0,1,len(colors))
    return Image.fromarray(np.stack([np.interp(t,idx,axis) for axis in colors.T],axis=-1).astype('uint8'))


def luminescence(im,x,y,w,h,c,k=1):
    yy,xx=np.ogrid[:im.height,:im.width]
    d=np.exp(-((xx-x)/w)**2-((yy-y)/h)**2)
    old=np.array(im,dtype=np.float32)
    rgb=np.array(list(bytes.fromhex(c[1:])))
    return Image.fromarray(np.uint8(np.minimum(old+d[:,:,None]*k*rgb[None,None,:],255)))


def tide(index):
    # Projected wave lattice and jellyfish drawn from parametric filaments.
    rng = random.Random(71123+index)
    if index==0:
        poster=spectrum(1024,1536,['#170e32','#152b52','#055774','#f63f73'],-.357)
        poster=luminescence(poster,331,455,646,792,'#0a4282')
        d=ImageDraw.Draw(poster)
        for k in range(450):
            x,y=rng.randrange(1024),rng.randrange(1536)
            r=rng.uniform(1,4)
            d.ellipse((x-r,y-r,x+r,y+r),fill=rng.choice(['#105991','#11acd7','#b2fffd']))
        d.ellipse((146,268,865,987),outline='#ff6785',width=7)
        d.arc((123,245,888,1010),27,245,fill=ICE,width=3)
        d.arc((94,216,917,1039),-72,71,fill=PINK,width=16)
        for k in range(36):
            c=rng.choice(['#65fff2','#5ff2ff','#a1fcea','#ff9cab','#ffe2e2'])
            dx=rng.uniform(-293,293)
            length=rng.randint(360,874)
            pts=[]
            for v in range(138):
                t=v/137
                y=621+length*t
                x=507+dx*(1.-.37*t)+57*sin(dx+11*t)*t+137*sin(3*t+.55)-t*t*119
                pts.append((x,y))
            d.line(pts,fill=c,width=rng.choice([1,2,3,4,6,7]))
        for i in range(125):
            a=i/124*pi
            pts=[]
            for j in range(64):
                t=j/63
                y=643-(1.-t)**.91*(238+42*sin(a)) + 41*t*sin(a*4.21)
                x=534 + cos(a)*330*sqrt(max(.002,1.-(1.-t)**2)) + 32*sin(a*4.)*t
                pts.append((x,y))
            d.line(pts,fill=['#f9accc','#77ffff','#30d1f1','#8eeaed'][i%4],width=3 if i%6 else 8)
        for j in range(24):
            pts=[]
            for i in range(81):
                a=i/80*pi
                pts.append((541+319*cos(a),650+44*sin(6.*a)-j*2+13*sin(a*17+j*.2)))
            d.line(pts,fill=ICE if j%3 else '#ff7299',width=3)
    else:
        poster=spectrum(1024,1536,['#1b2044','#d32e56','#fa955e','#182039'],.24)
        poster=luminescence(poster,642,518,561,466,'#f99361',.76)
        d=ImageDraw.Draw(poster)
        d.ellipse((182,229,891,938),fill='#ffdc92')
        for i in range(76):
            t=i/76.
            pts=[]
            for j in range(150):
                x=j/149*1024
                y=693+t*631+(64+144*t)*sin(7*j/149+t*3.3)+85*cos(t*TAU+j*.059)
                pts.append((x,y))
            d.line(pts,fill=['#2c2749','#f26276','#f8c490','#405274','#e45367'][i%5],width=6)
        for k in range(55):
            x,y=rng.randint(76,924),rng.randint(100,526)
            d.line((x-20,y+8,x,y-2,x+15,y-11,x+27,y-10),fill='#552634',width=4)
        for i in range(25):
            d.line((62,1058+i*16,974,1058+i*16),fill='#e2c58b' if i%2 else '#391b43',width=2)
    return poster


def campaign(i):
    if i<6:
        source=Image.open(STUDIO/f'product-{i}.png').convert('RGB')
        photo=ImageOps.autocontrast(source,cutoff=(.4,.28))
    else:
        photo=tide(i-6)
    palette=[('#08152b','#10f4ed','#fff1ca'),('#110c1e','#efa95d','#efffff'),
             ('#170e25','#fa5e96','#ffecde'),('#070d1f','#ff503b','#dcfaff'),
             ('#061626','#58ffff','#efefff'),('#171634','#d3a1f4','#dcfbfe'),
             ('#071426','#fa577f','#81fdff'),('#1f1835','#f79b5b','#ffe5b5')]
    base,edge,ink=palette[i]
    canvas=Image.new("RGB",(1024,2048),base)
    offset=(2048-photo.height)//2
    # Feather the full-height layout into its own studio backdrop.
    fade=Image.new('L',photo.size)
    pen=ImageDraw.Draw(fade)
    for y in range(photo.height):
        pen.line((0,y,1024,y),fill=int(255*min(1,y/130,(photo.height-y)/137)))
    canvas.paste(photo,(0,offset),fade)
    d=ImageDraw.Draw(canvas)
    if i%3==0:
        line_of_type(d,(77,214),(946,214),4,173,ink,i+839,.085,1)
        d.line((105,359,916,359),fill=edge,width=6)
        line_of_type(d,(292,71),(733,71),13,22,edge,i+862,.10,0)
        emblem(d,507,1716,93,ink,edge,i+13)
    elif i%3==1:
        emblem(d,519,203,147,ink,edge,i+11)
        line_of_type(d,(69,832),(69,1284),7,36,edge,i+33,.07)
        line_of_type(d,(916,197),(916,749),3,135,ink,i+49,.092,2)
        line_of_type(d,(127,1710),(901,1710),5,111,ink,i+785,.096,2)
    else:
        line_of_type(d,(199,211),(861,211),3,180,ink,i+49,.086,2)
        line_of_type(d,(197,360),(815,360),12,27,edge,i+82,.081,0)
        line_of_type(d,(119,1636),(119,1151),7,38,ink,959+i,.088)
        emblem(d,837,1607,136,edge,ink,i+33)
    for a in (0,1):
        d.line((55,1821+a*93,967,1821+a*93),fill=edge,width=3)
    line_of_type(d,(119,1868),(913,1868),17,30,ink,i+16,.088)
    line_of_type(d,(311,1970),(713,1970),14,18,ink,i+19,.097)
    for x in [46,973]:
        for y in [41,2007]:
            d.line((x-11,y,x+11,y),fill=edge,width=5)
            d.line((x,y-11,x,y+11),fill=edge,width=5)
    return canvas


def menu(i):
    rng=random.Random(256+i)
    paper=rng.choice(["#fff2cf","#b52e24","#efc46a","#fbdf99","#192128","#e8e5d5"])
    fg="#302031" if paper not in ("#b52e24","#192128") else RICE
    accent=rng.choice(["#399aa2","#e45431","#eb7b26","#408080","#69d1c8"])
    img=Image.new('RGB',(512,512),paper)
    d=ImageDraw.Draw(img)
    d.rectangle((14,14,497,497),outline=fg,width=4)
    d.rectangle((28,28,484,135),fill=fg)
    line_of_type(d,(64,81),(455,81),5,61,paper,i+513,.114,2)
    if i%3==0:
        emblem(d,139,249,85,accent,fg,i+17)
        line_of_type(d,(72,401),(209,401),2,54,fg,i+21,.091)
        for j in range(5):
            line_of_type(d,(239,177+j*60),(446,177+j*60),7,19,fg,i*11+j,.116)
            d.line((239,208+j*60,448,208+j*60),fill=accent,width=2)
    elif i%3==1:
        for j in range(5):
            x=87+j*82
            line_of_type(d,(x,181),(x,380),4,37,fg,i*85+j,.088,2)
            d.line((x-33,396,x+33,396),fill=fg,width=2)
            line_of_type(d,(x-32,431),(x+32,431),2,21,accent,i+j*32,.12)
    else:
        for j in range(8):
            y=165+j*41
            line_of_type(d,(49,y),(282,y),rng.randrange(7,12),16,fg,i*54+j,.096)
            d.line((294,y,383,y),fill=fg,width=1)
            line_of_type(d,(393,y),(459,y),3,16,accent,i*34+j,.121)
    return img


if __name__=="__main__":
    if len(sys.argv)<2 or "menu" in sys.argv: atlas("T_Menu",4,4,menu)
    if len(sys.argv)<2 or "mural" in sys.argv: atlas("T_Mural",4,2,campaign)
