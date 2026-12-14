"""Original sign painter. No fonts, Unicode glyphs, logos, photos or external artwork."""
from pathlib import Path
from math import pi, cos, sin, exp, sqrt
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "Work" / "Art"
ART.mkdir(parents=True, exist_ok=True)
TAU = pi * 2
INK = "#0b1526"
RICE = "#fff1d1"
ICE = "#c4f8ff"
RED = "#ff3842"
CYAN = "#35d9ff"
PINK = "#ff4184"
GOLD = "#ffb54b"
PALETTES = [
    (INK, ICE, CYAN), ("#192336", PINK, RICE), ("#ed483c", RICE, "#ffe157"),
    (RICE, "#241b2b", "#e53934"), ("#e8f2f3", "#123872", RED), ("#4d1c32", "#ff9351", "#ffe9b2"),
    ("#005b85", "#aaffea", ICE), ("#101f2b", GOLD, RICE), ("#122740", "#36dff6", RICE),
    ("#ffd680", "#392127", "#f03c46"), ("#ff3273", "#fff6ec", "#ffd577"),
    ("#101b21", RICE, "#f34836"), ("#0d504f", "#94ffbc", RICE), ("#26203b", "#ba9aff", ICE),
    ("#eaefe1", "#e04337", "#151f2b"), ("#0d111a", "#ff5537", "#ffd866"),
]
# Each component is a hand-designed stroke bundle on a fractional grid.
# Combine mirrored, stretched components around a shared spine. The script has no dictionary.
parts = [
    [[(9,14),(80,7),(91,27)], [(49,12),(38,73),(7,94)], [(25,48),(92,39),(69,89),(49,79)]],
    [[(16,8),(9,47),(85,53),(79,13),(5,22)],[(53,21),(58,95),(90,78)],[(2,80),(33,62)]],
    [[(3,23),(96,13)], [(25,3),(42,56),(2,79)],[(64,25),(95,57),(52,93),(30,86)]],
    [[(6,8),(54,22),(31,36),(90,40),(85,81),(8,90),(14,43)],[(34,56),(66,64)]],
    [[(6,9),(15,95),(80,80),(91,27),(33,19),(38,58),(73,48)],[(73,80),(89,94)]],
    [[(29,5),(5,32),(45,42),(4,59)],[(68,12),(80,85),(55,92)],[(52,35),(93,28)],[(9,90),(37,64)]],
    [[(41,8),(8,56),(38,47),(26,94)],[(12,18),(89,26)],[(54,42),(93,54),(59,93),(45,77)]],
    [[(8,4),(33,25)],[(4,32),(70,30),(38,66),(89,57)],[(79,11),(91,86),(10,92)]],
    [[(8,18),(77,3),(87,71),(40,93),(38,26)],[(11,39),(65,35)],[(24,70),(76,56)]],
    [[(15,18),(70,11),(95,46),(44,54),(60,91)],[(7,91),(27,33)],[(8,60),(20,50)]],
    [[(15,2),(21,93)],[(0,23),(90,17),(68,36)],[(1,55),(86,51)],[(42,43),(31,89),(93,72)]],
    [[(33,1),(7,31),(86,25),(80,48),(34,48),(50,86),(89,75)],[(12,57),(3,92)],[(68,2),(92,14)]],
    [[(38,4),(33,62),(12,92)],[(12,21),(70,16),(55,39),(85,79),(96,34)],[(9,47),(59,60)]],
]


