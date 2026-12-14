"""HLSL bodies built into actual Substrate graphs by UAstraArt.
Modes use bits for two-sided, additive, Niagara, sky and transmittance. Length units here are metres.
"""
MATERIALS = {}


def surface(label, textures="", mode=0):
    def register(shader):
        MATERIALS["M_"+label] = (mode, textures.split(), shader)
        return shader
    return register


# The base course, aggregate and clear wet layer share a slab. Fresnel, energy and
# roughness are evaluated on either side of a nonuniform meniscus. Paint uses the
# vertex mask instead of a second depth layer for the weathering.
surface("Road", "T_Road_Data T_Wave_Data T_Wear_Data")("""
float2 p = InWorld.xy*.01;
float4 bed = Texture2DSample(Art0,Art0Sampler,p/8.13);
float4 fine = Texture2DSample(Art0,Art0Sampler,p.yx/2.14+.37);
float4 age = Texture2DSample(Art2,Art2Sampler,p/float2(8.,1.05));
float4 grit = Texture2DSample(Art2,Art2Sampler,p*float2(1.739,1.19));
float d = length(EyePos-InWorld)*.01;
float nearMask = 1.-smoothstep(5.,19.,d);
float standing = bed.a+(fine.a-.5)*.22+(age.g-.5)*.142+(bed.b-.5)*.069;
float level = standing+.197*(WetFilm-.86);
float tar = saturate(bed.b*.86+fine.b*.23-.065);
float paving = smoothstep(.34,.6,VAlpha);
float traffic = abs(frac((p.y+32.)/64.)-.5)*64.;
float across = abs(frac((p.x+40.)/80.)-.5)*80.;
float along = 1.-smoothstep(31.78,32.08,across);
float junction = 1.-smoothstep(3.94,4.08,traffic);
float axis = lerp(40.-across,traffic,max(junction,along));
float lineDist = abs(abs(axis-1.96)-.807);
float gutter = (1.-smoothstep(.043,.524,abs(traffic-3.828)+.079*(age.r-.5)))*along;
level += (.032+.164*gutter)*WetFilm;
float wheel = (1.-smoothstep(.071,.242,lineDist+.073*(age.r-.5)))*(1.-paving);
float worn = tar+.072*age.r-.083*wheel+.127*(grit.a-.5);
// Abrasion in the pair of wheel tracks and the ragged edges of old thermoplastic.
float pigment = smoothstep(.12,.37,VCol.g);
float2 inset = min(UV,1.-UV);
float taper = smoothstep(.009,.096,min(inset.x,inset.y)+.076*(grit.a-.5)+.042*(age.r-.5));
float paint = pigment*smoothstep(.241,.385,worn-.133*(1.-taper)-.044*wheel-.081*grit.b);
float2 brick = (p+float2(.19,.03))*float2(2.1,3.6);
brick.x += floor(brick.y)*.5;
float2 joint = abs(frac(brick)-.5);
float seam = smoothstep(.476,.5,max(joint.x,joint.y))*paving;
float brickTone = frac(52.98203*frac(dot(floor(brick),float2(.06711056,.00583715))));
float edgeShade = (1.-smoothstep(0.,.28,abs(traffic-3.912)))*along;
float2 stud = float2(abs(frac((p.x+2.)/8.-.5)-.5)*8.,traffic-4.386);
float contact = (1.-smoothstep(.059,.267,length(stud)+.04*(grit.g-.5)))*paving*along;
float pond = smoothstep(.448,.503,level-.043*wheel)*(1.-.491*paving);
float edge = smoothstep(.373,.46,level)*(1.-smoothstep(.494,.587,level));
float2 slope = (bed.rg-.5)*.47+(fine.gr-.5)*.265;
slope *= lerp(1.,.019,pond);
slope += ((grit.ra-.5)*.137*(1.-taper)+.049*(age.ga-.5))*paint*nearMask;
slope += (1.-smoothstep(.134,.287,abs(traffic-3.732)))*float2(.016,.038)*(age.ga-.52)*along;
slope += (grit.ar-.51)*(.023+.133*edge)*nearMask;
slope += (float2(age.g,age.r)-.5)*float2(.012,.028);
slope += (age.ar-.53)*.017;

// Two scales and independent arrival phases keep wave fronts from lining
// up tile to tile. Preserve the fine rings near the lens and filter far field.
float phase = ClockT*16.;
float k0 = fmod(floor(phase),32.);
float k1 = fmod(k0+1.,32.);
float2 local = .002+frac(p/1.78)*.996;
float2 idx0 = float2(fmod(k0,8.),floor(k0/8.));
float2 idx1 = float2(fmod(k1,8.),floor(k1/8.));
float footprint = max(length(ddx(p)),length(ddy(p)));
float lod = clamp(.5*log2(1.+footprint*footprint*6681.),0.,2.5);
float2 ripple0 = Texture2DSampleLevel(Art1,Art1Sampler,(local+idx0)/float2(8,4),lod).rg;
float2 ripple1 = Texture2DSampleLevel(Art1,Art1Sampler,(local+idx1)/float2(8,4),lod).rg;
float2 ripple = lerp(ripple0,ripple1,frac(phase))-.5;
float2 drift = float2(.8*p.x-.6*p.y,.6*p.x+.8*p.y);
float phase2 = ClockT*13.19+6.7;
k0 = fmod(floor(phase2),32.);
k1 = fmod(k0+1.,32.);
local = .003+frac(drift/2.764+.462)*.994;
idx0 = float2(fmod(k0,8.),floor(k0/8.));
idx1 = float2(fmod(k1,8.),floor(k1/8.));
float3 wave0 = Texture2DSampleLevel(Art1,Art1Sampler,(local+idx0)/float2(8,4),lod*.69).rgb;
float3 wave1 = Texture2DSampleLevel(Art1,Art1Sampler,(local+idx1)/float2(8,4),lod*.69).rgb;
float3 wave = lerp(wave0,wave1,frac(phase2))-.5;
float2 rippleB = float2(.8*wave.x+.6*wave.y,-.6*wave.x+.8*wave.y);
float closeUp = 1.-smoothstep(8.,28.,d);
float impulse = .184+.936*RainLevel;
float2 ripples = ripple*(.71+RainLevel*.289)+rippleB*.688*RainLevel;
slope += ripples*lerp(.089,.316,pond)*closeUp*impulse;
float sparkle = saturate((dot(ripples,ripples)-.009)*7.23)*RainLevel*closeUp;
Bump = normalize(float3(slope,1.));
float rough = lerp(.17+(1.-tar)*.182,.019+.026*fine.b,pond)+.037*paving;
Micro = saturate(rough+.104*paint+.204*seam-.019*age.r+.024*wheel+.127*(1.-WetFilm));
Spec = lerp(float3(.064,.068,.072),float3(.039,.044,.049),pond)+.088*sparkle;
Spec *= 1.-.451*contact;
float3 carbon = lerp(float3(.046,.052,.061),float3(.088,.097,.106),paving);
float3 base = lerp(carbon,VCol.rgb,paint)*lerp(.26+1.32*tar+.143*age.r,.571+.81*tar+.12*age.r,paving);
base *= lerp(.81,.376,pond)+.22*paint+.076*(1.-WetFilm);
base *= (1.-.71*seam)*(1.-.193*wheel)*(1.-.52*edgeShade)*(1.-.79*contact);
base *= (1.+.428*(brickTone-.48)*paving);
base = lerp(base,base*float3(.72,.561,.417),gutter*saturate(.42+age.r-grit.a));
base *= 1.-.292*paint*wheel;
base *= lerp(saturate(.36+1.04*age.a+.15*fine.g),.745+.448*age.a,paving);
float reflected = smoothstep(.054,.226,abs(wave.b))*sparkle*pond;
Glow = base*float3(.017,.033,.066)+reflected*float3(.106,.128,.166);
return base;
""")

surface("Granite","T_Road_Data T_Wear_Data")("""
float3 p = InWorld*.01;
float2 u = p.xy+float2(.416,1.36)*p.z;
float4 rock = Texture2DSample(Art0,Art0Sampler,u/1.967);
float4 grit = Texture2DSample(Art1,Art1Sampler,u*1.2);
float4 rust = Texture2DSample(Art1,Art1Sampler,u*float2(.394,1.763));
float coating = smoothstep(.395,.562,VAlpha);
float steel = smoothstep(.651,.79,VAlpha);
float brass = smoothstep(.42,.479,VAlpha)*(1.-smoothstep(.596,.648,VAlpha));
float grime = smoothstep(.346,.669,rock.b+.39*(rust.g-.51)+.217*(grit.a-.5));
float run = saturate(.76*grit.g+.31*rust.r);
float wet = saturate((.319+.913*WetFilm)*(.346+.241*grit.a+.824*rust.a));
float3 exposed = lerp(float3(.127,.122,.099),float3(.132,.075,.045),steel);
float damage = (.379+.111*steel-.152*brass)*pow(1.-grime,1.48);
float3 c = lerp(VCol.rgb,exposed,damage*coating);
c *= (.586+.438*rock.b+.242*run)*(.824+.249*grime);
c *= 1.-.207*wet+.076*brass;
c = lerp(c,c*float3(1.,.722,.47),saturate((.446-grit.r)*2.16));
Spec = (.036+.018*wet).xxx+(.078+.186*c)*steel;
Micro = clamp(.64-.228*coating-.201*wet+.214*(rock.b-.5)-.089*steel+.074*(1.-grime),.089,.81);
Bump = normalize(float3((rock.rg-.5)*(.319-.132*coating)+(grit.ag-.5)*.091,1.));
Glow = c*float3(.009,.014,.032);
return c*(1.-.33*steel);
""")

