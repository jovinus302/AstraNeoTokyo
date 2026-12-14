"""Skin detail in the local portrait coordinate frame, in metres.

R contains folds, occlusion and freckles, G warm/cool pigmentation,
B the follicles and diffuse shadow of the beard, A fine pore relief.
No images, fonts or scans are used.
"""
from pathlib import Path
import numpy as np
from PIL import Image

N = 1024
OUT = Path(__file__).resolve().parents[1]/"Work"/"Art"
OUT.mkdir(exist_ok=True,parents=True)
rng = np.random.default_rng(628005)
row,col = np.mgrid[:N,:N].astype(np.float32)
y = ((col+.5)/N-.5)*.164
z = (row+.5)/N*.228-.004
u = abs(y)


def noise(f,h=None):
    a = rng.standard_normal((h or f,f),dtype=np.float32)
    return np.asarray(Image.fromarray(a).resize((N,N),Image.Resampling.BICUBIC))


def patch(cx,cz,rx,rz):
    return np.exp(-((u-cx)/rx)**2 - ((z-cz)/rz)**2)


def ribbon(line, width, centre, spread):
    return np.exp(-((z-line)/width)**2-((u-centre)/spread)**2)


def soft(a,b,v):
    t=np.clip((v-a)/(b-a),0,1)
    return t*t*(3.-2.*t)


def portrait():
    grain = noise(N)
    small = noise(288)
    base = noise(30)+.61*noise(63)
    blood = noise(12)
    soft_tissue = .046*base+.038*blood+.094*small+.024*grain
    dark = .124*patch(.026,.099,.027,.013)+.143*patch(.041,.113,.019,.007)
    dark += .151*patch(.018,.067,.0071,.014)+.17*patch(.007,.058,.014,.004)
    dark += .109*patch(.016,.048,.006,.013)+.143*patch(.019,.035,.0034,.0041)
    dark += .081*patch(.04,.028,.02,.024)+.17*patch(.018,.007,.036,.008)
    dark += .197*patch(.059,.114,.019,.028)+.152*patch(.057,.047,.014,.023)
    # Lower lids, crow's feet, nasolabial grooves and the little valley over the upper lip.
    for i in range(2):
        line=.09-.004*i+.0027*((u-.027)/.013)**2+.00042*base+y*.024
        dark += (.078-.02*i)*ribbon(line,.00065+.0003*i,.029,.014)
    for i in range(3):
        line=.099-.0035*i-(.009+.246*i)*(u-.039)+.00031*base
        dark+=.074*ribbon(line,.00051,.049,.0068)
    fold=.016+.012*np.sin((.062-z)*42.)+.00059*small
    dark+=.113*np.exp(-((u-fold)/.00142)**2)*np.exp(-((z-.05)/.013)**2)
    dark+=.103*patch(0.,.05,.0024,.0063)
    dark-=.056*patch(.006,.051,.0014,.0057)
    # Irregular forehead furrows under the fringe.
    for i in range(3):
        line=.127+.0047*i+.0017*np.sin(y*103.+i*.458)+.00041*base
        dark+=.044*ribbon(line,.00066,.014,.027)
    sclera = ribbon(.097+(.0022*soft(.015,.043,u)),.0038,.029,.015)
    dark+=.178*sclera
    vermilion = np.exp(-((z-.036-.00072*np.cos(y*394.))/.0058)**2-(u/.0184)**4)
    split = ribbon(.036+.00047*np.cos(y*297.),.0012,.003,.0173)
    dark += .27*split+.072*vermilion+.048*vermilion*noise(243,65)
    heat=.504+soft_tissue*.665+.206*patch(.042,.076,.018,.013)
    heat+=.132*patch(.011,.063,.015,.009)+.325*vermilion
    heat-=.213*patch(.029,.091,.019,.005)+.067*patch(.051,.11,.012,.032)
    freckles=soft(1.53,2.91,noise(211)+.481*noise(110))*(.81*patch(.043,.08,.022,.012)+.26)
    dark+=.201*freckles+.019*grain+.013*base
    # Stubble tracks the jaw and moustache, never crossing the lips.
    jaw = 1.-soft(.012,.033,z-.59*u+.009*base)
    moustache = ribbon(.046+.0048*np.exp(-(y/.011)**2),.0042,.008,.014)
    chin = patch(0.,.014,.019,.011)
    beard = np.clip(np.maximum(jaw,chin)+moustache,0,1)*(1.-vermilion)
    beard *= .312+.662*soft(.34,1.704,noise(418,278)+.46*small)+.059*noise(37)
    surface = .5+.112*small+.201*grain-.113*freckles
    # The back and underside use vertex paint. Blend into it at the cut.
    opacity = (1.-soft(.059,.073,u))*soft(-.002,.004,z)*(1.-soft(.142,.192,z))
    channels = [.683-dark*opacity,.5+(heat-.5)*opacity,beard*opacity,surface]
    pixels=np.stack(channels,axis=-1)
    encoded=np.uint8(np.clip(pixels*255+.5,0,255))
    Image.fromarray(encoded).save(OUT/"T_Complexion_Data.png",compress_level=3)
    print("T_Complexion_Data",encoded.shape,flush=True)


def fibres():
    """Curved strands at three scales. The green channel holds lateral slopes."""
    a=col/N
    b=row/N
    gen=np.random.default_rng(927422)
    def waviness(n,jitter):
        base=gen.standard_normal(n,dtype=np.float32)
        along=b*2*np.pi
        curve=.019*np.sin(2*np.pi*a*3+.3*np.sin(along))+a
        curve+=jitter*(np.sin(2*np.pi*a*15+along*1.32)+.57*np.cos(53.*a-4.3*along))
        x=(curve%1)*n
        t=x%1
        i=x.astype(np.int32)
        return base[i%n]*(1.-t)+base[(i+1)%n]*t
    strand=waviness(768,.0018)
    lock=waviness(177,.0043)
    flow=waviness(37,.0091)
    shine=.56+.102*strand+.121*lock+.051*flow+.083*noise(121,7)
    relief=.36*strand+.37*lock+.25*flow
    across=.5+.29*(np.roll(relief,-1,1)-np.roll(relief,1,1))
    roughness=.41+.142*noise(274,3)+.051*flow+.062*lock
    image=np.uint8(np.clip(np.stack((shine,across,roughness),axis=-1)*255+.5,0,255))
    Image.fromarray(image).save(OUT/"T_Filament_Data.png",compress_level=3)
    print("T_Filament_Data",image.shape,flush=True)


if __name__=="__main__":
    portrait()
    fibres()
