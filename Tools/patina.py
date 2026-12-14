"""Build periodic data textures for the material library using the local Python install."""
from pathlib import Path
from math import pi, cos, sin
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "Work" / "Art"
ART.mkdir(parents=True, exist_ok=True)
rnd = random.Random(2938204)
rng = np.random.default_rng(128319)
TAU = pi*2


def tile(n, x, y=None):
    """Periodic cubic interpolation using a wrapped two-sample margin."""
    y = y or x
    data = np.pad(rng.standard_normal((y,x),dtype=np.float32), 2, mode='wrap')
    return np.array(Image.fromarray(data).resize((n,n),Image.Resampling.BICUBIC,box=(2,2,x+2,y+2)),dtype=np.float32)


def normal(field):
    return (np.roll(field,1,axis=1)-np.roll(field,-1,axis=1),
            np.roll(field,1,axis=0)-np.roll(field,-1,axis=0))


def channel(samples):
    return np.uint8(np.clip(samples*255+.5,0,255))


def save(name, images):
    result = Image.fromarray(np.stack([channel(s) for s in images],axis=-1))
    result.save(ART / (name + ".png"),compress_level=3)
    result.convert('RGB').resize((640,640)).save(ART.parent / (name + ".jpg"),quality=94)
    print(name, result.size, flush=True)