# On the barrier and traffic cones the lowest mask values are glass-bead
# reflective strips, followed by dyed rubber, enamelled steel and bare fasteners.
surface("StreetMetal","T_Wear_Data T_Road_Data")("""
float3 p=InWorld*.01;
float2 u=float2(p.x+p.y*.451+.047*p.z,p.y*.619+p.z);
float4 stains=Texture2DSample(Art0,Art0Sampler,u*float2(.762,1.514));
float4 grain=Texture2DSample(Art1,Art1Sampler,u*float2(1.614,1.862));
float4 spray=Texture2DSample(Art0,Art0Sampler,u*float2(5.832,6.217));
float beads=1.-smoothstep(.24,.293,VAlpha);
float metal=smoothstep(.53,.704,VAlpha);
float buckle=smoothstep(.773,.922,VAlpha);
float feet=1.-smoothstep(.044,.441,p.z+.065*(stains.r-.5));
float water=WetFilm*saturate(.263+stains.a*.957+spray.b*.471);
float loss=(1.-smoothstep(.294,.492,grain.b*.47+.519*stains.r+.113*spray.a))*(.491+feet*.597);
float fleck=1.-smoothstep(.12,.292,grain.b+.321*spray.r);
float abrasion=saturate(loss*.872+fleck*.477+spray.b*.339);
float3 original=VCol.rgb*(.799+.214*stains.g+.124*grain.b);
float3 exposed=lerp(float3(.047,.041,.036),float3(.167,.094,.052),metal);
float3 c=lerp(original,exposed,abrasion*(1.-.51*buckle));
c*=1.-.393*feet-.311*pow(1.-grain.a,2.)-.151*water;
Spec=(.033+.067*metal+.041*buckle+.022*beads+.012*water).xxx;
Micro=clamp(.542-.263*water-(.132+.064*water)*metal+.134*abrasion+.083*feet+.163*(grain.b-.586),.126,.743);
Bump=normalize(float3((grain.rg-.5)*(.123+.21*abrasion)+(spray.rg-.5)*.115,1.));
Glow=c*(.021+beads*(.142+.436*VAlpha)*(.753+.396*spray.a));
return c*(1.-.324*metal);
""")

# The stone faces and bed have separate wear. Dirt accumulates in the joint,
# below the public side of the kerb and where the gutter meets the casting.
surface("Kerbstone","T_Road_Data T_Wear_Data")("""
float3 p=InWorld*.01;
float2 uv=p.xy+float2(.023,1.328)*p.z;
float4 grains=Texture2DSample(Art0,Art0Sampler,uv*1.327);
float4 streaks=Texture2DSample(Art1,Art1Sampler,uv*float2(.738,3.192));
float4 scales=Texture2DSample(Art1,Art1Sampler,uv*float2(5.69,8.397));
float y=abs(frac(p.y/64.+.5)-.5)*64.;
float seam=abs(frac(p.x/.8+.5)-.5)*.8;
float old=frac(51.139*frac(floor(p.x/.8)*.1132+floor(p.y/32.)*.61817));
float atJoint=1.-smoothstep(.003,.044,seam+.017*(streaks.g-.41));
float gutter=1.-smoothstep(.027,.124,p.z+.021*(scales.r-.514));
float chips=1.-smoothstep(.112,.334,grains.b*.619+.371*scales.g-.09*atJoint);
float runoff=saturate(.52*streaks.g+.479*grains.a+.287*scales.r-.082);
float nearPaving=smoothstep(4.,4.094,y);
float film=saturate((.223+.791*WetFilm)*(.331+.437*runoff+.544*streaks.a+.13*gutter));
float3 mineral=VCol.rgb*(.701+.299*old+.416*(grains.b-.47)+.248*(scales.a-.48));
float3 stain=lerp(float3(.151,.142,.108),float3(.067,.073,.047),nearPaving);
float3 c=lerp(mineral,mineral*.379+stain*.238,saturate(.688*chips+.348*atJoint+.376*gutter+.267*(1.-runoff)));
c*=1.-.231*film-.094*nearPaving;
Spec=(.027+.017*film).xxx;
Micro=clamp(.689-.363*film+.142*chips+.054*(scales.g-.42),.164,.95);
Bump=normalize(float3((grains.rg-.5)*(.32+.266*chips)+(scales.rg-.5)*.158,1.));
Glow=c*float3(.014,.018,.022);
return c;
""")

surface("Works", "T_Wear_Data")("""
float2 uv = UV * float2(.72,.59);
float4 skin = Texture2DSample(Art0,Art0Sampler,uv);
float4 oxide = Texture2DSample(Art0,Art0Sampler,uv*.225+.81);
float3 tone = VCol.rgb;
float metal = smoothstep(.54,.92,VAlpha);
float wet = smoothstep(.045,.38,VAlpha);
float water = saturate(skin.b*1.45 + oxide.b);
float stain = saturate((.54-skin.g)*.71 + (.56-oxide.r)*.98 + (.43-skin.r)*.36);
float3 pigment = tone*(.69 + skin.r*.43 + skin.a*.18) * (1.-.63*stain);
pigment = lerp(pigment,pigment*float3(1.1,.64,.42),saturate(stain*metal*1.66));
Spec = lerp(.039.xxx, max(.064.xxx,pigment*.68),metal);
Micro = clamp(.72 - .35*wet - .09*metal + .18*(skin.a-.52) + .14*stain - .18*water,.095,.86);
Bump = normalize(float3((skin.ag-.5)*(.114-.058*metal) + (oxide.bb-.13)*.03,1.));
Glow = pigment*float3(.013,.022,.037);
return pigment*(1.-.66*metal);
""")

surface("Timber", "T_Wear_Data")("""
float4 wet = Texture2DSample(Art0,Art0Sampler,UV*float2(1.36,.328));
float4 fibers = Texture2DSample(Art0,Art0Sampler,UV*float2(2.78,.061)+wet.aa*.008);
float dark = saturate(.68*fibers.g+.25*wet.a+.17*wet.g);
float grain = .39+.91*dark+.12*fibers.r;
float3 c = VCol.rgb * grain * lerp(float3(1.,.97,.91),float3(1.,.72,.5),1.-dark);
Spec = .048.xxx;
Micro = .24 + .23*fibers.a + .08*wet.r - .134*wet.b;
Bump = normalize(float3(.12*(fibers.ga-.5)+.039*(wet.ga-.5),1.));
Glow = c*float3(.019,.017,.013);
return c;
""")

surface("Leaf", "T_Wear_Data",1)("""
float4 fleck = Texture2DSample(Art0,Art0Sampler,UV*2.33);
float c = saturate(fleck.r*.57+fleck.g*.22+fleck.a*.28);
Spec = float3(.054,.051,.047);
Micro = .166+.087*c-.095*fleck.b;
Bump = normalize(float3((fleck.ag-.5)*.43,1.));
Glow = VCol.rgb*float3(.03,.047,.027);
return VCol.rgb*(.52+c*.86);
""")

surface("Cloth", "T_Blade T_Wear_Data")("""
float tile = floor(Selector);
float2 cell = float2(fmod(tile,16.),fmod(floor(tile/16.),4.));
float3 dye = Texture2DSample(Art0,Art0Sampler,(cell+.032+.936*UV)*float2(.0625,.25)).rgb;
float4 fleck = Texture2DSample(Art1,Art1Sampler,UV*float2(.641,1.36));
float pressed = .72+.21*fleck.r+.212*fleck.a;
Spec = .039.xxx;
Micro = .52+.09*fleck.a-.176*fleck.b;
Bump = normalize(float3((fleck.gb-.4)*.087,1.));
float3 cotton = (dye*.769+.046)*pressed*VCol.rgb;
Glow = cotton*.261;
return cotton;
""")

# Rain builds up on the bowed span and runs down the irregular sewn valance.
surface("Sail","T_Wear_Data",1)("""
float2 p=UV;
float4 roll=Texture2DSample(Art0,Art0Sampler,p*float2(.937,1.213));
float4 fade=Texture2DSample(Art0,Art0Sampler,p*float2(.438,.336));
float4 drip=Texture2DSample(Art0,Art0Sampler,p*float2(3.541,1.41)-float2(0,.212*ClockT));
float4 close=Texture2DSample(Art0,Art0Sampler,p*float2(4.15,5.96));
float top=smoothstep(.581,.831,VAlpha);
float welt=1.-smoothstep(.011,.032,abs(frac(p.x*2.033)-.5));
float trail=smoothstep(.282,.645,.417*drip.b+.771*close.b+.239*roll.r);
float run=pow(saturate(.62*drip.r+.742*drip.g),5.);
float film=(.1+.644*trail+.14*run)*WetFilm;
float chalk=pow(saturate((fade.r+.422*roll.g)*.896),3.);
float dye=(.746+.318*roll.g+.293*fade.a+.06*close.a)*(.928+.153*VAlpha);
float3 canvas=VCol.rgb*dye*(1.-film*.293-.106*welt)+chalk*.014;
Spec=.035.xxx;
Micro=saturate(.555-.244*film-.049*top+.101*fade.b+.053*roll.g);
Bump=normalize(float3((close.rg-.5)*(.153+film*.382)+(drip.gr-.5)*(.131*RainLevel)+(fade.ga-.5)*.174,1.));
Glow=canvas*(.021+.046*(1.-top));
return canvas;
""")

