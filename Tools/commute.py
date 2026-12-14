"""Procedural illuminated transit windows. No photographed passengers or borrowed art."""
from pathlib import Path
import math
import random
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

ART = Path(__file__).resolve().parents[1]/"Work"/"Art"
ART.mkdir(parents=True, exist_ok=True)


def passenger(draw,x,y,scale,side,bag,seed):
    rr = random.Random(seed)
    body = rr.choice([(19,32,46),(38,48,58),(42,39,48),(32,46,51),(63,57,60)])
    hair = (13,23,33)
    face = tuple(n+21 for n in body)
    def xy(p):
        return x+p[0]*scale*side,y+p[1]*scale
    def shape(col,pts):
        draw.polygon([xy(p) for p in pts],col)
    shape(body,[(-13,19),(-5,9),(9,8),(14,17),(31,22),(41,38),(43,68),(36,101),(34,170),(-38,170),(-34,114),
                (-44,68),(-37,38),(-31,28),(-17,22)])
    shape(face,[(-10,4),(-9,-9),(-14,-24),(-9,-31),(7,-32),(15,-27),(16,-18),(19,-12),(15,-10),(13,0),
                (9,4),(4,4),(6,15),(0,18),(-11,16)])
    fringe = rr.randint(7,23)
    shape(hair,[(-14,3),(-18,-12),(-17,-25),(-12,-33),(-5,-36),(6,-36),(14,-31),(18,-23),(15,-21),
                (8,-25),(10,-18),(5,-23),(-4,-16),(-5,-13),(-7,5),(-12,fringe),(-19,fringe-5)])
    shape(hair,[(-18,16),(-6,14),(6,24),(13,15),(18,19),(7,34),(3,67),(-3,32)])
    if bag:
        shape(hair,[(-27,34),(-20,36),(28,93),(30,103),(11,121),(-19,105),(-27,91),(11,91)])
    if rr.random()<.43:
        shape(body,[(18,24),(46,56),(68,11),(74,13),(62,60),(50,76),(26,60)])
        shape(hair,[(67,18),(66,1),(72,-3),(78,8),(77,19)])
        shape(hair,[(64,13),(57,-6),(65,-9),(72,12)])


def windows():
    w,h = 512,256
    atlas=Image.new("RGB",(w*4,h*4))
    r = random.Random(77017)
    for index in range(16):
        im = Image.new("RGB",(w,h),(161,178,186))
        d = ImageDraw.Draw(im)
        pale = [(183,206,213),(185,192,190),(223,208,184),(180,199,204)][index%4]
        d.rectangle((0,0,w,93),fill=pale)
        # Interior ceiling light, fascia, the far window and its frame.
        d.polygon([(0,4),(w,6),(w,32),(0,38)],(118,142,149))
        d.polygon([(32,12),(465,13),(461,21),(35,25)],(255,255,248))
        d.rectangle((0,45,w,48),(72,85,93))
        d.rectangle((0,82,w,255),(126,139,144))
        x = r.randint(-123,12)
        for j in range(3):
            d.rounded_rectangle((x,83,x+202,211),radius=12,fill=(44,59,78),outline=(98,126,142),width=5)
            d.rectangle((x+4,94,x+197,101),(93,135,154))
            d.rectangle((x+5,189,x+198,195),(85,107,131))
            d.rectangle((x+212,61,x+243,262),pale)
            x+=255
        for k in range(r.randint(1,4)):
            x = r.randrange(18,465)
            d.rounded_rectangle((x,50,x+r.randrange(23,78),75),radius=2,fill=r.choice([(90,156,176),(170,91,77),(122,139,91)]))
        for x in range(11,w,64):
            n=x+r.randint(-6,5)
            low=r.randint(73,84)
            d.line([(x,34),(n,low)],(56,78,81),5)
            d.ellipse((n-11,low-1,n+11,low+19),outline=(231,219,187),width=4)
        for i in range(5):
            x = i*103 + r.randint(32,89)
            if r.random()<.76:
                passenger(d,x,r.randrange(159,196),r.uniform(.733,.912),r.choice([-1.,1.]),False,index*1248+i)
        for x in [89,414]:
            d.rectangle((x-4,29,x+3,255),(87,97,112))
            d.line((x+2,32,x+2,254),(246,225,205),2)
        for x in (71,207,329,455):
            if r.random()<.6:
                passenger(d,x+r.randint(-31,22),r.randrange(99,166),r.uniform(1.04,1.434),r.choice([-1.,1.]),True,index*37+x)
        d.line([(0,232),(w,232)],(49,66,74),5)
        d.line([(0,230),(w,230)],(179,187,172),2)
        atlas.paste(im.filter(ImageFilter.GaussianBlur(.94)),(w*(index%4),h*(index//4)))
    atlas.save(ART/"T_Rider.png")
    print("T_Rider",atlas.size)


if __name__=="__main__":
    windows()