def glyph(draw, centre, size, colour, key, thickness=.074, style=0):
    """Write one unique ligature with alternating square, round and brush endings."""
    rng = random.Random(91001 + key)
    cx, cy = centre
    split = rng.randrange(5)
    if split in [1, 3]:
        boxes = [(0,.05,.31,.95),(.38,0,.62,1)]
    elif split == 2:
        boxes = [(.04,0,.93,.31),(0,.37,1,.63)]
    else:
        boxes = [(0,0,1,1)]
    pen = max(1, int(size * thickness * (1 if len(boxes)==1 else .78)))
    for bx,by,bw,bh in boxes:
        mirror = rng.random() < .31
        slant = rng.uniform(-.09, .01) if style==2 else 0
        strokes = rng.choice(parts)
        for path in strokes:
            points = []
            for x,y in path:
                x = 100 - x if mirror else x
                px = (x/100)*bw + bx + (y/100-.5)*slant
                py = (y/100)*bh + by
                points.append((round(cx+(px-.5)*size), round(cy+(py-.5)*size)))
            if style==2:
                # Vary stroke weight at joins and finish with a dry brush taper.
                for a,b in zip(points, points[1:]):
                    dx,dy = b[0]-a[0],b[1]-a[1]
                    d = max(1, sqrt(dx*dx+dy*dy))
                    nx,ny = dy/d*pen*.5,-dx/d*pen*.5
                    s = rng.uniform(.82,1.35)
                    t = .30 if b==points[-1] else rng.uniform(.65,1.05)
                    draw.polygon([(a[0]+nx*s,a[1]+ny*s),(a[0]-nx*s,a[1]-ny*s),
                                  (b[0]-nx*t,b[1]-ny*t),(b[0]+nx*t,b[1]+ny*t)], fill=colour)
            else:
                draw.line(points, fill=colour, width=pen, joint="curve")
            if style == 1:
                r = pen // 2
                for x,y in points:
                    draw.ellipse((x-r,y-r,x+r,y+r),fill=colour)
    # Off-grid index marks make the fictional alphabet visibly nonstandard.
    r = max(1, pen*.53)
    x, y = cx+size*.46, cy-size*.456
    if key % 3 != 0:
        draw.polygon([(x-r,y),(x,y-r),(x+r,y),(x,y+r)], fill=colour)


def line_of_type(draw, a, b, count, size, colour, seed, weight=.077, style=0):
    for k in range(count):
        t = (k+.5)/count
        glyph(draw, (a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1])), size, colour,
              seed*149+k*43, weight, style)


def emblem(draw, x, y, r, c1, c2, seed):
    def xy(a, d):
        return x+cos(a)*d*r, y+sin(a)*d*r
    n = seed % 7
    stroke = max(1, int(r*.071))
    if n == 0:
        for j in range(9):
            a = j/9 * TAU
            draw.polygon([xy(a,.26), xy(a+.03,.99),xy(a+.29,.76),xy(a+.5,.8)],fill=c1 if j%2 else c2)
        draw.ellipse((x-.19*r,y-.19*r,x+.19*r,y+.19*r),fill=c2)
    elif n == 1:
        for i in range(4):
            d = r*(.28+.22*i)
            draw.arc((x-d,y-d,x+d,y+d), -80+i*26, 185+i*26, fill=c1 if i!=1 else c2,width=stroke*2)
        draw.line([xy(2.0,1.05),xy(-.76,1.12)], fill=c2,width=stroke)
    elif n == 2:
        for j in range(5):
            a = TAU*j/5
            pts = [xy(a,.14),xy(a-.26,.82),xy(a-.07,1),xy(a+.38,.66),xy(a+.29,.51)]
            draw.polygon(pts,fill=c1 if j!=0 else c2)
        draw.arc((x-r,y-r,x+r,y+r),44,265,fill=c2,width=stroke)
    elif n == 3:
        for i in range(3):
            a = TAU*i/3
            draw.line([xy(a+.75,.3),xy(a+.32,.97),xy(a+1.1,.55),xy(a+1.53,.97),xy(a+2.1,.4)], fill=c1 if i!=2 else c2,width=stroke*2,joint="curve")
    elif n == 4:
        draw.ellipse((x-r,y-r,x+r,y+r),outline=c1,width=stroke)
        for i in range(5):
            v = i*.21-.42
            draw.line([(x-r*.73,y+r*v),(x-r*.32,y+r*(v-.21)),(x+r*.21,y+r*(v+.21)),(x+r*.7,y+r*v)],fill=c2 if i in [0,4] else c1,width=stroke,joint="curve")
    elif n == 5:
        for i in range(7):
            a = TAU*i/7
            draw.polygon([xy(a-.74,.26),xy(a,1),xy(a+.24,.77),xy(a+.60,.53)],fill=c1 if i%2 else c2)
        draw.ellipse((x-r*.32,y-r*.32,x+r*.32,y+r*.32),outline=c2,width=stroke)
    else:
        for j in range(4):
            a = j*TAU/4+.19
            draw.polygon([xy(a,1),xy(a+.74,.8),xy(a+1.4,.43),xy(a,.15)], fill=c1 if j!=1 else c2)


