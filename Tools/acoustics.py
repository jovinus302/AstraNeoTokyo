"""Field sound for Rain Line. Synthesis only, no recordings or samples as inputs.

Each bed is cyclic. Events straddling the splice wrap round the first sample.
The separate camera mix follows Tools/sequence.py, including the four coach
wheel rhythm at the centre of the viaduct.
"""
from pathlib import Path
import math
import wave
import numpy as np
from sequence import trajectory


PATH=Path(__file__).resolve().parents[1]/"Work"/"Sound"
PATH.mkdir(exist_ok=True,parents=True)
HZ=48000
TAU=2*math.pi
RNG=np.random.default_rng(6297139)


def db(amplitude):
    return 20*math.log10(max(1.e-8,float(amplitude)))


def normal(data):
    data=data.astype(np.float32,copy=False)
    data-=np.mean(data,axis=0)
    data/=max(1.e-8,float(np.sqrt(np.mean(data**2))))
    return data


def length(seconds):
    return int(round(HZ*seconds))


def signal(n,spectrum):
    """Independent phases with a log-linear envelope in dB."""
    tones=RNG.standard_normal((2,n//2+1),dtype='f')
    phase=tones[0]+1j*tones[1]
    freqs,power=zip(*spectrum)
    f=np.arange(n//2+1,dtype='f')*np.float32(HZ/n)
    f[0]=1.e-5
    gain=10.**(.05*np.interp(np.log2(f),np.log2(freqs),power))
    phase*=gain
    phase[0]=0
    return normal(np.fft.irfft(phase,n))


def field(n,curve,correlate=.51):
    centre=signal(n,curve)
    extra=math.sqrt(1-correlate**2)
    return np.stack([centre*correlate+extra*signal(n,curve) for _ in range(2)],axis=1)


def movement(n,pulses,depth):
    src=RNG.normal(0.,1.,max(2,pulses))
    t=np.arange(n,dtype='f')*(len(src)/n)
    f=np.floor(t)
    u=t-f
    u=u*u*(3.-2.*u)
    j=f.astype(np.int32)
    return 1.+depth*(src[j]*(1.-u)+src[(j+1)%len(src)]*u).astype('f')


def strikes(n,count,low,high,tau,rough,spread=.951,droop=.33):
    """Impulsive bubbles, solid impacts, or a spray of tiny hiss transients.

    Accentuate a few large, close splashes with a heavy-tailed distribution
    of amplitudes. Interaural time and level differ at each point of impact.
    """
    total=np.zeros((n,2),'f')
    t=np.arange(length(tau*6.32),dtype='f')/HZ
    env=(1.-np.exp(-t/.00018))*np.exp(-t/tau)
    for _ in range(21):
        # Matched noise for left and right. Each group has its own resonance and decay.
        f=math.exp(RNG.uniform(math.log(low),math.log(high)))
        phi=t*f*(1.+droop*(1.-np.exp(-t/(tau*.91))))
        z=np.sin(TAU*phi)+.29*np.sin(TAU*1.493*phi)
        w=RNG.normal(0.,1.,len(t)).astype('f')
        w=(np.roll(w,2)+2*w+np.roll(w,-2)+np.roll(w,1)+np.roll(w,-1))/3.
        transient=env*((1.-rough)*z+rough*w)
        for j in range(RNG.poisson(count/21)):
            position=RNG.uniform(-spread,spread)
            start=RNG.integers(n)
            vol=.077+.823*RNG.random()**2.78
            for ear in range(2):
                s=position*(-1 if ear==0 else 1)
                v=vol*math.sqrt(1.+.693*s)
                i=(start+int(14.*(1.-s)))%n
                end=min(n-i,len(t))
                total[i:i+end,ear]+=transient[:end]*v
                if end<len(t): total[:len(t)-end,ear]+=transient[end:]*v
    return normal(total)


def canyon(x,amount):
    out=x.copy()
    for i,(delay,scale) in enumerate(((.017,.284),(.033,.207),(.061,.266),(.121,.218),
            (.214,.151),(.279,.112),(.319,.081),(.456,.079),(.527,.061),(.743,.031))):
        late=x[:,::-1] if i%3 else x
        out+=np.roll(late,length(delay),axis=0)*amount*scale
    return out


def glint(n,hz,amount=.51):
    cycles=int(round(hz*n/HZ))
    phase=np.arange(n)*TAU*cycles/n
    t=np.arange(n,dtype='f')*(TAU/n)
    a=np.sin(phase+amount*np.sin(t*6.)+.113*np.sin(t*13.))
    return a.astype('f')


def bed_rain():
    n=length(17.5)
    spray=field(n,[(24,-69),(100,-30),(390,-9),(630,-4),(1060,0),(1640,-2),
                         (2490,-5),(3730,-10),(5710,-14),(9460,-21),(13900,-36),(18400,-61)],.62)
    sheet=field(n,[(40,-35),(114,-12),(213,0),(510,-5),(1083,-17),(2110,-35),(4480,-74)],.85)
    body=.66*spray+.51*sheet
    body*=movement(n,11,.078)[:,None]
    pin=strikes(n,17400,1318,6100,.0027,.914)
    tap=strikes(n,2430,751,2600,.0041,.773)
    return normal(canyon(body+.302*pin+.118*tap,.62))


def bed_runoff():
    n=length(13.25)
    ripple=field(n,[(114,-49),(456,-17),(895,-7),(1335,-2),(1730,0),(2930,-2),
                    (3800,-7),(5600,-12),(8900,-27),(11100,-40),(18400,-78)],.39)
    drip=strikes(n,620,472,1793,.0072,.572,1.,.458)
    spray=strikes(n,4500,777,5292,.0032,.876)
    rim=strikes(n,282,420,1100,.0062,.399,1.,.39)
    body=.393*ripple+.313*drip+.51*spray+.103*rim
    body*=movement(n,42,.134)[:,None]
    return normal(canyon(body,.79))


def bed_traffic():
    n=length(19.75)
    below=field(n,[(16,-74),(32,-16),(55,-2),(73,0),(102,-5),(151,-8),
                   (246,-15),(392,-21),(1129,-26),(2222,-37),(5220,-57)],.91)
    far=field(n,[(50,-38),(118,-11),(270,-3),(480,-6),(784,-13),(2666,-27),
                   (3800,-38),(8000,-76)],.516)
    lines=.15*glint(n,59.991)+.132*glint(n,119.994)+.052*glint(n,179.8)
    pump=(.151*glint(n,84.17)+.095*glint(n,168.463)+.054*glint(n,431.28))*movement(n,4,.173)
    return normal(.79*below+.41*far*movement(n,6,.21)[:,None]+(lines+pump)[:,None])


def bed_sky():
    n=length(16.125)
    torn=field(n,[(15,-43),(41,-3),(89,0),(121,-4),(198,-16),(287,-27),(652,-48),(1280,-71)],.81)
    high=field(n,[(32,-68),(110,-15),(335,-6),(511,-12),(852,-9),(1615,-15),
                  (2538,-19),(4794,-35),(8330,-55)],.384)
    air=movement(n,9,.173)
    chord=glint(n,148.5,4.61)+.48*glint(n,296.96,7.01)+.37*glint(n,701.84,9.16)
    return normal(.846*torn*air[:,None]+.536*high*(1.4-air*.42)[:,None]+.042*chord[:,None])


def bed_griddle():
    n=length(10.875)
    hiss=field(n,[(40,-63),(247,-19),(731,-7),(1338,-3),(2301,-1),(3260,0),
                  (3761,-4),(5274,-12),(6311,-10),(9542,-16),(12400,-31),(17000,-58)],.63)
    lid=field(n,[(17,-73),(92,-12),(222,-2),(362,0),(642,-9),(915,-28),(2594,-54)],.66)
    pops=strikes(n,6503,900,5630,.0018,.97)
    drops=strikes(n,291,317,1024,.0059,.472,.493,.611)
    sizzle=.317*hiss+.272*pops+.122*drops+.167*lid
    sizzle*=movement(n,23,.194)[:,None]
    for sec,pitch,gain,pan in ((.887,1300,.54,-.57),(1.056,1410,.306,-.41),(3.974,761,.653,.19),
              (4.042,789,.414,.12),(6.139,1738,.771,-.06),(8.09,1088,.737,-.19),(8.41,1722,.325,-.241)):
        porcelain(sizzle,sec,pitch,gain,pan)
    return normal(canyon(sizzle,.473))


def porcelain(x,sec,hz,gain,pan):
    t=np.arange(length(.725),dtype='f')/HZ
    ring=(np.sin(TAU*hz*t)*np.exp(-t/.094)+.71*np.sin(TAU*hz*1.468*t)*np.exp(-t/.052)
          +.47*np.sin(TAU*hz*2.197*t)*np.exp(-t/.107)+.227*np.sin(TAU*hz*3.711*t)*np.exp(-t/.03))
    ring+=RNG.standard_normal(len(t),dtype='f')*1.235*np.exp(-t/.00134)
    ring*=gain*(1.-np.exp(-t/.00022))
    x[length(sec):length(sec)+len(t)]+=ring[:,None]*np.sqrt(np.array([1.-pan,1.+pan],dtype='f'))


def bed_tyres():
    n=length(7.125)
    swash=signal(n,[(83,-43),(147,-21),(392,-13),(590,-6),(871,0),(1300,-1),
                     (1791,-7),(2461,-6),(3982,-11),(8030,-24),(13006,-43)])
    motor=signal(n,[(15,-49),(61,0),(104,-1),(217,-9),(431,-26),(701,-37),(1544,-53)])
    tread=.142*glint(n,140.16,1.92)+.057*glint(n,281.31,2.35)+.036*glint(n,422.19,3.31)
    return normal(.776*swash*movement(n,22,.134)+.641*motor+tread)[:,None]


def bed_rail():
    n=length(10)
    low=signal(n,[(19,-47),(52,-9),(81,-1),(117,0),(253,-7),(422,-14),
                    (832,-29),(1978,-38),(4751,-58)])
    high=signal(n,[(67,-43),(180,-16),(541,-3),(811,-1),(1367,-9),(1894,-19),
                     (2317,-4),(2433,-4),(2781,-14),(3333,-17),(5202,-31),(8625,-42)])
    t=np.arange(n)/HZ
    motor=.263*glint(n,122.48,.3)+.191*glint(n,244.875,1.07)+.127*glint(n,489.86,1.02)
    whine=.094*glint(n,786.5,3.07)+.05*glint(n,1110.16,13.61)
    wheel=np.zeros(n,dtype='f')
    for j in range(12):
        for track in (.101,.203,.505,.609):
            k=np.mod(t-(j*16./19.2+track),10.)
            wheel+=(np.sin(TAU*k*231.)+.77*np.sin(TAU*k*423.)+1.99*high)*np.exp(-k/.0253)*(1.-np.exp(-k/.0016))
    return normal(.81*low+.391*high+motor+whine*movement(n,24,.414)+1.53*wheel)[:,None]


def bed_rotor():
    n=length(8.75)
    wind=signal(n,[(13,-51),(39,-8),(61,0),(99,-3),(163,-9),(391,-17),(960,-23),(2333,-34),(5114,-60)])
    spin=.141*glint(n,94.6,2.46)+.163*glint(n,189.2,5.19)+.144*glint(n,334.5,5.44)
    shriek=.074*glint(n,717.4,13.71)+.067*glint(n,1230.73,5.61)
    body=wind*(1.+.231*glint(n,19.42,.71)) + spin+shriek
    return normal(body)[:,None]


def write(name,x,level=-22):
    rms=np.sqrt(np.mean(x**2))
    y=x*min(.837/max(.001,np.max(abs(x))),10.**(level/20.)/rms)
    buf=np.rint(np.clip(y,-.962,.962)*32767.).astype('<i2')
    with wave.open(str(PATH/(name+".wav")),"wb") as out:
        out.setnchannels(y.shape[1])
        out.setsampwidth(2)
        out.setframerate(HZ)
        out.writeframes(buf.tobytes())
    print(f"{name:16} {len(y)/HZ:8.3f}s {y.shape[1]} ch   RMS {db(np.sqrt(np.mean(y**2))):6.2f} dB"
          f"  peak {db(np.max(abs(y))):6.2f} dB",flush=True)


def passby(x,mono,t0,speed,range_min,gain,reverse=False):
    """Point-source propagation delay, panning and Doppler around closest approach."""
    a=max(0,length(t0-6.75))
    b=min(length(t0+6.75),len(x))
    t=(np.arange(a,b)/HZ-t0)
    y=t*speed
    d=np.hypot(range_min,y)
    delay=(d-range_min)/343.
    offset=(t-delay+8.125)*HZ
    pan=y/d*.912*(-1 if reverse else 1)
    fade=np.clip((6.75-abs(t))*.813,0.,1.)
    amp=(range_min/d)**1.294*fade*gain
    for k,s in enumerate((-1,1)):
        f=(offset+pan*s*12.)%len(mono)
        j=f.astype(np.int64)
        body=mono[j,0]+(mono[(j+1)%len(mono),0]-mono[j,0])*(f-j)
        x[a:b,k]+=body*amp*np.sqrt(1.+s*pan)


def camera(layers):
    n=length(60.)
    guide=np.linspace(0.,60.,1441)
    path=np.array([trajectory(t) for t in guide])
    t=np.arange(n,dtype='f')/HZ
    def curve(a): return np.interp(t,guide,a).astype('f')
    def at(a): return curve(path[:,a])
    def peak(when,scale): return np.exp(-((t-when)/scale)**2)
    z=at(2)
    close=np.exp(-z/23.7)
    towers=1.-np.exp(-z/87.)
    pitch=np.abs(np.sin(at(3)*math.pi/180.))
    sound=np.zeros((n,2),'f')
    def bed(label,gain):
        samples=layers[label]
        for idx in range(0,n,len(samples)):
            vol=gain[idx:idx+len(samples)]
            sound[idx:idx+len(samples)]+=samples[:len(vol)]*vol[:,None]
    bed("Rain",(.593+.121*close-.282*towers)*movement(n,14,.061))
    bed("Eaves",.388*close*(.56+.54*peak(1.4,6.)+.354*peak(14.,4.)))
    bed("Blocks",.381*close+.266*(1.-towers)+.113)
    bed("HighWind",.117+.411*towers+.138*pitch)
    bed("Griddle",.07*close+.437*peak(14.811,2.073)+.219*peak(3.41,1.516))
    near=np.zeros_like(sound)
    # At the junction the track is 19-22 m away. Four coaches pass north.
    for i in range(4):
        passby(near,layers["Viaduct"],24.604+(8.+16*i)/19.2,19.2,22.-i*.871,.705)
    passby(near,layers["Tyres"],4.959,9.8,4.1,.671,True)
    passby(near,layers["Tyres"],11.22,8.93,5.74,.371)
    passby(near,layers["Tyres"],18.985,10.7,3.37,.483,True)
    passby(near,layers["Tyres"],24.248,6.8,6.26,.438)
    passby(near,layers["Turbine"],35.038,22.,16.651,.473,True)
    passby(near,layers["Turbine"],39.817,26.,11.817,.429)
    passby(near,layers["Turbine"],43.191,27.,12.178,.424,True)
    passby(near,layers["Turbine"],50.233,32.,32.1,.38,True)
    passby(near,layers["Turbine"],56.736,30.,29.,.431)
    # A sharp porcelain click in the kitchen, subdued by the awning and rain.
    porcelain(near,14.009,1103.,1.65,-.86)
    porcelain(near,14.141,1577.,.87,-.773)
    porcelain(near,15.405,1271.,1.092,-.79)
    sound+=canyon(near,.699)
    sound*=np.clip(t/.304,0.,1.)[:,None]
    sound*=np.clip((60.-t)/1.218,0.,1.)[:,None]
    return np.tanh(.164*sound)


if __name__=="__main__":
    layers={}
    for label,fn in [("Rain",bed_rain),("Eaves",bed_runoff),("Blocks",bed_traffic),("HighWind",bed_sky),
                     ("Griddle",bed_griddle),("Tyres",bed_tyres),("Viaduct",bed_rail),("Turbine",bed_rotor)]:
        layers[label]=fn()
        write(label,layers[label])
    write("LastTrainMix",camera(layers),-21.9)
