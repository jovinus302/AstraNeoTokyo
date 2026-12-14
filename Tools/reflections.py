"""Project six own-game views into a panoramic reflection source.

The included prefiltered map breaks the dependency between cooking the
scene and photographing it. Refresh with capture_light.ps1 after a cook.
"""
from pathlib import Path
from math import pi, tan, radians
import sys
import numpy as np
from PIL import Image, ImageFilter

ROOT=Path(__file__).resolve().parents[1]
PROBES=[('StreetSky','SkyProbe','T_CityLight'),('CloudSky','CloudProbe','T_AirLight')]
ART=ROOT/'Work'/'Art'
W,H=2048,1024


def panorama(prefix,source_path):
    a=(np.arange(W,dtype=np.float32)+.5)*(2*pi/W)-pi
    h=(.5-(np.arange(H,dtype=np.float32)+.5)/H)*pi
    x=np.cos(a)*np.cos(h[:,None])
    y=np.sin(a)*np.cos(h[:,None])
    z=np.sin(h[:,None])+np.zeros_like(x)
    image=np.zeros((H,W,3),np.float32)
    weights=np.zeros((H,W),np.float32)
    # 96 degree fields overlap. Blend near the edges in linear light.
    for i,(forward,right,up) in enumerate([(x,y,z),(y,-x,z),(-x,-y,z),(-y,x,z),(z,y,-x),(-z,y,x)]):
        source=Image.open(ROOT/'Work'/f'{prefix}{i}'/'0000.png').convert('RGB')
        assert source.height==source.width
        sky=(np.asarray(source,dtype=np.float32)/255.)**2.2
        s=1./(np.maximum(.001,forward)*tan(radians(48)))
        u=right*s
        v=-up*s
        edge=np.maximum(np.abs(u),np.abs(v))
        mask=(forward>0)&(edge<.995)
        w=np.minimum(1,(.995-edge[mask])/.153)**1.35
        uu=(u[mask]*.5+.5)*(source.width-1)
        vv=(v[mask]*.5+.5)*(source.height-1)
        lo,hi=uu.astype(np.int32),vv.astype(np.int32)
        fx=(uu-lo)[:,None]
        fy=(vv-hi)[:,None]
        col=((1-fx)*sky[hi,lo]+fx*sky[hi,lo+1])*(1-fy)+((1-fx)*sky[hi+1,lo]+fx*sky[hi+1,lo+1])*fy
        image[mask]+=col*w[:,None]
        weights[mask]+=w
    assert weights.min()>.02
    image/=weights[:,:,None]
    # Re-encode in display space. Filter through both ends of the azimuth seam.
    diffuse=Image.fromarray(np.uint8(np.clip(255*image**.4545,0,255)))
    strip=Image.new('RGB',(W+64,H))
    strip.paste(diffuse,(32,0))
    strip.paste(diffuse.crop((W-32,0,W,H)),(0,0))
    strip.paste(diffuse.crop((0,0,32,H)),(W+32,0))
    soft=strip.filter(ImageFilter.GaussianBlur(1.46))
    haze=strip.filter(ImageFilter.GaussianBlur(6.84))
    Image.blend(soft,haze,.294).crop((32,0,W+32,H)).save(source_path)


if __name__=='__main__':
    ART.mkdir(exist_ok=True,parents=True)
    capture=('--capture' in sys.argv or '--capture-air' in sys.argv)
    for index,(prefix,filename,asset) in enumerate(PROBES):
        if capture and bool(index)!=('--capture-air' in sys.argv):
            continue
        source=ROOT/'Tools'/(filename+'.png')
        if capture:
            panorama(prefix,source)
        with Image.open(source) as sky:
            assert sky.size==(W,H)
            sky.save(ART/(asset+'.png'))
            sky.resize((1024,512)).save(ART.parent/(asset+'.jpg'),quality=91)
            print('ASTRA_PANORAMA',asset,sky.size)
