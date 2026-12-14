"""Articulated rapid, 16 m coupler pitch, wheel contact at 0, rooftop equipment under 4.1 m."""
from coachwork import *

SILVER = 'b2bebf'
INK = '192e42'
CYAN = '60dfec'
TEAL = '23869b'


def undercarriage(m):
    m.box((0,0,.834),(15.032,2.719,.214),BLACK,158,.086)
    for i in [-1,1]:
        x=i*5.158
        m.box((x,0,.586),(3.753,2.026,.351),IRON,176,.066)
        for j in [-1,1]:
            xc=x+j*1.22
            m.rod((xc,-1.138,.346),(xc,1.138,.346),.147,IRON,172)
            for s in [-1,1]:
                m.rod((xc,s*.82,.346),(xc,s*.988,.346),.346,STEEL,212,n=24)
                m.rod((xc,s*.816,.346),(xc,s*.792,.346),.375,IRON,205,n=22)
                m.rod((xc,s*.99,.346),(xc,s*1.096,.346),.258,BLACK,173,n=19)
                m.rod((xc,s*1.089,.346),(xc,s*1.153,.346),.136,ZINC,204,n=14)
                m.rod((xc,s*1.157,.346),(xc,s*1.198,.346),.081,IRON,201)
        for side in [-1,1]:
            m.box((x,side*1.217,.436),(3.031,.154,.236),IRON,187,.039)
            for q in [-1,1]:
                m.rod((x+q*.744,side*1.207,.443),(x+q*.983,side*1.218,.844),.067,STEEL)
                for n in range(5):
                    m.hoop((x+q*.495,side*1.213,.551+n*.057),.118,.019,'656e6d',192,n=11,detail=4)
            m.box((x,side*1.234,.563),(.484,.207,.528),BLACK,177,.039)
    for i in range(6):
        x=(i-2.5)*.979
        m.box((x,0,.594),(.918,2.37,.562),IRON,171,.063)
        for s in [-1,1]:
            for k in range(4):
                m.box((x,s*1.199,.431+k*.083),(.791,.047,.033),BLACK,157)
    m.rod((-7.951,0,.577),(7.441,0,.577),.117,IRON,224)
    for k in range(2):
        m.box((0,.718-k*1.436,3.903),(13.326,.097,.107),IRON,179,.028)
        x=-3.374+6.748*k
        m.box((x,0,3.884),(4.088,1.899,.233),STEEL,176,.072)
        for s in [-1,1]:
            m.rod((x+s*.846,0,3.992),(x+s*.846,0,4.018),.653,BLACK,n=20)
            grille(m,x+s*.846,0,4.032,1.31,16,1.201)
            m.hoop((x+s*.846,0,4.052),.647,.035,STEEL,188,n=22)


def door(m,x,s):
    y=s*1.493
    m.box((x,y,2.222),(1.544,.063,2.31),BLACK,155,.028)
    for d in [-1,1]:
        q=x+d*.368
        m.box((q,y+s*.024,2.223),(.717,.094,2.188),SILVER,181,.031,'Enamel')
        car_window(m,q,y+s*.074,2.643,.486,.871,round(28+x*1.61+d))
        m.box((q,y+s*.079,1.741),(.704,.019,.166),TEAL,181)
        m.box((q,y+s*.079,1.587),(.706,.019,.039),CYAN,98,0,'Lamp')
        m.box((q,y+s*.083,1.314),(.646,.013,.087),STEEL,192)
        m.box((q-d*.264,y+s*.083,2.05),(.056,.017,.288),IRON,167)
    m.box((x,y+s*.08,1.087),(1.617,.182,.112),ZINC,202,.026)
    m.box((x,y+s*.09,1.117),(1.577,.168,.04),'f4c95b',119)
    m.box((x,y+s*.053,3.435),(.235,.074,.071),'ff7544',167,0,'Lamp')


def end_cap(m,x):
    for i in range(5):
        m.box((x*(7.781+i*.047),0,2.354),(.052,1.993,2.546),BLACK if i%2 else IRON,128,.019)
    m.box((x*7.94,0,.907),(.119,.681,.247),IRON,182,.032)