surface("Drink","T_Drink T_Wear_Data")("""
float w=fmod(floor(UV.x)+floor(Selector)*13.,32.);
float2 uv=float2(frac(UV.x),saturate(UV.y));
float2 scale=float2(.125,.25);
float2 cell=float2(fmod(w,8.),floor(w*.125));
float3 paper=Texture2DSampleGrad(Art0,Art0Sampler,(cell+uv)*scale,ddx(UV)*scale,ddy(UV)*scale).rgb;
float fibre=Texture2DSample(Art1,Art1Sampler,UV*.771).r;
float card=step(.84,UV.y);
float centre=smoothstep(.05,.47,uv.x)*(1.-smoothstep(.523,.965,uv.x));
float shoulder=.58+.41*centre+.17*card;
float3 base=paper*VCol.rgb*(.853+.247*fibre);
float low=pow(1.-saturate(uv.y*1.181),3.);
float skim=pow(saturate(1.-abs(uv.x-.215)*19.),2.)*.167;
Micro=.191+.151*card+.062*fibre;
Spec=.051.xxx;
Glow=base*(.701+.344*low+.229*card)*shoulder+.033*base.gbr+skim*float3(.765,.957,.991)*(1.-card);
return base*.738;
""")

surface("CaseGlass","T_Wear_Data T_CityLight",49)("""
float3 raw=cross(ddx(InWorld),ddy(InWorld));
float3 n=raw*rsqrt(max(dot(raw,raw),1.e-8));
float3 eye=normalize(EyePos-InWorld);
float k=frac(Selector);
float2 uv=UV*float2(2.263,.632)+float2(.177*k,.0031*InWorld.z);
float4 crust=Texture2DSample(Art0,Art0Sampler,uv*1.381);
float4 creep=Texture2DSample(Art0,Art0Sampler,uv*float2(1.73,.612)+float2(k,-.127*ClockT));
float2 bead=(crust.rg-.5)*.052+(creep.ab-.5)*.033;
float flow=smoothstep(.37,.69,crust.b*.789+crust.g*.462)*(.411+.714*RainLevel);
float grazing=pow(1.-saturate(abs(dot(eye,n))),2.85);
float3 dir=reflect(-eye,normalize(n+float3(bead.x,bead.y,bead.y)*(.83+3.*flow)));
float2 q=float2(.5+atan2(dir.y,dir.x)*.15915494,.5-asin(clamp(dir.z,-.999,.999))*.31830989);
float3 city=Texture2DSample(Art1,Art1Sampler,q+float2(.13*k,0.)).rgb;
float edge=.69*smoothstep(.461,.493,abs(UV.y-.5))+.49*smoothstep(.46,.49,abs(UV.x-.5));
Glint=city*(.157+.362*grazing+.236*flow)+float3(.026,.038,.049)*(.44*crust.g+edge+.77*flow);
return float3(.907,.94,.958)*saturate(.974-.224*flow-.72*grazing-.164*edge);
""")

# Each pleat is modelled. Suppress the dark bamboo at subpixel pitches.
surface("Rice", "T_Sleeve_Data T_Wear_Data")("""
float seed=frac(Selector);
float page=floor(Selector);
float2 idx=float2(fmod(page,4.),fmod(floor(page*.25),4.));
float2 p=float2(frac(UV.x),saturate(UV.y));
float2 ink=Texture2DSampleGrad(Art0,Art0Sampler,(idx+.007+p*.986)*.25,ddx(UV)*.247,ddy(UV)*.247).rg;
float4 fibre=Texture2DSample(Art1,Art1Sampler,UV*float2(2.914,1.918)+seed);
float4 seam=Texture2DSample(Art1,Art1Sampler,UV*float2(.776,.81)-seed);
float pitch=UV.y*round(255.*VAlpha);
float width=fwidth(pitch);
float spine=1.-smoothstep(.028,.096+width*.32,abs(frac(pitch)-.5));
spine=lerp(spine,.123,smoothstep(.218,.812,width));
float age=.771+.22*fibre.r+.134*fibre.a+.071*seam.g;
float centre=exp2(-14.72*(p.y-.491)*(p.y-.491));
float edge=smoothstep(.01,.142,min(p.y,1.-p.y));
float3 shell=lerp(VCol.rgb,float3(.172,.017,.013),ink.g*.924);
float3 pigment=lerp(shell,float3(.029,.014,.008),ink.x*.986);
float3 ember=shell*float3(1.,.834,.586);
float3 heat=ember*(.561+2.52*centre)+float3(.623,.288,.088)*centre;
float falloff=(.38+.623*edge)*(.857+.248*seed)*age;
float alpha=1.-.991*ink.x;
Spec=.038.xxx;
Micro=.492+.061*fibre.r;
Bump=normalize(float3((fibre.ag-.5)*.079,1.));
Glow=heat*(.992-.421*spine)*falloff*alpha*(1.-.51*ink.g);
return pigment*.417;
""")

surface("Notice", "T_Notice T_Wear_Data",1)("""
float k=floor(Selector)+floor(UV.x)+8.*floor(UV.y);
float2 p=frac(UV);
float2 at=float2(fmod(k,8.),fmod(floor(k*.125),8.));
float3 printCol=Texture2DSampleGrad(Art0,Art0Sampler,(p*.978+.011+at)*.125,ddx(UV)*.123,ddy(UV)*.123).rgb;
float4 worn=Texture2DSample(Art1,Art1Sampler,UV*.657+frac(Selector));
float2 margin=min(p,1.-p);
float edge=1.-smoothstep(.0,.081+.036*worn.g,min(margin.x,margin.y));
float decay=saturate(.086+.461*(1.-VAlpha)+.15*edge+.167*worn.g);
float3 paper=lerp(printCol,float3(.762,.689,.518),decay*decay);
float3 ink=paper*VCol.rgb*(.612+.428*worn.r+.148*worn.a)*(1.-.23*edge);
Spec=.052.xxx;
Micro=.531+.122*worn.g-.189*WetFilm;
Bump=normalize(float3((worn.ra-.5)*.135,1.));
Glow=ink*(.054+.138*VAlpha);
return ink;
""")

surface("Glass", "T_Wear_Data")("""
float4 streaks = Texture2DSample(Art0,Art0Sampler,UV*float2(.37,.24));
float4 drops = Texture2DSample(Art0,Art0Sampler,UV*float2(1.03,.81)-float2(0,ClockT*.096));
float wet = saturate(drops.b*(.377+.744*RainLevel)+streaks.b*(.531+.532*WetFilm));
float3 c = VCol.rgb * (.78 + .28*streaks.g);
Spec = float3(.062,.078,.094);
Micro = .068 + .065*streaks.r + .16*wet;
Bump = normalize(float3((streaks.gr-.5)*.022 + wet*(drops.ag-.5)*.106,1));
Glow = c*(VAlpha*.50+.017);
return c*.31;
""")

surface("Lamp", "T_Wear_Data")("""
float4 mottling = Texture2DSample(Art0,Art0Sampler,UV*.7);
float3 c = VCol.rgb;
float tint = .87 + .16*mottling.r + .06*mottling.g;
float power = 17.*VAlpha*VAlpha + .035;
Spec = .042.xxx;
Micro = .256 + .1*mottling.r;
Bump = float3(0,0,1);
Glow = c*(power*tint);
return c*.24;
""")

# The projector on a moving car has a narrow horizontal lobe. The brake and
# near-side indicator share the lens material and use independent switch bits.
surface("Optic","T_Wear_Data")("""
float4 glass=Texture2DSample(Art0,Art0Sampler,UV*.7);
float3 eye=normalize(EyePos-InWorld);
float3 dp=cross(ddx(InWorld),ddy(InWorld));
float facing=dot(dp,eye)*rsqrt(max(dot(dp,dp),1.e-9));
float beam=exp2(-8.72*saturate(1.-facing*facing)-19.8*eye.z*eye.z);
float white=step(.71,VCol.b);
float amber=(1.-white)*step(.16,VCol.g);
float red=1.-white-amber;
float bits=max(0.,floor(LampCode+.5)-1.);
float brake=fmod(bits,2.);
float turn=step(1.5,bits);
float strength=VAlpha*VAlpha;
float wattage=white*(11.+207.*beam)+red*(5.26+12.63*brake)+amber*(.617+29.*turn);
float power=lerp(17.,wattage,step(.5,LampCode))*strength+.035;
float tint=.87+.16*glass.r+.06*glass.g;
Spec=.042.xxx;
Micro=.147+.123*glass.r;
Bump=normalize(float3((glass.gr-.5)*.057,1.));
float3 gel=1.-red*float3(0,.72,.79)-amber*float3(0,.498,.821);
Glow=VCol.rgb*lerp(1.,gel,step(.5,LampCode))*(power*tint);
return VCol.rgb*.24;
""")

