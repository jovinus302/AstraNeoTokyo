"""Defocused salt and spray on the front element. Only affects actual light spill."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

out=Path(__file__).resolve().parents[1]/"Work"/"Art"
out.mkdir(exist_ok=True,parents=True)
n=1024
random=np.random.default_rng(83451)
y,x=(np.mgrid[:n,:n].astype(np.float32)+.5)/n*2.-1.
edge=np.clip((x*x+y*y)*1.69,0.,1.)
glass=np.zeros((n,n),np.float32)


def spray(px,py,radius,energy):
    r=radius*1.55
    rows=slice(max(0,int(py-r)),min(n,int(py+r)+1))
    cols=slice(max(0,int(px-r)),min(n,int(px+r)+1))
    v,u=np.mgrid[rows,cols].astype(np.float32)
    if u.size==0:
        return
    vx,vy=(px/n-.5)*2.,(py/n-.5)*2.
    angle=np.arctan2(vy,vx)+np.pi*.5
    s,c=np.sin(angle),np.cos(angle)
    a=(u-px)/radius
    b=(v-py)/radius
    l=a*c+b*s
    h=(b*c-a*s)*(1.+min(1.5,vx*vx+vy*vy)*.16)
    phi=np.arctan2(l,h)
    d=np.sqrt(l*l+h*h)*(.993+.022*np.cos(7.*phi+.68+angle*7.))
    reach=random.uniform(.68,1.21)
    centre=np.clip((1.11-d)*4.,0.,1.)**2
    ring=np.exp(-33.*(d-.82)**2)
    ridge=np.exp(-7.*((l+.11)**2+(h+.518)**2))
    outer=np.exp(-2.17*d*d)
    weight=.217*centre+.447*ring*(.669+.337*np.sin(phi+angle))+.497*ridge+.268*outer
    glass[rows,cols]+=energy*weight*reach


# Broad defocus and fine atomised drops. The centre of the front glass
# remains relatively clear. A shell close to a street light catches its halo.
for count,low,high,amount in [(1670,1.5,6.8,.219),(295,6.,18.,.347),(69,16.,39.,.371),(15,37.,67.,.398)]:
    for j in range(count):
        px,py=random.uniform(0,n,2)
        r=random.uniform(low,high)
        spray(px,py,r,amount*random.uniform(.34,1.7))

for size,value in [(16,.053),(39,.034),(179,.024)]:
    noise=random.standard_normal((size,size),dtype=np.float32)
    smooth=np.asarray(Image.fromarray(noise).resize((n,n),Image.Resampling.BICUBIC))
    glass+=np.maximum(0.,smooth+.18)*value
glass=np.clip(glass*(.237+.845*edge),0.,1.)
mono=Image.fromarray(np.rint(glass*255).astype(np.uint8))
mono=mono.filter(ImageFilter.GaussianBlur(1.82))
mono.convert("RGB").save(out/"T_Filter_Data.png")
print("T_Filter_Data",mono.size,np.percentile(np.array(mono),[10,50,95,99,100]))
