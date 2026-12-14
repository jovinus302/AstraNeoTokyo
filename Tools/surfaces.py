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
float2 p = InWorld.xy * .01;
float4 bed = Texture2DSample(Art0,Art0Sampler,p/8.13);
float4 fine = Texture2DSample(Art0,Art0Sampler,p.yx/2.14 + .37);
float4 age = Texture2DSample(Art2,Art2Sampler,p/float2(8.0,1.05));
float pond = smoothstep(.451,.506, bed.a + (fine.a-.5)*.22 + (age.g-.5)*.142 + (bed.b-.5)*.069);
float tar = saturate(bed.b*.86 + fine.b*.23 - .065);
float paint = smoothstep(.12,.37,VCol.g) * smoothstep(.13,.27,tar + .035*age.r);
float paving = (1.-paint) * smoothstep(.34,.6,VAlpha);
float2 brick = (p + float2(.19,.03))*float2(2.1,3.6);
brick.x += floor(brick.y)*.5;
float2 joint = abs(frac(brick) - .5);
float seam = smoothstep(.476,.5,max(joint.x,joint.y)) * paving;
pond *= 1.-.48*paving;
float2 slope = (bed.rg-.5)*.39 + (fine.gr-.5)*.21;
slope *= lerp(1.,.018,pond);
float phase = ClockT*16.;
float k0 = fmod(floor(phase),32.);
float k1 = fmod(k0+1.,32.);
float2 local = .002 + frac(p/1.78)*.996;
float2 idx0 = float2(fmod(k0,8.),floor(k0/8.));
float2 idx1 = float2(fmod(k1,8.),floor(k1/8.));
float2 ripple0 = Texture2DSampleLevel(Art1,Art1Sampler,(local+idx0)/float2(8,4),0).rg;
float2 ripple1 = Texture2DSampleLevel(Art1,Art1Sampler,(local+idx1)/float2(8,4),0).rg;
float2 ripple = lerp(ripple0,ripple1,frac(phase))-.5;
float closeUp = 1.-smoothstep(8.,28.,length(EyePos-InWorld)*.01);
slope += ripple*lerp(.082,.27,pond)*closeUp;
slope += (float2(age.g,age.r)-.5)*float2(.013,.029);
slope += (age.ar-.53)*.018;
Bump = normalize(float3(slope,1.));
float rough = lerp(.221 + (1.-tar)*.17,.027 + .025*fine.b,pond) + .025*paving;
Micro = saturate(rough + .149*paint + .19*seam - .019*age.r);
Spec = lerp(float3(.057,.062,.064),float3(.031,.035,.039),pond);
float3 carbon = lerp(float3(.047,.053,.061),float3(.097,.105,.113),paving);
float3 base = lerp(carbon, VCol.rgb, paint) * (.31 + 1.29*tar + .15*age.r);
base *= lerp(.82,.38,pond) + .22*paint;
base *= 1.-.71*seam;
base *= saturate(.38 + 1.04*age.a + .14*fine.g);
Glow = base*float3(.017,.033,.066);
return base;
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

surface("Rice", "T_Wear_Data")("""
float4 fibre = Texture2DSample(Art0,Art0Sampler,UV*float2(4.,2.8));
float haze = .83+.21*fibre.r+.084*fibre.a;
float centre = 1.-smoothstep(.061,.258,abs(UV.y));
float3 fire = VCol.rgb*float3(1.,.85,.68);
Spec = .046.xxx;
Micro = .442;
Bump = normalize(float3((fibre.ag-.5)*.061,1.));
Glow = (fire*(.851+1.407*centre)+float3(.179,.066,.018)*centre)*haze;
return VCol.rgb*.32;
""")

surface("Glass", "T_Wear_Data")("""
float4 streaks = Texture2DSample(Art0,Art0Sampler,UV*float2(.37,.24));
float4 drops = Texture2DSample(Art0,Art0Sampler,UV*float2(1.03,.81)-float2(0,ClockT*.096));
float wet = saturate(drops.b + streaks.b);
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

surface("Rooms", "T_Rooms T_Wear_Data")("""
float2 cell = floor(UV);
float2 q = frac(UV);
float c = dot(cell,float2(7.31,43.781)) + floor(Selector)*5.234;
float3 s = frac(float3(c,c+3.142,c*1.47)*float3(.1031,.1030,.0973));
s += dot(s,s.yzx+33.33);
float3 h = frac((s.xxy+s.yxx)*s.zyx);
float style = frac(Selector*.1587);
float rim = max(abs(q.x-.5),abs(q.y-.5));
float lintel = smoothstep(.70-.19*style,.717-.19*style,q.y);
float metal = max(smoothstep(.452,.493,rim),lintel);
float2 at = (floor(h.xy*8.)+q*.96+.02)*.125;
float3 room = Texture2DSampleGrad(Art0,Art0Sampler,at,ddx(UV)*.125,ddy(UV)*.125).rgb;
float4 drips = Texture2DSample(Art1,Art1Sampler,UV*float2(.64,.27));
float life = smoothstep(.95,.997,sin(ClockT*.38+h.x*96.))*step(.888,h.y);
float zone = frac((cell.y+floor(Selector)*12.73)*.74158);
float office = .047*smoothstep(.77,.91,zone)-.073*(1.-smoothstep(.011,.212,zone));
float live = smoothstep(.57+.204*style,.69+.204*style,h.z+.211*life+office);
float strip = smoothstep(.89,.98,frac((cell.y+Selector)*.128));
float3 tone = lerp(float3(.046,.069,.112),float3(.124,.119,.124),style);
float3 panel = lerp(float3(.018,.033,.054),tone,metal) * (.56+.35*drips.r+.28*drips.g);
panel *= .66 + h.x*.33;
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
float wet = saturate(.861*speck.r+.719*speck.g+.161*grain.b-.061);
pigment = lerp(pigment*body,pigment,step(.5,VAlpha))*(.721+.216*speck.b+.092*grain.g);
Spec = .054.xxx+pigment*.084+.015*fleck;
Glow = pigment*.0192;
Micro = lerp(.232,.104,wet)+.026*grain.b;
Bump = normalize(float3((grain.rg-.5)*.052+(speck.gb-.5)*.019,1.));
return pigment*(.927-.214*wet);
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
float wet = smoothstep(.256,.662,dye.b*.4+dye.g*.806);
float leather = smoothstep(.81,.944,VAlpha);
float exposed = 1.-smoothstep(.542,.646,VAlpha);
Spec = (.032+.004*wet+.019*leather).xxx;
Micro = lerp(.57,.334,exposed*wet)-.199*leather+.048*dye.g;
Glow = pigment*float3(.016,.026,.042);
Bump = normalize(float3((weave.rg-.5)*.118+(dye.gb-.5)*.081,1.));
return pigment*(.927-.165*wet*exposed+.113*weave.g);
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
float wet = smoothstep(.19,.56,bead.b*.733+streak.g*.554);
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