# Each ceramic port and the broth use separate ranges of the vertex mask.
surface("Kettle","T_Wear_Data")("""
float2 p=InWorld.xy*.01;
float2 q=p*2.531+float2(.124,-.075)*ClockT;
float4 heat=Texture2DSample(Art0,Art0Sampler,q);
float4 flow=Texture2DSample(Art0,Art0Sampler,p*3.791-ClockT*float2(.103,.203));
float4 bubble=Texture2DSample(Art0,Art0Sampler,p*8.31+flow.rg*.106);
float boil=smoothstep(.43,.621,flow.b*.647+bubble.r*.491+heat.g*.252);
float flame=step(.63,VAlpha);
float jet=.668+.185*sin(ClockT*7.39+p.x*33.+p.y*57.)+.16*sin(p.x*42.+ClockT*23.3);
float3 glow=float3(.053,.335,.911)*jet*(5.7+12.8*heat.r);
float3 foam=float3(.743,.521,.307)*boil*.316;
Glow=lerp(.021*VCol.rgb,glow,flame);
Spec=.026.xxx;
Micro=lerp(.136+.183*boil,.311,flame);
Bump=normalize(float3((bubble.ra-.5)*.377+(flow.gr-.5)*.466,1.));
return VCol.rgb*(.583+.544*heat.r+.147*flow.g)+foam*(1.-flame);
""")

surface("Beacon")("""
float f = frac(Selector);
float pulse = pow(saturate(.5+.5*cos(ClockT*3.142+f*36.77)),6.);
Spec = .048.xxx;
Micro = .224;
Bump = float3(0,0,1);
Glow = VCol.rgb*(.123+(.42+VAlpha)*pulse*13.);
return VCol.rgb*.151;
""")

surface("Neon")("""
float seed = frac(Selector);
float faulty = step(.74,seed)*smoothstep(.66,1.,sin(ClockT*1.63+seed*172.));
float strength = 1.-faulty*.31*saturate(sin(ClockT*32.+seed*42.));
float3 body = VCol.rgb;
Spec = .054.xxx;
Micro = .19;
Bump = float3(0,0,1);
Glow = (body+.016)*11.*VAlpha*strength*(.77+.31*seed);
return body*.19;
""")

surface("Signal")("""
float time = frac((ClockT + floor(Selector)*.62)/25.);
float go = 1.-step(.573,time);
float stop = step(.655,time);
float lit = VAlpha<.42 ? go : (VAlpha<.7 ? 1.-go-stop : stop);
Spec = .064.xxx;
Micro = .18;
Bump = float3(0,0,1);
Glow = VCol.rgb*(.021+lit*13.);
return VCol.rgb*.075;
""")

# A facade cell is also a square opening onto a unit box. Project a ray into
# the room in the local U/down frame, including rotated and cylindrical faces.
# The rear image is projected from (0.5,0.5,-1). A second layer is at 34% depth.
surface("Rooms", "T_Rooms T_Wear_Data T_Suite T_Tenant")("""
float2 cell = floor(UV);
float2 q = frac(UV);
float c = dot(cell,float2(7.31,43.781)) + floor(Selector)*5.234;
float3 s = frac(float3(c,c+3.142,c*1.47)*float3(.1031,.1030,.0973));
s += dot(s,s.yzx+33.33);
float3 h = frac((s.xxy+s.yxx)*s.zyx);
float style = frac(Selector*.1587);
float rim = max(abs(q.x-.5),abs(q.y-.5));
float sill = .729-.169*style;
float lintel = smoothstep(sill,sill+.017,q.y);
float metal = max(smoothstep(.461,.493,rim),lintel);
float2 idx = floor(h.xy*8.);
float2 dx = ddx(UV);
float2 dy = ddy(UV);
float2 at = (idx+q*.96+.02)*.125;
float3 room = Texture2DSampleGrad(Art0,Art0Sampler,at,dx*.125,dy*.125).rgb;
float4 drips = Texture2DSample(Art1,Art1Sampler,UV*float2(.64,.27));
float life = smoothstep(.95,.997,sin(ClockT*.38+h.x*96.))*step(.888,h.y);
float zone = frac((cell.y+floor(Selector)*12.73)*.74158);
float office = .063*smoothstep(.77,.91,zone)-.073*(1.-smoothstep(.011,.212,zone));
float live = smoothstep(.562+.193*style,.66+.193*style,h.z+.211*life+office);
float strip = smoothstep(.89,.98,frac((cell.y+Selector)*.128));

float3 ray = InWorld-EyePos;
float2 tangent = ddx(InWorld.xy)*dy.y - ddy(InWorld.xy)*dx.y;
tangent *= sign(dx.x*dy.y-dx.y*dy.x)*rsqrt(max(dot(tangent,tangent),1.e-12));
float2 normalXY = float2(-tangent.y,tangent.x);
float3 eyeRay = ray*rsqrt(max(dot(ray,ray),.01));
float facing = max(.033,abs(dot(normalXY,eyeRay.xy)));
float2 dir = float2(dot(tangent,eyeRay.xy),-eyeRay.z)*float2(.744,.878)/facing;
float2 view = saturate((q-float2(.033,.031))/float2(.934,sill-.031));
float2 bounds = (step(0.,dir)-view)*sign(dir)/max(.00001,abs(dir));
bounds = lerp(1.0.xx,bounds,step(.00001,abs(dir)));
float travel = saturate(min(bounds.x,bounds.y));
float2 atlas = (view+travel*dir-.5)/(1.+travel)+.5;
float2 propUV = view+.34*dir;
float2 grad = float2(.13,.166)*(1.+.349*(1.-facing));
float3 suite = Texture2DSampleGrad(Art2,Art2Sampler,(idx+.013+.974*saturate(atlas))*.125,dx*grad,dy*grad).rgb;
float4 props = Texture2DSampleGrad(Art3,Art3Sampler,(idx+.009+.982*saturate(propUV))*.125,dx*grad,dy*grad);
float3 depth = lerp(suite,props.rgb,props.a*smoothstep(.339,.35,travel));
float focus = (1.-smoothstep(95.,204.,length(ray)*.01));
float slats = frac(h.x*15.4+h.y*3.26);
float shade = lerp(-.1,.96,smoothstep(.41,1.,slats));
float shutter = 1.-smoothstep(shade-.022,shade+.008,view.y);
float detail = 1.-smoothstep(.037,.187,max(length(dx),length(dy)));
float cloth = .036*sin(view.y*161.)*detail;
float3 tint = lerp(float3(.191,.324,.456),float3(.449,.318,.231),frac(h.y*3.6));
depth = lerp(depth,tint*(.779+cloth)+depth*.127,shutter*.92);
float post = 1.-smoothstep(.006,.013,abs(q.x-.5));
float sash = 1.-smoothstep(.004,.009,abs(view.y-.628));
float frame = max(post*step(.487,style),sash*step(.74,h.y))*detail;
room = lerp(room,depth,focus*smoothstep(.04,.33,slats));
metal = max(metal,frame);
float3 tone = lerp(float3(.046,.069,.112),float3(.124,.119,.124),style);
float3 panel = lerp(float3(.018,.033,.054),tone,metal)*(.56+.35*drips.r+.28*drips.g);
panel *= .66+h.x*.33;
float strength = (.35+3.19*h.y)*(1.-metal)*live;
Glow = room*(strength + .039*(1.-metal)) + panel*float3(.084,.16,.291);
Glow += lerp(float3(.051,.086,.144),float3(.137,.086,.041),style)*live*(1.-metal)*zone;
Glow += VCol.rgb*strip*(1.-smoothstep(.009,.023,abs(q.y-.925)))*.37;
Spec = lerp(float3(.047,.071,.098),.047.xxx,metal);
Micro = .136 + .28*metal + .065*drips.g;
Bump = normalize(float3((drips.gb-.42)*.012,1));
return panel;
""")


