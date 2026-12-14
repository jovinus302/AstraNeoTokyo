"""Additive Substrate shaders for six Niagara populations. Coordinates in centimetres."""


def register(surface):
    # Pitched bright streaks in a sparse volume around the eye. The screen footprint limits
    # highlights near the lens, and the lifetime envelope suppresses births at volume edges.
    surface("Drops","",52)("""
float dist = length(InWorld-EyePos)*.01;
float age = smoothstep(.0,.156,LifeT)*(1.-smoothstep(.82,.997,LifeT));
float fade = smoothstep(.41,1.677,dist)*(1.-smoothstep(6.29,12.339,dist));
float thin = abs(UV.x-.5)*2.;
float core = exp2(-5.72*thin*thin);
float t = saturate(UV.y);
float streak = smoothstep(0.,.234,t)*(1.-smoothstep(.38,1.,t))*(.77+.479*(1.-t));
float lamp = .644+.36*sin(InWorld.y*.034+InWorld.x*.008);
float3 cast = lerp(float3(.62,.761,1.),float3(1.,.566,.429),smoothstep(.29,.88,sin(InWorld.x*.0068+InWorld.y*.0058)));
float height = smoothstep(-3.,17.,InWorld.z);
float drop = streak*core*age*fade*height;
Glint = PartRGB.rgb*cast*drop*(.432+1.349*lamp);
return saturate(1.-.473*drop).xxx;
""")

    # Screen-space derivatives suppress the fine lines before they become subpixel noise.
    surface("Sheet","T_Sky_Data",6)("""
float dist = length(InWorld-EyePos)*.01;
float rise = smoothstep(3.78,8.86,dist)*(1.-smoothstep(18.04,32.07,dist));
float age = smoothstep(.006,.24,LifeT)*(1.-smoothstep(.648,.991,LifeT));
float2 k = (UV-.5)*2.;
float edge = 1.-smoothstep(.28,.969,dot(k,k));
float2 q = UV*float2(62.,6.);
q.x += k.y*(.716+.061*sin(InWorld.x*.00461));
q.y += .687*frac(floor(q.x)*.73917);
float2 cell = floor(q);
float3 v = frac(cell.xyx*float3(.113,.137,.175));
v += dot(v,v.zyx+21.34);
float2 h = frac((v.xx+v.yz)*v.zy);
float2 a = frac(q);
float sw = .073+.081*h.y+min(.259,fwidth(q.x)*.34);
float streak = 1.-smoothstep(.009,sw,abs(a.x-h.x*.58-.243));
streak *= 1.-smoothstep(.063,.445,abs(a.y-.5));
float cloth = Texture2DSample(Art0,Art0Sampler,UV*float2(.54,.477)+float2(.07,LifeT*.14)).g;
float veil = .056*cloth+streak*(.163+h.y*.654)*(1.-smoothstep(.36,1.21,fwidth(q.x)));
return PartRGB.rgb*(age*edge*rise*veil)*smoothstep(1.,87.,InWorld.z);
""")

    surface("Mist","T_Sky_Data",6)("""
float dist = length(InWorld-EyePos)*.01;
float fade = smoothstep(14.31,26.66,dist)*(1.-smoothstep(52.81,87.33,dist));
float age = smoothstep(.0,.39,LifeT)*(1.-smoothstep(.617,.991,LifeT));
float2 q = (UV-.5)*2.;
float edge = 1.-smoothstep(.029,.989,dot(q,q));
float f = Texture2DSample(Art0,Art0Sampler,UV*.71+float2(0,LifeT*.277)).r;
float curtains = Texture2DSample(Art0,Art0Sampler,UV*.6+float2(.11,LifeT*.143)).g;
float density = smoothstep(.151,.817,.916*f+.467*curtains);
return PartRGB.rgb*(fade*age*edge*density);
""")

    # Short crown and beads separating on impact. The wet-slab normal has its own ripples.
    surface("Impact","",6)("""
float d = length(InWorld-EyePos)*.01;
float fade = (1.-smoothstep(6.,12.36,d))*smoothstep(.453,1.2,d);
float t = saturate(LifeT);
float2 p = (UV-.5)*2.;
float r = .09+.728*sqrt(t);
float2 q = p-float2(0,.579-.423*sin(3.142*t));
float crown = abs(length(q*float2(1.,2.51))-r);
float lip = (1.-smoothstep(.032,.181,crown))*saturate(1.-t*1.74);
float air = saturate(sin(t*3.14159));
float2 dot1 = p-float2(-.645*t,-.769*air+.124);
float2 dot2 = p-float2(.751*t,-.512*air+.119);
float2 dot3 = p-float2(-.26*t,-.436*air+.31);
float m = min(dot(dot1,dot1),min(dot(dot2,dot2),dot(dot3,dot3)));
float spray = (1.-smoothstep(.001,.015,m))*air;
float glint = (.143+.119*air)*exp2(-8.*dot(q,q));
return PartRGB.rgb*fade*(.63*lip+spray+glint);
""")

    surface("Runoff","",6)("""
float2 p = (UV-.5)*2.;
float d = length(EyePos-InWorld)*.01;
float core = exp2(-6.9*p.x*p.x)*(1.-smoothstep(.32,.98,abs(p.y)));
float2 g = p-float2(0.,-.63);
float head = exp2(-3.58*g.x*g.x-21.2*g.y*g.y);
float fade = smoothstep(.11,.68,d)*(1.-smoothstep(12.,26.,d))*smoothstep(.0,.09,LifeT);
return PartRGB.rgb*((.373*core+head)*fade);
""")

    surface("Vapour","T_Sky_Data",6)("""
float d = length(EyePos-InWorld)*.01;
float t = saturate(LifeT);
float2 j = UV-float2(.5,.587-.19*t);
float size = .138+.362*sqrt(t);
float2 q = j/size;
float2 uv = UV*.598+float2(.033*ClockT,.351*t);
float2 curl = Texture2DSample(Art0,Art0Sampler,uv*.515).rb-.5;
float n = Texture2DSample(Art0,Art0Sampler,uv+curl*.373).r;
float m = Texture2DSample(Art0,Art0Sampler,uv*1.847+curl*.12+ClockT*.054).b;
float w = saturate(n*.811+m*.592-.188);
float plume = 1.-smoothstep(.018,.961,dot(q+curl*.56,q+curl*.56));
float age = smoothstep(.0,.246,t)*(1.-smoothstep(.318,.996,t));
float dist = smoothstep(.13,.61,d)*(1.-smoothstep(15.,32.,d));
return PartRGB.rgb*(plume*age*dist*w*w*1.423);
""")