def train(kind):
    # One coach type and a mirrored pair of end units.
    cab=kind!=0
    m=Foundry("Railcar"+str(kind),0)
    undercarriage(m)
    sections=[(-7.765,1.393,.968,3.669,.048),(-7.659,1.48,.836,3.827,.043),(-7.46,1.49,.812,3.848,.046)]
    if cab:
        sections += [(5.143,1.49,.812,3.848,.046),(5.836,1.479,.808,3.771,.086),
                     (6.776,1.435,.762,3.486,.132),(7.376,1.34,.654,2.535,.119),
                     (7.687,1.189,.612,2.264,.048),(7.793,.949,.65,1.975,.073)]
    else:
        sections += [(7.46,1.49,.812,3.848,.046),(7.659,1.48,.836,3.827,.043),(7.765,1.393,.968,3.669,.048)]
    shell(m,sections,SILVER,218,'Enamel',.283,5)
    end_cap(m,-1)
    if not cab:
        end_cap(m,1)
    for s in (-1,1):
        end=5.344 if cab else 7.643
        start=-7.641
        span=end-start
        mid=(end+start)*.5
        # Continuous glazing reveal, metal belt and illuminated destination marks.
        m.box((mid,1.473*s,2.688),(span,.048,1.473),INK,202,.021,'Enamel')
        m.box((mid,1.491*s,1.741),(span,.027,.164),TEAL,161,0,'Enamel')
        m.box((mid,1.489*s,1.587),(span,.025,.041),CYAN,119,0,'Lamp')
        m.box((mid,1.468*s,1.314),(span,.066,.104),STEEL,183,.016)
        m.box((mid,1.496*s,1.148),(span,.049,.082),IRON,198)
        m.box((mid,1.418*s,3.557),(span,.078,.066),INK,174)
        for q in [-4.837,0.,4.837] if not cab else [-5.584,-.719,4.127]:
            door(m,q,s)
        windows = [-6.68,-2.454,2.454,6.68] if not cab else [-3.16,1.698]
        for j,x in enumerate(windows):
            wide = 1.341 if abs(x)>6 else 2.783
            car_window(m,x,1.491*s,2.654,wide,1.108,j*3+kind*4+(1 if s>0 else 0))
            if wide>2.:
                m.box((x,1.539*s,2.641),(.063,.038,1.153),BLACK,187,.008)
            m.box((x,1.539*s,3.249),(wide,.025,.044),COOL,77,0,"Lamp")
        placard(m,-3.755 if not cab else -6.711,1.51*s,3.373,1.733,.274,"Lintel","d4d9c8")
        placard(m,1.071 if not cab else -1.722,1.514*s,1.376,.286,.291,'Crest','c3d2da')
        for x in [-7.38,-3.647,1.231,4.98]:
            m.box((x,s*1.517,.989),(.128,.044,.062),AMBER,119,0,"Lamp")
        if cab:
            # Dark sloping cab brow and twin windscreen wipers.
            path=[(5.213,1.478,.0),(5.81,1.471,.0),(6.764,1.436,-.086),(7.317,1.363,-.434),(7.676,1.204,-.533)]
            ribbon(m,path,1.739,.178,s,TEAL,185,"Enamel")
            ribbon(m,path,1.587,.044,s,CYAN,119,"Lamp")
            frame=[(5.251,1.431*s,3.424),(6.627,1.387*s,3.312),(7.393,1.349*s,2.313),(5.248,1.481*s,2.262)]
            if s<0: frame.reverse()
            m.face(m.vertices(frame),'1d394b',83,'Glass')
            m.rod((6.66,1.362*s,3.377),(7.423,1.327*s,2.226),.056,STEEL,184)
            m.box((5.271,s*1.497,2.52),(.144,.072,1.87),INK,186)
            m.box((6.443,s*1.474,1.146),(1.087,.046,.112),IRON,169,.016)
            m.tube([(6.841,1.104*s,3.468),(7.448,1.156*s,2.542),(7.731,1.081*s,2.292)],.052,INK,208,n=9)
            m.rod((7.731,.844*s,2.299),(7.264,.316*s,2.951),.021,BLACK,193,n=8)
            m.rod((7.494,.519*s,2.664),(7.065,.118*s,3.293),.026,BLACK,208,n=7)
            m.rod((7.545,s*1.031,1.937),(7.773,s*.577,1.781),.125,BLACK,n=12)
            m.rod((7.597,s*1.067,1.961),(7.831,s*.644,1.787),.064,COOL if kind==1 else 'ff3131',213,'Lamp',n=11)
            m.bulb((7.755,s*.955,1.47),(.057,.081,.078),AMBER,178,'Lamp')
    if cab:
        windscreen=[(6.841,1.104,3.468),(7.448,1.156,2.542),(7.731,1.081,2.292)]
        for (x,w,z),(xx,ww,zz) in zip(windscreen, windscreen[1:]):
            m.face(m.vertices([(xx,-ww,zz),(xx,ww,zz),(x,w,z),(x,-w,z)]),'1a384e',104,'Glass')
        m.tube([(x,0,z) for x,w,z in windscreen],.039,INK,197,n=10)
        for x,w,z in [windscreen[0],windscreen[-1]]:
            m.rod((x,-w,z),(x,w,z),.054,INK,198)
        m.box((7.841,0,.792),(.139,.516,.208),BLACK,194,.053)
        m.rod((7.787,0,.796),(7.968,0,.796),.076,STEEL,167,n=12)
        m.box((7.965,0,.798),(.086,.304,.155),IRON,168,.033)
        for i in [-1,1]:
            m.tube([(7.823,i*.237,.754),(7.854,i*.196,.562),(7.682,i*.091,.517),(7.526,i*.147,.654)],.029,BLACK,148,n=7)
        m.box((7.792,0,1.068),(.093,1.857,.308),BLACK,166,.036)
        for z in [.98,1.057,1.133]:
            stripe(m,7.844,0,z,1.632,.033,STEEL,197,"Works")
        stripe(m,7.805,0,1.631,1.354,.074,CYAN if kind==1 else RED,97)
        m.box((6.166,0,3.684),(.371,1.377,.335),INK,169,.048)
        m.quad((6.366,0,3.709),-Y*1.29,-Z*.234,'d9dbbf',216,'Lintel')
    m.save()


def build():
    for kind in range(3):
        train(kind)