def panel(name, tex, width, height, brightness):
    # Atlas membership varies independently of mounting, age, clock phase and light fault.
    surface(name, tex+" T_Wear_Data")("""
float k = floor(Selector+.0001);
float seed = frac(Selector);
float2 grid = float2(WIDTH,HEIGHT);
float2 idx = float2(fmod(k,grid.x),fmod(floor(k/grid.x),grid.y));
float2 at = (saturate(UV)*.992 + .004 + idx)/grid;
float3 printCol = Texture2DSample(Art0,Art0Sampler,at).rgb;
float4 rain = Texture2DSample(Art1,Art1Sampler,UV*float2(1.61,1.32)+seed*3.24);
float grain = .89 + .12*rain.g + .11*rain.a;
float exposure = .36 + .67*frac(seed*87.231);
float age = seed*94.2+ClockT*(1.4+seed*3.7);
float bad = step(.91,seed)*smoothstep(.87,1.,sin(age))*smoothstep(.3,.92,sin(ClockT*21.+k));
float flutter = 1.+.017*sin(age*2.21) - bad*.42;
float3 tint = lerp(float3(.76,.92,1.03),float3(1.07,.91,.71),frac(seed*11.6));
float3 ink = max(printCol-.004,0.)*grain*tint;
float display = smoothstep(.072,.71,dot(ink,float3(.267,.613,.12)));
float tube = lerp(1.35,1.,display);
float scan = .95 + .05*cos(UV.y*408.4+ClockT*.52)*saturate(1.-fwidth(UV.y)*184.);
float3 clad = ink + .016;
Spec = .046.xxx;
Micro = .17 + .11*rain.r + .09*rain.b;
Bump = normalize(float3((rain.gb-.32)*.015,1.));
Glow = ink * (POWER * exposure * flutter * tube * scan) * VCol.rgb;
return clad*.29;
""".replace("WIDTH",str(width)).replace("HEIGHT",str(height)).replace("POWER",str(brightness)))


panel("Blade","T_Blade",16,4,4.89)
panel("Lintel","T_Lintel",4,8,3.06)
panel("Crest","T_Crest",4,8,3.93)
panel("Tavern","T_Tavern",16,4,4.37)
panel("Badge","T_Badge",4,8,3.28)

surface("Menu", "T_Menu T_Wear_Data")("""
float k = floor(Selector) + floor(UV.x) + floor(UV.y)*3.;
float2 q = frac(UV);
float2 idx = float2(fmod(k,4.),fmod(floor(k/4.),4.));
float3 paper = Texture2DSampleGrad(Art0,Art0Sampler,(idx+.01+q*.98)*.25,ddx(UV)*.25,ddy(UV)*.25).rgb;
float4 rot = Texture2DSample(Art1,Art1Sampler,UV*.36 + frac(Selector));
float3 ink = paper * VCol.rgb*(.58+.41*rot.r+.18*rot.a);
Spec = .041.xxx;
Micro = .47 + .12*rot.g;
Bump = normalize(float3((rot.ga-.5)*.085,1));
Glow = ink*VAlpha*.37;
return ink;
""")

surface("Mural","T_Mural T_Wear_Data")("""
float tile = floor(Selector);
float s = frac(Selector);
float2 id = float2(fmod(tile,4.),fmod(floor(tile*.25),2.));
float zoom = .975-.019*cos(ClockT*.69+tile);
float2 panel = (UV-.5)*zoom+.5;
float3 ad = Texture2DSample(Art0,Art0Sampler,(id+panel)*float2(.25,.5)).rgb;
float4 grit = Texture2DSample(Art1,Art1Sampler,UV*float2(3.5,6.3));
float3 face = max(ad-.003,0.)*VCol.rgb;
float2 edgeGrid = abs(frac(UV*float2(8.,16.))-.5);
float2 seams = smoothstep(.483,.5,edgeGrid) * saturate(1.-fwidth(UV)*float2(77.,131.));
float grid = 1.-.43*max(seams.x,seams.y);
float scan = 1.-.13*smoothstep(.972,1.,sin(UV.y*313.+ClockT*5.6));
float pulse = .965+.035*sin(28.*UV.y+ClockT*.87+tile*3.);
float v = lerp(.87,1.32,s)*grid*scan*pulse*(.87+.16*grit.g+.09*grit.a);
Spec = .046.xxx;
Micro = .21 + .09*grit.r;
Bump = normalize(float3((grit.gb-.43)*.021,1.));
Glow = face*v*3.18;
return .16*face+.027;
""")

surface("Projection","T_Mural",3)("""
float tile = floor(Selector);
float2 id = float2(fmod(tile,4.),fmod(floor(tile*.25),2.));
float2 q = UV;
q.x += .0018*sin(ClockT*2.+q.y*84.)+.004*sin(ClockT*1.3+q.y*8.);
float3 rgb = Texture2DSample(Art0,Art0Sampler,(id+saturate(q)*.99+.005)*float2(.25,.5)).rgb;
float edge = 1.-smoothstep(.419,.494,max(abs(q.x-.5),abs(q.y-.5)));
float sweep = .55+.45*smoothstep(.0,.87,sin(ClockT*1.6+UV.y*522.));
return max(rgb-.062,0.)*edge*sweep*float3(.418,1.183,1.582);
""")

# The bell, veins and tentacles move as one surface, with a wave travelling
# from the scalloped rim into the water column. UV.y is signed height.
surface("Aurelia","",3)("""
float3 eye = EyePos-InWorld;
float3 raw = cross(ddx(InWorld),ddy(InWorld));
float3 n = raw*rsqrt(max(dot(raw,raw),1.e-9));
float rim = pow(saturate(1.-abs(dot(normalize(eye),n))),2.08);
float height = UV.y;
float u = UV.x;
float phase = floor(Selector)*1.317;
float wall = InWorld.z*.01;
float pulse = .5+.5*sin(ClockT*2.07+phase-height*2.781);
float scanner = 1.-smoothstep(.009,.065,abs(frac(height*.231-ClockT*.116+phase)-.5));
float bars = sin(wall*59.3+ClockT*2.13);
float fine = 1.-smoothstep(.009,.058,fwidth(wall));
float scan = 1.-.16*(.51+.49*bars)*fine;
float3 c = VCol.rgb*lerp(float3(.76,1.,1.03),float3(1.32,.53,.916),step(.448,frac(phase)));
float3 glow;
if (u<1.25)
{
    float comb = pow(saturate(.5+.5*cos(u*75.398+.37*cos(height*7.2))),5.);
    float d = .038+.193*rim+.053*comb+.139*scanner+.12*smoothstep(.69,.97,height);
    glow = c*d;
}
else if (u<3.25)
{
    float extinction = smoothstep(-3.811,-.891,height);
    float d = (.391+.53*pulse+.614*scanner+.243*rim)*extinction;
    glow = c*d;
}
else
{
    glow = c*(.047+.109*rim+.051*pulse+.094*scanner)*smoothstep(-2.1,.15,height);
}
float dist = length(eye)*.01;
float fade = smoothstep(.7,3.8,dist)*(1.-smoothstep(134.,183.,dist));
return glow*scan*fade;
// ASTRA_VERTEX
float h = UV.y;
float angle = UV.x*6.283185;
float k = floor(Selector)*1.317;
float scale = frac(Selector);
float time = ClockT*(1.723+.187*sin(k))+k;
float sway = sin(ClockT*.478+k);
float tail = saturate(-h*.32);
float delay = .97*saturate(1.-h)+2.72*tail;
float stroke = sin(time-delay);
float radius = 455.*VAlpha;
float2 normal = float2(cos(angle),sin(angle));
float2 pulse = radius*(.077*stroke+.03*sin(2.*time-delay))*normal;
float2 trail = float2(88.*sin(ClockT*1.304+k+h*1.691)+32.*cos(angle+time),
                      94.*cos(ClockT*.893+k+h*1.968)+27.*sin(angle+time));
float2 side = pulse+float2(31.*sway,33.*cos(ClockT*.324+k))+trail*tail;
float z = 81.*sin(ClockT*.591+k)+18.*cos(time-delay)+14.*stroke*h;
return float3(side,z)*scale;
""")

# A room with a view. Wider panes and more lighting than the apartments below.
surface("Lounge","T_Suite T_Tenant T_Wear_Data")("""
float2 cell = floor(UV);
float2 q = frac(UV);
float seed = frac(dot(cell,float2(.213876,.75231))+Selector*.0197);
float3 h = frac(float3(seed,seed*.773,seed+.13)*float3(61.37,83.72,15.11));
float2 idx = floor(h.xy*8.);
float2 gradX = ddx(UV)*.12;
float2 gradY = ddy(UV)*.12;
float4 scum = Texture2DSample(Art2,Art2Sampler,UV*float2(1.193,2.31));
float2 dp = q*.95+.024+(scum.ba-.5)*.003;
float3 hall = Texture2DSampleGrad(Art0,Art0Sampler,(idx+dp)*.125,gradX,gradY).rgb;
float4 stools = Texture2DSampleGrad(Art1,Art1Sampler,(idx+dp)*.125,gradX,gradY);
float3 suite = lerp(hall,stools.rgb,stools.a);
float shine = .937+.033*cos(ClockT*2.31+14.83*seed)+.037*scum.r;
float strength = (.068+2.369*smoothstep(.293,.426,h.z+.319*(VAlpha-.62)))*(.537+h.y*.891);
float2 corner = abs(q-.5);
float frame = smoothstep(.446,.49,max(corner.x,corner.y));
float shelf = (1.-smoothstep(.017,.03,abs(q.y-.156)))*(.331+.967*h.y);
float blind = smoothstep(.614,.737,h.x)*(1.-smoothstep(.11,.214+h.y*.621,q.y));
float3 colour = VCol.rgb*.773+.244;
float3 light = (suite*.969+.103)*colour;
float3 c = lerp(light,colour*.263,blind);
Glow = (1.-frame)*strength*shine*(c+VCol.rgb*shelf);
Spec = lerp(float3(.056,.067,.086),.061.xxx,frame);
Micro = .084+.213*scum.g+frame*.186;
Bump = normalize(float3((scum.bg-.5)*.023,1.));
return lerp(float3(.042,.053,.083),float3(.089,.108,.131),frame);
""")