def ticket(index, vertical=True):
    """Two-by raster for close camera work. Physical shape is four units long."""
    S = 512
    W,H = (S, 4*S) if vertical else (4*S, S)
    rng = random.Random(430 + index + int(vertical)*130)
    base, ink, accent = PALETTES[(index*7 + index//16*3 + int(vertical)*6) % len(PALETTES)]
    variant = (index*11 + index//10) % 10
    if variant in (0, 6):
        base,ink,accent = rng.choice([(INK,PINK,ICE),("#062033",ICE,CYAN),("#26121f","#ff5c3c",GOLD),("#162038","#5efdff",RICE)])
    img = Image.new('RGB',(W,H),base)
    d = ImageDraw.Draw(img)
    def p(u,v):
        return (u*S,v*S) if vertical else (v*S,u*S)
    def frame(m,colour,line,radius=10):
        d.rounded_rectangle((m,m,W-m,H-m),radius,outline=colour,width=line)
    def row(u,a,b,n,s,c,k,t=.075,style=0):
        line_of_type(d,p(u,a),p(u,b),n,s*S,c,index*27+k,t,style)
    def box(x0,y0,x1,y1,c):
        d.rectangle((p(x0,y0),p(x1,y1)),fill=c)
    if variant in (0,6):
        # Bent tubes, ceramic backing clips, an intermittent inner tube.
        frame(32,ink,9,39)
        frame(50,accent,3,29)
        emblem(d,*p(.5,.58),.31*S,ink,accent,index)
        row(.50,1,3.58,3,.61,ink,3,.070,1)
        if variant==0:
            row(.50,1,3.58,3,.61,accent,3,.018,1)
        row(.50,3.61,3.83,1,.13,accent,8)
    elif variant in (1,7):
        frame(19,accent,9)
        box(.085,.073,.91,.75,accent)
        emblem(d,*p(.5,.411),S*.28,base,ink,index+2)
        n = rng.choice([3,4,5])
        row(.5,.86,3.53,n,min(.66,2.25/n),ink,8,.09,2 if index%2 else 0)
        line_of_type(d,p(.18,3.77),p(.82,3.77),6,.083*S,ink,index)
    elif variant==2:
        box(0,.05,1,.16,accent)
        box(0,3.82,1,3.95,accent)
        row(.21,.37,2.83,15,.117,ink,14,.09)
        row(.61,.28,3.72,5,.49,ink,15,.091)
        emblem(d,*p(.19,3.35),S*.14,accent,ink,index+3)
    elif variant==3:
        frame(33,ink,3)
        for k in range(4):
            x,y = p(.5,k*.95+.56)
            r = S*.398
            d.ellipse((x-r,y-r,x+r,y+r), fill=ink if k==3 else accent)
            glyph(d,(x,y),r*1.18,base,index*82+k,.11,2)
    elif variant==4:
        n = rng.randrange(3,6)
        box(.00,.0,.08,4,accent)
        box(.92,.0,1,4,accent)
        row(.5,.16,3.16,n,min(.66,2.40/n),ink,3,.118,2)
        box(.1,3.27,.90,4,ink)
        line_of_type(d,p(.19,3.59),p(.83,3.59),3,.16*S,base,index+17,.09)
        line_of_type(d,p(.23,3.82),p(.79,3.82),7,.056*S,base,index+16)
    elif variant==5:
        for k in range(4):
            t = k*.99+.02
            bg,fg = ((accent,base),(ink,base),(base,ink),(base,accent))[k]
            box(.025,t,.975,t+.96,bg)
            line_of_type(d,p(.13,t+.2),p(.87,t+.2),6,.087*S,fg,k+index*16)
            if k==0:
                emblem(d,*p(.5,t+.59),S*.24,fg,ink,index)
            else:
                line_of_type(d,p(.1,t+.54),p(.9,t+.54),2,.315*S,fg,index*5+k,.109)
            line_of_type(d,p(.22,t+.84),p(.78,t+.84),8,.054*S,fg,index*13+k)
            box(.04,t+.941,.96,t+.96,fg)
    elif variant==8:
        frame(34,accent,5,120)
        row(.49,.21,3.79,4,.64,ink,1,.095,1)
        for i in range(29):
            v = .4 + i*.114
            box(.095,v,.128,v+.028,ink)
            box(.872,v,.905,v+.028,ink)
    else:
        emblem(d,*p(.5,.51),S*.39,ink,accent,index)
        box(.13,1.03,.87,1.05,ink)
        row(.5,1.18,3.44,3,.57,ink,1,.094,2)
        for i in range(2):
            line_of_type(d,p(.1,3.59+i*.15),p(.9,3.59+i*.15),7,.078*S,accent if i==1 else ink,index+i+14)
    # Physical dirt in the frame, minor lamp falloff, tube diffusion.
    if variant in [0,6]:
        blur = np.asarray(img.filter(ImageFilter.GaussianBlur(15)), dtype=np.float32)
        data = np.maximum(0, np.asarray(img,dtype=np.float32) + (blur-25)*.55)
    else:
        data = np.asarray(img,dtype=np.float32)
    v,u = np.ogrid[0:H,0:W]
    edge = np.minimum(np.minimum(v,H-v), np.minimum(u,W-u))
    fade = (1 - np.exp(-edge/19)*.53) * (.96 + .035*np.sin((v if vertical else u)/44+index))
    data = data*fade[:,:,None]
    return Image.fromarray(np.clip(data,0,255).astype('uint8')).resize((W//2,H//2),Image.Resampling.LANCZOS)


def icon(index):
    n = 1024
    rng = random.Random(index*858)
    base,ink,accent = PALETTES[(index*3 + index//16) % len(PALETTES)]
    img = Image.new("RGB",(n,n),base)
    d = ImageDraw.Draw(img)
    if index%4==0:
        d.rounded_rectangle((27,27,997,997),radius=88,outline=ink,width=22)
        emblem(d,512,409,313,ink,accent,index)
        line_of_type(d,(169,857),(855,857),4,120,ink,index,.096,1)
    elif index%4==1:
        d.ellipse((56,56,968,968),outline=accent,width=42)
        d.ellipse((117,117,907,907),outline=accent,width=9)
        glyph(d,(512,512),525,ink,index*17,.123,2)
    elif index%4==2:
        emblem(d,512,512,410,ink,accent,index)
    else:
        d.rectangle((0,0,1024,203),fill=ink)
        line_of_type(d,(110,106),(914,106),6,103,base,index)
        line_of_type(d,(75,503),(949,503),2,374,ink,index+13,.08,2)
        line_of_type(d,(169,865),(855,865),rng.randint(5,10),53,accent,index+12)
        d.line((103,742,924,742),fill=ink,width=11)
    return img.resize((512,512),Image.Resampling.LANCZOS)


def atlas(name, cols, rows, fn):
    origin = fn(0)
    w,h = origin.size
    out = Image.new("RGB", (cols*w, rows*h))
    for i in range(cols*rows):
        out.paste(fn(i) if i else origin, (w*(i%cols), h*(i//cols)))
    out.save(ART / (name + ".png"))
    out.thumbnail((1296,1296),Image.Resampling.LANCZOS)
    out.save(ART.parent / (name + ".jpg"),quality=93)
    print(name, w*cols, h*rows, flush=True)


if __name__=="__main__":
    atlas("T_Blade",16,4,lambda i: ticket(i,True))
    atlas("T_Lintel",4,8,lambda i: ticket(i,False))
    atlas("T_Crest",4,8,icon)
