"""Additive Substrate shaders for six Niagara populations. Coordinates in centimetres."""


# Unrolled so even overlapping profiles cost only a few comparisons each.
# World coordinates are in cm. The hem, downspouts and train deck remain wet.
COVER = """
float exposure = 1.;
if (InWorld.z < 803. && Cover00.x < 1.e6) {
    float deck = 1.-smoothstep(202.,239.,abs(InWorld.x-4000.));
    exposure = 1.-deck*(1.-smoothstep(734.,802.,InWorld.z));
    if (InWorld.z < 287.) {
        float4 hoods[] = {""" + ",".join(f"Cover{i:02}" for i in range(16)) + """};
        float openEdge = 10000.;
        [unroll] for (int i=0; i<16; i++) {
            float2 edge = max(hoods[i].xy-InWorld.xy, InWorld.xy-hoods[i].zw);
            openEdge = min(openEdge,max(edge.x,edge.y));
        }
        exposure *= max(smoothstep(254.,287.,InWorld.z),smoothstep(-8.,5.,openEdge));
    }
}
"""


def register(surface):
    # Pitched bright streaks in a sparse volume around the eye. The screen footprint limits
    # highlights near the lens, and the lifetime envelope suppresses births at volume edges.
    surface("Drops","",52)(COVER + """
float dist = length(InWorld-EyePos)*.01;
float age = smoothstep(.0,.156,LifeT)*(1.-smoothstep(.82,.997,LifeT));
float fade = smoothstep(.41,1.677,dist)*(1.-smoothstep(6.29,12.339,dist));
float thin = abs(UV.x-.5)*2.;
float mass = .653+BeadSeed*.533;
float core = exp2(-5.36*thin*thin/mass);
float t = saturate(UV.y);
float streak = smoothstep(0.,.191,t)*(1.-smoothstep(.294,1.,t))*(.731+.522*(1.-t));
float bead = exp2(-42.*(t-.216)*(t-.216))*BeadSeed*BeadSeed;
streak = mass*streak+.316*bead;
float lamp = .644+.36*sin(InWorld.y*.034+InWorld.x*.008);
float3 cast = lerp(float3(.62,.761,1.),float3(1.,.566,.429),smoothstep(.29,.88,sin(InWorld.x*.0068+InWorld.y*.0058)));
float height = smoothstep(-3.,17.,InWorld.z);
float drop = streak*core*age*fade*height*exposure;
Glint = PartRGB.rgb*cast*drop*(.459+1.607*lamp);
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
float veil = .047*cloth+streak*(.218+h.y*.819)*(1.-smoothstep(.36,1.21,fwidth(q.x)));
return PartRGB.rgb*(age*edge*rise*veil)*smoothstep(19.,209.,InWorld.z);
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
    surface("Impact","",6)(COVER + """
float d = length(InWorld-EyePos)*.01;
float fade = (1.-smoothstep(6.,12.36,d))*smoothstep(.453,1.2,d);
float t = saturate(LifeT);
float2 p = (UV-.5)*2.;
float4 variation=frac(float4(33.724,49.188,9.73,22.363)*BeadSeed+float4(.17,.94,.81,.74));
float air=saturate(4.*t*(1.-t));
float facing=abs(normalize(EyePos-InWorld).z);
// A short uneven rim rises first, flattening into the plane of the water.
float2 q=p-float2(0.,.637-.346*air);
float2 projected=q*float2(1.,lerp(5.67,1.43,facing));
float phase=variation.y*5.741;
float r=.094+(.429+.326*variation.x)*sqrt(t);
float ripple=sin(14.1*q.x+phase)*sin(7.13*q.x-8.2*t+phase);
float crown=abs(length(projected)-r-.089*air*ripple);
float lip=(1.-smoothstep(.019,.168,crown))*saturate(1.-t*1.87);
float basin=exp2(-13.4*dot(projected,projected));
float wake=exp2(-7.*q.x*q.x-16.*q.y*q.y);
// Individual ballistic beads have distinct directions, heights and lifetimes.
float spray=0.;
[unroll] for(int j=0;j<5;++j)
{
    float seed=variation.w+j*.3847;
    float2 tilt=frac(float2(4.175,7.364)*seed);
    float flight=saturate((t-.097*tilt.x)*(.91+.6*tilt.y));
    float side=frac(6.854*seed)*1.822-.911;
    float2 v=p-float2(side*flight,.509-(.431+tilt.x*.923)*(4.*flight*(1.-flight)));
    v.x*=1.224;
    float radius=.037+.062*tilt.y;
    float fleck=1.-smoothstep(.013,radius,length(v));
    spray+=fleck*4.*flight*(1.-flight)*(.626+.418*tilt.x);
}
float skim=.397*lip*(.65+.413*ripple)+basin*.148+wake*(.067+.087*air);
float fadeIn=smoothstep(0.,.061,t)*(1.-smoothstep(.72,1.,t));
float3 colour=lerp(float3(.716,.86,1.),float3(1.293,1.012,.693),variation.z);
return PartRGB.rgb*colour*exposure*fade*fadeIn*(skim+spray)*(.685+.733*variation.y);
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