surface("Ticker", "T_Lintel")("""
float seed = frac(Selector);
float2 grid = float2(4.,8.);
float s = UV.x - ClockT*(.107+.061*seed) + seed*18.;
float cell = fmod(floor(Selector)+floor(s)*7.+16384.,32.);
float2 idx = float2(fmod(cell,4.),floor(cell*.25));
float2 at = (idx+.014+float2(frac(s),saturate(UV.y))*.972)/grid;
float3 rgb = Texture2DSampleGrad(Art0,Art0Sampler,at,ddx(UV)/grid,ddy(UV)/grid).rgb;
float v = frac(Selector*.731);
float3 tint = lerp(float3(.61,.86,.99),float3(1.,.78,.562),v);
float bars = 1.-.146*max(0.,cos(UV.y*339.29))*saturate(1.-fwidth(UV.y)*70.);
float3 ink = tint*rgb*bars;
Glow = ink*(1.64+.93*seed);
Spec = .049.xxx;
Micro = .236;
Bump = float3(0,0,1);
return ink*.155;
""")

surface("Outskirts","T_Wear_Data")("""
float2 p = .01*InWorld.xy;
float2 tile = frac(p/float2(80.,64.)+float2(0.,.5));
float2 toLane = abs(tile-.5)*float2(80.,64.);
float2 nearRoad = 1.-smoothstep(float2(4.73,3.87),float2(5.47,4.37),toLane);
float2 curb = smoothstep(4.1,5.44,toLane)*(1.-smoothstep(5.45,9.68,toLane));
float4 v = Texture2DSample(Art0,Art0Sampler,p/44.);
float k = .54+.37*sin(p.x*.32+p.y*.148);
float g = saturate(curb.x+curb.y);
float3 signage = lerp(float3(.512,.224,.121),float3(.146,.334,.551),k);
float grit = saturate(v.g*.36+v.a*.38+v.r*.26);
float wet = saturate(max(nearRoad.x,nearRoad.y));
float paint = (1.-smoothstep(.0,.22,min(toLane.x,toLane.y)))*(.7+.4*sin(p.x*.8+p.y*.8));
Glow = (g+.25*wet)*signage*grit*.683 + float3(.059,.124,.193)*grit + paint*float3(.284,.133,.032);
Spec = .039.xxx;
Micro = .499;
Bump = float3(0,0,1);
return float3(.048,.061,.067);
""")

surface("CityFar","T_Rooms")("""
float2 cell = floor(UV);
float2 q = frac(UV)-.5;
float c = dot(cell,float2(113.,13.799))+floor(Selector)*14.27;
float3 s = frac(float3(c,c*1.23,c)*float3(.1031,.1030,.0973));
s += dot(s,s.yzx+33.33);
float3 h = frac((s.xxy+s.yxx)*s.zyx);
float d = frac(Selector);
float2 door = 1.-smoothstep(float2(.411-.071*d,.183),float2(.48,.213+.074*d),abs(q+float2(.0,.085)));
float strip = frac((cell.y+floor(Selector))*.36817);
float lit = smoothstep(.61+.172*d,.739+.154*d,h.z+.21*step(.879,strip));
float pane = lerp(door.x*door.y,.336,smoothstep(.263,1.,max(fwidth(UV.x),fwidth(UV.y))));
float band = step(.982,strip)*smoothstep(.363,.423,q.y);
float2 roomUV = (floor(h.xy*8.)+(q+.5)*.94+.03)*.125;
float3 room = Texture2DSampleGrad(Art0,Art0Sampler,roomUV,ddx(UV)*.125,ddy(UV)*.125).rgb;
float3 light = lerp(float3(1.,.659,.3),float3(.365,.662,1.),saturate(h.x*.94 + .46*d - .113));
float trim = smoothstep(.313,.485,q.y)*(.41+h.y*.56);
float frame = smoothstep(.427,.483,abs(q.x));
float muted = (1.-pane*lit)*(.017*frame+.022*trim+.009);
Glow = light*(.066+room*1.949)*lit*pane*(.18+1.48*h.y) + VCol.rgb*band*.193;
Glow += float3(.314,.521,.782)*muted;
Spec = .036.xxx;
Micro = .467;
Bump = float3(0,0,1);
return float3(.023,.035,.051)*(.69+.81*d);
""")

surface("Cloud", "T_Sky_Data", 3)("""
float2 q = UV*2.-1.;
float f = frac(Selector);
float db = length(InWorld-EyePos)*.01;
float feather = (1.-smoothstep(.33,.969,dot(q,q)))*smoothstep(14.,67.,db)*(1.-smoothstep(290.,641.,db));
float2 uv = UV*.77+float2(.037*Selector,f*1.78);
float n = Texture2DSample(Art0,Art0Sampler,uv+float2(ClockT*.0027,0)).r;
float haze = Texture2DSample(Art0,Art0Sampler,uv*2.78+float2(ClockT*.0049,.24)).b;
float veil = saturate(n*1.46+haze*.64-.54);
float3 fog = lerp(float3(.038,.087,.172),float3(.139,.088,.126),f*f);
return fog*(feather*veil*veil)*1.33;
""")

surface("Sky", "T_Sky_Data", 9)("""
float3 dir = normalize(InWorld-EyePos);
float2 sky = dir.xy/(.167+.77*dir.z+sqrt(.734*dir.z*dir.z+.033));
float storm = Texture2DSample(Art0,Art0Sampler,sky*.143+ClockT*.00073).r;
float veil = Texture2DSample(Art0,Art0Sampler,sky*.066-ClockT*.00024).b;
float wisps = Texture2DSample(Art0,Art0Sampler,sky*.292+ClockT*.0017).r;
float weight = smoothstep(.317,.762,.65*storm+.34*veil+.134*wisps);
float3 blue = lerp(float3(.074,.139,.245),float3(.007,.021,.051),smoothstep(0.,.69,dir.z));
float horizon = exp(-6.3*abs(dir.z));
float3 sodium = float3(.111,.024,.038) * horizon * (.53+dir.y*.37+.162*dir.x);
float3 graded = (blue+sodium)*(.496+weight*.87);
return lerp(float3(.046,.094,.182),graded,smoothstep(-.178,.069,dir.z));
""")

# Enamel wash coat. A low vertex mask selects the fleet finish instead of the fixed livery.
surface("Enamel","T_Wear_Data")("""
float2 q = UV*float2(.493,.717);
float4 speck = Texture2DSample(Art0,Art0Sampler,q);
float4 grain = Texture2DSample(Art0,Art0Sampler,q*8.46);
float3 pigment = VCol.rgb;
float k = frac(Selector);
float3 body = float3(.026,.035,.052);
if(k>.242) body = float3(.468,.482,.465);
if(k>.459) body = float3(.045,.149,.156);
if(k>.57) body = float3(.163,.069,.044);
if(k>.643) body = float3(.238,.265,.305);
if(k>.766) body = float3(.059,.076,.111);
if(k>.91) body = float3(.367,.237,.094);
float fleck = smoothstep(.394,.669,grain.r)*smoothstep(.236,.417,speck.r);
float wet = saturate(.861*speck.r+.719*speck.g+.161*grain.b-.061)*(.529+.471*WetFilm);
pigment = lerp(pigment*body,pigment,step(.5,VAlpha))*(.721+.216*speck.b+.092*grain.g);
Spec = .054.xxx+pigment*.084+.015*fleck;
Glow = pigment*.0192;
Micro = lerp(.232,.104,wet)+.026*grain.b;
Bump = normalize(float3((grain.rg-.5)*.052+(speck.gb-.5)*.019,1.));
return pigment*(.927-.214*wet);
""")

