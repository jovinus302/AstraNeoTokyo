"""HLSL bodies built into actual Substrate graphs by UAstraArt.
Modes use bits for two-sided, additive, Niagara and sky. Length units here are metres.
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
