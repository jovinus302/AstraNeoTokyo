"""Seated guest. Coordinate frame for the right hand points X down the chopsticks."""
from patrons import *


def sleeve(m,lower):
    # Shared cut for the fixed and serving arms. The cloth returns into the
    # joint so that the two parts overlap inside a fold rather than at a seam.
    if lower:
        rows=[(-.046,.022,.023,0,0),(-.026,.055,.053,0,0),
              (-.007,.071,.069,-.002,.004),(.021,.073,.07,-.004,.006),
              (.053,.069,.067,.0,.003),(.075,.064,.064,-.001,.001),
              (.107,.066,.067,.004,0),(.157,.054,.057,.002,0),
              (.172,.058,.055,.003,.0),(.206,.049,.047,0,0),
              (.215,.052,.056,.002,0),(.223,.046,.047,.002,0),(.239,.039,.039,0,0)]
        drape(m,rows,CLOTH,JACKET,34,.0086)
        drape(m,[(.216,.046,.045,0,0),(.223,.048,.048,0,0),
                 (.235,.041,.042,0,0),(.253,.033,.034,0,0)],STITCH,119,29,.0048)
        m.hoop((0,0,.244),.036,.0024,'353945',192,FIBRE,n=28)
        m.rod((0,0,.234),(0,0,.263),.032,SKINS[2],172,FIBRE,18,.026)
    else:
        rows=[(-.074,.024,.03,0,0),(-.056,.059,.055,0,0),(-.022,.078,.075,.003,0),
              (.017,.086,.079,.001,.001),(.046,.084,.074,-.002,.002),
              (.132,.074,.069,-.006,-.003),(.172,.072,.076,.003,0),
              (.187,.065,.068,.004,0),(.219,.073,.073,.001,-.003),
              (.236,.068,.073,0,.002),(.263,.064,.062,.0,.005),
              (.285,.052,.049,0,0),(.309,.021,.026,0,0)]
        drape(m,rows,CLOTH,JACKET,37,.0076)
        for j in (-1,1):
            rail=[(j*(rx+.001)+x,y,z) for z,rx,ry,x,y in rows[1:-2]]
            m.tube(rail,.002,STITCH,131,FIBRE,n=6)


def support(m,kind):
    # A second hand cups the bowl at the base and braces it with the thumb.
    colour=SKINS[kind]
    shoulder=V((.071,-.191,.512))
    elbow=V((.248,-.251,.304))
    wrist=V((.326,-.101,.393))
    for start,end,l,lower in [(shoulder,elbow,.271,False),(elbow,wrist,.257,True)]:
        diff=end-start
        with m.local(start,Z.rotation_difference(diff.normalized()).to_euler(),(1,1,diff.length/l)):
            sleeve(m,lower)
    soft(m,(.324,-.077,.386),(.043,.047,.024),colour,172)
    hands.digit(m,[(.312,-.092,.391),(.297,-.107,.398),(.285,-.117,.415),(.28,-.122,.428),
               (.278,-.129,.442),(.278,-.13,.45),(.277,-.126,.454)],
                [.014,.013,.012,.0115,.01,.008,.003],colour,'ce9784',(-.72,-.56,.63),9)
    for j in range(4):
        x=.298+.019*j
        q=.004-.018*abs(j-1.2)
        hands.digit(m,[(x,-.078,.394),(x,-.054,.391),(x,-.032,.396),
                   (x,q-.016,.401),(x,q,.411),(x,q+.004,.42),(x,q+.003,.426)],
                   [.0108,.01,.0104,.0094,.0092,.0076,.0029],colour,'d49e86',(.3,.89,.43),9)


def raised_hand():
    m=Foundry("GuestGrip",0)
    c=SKINS[2]
    # Both sticks are seated between the thumb and forefinger. The taper
    # continues past the index finger to the runtime contact target.
    for s in (-1,1):
        m.rod((-.076,0,.011*s),(.147,0,.0029*s),.0046,'a76336',96,'Timber',12,.0022)
        m.rod((-.074,0,.01093*s),(-.032,0,.0094*s),.0047,'542c24',162,n=12,r2=.00429)
        for j in range(2):
            x=-.061+.009*j
            m.rod((x,0,(.0105-.00033*j)*s),(x+.003,0,(.01038-.00033*j)*s),
                  .00462,'ca9257',194,n=12)
    soft(m,(-.025,-.028,-.013),(.032,.019,.034),c,173,n=19)
    soft(m,(-.04,-.026,-.022),(.028,.023,.025),c,173,n=18)
    # Raised index, middle finger under the top stick, curled ring and pinkie.
    for i in range(4):
        x=(.042,.032,.018,.005)[i]
        z=(.021,.001,-.016,-.031)[i]
        k=[1.,.95,.926,.824][i]
        ends=(.017,.01,-.015,-.027)[i]
        hands.digit(m,[(-.025,-.021,z-.008),(-.008,-.028,z-.003),
                     (.006,-.031,z+.002),(x-.014,-.021,z+.003),
                     (x-.004,-.009,z+.004),(x,.004,z+.003),
                     (x+.001,.011,ends),(x-.004,.014,ends-.005)],
                    [k*q for q in (.012,.0107,.0106,.011,.0093,.009,.0071,.0024)],
                    c,'cd947e',(.68,.68,.252),11)
    hands.digit(m,[(-.048,-.019,-.011),(-.037,-.005,.0),(-.029,.002,.008),
                   (-.022,.009,.012),(-.013,.014,.018),(-.003,.015,.017),(.009,.009,.013)],
                [.016,.014,.014,.012,.0118,.0086,.0021],c,'d19b86',(-.09,.935,.45),11)
    m.save()


def props():
    a=Foundry('GuestUpper',0)
    sleeve(a,False)
    a.save()
    b=Foundry('GuestFore',0)
    sleeve(b,True)
    b.save()
    raised_hand()
    m=Foundry('GuestNoodles',0)
    # Escaping ends at different lengths. Both endpoints stay in the bowl or
    # at the utensil. The bend is most pronounced in the middle of a lift.
    for j in range(5):
        path=[]
        for n in range(19):
            t=n/18
            a=.919*j+19.2*t
            x=.0041*cos(a)+.0134*sin(pi*t)-.0065*t
            y=.0037*sin(a)+.0031*(j-2)
            path.append((x,y,.183*t))
        m.tube(path,.0019,'e4b362' if j%2==0 else 'c6904d',103,n=7)
    m.save()