# The wet safety glass carries a soft probe photographed in this street.
# The angular track of both blades is shared with FRainRoads.
surface("AutoPane","T_Wear_Data T_CityLight",49)("""
float3 raw = cross(ddx(InWorld),ddy(InWorld));
float3 n = raw*rsqrt(max(dot(raw,raw),1.e-8));
float3 E = normalize(EyePos-InWorld);
float k = frac(Selector);
float f = abs(dot(n,E));
float2 uv = UV*float2(1.73,.961);
float4 grime = Texture2DSample(Art0,Art0Sampler,uv*float2(.91,.387)+k);
float4 bead = Texture2DSample(Art0,Art0Sampler,uv*2.978+Selector);
float4 flow = Texture2DSample(Art0,Art0Sampler,uv*float2(2.29,.81)+float2(k,.13*ClockT));
float trace = 0.;
float wipe = 0.;
if(VAlpha < .34)
{
    float sweep = ClockT*(3.724+.98*k)+Selector*16.27;
    float c = .5-.5*cos(sweep);
    float reach = .147+1.394*c;
    float2 glassPos = float2((UV.x*2.-1.)*(.793-.121*UV.y),UV.y*lerp(.942,1.037,step(.195,VAlpha)));
    for(int j=0;j<2;j++)
    {
        float2 q = float2(-.021+j*.658-glassPos.x,glassPos.y);
        float r = length(q);
        float az = atan2(q.y,q.x);
        float covered = smoothstep(.139,.163,r)*(1.-smoothstep(.687,.703,r))*smoothstep(.14,.15,az)*(1.-smoothstep(1.528,1.553,az));
        float just = exp2(-3.76*abs(az-reach));
        float tail = step(0.,sin(sweep)*(reach-az));
        wipe = max(wipe,covered*(.57+.419*just*tail));
        float rings = sin(r*487.4+2.2*sin(r*111.3))*.61+sin(r*253.37)*.39;
        trace += (.31+.43*bead.a)*covered*pow(.5+.5*rings,2.)*(1.-smoothstep(.002,.013,fwidth(r)));
    }
}
float wet = smoothstep(.259,.577,bead.b*.49+bead.g*.862)*(.963-wipe)*(.252+.834*RainLevel);
float drip = .148*flow.b+.112*flow.g+.067*grime.r;
float2 disturbance = (bead.rg-.5)*(.021+.152*wet)+(flow.rb-.5)*(.196*drip+.067*trace);
float3 dir = reflect(-E,normalize(n+float3(disturbance,disturbance.y)));
float2 q = float2(.5+atan2(dir.y,dir.x)*.15915494,.5-asin(clamp(dir.z,-.9999,.9999))*.31830989);
q.x+=.113*sin(.0362*InWorld.x*.1+.161*k)+.051*sin(.0647*InWorld.y*.1);
float3 street = Texture2DSample(Art1,Art1Sampler,q).rgb;
float rim = pow(1.-saturate(f),3.);
float edge = smoothstep(.451,.491,max(abs(UV.x-.5),abs(UV.y-.5)));
float3 reflected = street*(.236+.814*rim+.061*wet)*float3(.883,.979,1.11);
float glare = .061*wet+.012*trace+.023*grime.g;
Glint = (reflected+float3(.61,.731,1.)*glare)*(.97-.54*edge);
float trans = (.61+.034*wipe-.171*wet-.030*grime.r)*(1.-rim)*(.992-.863*edge);
return saturate(trans*float3(.811,.93,.98));
""")

# A closed, single-sided shell. The two soft panoramas were photographed in
# this district with traffic hidden. The upper one takes over between the towers.
surface("AirGlass","T_Wear_Data T_CityLight T_AirLight",48)("""
float3 raw=cross(ddx(InWorld),ddy(InWorld));
float3 N=raw*rsqrt(max(dot(raw,raw),1.e-9));
float3 E=normalize(EyePos-InWorld);
float d=length(EyePos-InWorld)*.01;
float facing=saturate(abs(dot(N,E)));
float seed=frac(Selector*.17931);
float4 salt=Texture2DSample(Art0,Art0Sampler,UV*float2(.491,1.981)+seed);
float4 drops=Texture2DSample(Art0,Art0Sampler,UV*float2(.863,3.46)+float2(.524*ClockT,seed));
float track=smoothstep(.594,.793,.743*salt.g+.294*drops.r+.096*salt.r)*RainLevel;
float2 roughen=(drops.ag-.51)*(.009+.042*track)+(salt.rg-.5)*.014;
float3 reflected=reflect(-E,normalize(N+float3(roughen,roughen.y)));
float2 proj=float2(.5+atan2(reflected.y,reflected.x)*.15915494,.5-asin(clamp(reflected.z,-.9999,.9999))*.31830989);
proj.x+=.047*sin(.0023*InWorld.y+seed)+.007*salt.b;
float3 street=Texture2DSample(Art1,Art1Sampler,proj).rgb;
float3 tower=Texture2DSample(Art2,Art2Sampler,proj).rgb;
float alt=smoothstep(3270.,16010.,InWorld.z);
float3 scene=lerp(street,tower*1.82,alt);
float edge=pow(1.-facing,3.);
float3 tint=lerp(float3(.618,.852,1.),float3(.82,.924,1.),seed);
float fill=smoothstep(19.,84.,d);
Glint=scene*(.174+.314*fill+edge*.603)+float3(.047,.104,.159)*(.147+.326*track+.192*alt);
return tint*(1.-edge)*(.743-.094*track-.387*fill-.058*salt.r);
""")

surface("Cabin","T_Rider T_Wear_Data")("""
float id = fmod(floor(UV.x)+floor(Selector)+256.,16.);
float2 windowUV = float2(frac(UV.x),saturate(UV.y));
float2 cell = float2(fmod(id,4.),floor(id*.25));
float2 span = float2(VAlpha,1.);
float2 offset = float2(lerp(.5,frac(id*.41875),.61),.5);
float2 crop = windowUV*span+offset*(1.-span);
float2 loc = (cell+crop*.977+.0115)*.25;
float3 carriage = Texture2DSampleGrad(Art0,Art0Sampler,loc,ddx(UV)*span*.25,ddy(UV)*span*.25).rgb;
float3 streak = Texture2DSample(Art1,Art1Sampler,UV*float2(1.48,.234)).rgb;
float3 white = lerp(float3(.816,.961,1.),float3(1.,.746,.553),frac(Selector));
float lens = smoothstep(.251,.465,max(abs(windowUV.x-.5),abs(windowUV.y-.5)));
float detail = 1.-.168*lens-.219*streak.g;
Glow = carriage*white*detail*(2.72+.4*frac(id*.184));
Spec = float3(.056,.077,.082);
Micro = .095+.095*streak.b;
Bump = normalize(float3((streak.rb-.5)*.087,1.));
return float3(.026,.039,.049);
""")

surface("Contact","",16)("""
float2 q = abs(UV-.5)*2.;
float tight = length(q);
float2 box = max(q-float2(.603,.38),0.)/float2(.392,.618);
float broad = length(box);
float vignette = VAlpha>.7 ? (1.-smoothstep(.013,.969,broad)) : (1.-smoothstep(.08,.969,tight));
float dist = length(EyePos-InWorld)*.01;
float gate = 1.-smoothstep(28.,76.,dist);
return lerp(1.,.167,vignette*gate).xxx;
""")

surface("Spume","T_Sky_Data",3)("""
float2 q = UV*float2(2.16,.682)-float2(ClockT*4.318,.06*ClockT);
float mist = Texture2DSample(Art0,Art0Sampler,q).r;
float breakup = Texture2DSample(Art0,Art0Sampler,q*float2(3.61,4.19)).g;
float v = .583-.131*UV.x;
float g = abs(UV.y-v);
float soft = (1.-smoothstep(.021,.128+UV.x*.25,g))*(1.-smoothstep(.074,.947,UV.x));
float dist = length(EyePos-InWorld)*.01;
float dust = saturate(mist*.763+breakup*.712-.57);
return VCol.rgb*(dust*soft*(1.-smoothstep(18.,47.,dist))*.482);
""")

surface("Wake","",3)("""
float d = length(InWorld-EyePos)*.01;
float u = saturate(UV.x);
float v = abs(UV.y-.5)*2.;
float focus = exp2(-95.*v*v)+.186*exp2(-8.4*v*v);
float pulse = .78+.198*sin(ClockT*4.4+frac(Selector)*8.-u*2.7);
float tail = (1.-smoothstep(.001,.936,u))*(1.-u);
float range = smoothstep(2.,19.,d)*(1.-smoothstep(379.,606.,d));
return VCol.rgb*(pulse*VAlpha*tail*focus*range*(5.84+8.942*smoothstep(63.,171.,d)));
""")

surface("Shaft","T_Sky_Data",2)("""
float3 eye = EyePos-InWorld;
float meters = length(eye)*.01;
float3 d = cross(ddx(InWorld),ddy(InWorld));
float3 n = d*rsqrt(max(dot(d,d),1.e-7));
float edge = saturate(abs(dot(n,normalize(eye))));
float fog = Texture2DSample(Art0,Art0Sampler,InWorld.xz*.000305+float2(-.017,.009)*ClockT).r;
float bands = Texture2DSample(Art0,Art0Sampler,InWorld.yz*.000824+float2(.023,.002)*ClockT).b;
float v = saturate(UV.x);
float atten = (1.-smoothstep(.211,1.,v))/(.134+6.07*v);
float strength = smoothstep(.41,5.77,meters)*(1.-smoothstep(256.,552.,meters));
return VCol.rgb*(VAlpha*atten*strength*edge*edge*(.214+fog*.583+bands*.466));
""")