def fractures(n):
    # Shrinkage cracks walk in small chains and fork under compression.
    image = Image.new("L",(n,n))
    d = ImageDraw.Draw(image)
    def crack(p, angle, count, intensity):
        pts = [p]
        for k in range(count):
            angle += rnd.gauss(0,.43)
            step = rnd.uniform(1,21)
            p = p[0]+cos(angle)*step,p[1]+sin(angle)*step
            pts.append(p)
            if rnd.random()<.05 and count>23 and intensity>85:
                crack(p, angle+rnd.choice([1.3,-1.3]), count//3, intensity*.61)
        for dx in [-n,0,n]:
            for dy in [-n,0,n]:
                d.line([(x+dx,y+dy) for x,y in pts],width=rnd.choice([1,2,2,3,4]),fill=int(intensity))
    for _ in range(22):
        crack((rnd.random()*n,rnd.random()*n),rnd.random()*TAU,rnd.randrange(6,86),rnd.uniform(65,255))
    return (np.array(image.filter(ImageFilter.GaussianBlur(.68)),dtype=np.float32) +
            np.array(image.filter(ImageFilter.GaussianBlur(5)),dtype=np.float32)*.65)/255


def asphalt(n=2048):
    gravel = rng.standard_normal((n,n), dtype=np.float32)
    stone = tile(n,770)
    pit = np.maximum(0, -stone-.46) ** 1.19
    clump = tile(n,190)*.45+tile(n,71)*.25
    bind = np.clip(tile(n,63)*.22 + tile(n,17)*.19 + .75,.13,1)
    wear = fractures(n)
    field = (.32*gravel + .51*stone + clump - pit)*bind - 3.1*wear
    nx,ny = normal(field)
    albedo = .52 + field*.132 + tile(n,21)*.07 + tile(n,9)*.05 + tile(n,120)*.035
    basins = (.52 + tile(n,4)*.129 + tile(n,12)*.086 + tile(n,33)*.044 +
              tile(n,73)*.021 + tile(n,160)*.012 + stone*.009)
    save("T_Road_Data",(.5+.17*nx,.5+.17*ny,albedo,basins))


def grime(n=1024):
    # Separate horizontal fibres from long runoff and rust staining.
    dust = tile(n,14)*.32 + tile(n,50)*.24 + tile(n,135)*.16 + tile(n,450)*.18
    runoff = tile(n,194,7)*.32 + tile(n,44,6)*.4 + tile(n,482,28)*.20
    grain = rng.standard_normal((n,n),dtype=np.float32)
    scratches = Image.new("L",(n,n))
    d = ImageDraw.Draw(scratches)
    for _ in range(1600):
        x,y = rnd.randrange(n),rnd.randrange(n)
        h = min(380, rnd.expovariate(.045))
        end = (x+rnd.gauss(0,h*.024),y+h)
        v = rnd.randint(24,173)
        for dy in (0,-n):
            d.line((x,y+dy,end[0],end[1]+dy),fill=v,width=rnd.choice([1,1,2,3]))
            r = rnd.uniform(.5,3)
            d.ellipse((end[0]-r,end[1]-r+dy,end[0]+r,end[1]+r*2+dy),fill=min(255,v+39))
    drops = np.array(scratches.filter(ImageFilter.GaussianBlur(.54)),dtype=np.float32)/255
    porous = tile(n,510)*.23 + grain*.13 + dust*.18
    save("T_Wear_Data",(.5 + dust*.41 + grain*.049,.5 + runoff*.39 + grain*.031, drops, .5 + porous))


def waves(n=512):
    """Two-second seamless ripple sequence. Each impulse has a different phase and amplitude."""
    # Precompute a radial propagator and then splat impulses in a toroidal domain.
    radius = 39
    y,x = np.mgrid[-radius:radius+1,-radius:radius+1].astype(np.float32)
    d = np.sqrt(x*x+y*y)
    kernels = []
    for age in range(18):
        dst = d-4-age*1.71
        a = 1-age/18
        env = np.exp(-dst*dst*.034)
        kernels.append(np.sin(dst*1.16)*env*(a**1.3))
    drops = [(rnd.randrange(n),rnd.randrange(n),rnd.randrange(32),rnd.uniform(.16,.74)) for _ in range(283)]
    result = np.zeros((4*n,8*n,3),dtype=np.uint8)
    for t in range(32):
        h = np.zeros((n+2*radius,n+2*radius),np.float32)
        for x,y,start,amp in drops:
            age = (t-start)%32
            if age<len(kernels):
                h[y:y+2*radius+1,x:x+2*radius+1] += amp*kernels[age]
        h[:,n:n+2*radius] += h[:,:2*radius]
        h[n:n+2*radius,:] += h[:2*radius,:]
        h = np.roll(h[2*radius:,2*radius:],(radius,radius),axis=(0,1))
        nx,ny = normal(h)
        result[(t//8)*n:(t//8+1)*n, (t%8)*n:(t%8+1)*n] = np.stack(
            [channel(.5 + .39*nx), channel(.5 + .39*ny),channel(.5+.46*h)],axis=-1)
    Image.fromarray(result).save(ART / "T_Wave_Data.png")
    print("T_Wave_Data",result.shape,flush=True)


def rooms():
    """A library of fluorescent offices, shaded rooms and residential blinds."""
    w,h = 256,256
    img = Image.new("RGB",(w*8,h*8))
    for i in range(64):
        room = Image.new("RGB",(w,h))
        d = ImageDraw.Draw(room)
        hue = rnd.choice([(255,205,149),(254,231,203),(195,224,255),(130,188,222),(185,253,231),(255,159,106)])
        def lit(t):
            return tuple(int(c*t) for c in hue)
        d.rectangle((0,0,w,h),fill=lit(.37))
        horizon = rnd.randint(139,222)
        d.rectangle((0,horizon,w,h),fill=lit(.17))
        d.polygon([(0,0),(w,0),(w,44),(26,68),(0,58)],fill=lit(.74))
        for k in range(rnd.randint(1,4)):
            x = rnd.randrange(0,150)
            y = rnd.randrange(18,63)
            d.polygon([(x,y),(x+52,y-3),(x+57,y),(x+2,y+5)],fill=lit(1))
        for k in range(7):
            x,y = rnd.randint(-29,240),rnd.randint(74,166)
            d.rectangle((x,y,x+rnd.randint(21,88),y+rnd.randint(80,169)),fill=lit(rnd.uniform(.10,.31)))
        for k in range(rnd.randrange(3)):
            x,y = rnd.randrange(45,236),rnd.randrange(87,173)
            d.ellipse((x-9,y-28,x+9,y-9),fill=lit(.09))
            d.rounded_rectangle((x-18,y-11,x+18,y+74),radius=12,fill=lit(.09))
        if i%5==0:
            for x in range(13,256,22):
                d.rectangle((x,0,x+16,256),fill=lit(.58))
                d.rectangle((x+14,0,x+19,256),fill=lit(.37))
        elif i%5 in [1,3]:
            for y in range(0, rnd.randrange(69,254),9):
                d.rectangle((0,y,w,y+6),fill=lit(.63 if i%2 else .42))
                d.rectangle((0,y,w,y+1),fill=lit(.80 if i%2 else .57))
        else:
            x = rnd.randrange(10,105)
            for j in range(x):
                v = max(.09, .37+.19*cos(j*.43)+.14*cos(j*.21))
                d.line((j,0,j*(1+j*.0008),256),fill=lit(v))
        if i%4:
            y = rnd.randint(75,192)
            d.rectangle((0,y,256,y+5),fill=lit(.038))
        if i%3:
            d.rectangle((119,0,126,256),fill=lit(.05))
        d.rectangle((0,0,255,255),outline=(3,5,10),width=8)
        img.paste(room.filter(ImageFilter.GaussianBlur(.85)),((i%8)*w,(i//8)*h))
    img.save(ART / "T_Rooms.png")
    print("T_Rooms",img.size,flush=True)


def atmosphere(n=1024):
    clouds = (.51 + tile(n,6)*.154 + tile(n,17)*.085 + tile(n,38)*.043 +
              tile(n,77)*.036 + tile(n,170)*.021 + tile(n,326)*.013)
    sheets = tile(n,223,12)*.101 + tile(n,381,31)*.081 + tile(n,72,6)*.087
    save("T_Sky_Data",(clouds, .42 + sheets, .5 + tile(n,8)*.16 + tile(n,24)*.11))


if __name__=="__main__":
    asphalt()
    grime()
    waves()
    rooms()
    atmosphere()
