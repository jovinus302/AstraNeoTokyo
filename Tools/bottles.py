"""Original curved papers for jars, bottles, cans and the illuminated selector cards."""
from letterpress import *

PAPER = [
    ('#152031','#df993f','#fbebcc'),('#82481c','#f5ebca','#37261d'),
    ('#08514a','#e1d965','#f4f3dd'),('#e3e1bf','#07443e','#ca461f'),
    ('#133978','#64bbc8','#f3f1e6'),('#e49027','#d31b35','#fff4c9'),
    ('#b33532','#f5d081','#fff7e9'),('#421840','#e388b2','#faebe2'),
    ('#eae5ce','#5c3825','#b59653'),('#212229','#dda344','#e9e8ca'),
    ('#d8d7e0','#2c579c','#d55d4f'),('#082c53','#eb514a','#ececce'),
    ('#81263e','#e6aeb6','#f2e9de'),('#eee9dc','#cb3852','#332725'),
    ('#222123','#97b772','#fef7e9'),('#3c4038','#b8ad89','#fcf1d2')]


def medallion(d,x,y,r,shade,lite,base,i):
    if i%4==0:
        # Two tea leaves on an arcing stem.
        for k in (1,-1):
            points=[]
            for j in range(81):
                t=j*TAU/80
                u=cos(t)*.92
                w=sin(t)*.317*(1.-.416*u*u)
                points.append((x+k*(u*.47+.469+w*.63)*r,y+((-.659*u+w*.517)-.017-.409*(k==1))*r))
            d.polygon(points,fill=shade if k==1 else lite)
            d.line([(x,y+r*(.729-.409*(k==1))),(x+k*.72*r,y+(-.33-.41*(k==1))*r)],fill=base,width=4)
    elif i%4==1:
        for j in (1,.84,.746):
            d.ellipse((x-r*j,y-r*j,x+r*j,y+r*j),fill=shade if j!=.84 else lite)
        for k in range(8):
            a=TAU*k/8+.246
            d.line((x,y,x+r*.786*cos(a),y+r*.786*sin(a)),fill=lite,width=5)
        d.ellipse((x-.114*r,y-.114*r,x+.114*r,y+.114*r),fill=lite)
    elif i%4==2:
        for k in range(7):
            a=TAU*k/7
            x0=x+r*(.586*cos(a))
            y0=y+r*(.699*sin(a))
            s=.37*r
            d.ellipse((x0-s,y0-s,x0+s,y0+s),fill=shade)
            d.arc((x0-s*.806,y0-s*.806,x0+s*.806,y0+s*.806),193,274,fill=lite,width=8)
        d.ellipse((x-.45*r,y-.45*r,x+.45*r,y+.45*r),fill=lite)
    else:
        emblem(d,x,y,r,shade,lite,i)


def wrap(i):
    img=Image.new('RGB',(512,512))
    d=ImageDraw.Draw(img)
    rng=random.Random(14318+i)
    tone,key,light=PAPER[(i*5+i//16*3)%len(PAPER)]
    d.rectangle((0,0,512,512),fill=tone)
    for x in range(24,505,49):
        for y in range(6,450,55):
            w=rng.randint(2,11)
            d.ellipse((x-w,y-w,x+w,y+w),outline=key,width=2)
    for y in (9,408,428):
        d.line((0,y,512,y),fill=key,width=6)
    base,ink=tone,light
    if i%4 in (1,3):
        base,ink=light,tone
        d.rounded_rectangle((65,33,447,406),radius=137,fill=base,outline=key,width=8)
        d.rounded_rectangle((79,47,433,393),radius=127,outline=tone,width=4)
    if i%4==0:
        d.polygon([(0,86),(512,12),(512,307),(0,261)],fill=light)
        d.polygon([(0,73),(512,7),(512,31),(0,99)],fill=key)
        medallion(d,254,189,83,tone,key,light,i)
        d.rectangle((83,280,431,386),fill=tone)
        line_of_type(d,(98,335),(414,335),3,84,ink,i+264,style=2)
    elif i%4==1:
        medallion(d,253,239,74,key,ink,base,i)
        line_of_type(d,(126,127),(386,127),3,66,ink,i+165,.116)
        line_of_type(d,(165,344),(348,344),6,20,ink,i+710,.078)
    elif i%4==2:
        # An offset band wraps behind a stack of painted ligatures.
        d.polygon([(0,310),(512,128),(512,198),(0,350)],fill=key)
        d.rounded_rectangle((219,22,351,388),radius=26,fill=tone,outline=light,width=6)
        line_of_type(d,(282,39),(282,359),3,82,ink,i+731,.114,2)
        medallion(d,152,179,49,key,light,base,i)
        d.ellipse((128,294,192,358),fill=tone,outline=light,width=4)
        glyph(d,(160,325),40,light,i+2199)
    else:
        medallion(d,254,165,80,ink,key,base,i)
        line_of_type(d,(98,304),(414,304),4,66,tone,i+1131,.131)
        line_of_type(d,(173,364),(338,364),7,18,key,i+65,.091)
    for x in (43,474):
        line_of_type(d,(x,56),(x,384),14,21,light,i+x,.085)
    # A separate backlit paper price strip occupies the last part of the cell.
    d.rectangle((0,434,511,512),fill='#eae5dc')
    d.rectangle((15,440,167,505),fill='#a8362a' if i in (2,3,6,14,22,23,25) else '#133c62')
    line_of_type(d,(33,472),(150,472),2,43,'#f5f0e3',i+824,.111)
    line_of_type(d,(178,470),(450,470),3,47,INK,i+944,.108)
    d.ellipse((458,455,488,485),outline='#b55634',width=6)
    return img.resize((256,256),Image.Resampling.LANCZOS)


if __name__=="__main__":
    atlas("T_Drink",8,4,wrap)