# Wardrobe, umbrellas and leather accessories use independent indices within one per-person seed.
# Analytic face pigment uses the portrait's own lateral and vertical position.
surface("Complexion","T_Complexion_Data T_Wear_Data")("""
float4 skin = Texture2DSample(Art0,Art0Sampler,UV);
float2 spot = UV*float2(.966,1.273)+VAlpha*.383;
float4 detail = Texture2DSample(Art1,Art1Sampler,spot);
float beard = (1.-smoothstep(.133,.21,VAlpha))+smoothstep(.633,.841,VAlpha);
float dust = skin.b*beard;
float pigment = .5-skin.g;
float warm = .172*detail.r-.078;
float shadow = saturate(.223+1.137*skin.r);
float3 flesh = VCol.rgb*(.956+.105*detail.a)*shadow;
flesh *= (1.+float3(-.238,.773,.531)*pigment);
flesh *= (1.+float3(.118,-.11,-.134)*warm);
flesh *= 1.-dust*float3(.615,.523,.352);
float2 mid = abs(UV-float2(.5,.377));
float sheen = (1.-smoothstep(.03,.127,mid.x))*(1.-smoothstep(.021,.127,mid.y));
Spec = (.026+.009*sheen+.006*skin.a).xxx;
Micro = saturate(.571-.169*sheen-.143*skin.a+.097*detail.g+.077*dust);
float2 pores = float2(skin.a-.5,detail.a-.5);
Bump = normalize(float3(.092*pores+.018*(detail.gr-.5),1.));
Glow = flesh*float3(.044,.036,.035);
return max(flesh,.001.xxx);
""")

# One half of each eye runs from the canthus to the temple. A shared UV
# profile allows the two eyes to glance together despite the mirrored lids.
surface("Glance")("""
float seed=frac(Selector*.97123+.1377);
float axis=VAlpha>.5?1.:-1.;
float socket=sin(3.14159*UV.x);
float phase=ClockT*(.167+.133*seed)+seed;
float blink=1.-smoothstep(.0037,.0261,abs(frac(phase)-.5));
float glance=.057*tanh(4.*sin(phase*8.23+1.47))+.024*sin(phase*17.9);
float2 p=float2(UV.x-.472-axis*glance,(UV.y-.457)*.246*socket);
p.y+=.014*cos(phase*10.67);
float r=length(p);
float edge=clamp(fwidth(r)*.613,.006,.127);
float iris=1.-smoothstep(.178-edge,.18+edge,r);
float pupil=1.-smoothstep(.084-edge,.085+edge,r);
float3 hazel=float3(.039,.021,.011)*(.86+.477*p.y+.14*sin(17.*atan2(p.y,p.x)));
float3 eye=lerp(float3(.499,.42,.366)*(.421+.492*socket),hazel,iris);
eye=lerp(eye,.008.xxx,pupil);
float lid=(1.-smoothstep(blink-.054,blink+.054,UV.y))*.994;
float lash=1.-smoothstep(.0,.117,abs(UV.y-blink));
float3 skin=VCol.rgb*(.505+.264*UV.y);
float3 tint=lerp(eye,skin,lid)*(1.-.782*lash);
float highlight=1.-smoothstep(.007,.032+edge*.23,length(p-float2(-.064*axis,-.041)));
Spec=(.041+.043*(1.-lid)).xxx;
Micro=.186+.361*lid;
Bump=normalize(float3(.411*p,1.));
Glow=tint*.058+float3(.704,.789,.842)*highlight*(1.-lid);
return tint;
""")

surface("Locks","T_Filament_Data")("""
float3 comb=Texture2DSample(Art0,Art0Sampler,UV).rgb;
float3 split=Texture2DSample(Art0,Art0Sampler,UV*float2(1.933,.711)+float2(.026,.17)).rgb;
float grain=saturate(.656*comb.r+.397*split.r);
float3 pigment=VCol.rgb*(.142+.94*grain*grain);
Spec=(.014+.016*grain).xxx;
Micro=.439+.253*comb.b-.11*grain;
Bump=normalize(float3((comb.g-.5)*.72+(split.g-.5)*.282,(comb.r-.5)*.061,1.));
Glow=pigment*.033;
return pigment;
""")

surface("Raiment","T_Wear_Data")("""
float k = frac(Selector);
float coat = floor(fmod(Selector,9.));
float3 wool = float3(.034,.044,.062);
if(coat==1.) wool = float3(.066,.068,.072);
if(coat==2.) wool = float3(.224,.197,.149);
if(coat==3.) wool = float3(.016,.032,.056);
if(coat==4.) wool = float3(.144,.039,.037);
if(coat==5.) wool = float3(.036,.077,.071);
if(coat==6.) wool = float3(.044,.033,.044);
if(coat==7.) wool = float3(.394,.342,.284);
if(coat==8.) wool = float3(.419,.217,.073);
float3 denim = lerp(float3(.013,.018,.023),float3(.074,.089,.114),k*k);
float3 pigment = VCol.rgb;
if(VAlpha < .284) pigment*=denim;
else if(VAlpha < .609) pigment*=wool;
else if(VAlpha < .71) pigment*=.88+.19*k;
float2 uv = UV;
float4 weave = Texture2DSample(Art0,Art0Sampler,uv*float2(13.19,10.32));
float4 dye = Texture2DSample(Art0,Art0Sampler,uv*float2(2.1,3.79)+k);
float wet = smoothstep(.256,.662,dye.b*.4+dye.g*.806)*(.424+.659*RainLevel);
float leather = smoothstep(.81,.944,VAlpha);
float exposed = 1.-smoothstep(.542,.646,VAlpha);
float drop = smoothstep(.476,.65,weave.b*.61+.446*weave.g)*wet*exposed;
Spec = (.031+.003*wet+.022*drop+.019*leather).xxx;
Micro = lerp(.564,.384,exposed*wet)-.152*drop-.193*leather+.046*dye.g;
Glow = pigment*lerp(float3(.016,.026,.042),float3(.039,.042,.057),exposed);
Bump = normalize(float3((weave.rg-.5)*(.146+.334*drop)+(dye.gb-.5)*.093,1.));
return pigment*(.967-.166*wet*exposed+.121*weave.g);
""")

surface("Parasol","T_Wear_Data",1)("""
float patchno=floor(Selector/9.);
float seed=frac(Selector);
float3 silk=float3(.029,.037,.052);
if(patchno==1.) silk=float3(.024,.059,.083);
if(patchno==2.) silk=float3(.086,.087,.111);
if(patchno==3.) silk=float3(.429,.052,.048);
if(patchno==4.) silk=float3(.349,.385,.381);
if(patchno==5.) silk=float3(.257,.125,.172);
if(patchno==6.) silk=float3(.402,.279,.133);
if(patchno==7.) silk=float3(.072,.141,.125);
if(patchno==8.) silk=float3(.029,.022,.034);
float2 q=UV*float2(.784,.999);
float4 weave=Texture2DSample(Art0,Art0Sampler,q*float2(.741,.486));
float4 drops=Texture2DSample(Art0,Art0Sampler,q*float2(3.81,1.36)-float2(0,ClockT*.076+seed));
float skin=smoothstep(.31,.566,.534*drops.b+.821*drops.r);
float edge=step(.841,VAlpha);
float seam=smoothstep(.464,.499,abs(frac(UV.x)-.5));
float band=1.-smoothstep(.005,.012,abs(UV.y-.928));
float thread=step(.695,seed);
float3 finish=silk*(VAlpha+.291)*(.924+.124*weave.r);
finish=lerp(finish,finish*.44+.039,edge);
finish=lerp(finish,float3(.364,.319,.252),thread*band);
Spec=lerp(.034,.066,skin).xxx;
Micro=.174+.174*(1.-skin)+.06*weave.b;
Glow=finish*.033;
Bump=normalize(float3((drops.ra-.5)*.116+(weave.rg-.5)*.047,1.));
return finish*(1.-.27*seam)*(.917-.201*skin);
""")

# Clear umbrella. The outer body transmits the lit street. Two broad environmental bands,
# stretched by the curved facets, describe the wet plastic independently of opacity.
surface("Vinyl","T_Wear_Data",49)("""
float3 e = EyePos-InWorld;
float3 p = ddx(InWorld);
float3 v = ddy(InWorld);
float3 n = cross(p,v);
n *= rsqrt(max(dot(n,n),1.e-8));
float3 E = normalize(e);
float k = frac(Selector);
float2 q = UV*float2(.444,.816);
float4 streak = Texture2DSample(Art0,Art0Sampler,q+float2(0,-.063*ClockT));
float4 bead = Texture2DSample(Art0,Art0Sampler,q*2.731);
float2 perturb = (streak.gb-.5)*.11+(bead.rg-.5)*.163;
n = normalize(n+float3(perturb,0.));
float3 refl = reflect(-E,n);
float horizon = smoothstep(.53,.981,abs(refl.y));
float glare = pow(saturate(1.-abs(refl.z-.37)),17.);
float wet = smoothstep(.19,.56,bead.b*.733+streak.g*.554)*(.39+.697*RainLevel);
float rib = smoothstep(.445,.499,abs(frac(UV.x)-.5));
float brim = step(.84,VAlpha);
float edge = pow(1.-saturate(abs(dot(n,E))),2.8);
float3 highlight = lerp(float3(.147,.46,.826),float3(1.,.499,.213),smoothstep(-.5,.87,refl.y));
float sheen = .081+.682*edge+.771*glare+.308*horizon;
Glint = highlight*sheen*(.505+.309*streak.r+.357*wet)+float3(.034,.046,.068)*k;
Glint += float3(.256,.36,.47)*(.51*rib+.34*brim);
float opacity = .186+.423*edge+.076*wet+.106*streak.r+.161*rib+.343*brim;
return saturate(1.-opacity).xxx;
""")

import precipitation
precipitation.register(surface)
