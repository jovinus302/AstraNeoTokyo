#include "CityMotion.h"
#include "DistrictCircuit.h"
#include "RainLife.h"
#include "RainDistrict.h"

namespace Promenade
{
    using MarketRoutes::FRound;
    constexpr double CurbZ = .13;
    constexpr double LaneY = 5.649;

    struct FGuest
    {
        int32 Model = 0;
        float Dye = 0.f;
        double Scale = 1.;
        double Girth = 1.;
        double Stride = 1.;
        double Start = 0.;
        double Offset = 0.;
    };

    struct FCommuter
    {
        FGuest Guest;
        int32 Loop,Next;
        double Along,Speed,Distance,Pace;
    };

    struct FStop
    {
        FGuest Guest;
        FVector Origin;
        double Yaw;
        double CrossDelay;
        int32 LastCycle = INDEX_NONE;
        double Start = -1.;
        bool bReverse = false;
    };

    static double Height(const FVector& P,bool Smooth)
    {
        const double Dx=32.-FMath::Abs(P.X-FMath::GridSnap(P.X,80.));
        const double Dy=FMath::Abs(P.Y-FMath::GridSnap(P.Y,64.))-4.;
        const double D=FMath::Min(Dx,Dy);
        if (Smooth) return CurbZ*FMath::SmoothStep(-.337,.337,D);
        return D>=0. ? CurbZ : 0.;
    }

    static void Leg(FCityMotion& City,const FGuest& Person,const FTransform& Ground,
        const FVector& Socket,double Phase,double Side,double Walk)
    {
        // A planted foot moves backwards in local space at exactly root velocity. The
        // swing returns on a cubic, with matching velocity at both ends of contact.
        const double P = FMath::Frac(Phase);
        const double A = FMath::Clamp((P-.55)/.45,0.,1.);
        const double Roll = FMath::Sin(A*UE_DOUBLE_PI);
        const double Step = Person.Stride*(.275-P+A*A*(3.-2.*A));
        const double Touch = Walk*(1.-FMath::SmoothStep(0.,.125,P));
        const double Lift = Walk*FMath::SmoothStep(.386,.568,P)*(1.-FMath::SmoothStep(.571,.927,P));
        const double Toe = FMath::SmoothStep(.854,1.,P)*Walk;
        const double Pitch = (Touch+Toe)*10.-Lift*19.;
        const double Boot = .102+.014*(Touch+Toe)+.053*Lift+.087*Roll*Walk;
        FVector Ankle(FMath::Lerp(.043*Side,Step,Walk),Side*(.1-.032*Walk),Boot);
        const double Floor = Height(Ground.TransformPosition(Ankle),false);
        Ankle.Z+=(Floor-Ground.GetTranslation().Z)/Person.Scale;
        // Equal-length upper and lower bones solve the projected ankle distance at the knee.
        // Scale at the curb only if the height discontinuity would exceed full extension.
        const FVector LegDir = Ankle-Socket;
        const double Reach = LegDir.Size();
        const FVector Lower = LegDir/Reach;
        const double Bend = FMath::Sqrt(FMath::Max(.00019,FMath::Square(.419)-FMath::Square(Reach*.5)));
        const FVector Forward = (FVector::ForwardVector-Lower*Lower.X).GetSafeNormal();
        const FVector Knee = Socket+LegDir*.5+Forward*Bend;
        auto Bone = [&](FName Name, const FVector& Root, const FVector& End)
        {
            const FVector Dir=End-Root;
            const auto Q=FQuat::FindBetweenNormals(FVector::DownVector,Dir.GetSafeNormal());
            const FTransform Local(Q,Root,FVector(1.,1.,Dir.Length()/.429));
            City.Place(Name,Local*Ground,Person.Dye);
        };
        Bone(TEXT("Trouser"),Socket,Knee);
        Bone(TEXT("Calf"),Knee,Ankle);
        const FTransform Shoe(FRotator(Pitch,Side*(11.3-6.7*Walk),0.),Ankle);
        City.Place(TEXT("Shoe"),Shoe*Ground,Person.Dye);
        const double W=FMath::Max(.013,1.-5.2*(Boot-.102));
        const FVector Contact(Ankle.X,Ankle.Y,(Floor-Ground.GetTranslation().Z)/Person.Scale);
        City.Place(TEXT("Shoeprint"),FTransform(FQuat::Identity,Contact,FVector(W,W,1.))*Ground,Person.Dye);
    }

    static void Draw(FCityMotion& City,const FGuest& Person,FVector Base,double Yaw,double Distance,double Walk)
    {
        static const FName Clothes[]={TEXT("Ped0"),TEXT("Ped1"),TEXT("Ped2"),TEXT("Ped3"),TEXT("Ped4")};
        static const FName Faces[]={TEXT("PedHead0"),TEXT("PedHead1"),TEXT("PedHead2"),TEXT("PedHead3"),TEXT("PedHead4")};
        const double Phase=FMath::Frac(Distance/(Person.Scale*Person.Stride)+Person.Start);
        const double Radians=Phase*UE_DOUBLE_TWO_PI;
        const double Idle=FMath::Sin(City.T*1.65+Person.Offset*5.342);
        const double Twist=FMath::Cos(Radians)*Walk;
        const double Sway=FMath::Sin(Radians)*Walk;
        if (Base.Z<1.) Base.Z=Height(Base,true);
        // A uniform skeleton scale preserves joint alignment. Girth varies with outerwear.
        const FTransform Ground(FRotator(0,Yaw,0),Base,FVector(Person.Scale));
        const double HipZ=.887-.022*Walk*FMath::Cos(Radians*2.)+.003*Idle;
        const FVector Pivot(0.,.022*Sway,HipZ);
        const FRotator Upper(-1.27-2.13*Walk+.321*Idle,4.69*Twist+Idle*1.72,1.69*Sway+.43*Idle);
        const FTransform Coat(Upper,Pivot,FVector(Person.Girth,Person.Girth,1.));
        // Keep the neck in the collar while the head briefly leads the gait,
        // glances down and turns toward either side of the street.
        const double Focus=Person.Offset+City.T*(.577+.121*FMath::Cos(Person.Offset));
        const double Interest=FMath::SmoothStep(.427,.913,FMath::Sin(Focus));
        const double Look=22.1*Interest*FMath::Sin(Focus*.489+Person.Offset*2.843);
        const FRotator Gaze(-4.3+.762*Idle-5.7*FMath::Sin(Focus*1.39)-1.1*Twist,
            Look+3.1*Idle-3.81*Twist,-1.16*Sway+1.431*FMath::Cos(Focus));
        const FTransform Head(Gaze,FVector(.078,.0,.646),FVector(.97,.976,1.));
        City.Place(Faces[Person.Model],Head*Coat*Ground,Person.Dye);
        City.Place(Clothes[Person.Model],Coat*Ground,Person.Dye);
        if (Person.Model==1 || Person.Model==4)
            City.Place(Person.Model==1 ? TEXT("PVC1") : TEXT("PVC4"),Coat*Ground,Person.Dye);
        const FVector Shoulder=Coat.TransformPosition(FVector(.039,.19,.527));
        const FTransform Arm(FRotator(-18.2*Twist-3.4+1.17*Idle,Upper.Yaw,-3.463),
            Shoulder,FVector(Person.Girth,Person.Girth,1.));
        City.Place(TEXT("Sleeve"),Arm*Ground,Person.Dye);
        for (double Side : {-1.,1.})
        {
            const FVector Hip=Pivot+FVector(.019*Twist*Side,Side*.094*Person.Girth,.008*Sway*Side);
            Leg(City,Person,Ground,Hip,Phase+(Side>0.?0.:.5),Side,Walk);
        }
    }
}

struct FRainCrowd
{
    TArray<Promenade::FCommuter> Walkers;
    TArray<Promenade::FStop> Waiting;
    TArray<MarketRoutes::FRound> Routes;
    double Previous = 0.;
    double NextSample = 0.;
    bool Trace = false;

    void Populate(FCityMotion& City)
    {
        using namespace Promenade;
        FRandomStream R(City.Owner.District->CitySeed+13383);
        const int32 Rings=City.Owner.District->DistrictRings;
        Trace=FParse::Param(FCommandLine::Get(),TEXT("CrowdTrace"));
        auto Person = [&](int32 Type=-1,int32 Raincoat=-1,int32 Canopy=-1)
        {
            FGuest G;
            G.Model=Type>=0 ? Type : R.RandRange(0,4);
            G.Scale=R.FRandRange(.957f,1.051f)-(G.Model==1 || G.Model==2 ? .047f : .003f);
            G.Girth=R.FRandRange(.926f,1.096f);
            G.Stride=R.FRandRange(1.097f,1.208f);
            G.Offset=R.FRandRange(0.f,65.f);
            G.Start=R.FRandRange(.018f,.984f);
            const int32 Cloth = Raincoat>=0 ? Raincoat : R.RandRange(0,R.FRand()<.533f ? 4 : 8);
            const int32 Umbrella = Canopy>=0 ? Canopy : R.RandRange(0,R.FRand()<.57f ? 2 : 8);
            G.Dye=Cloth+9*Umbrella+R.FRandRange(.07f,.982f);
            return G;
        };
        for (int32 I=-Rings;I<=Rings;++I)
        for (int32 J=-Rings-1;J<=Rings;++J)
        {
            const bool Hero=I==0 && (J==-1 || J==0);
            const double X=I*80.,Y=J*64.;
            const int32 Loop=Routes.Emplace(X-40.,X+40.,Y,6.063,LaneY,3.189);
            const auto& Path=Routes[Loop];
            int32 First=Walkers.Num();
            auto Add = [&](FGuest G,double S,double Speed)
            {
                const int32 Next=Walkers.Num()+1;
                Walkers.Add(FCommuter{G,Loop,Next,S,Speed,0.,Speed});
            };
            for (int32 A=0;A<2;++A)
            {
                const double S=Path.Half*A;
                if (Hero && J==-1 && A==0)
                {
                    Add(Person(4,6,4),7.526,1.206);
                    Add(Person(2,7,3),15.078,1.213);
                    Add(Person(0,0,0),22.42,1.263);
                    Add(Person(3,8,2),24.817,1.332);
                    Add(Person(1,3,6),34.636,1.018);
                    Add(Person(0,5,1),46.921,1.277);
                    Add(Person(2,1,5),57.821,1.185);
                }
                else if (Hero && J==0 && A==1)
                {
                    Add(Person(4,7,2),S+6.327,1.17);
                    Add(Person(3,6,0),S+13.221,1.34);
                    Add(Person(0,0,7),S+27.848,1.246);
                    Add(Person(1,3,4),S+29.862,1.279);
                    Add(Person(2,1,1),S+41.88,1.074);
                    Add(Person(0,2,8),S+53.663,1.243);
                }
                else
                {
                    const int32 Count=R.RandRange(2,4);
                    for (int32 K=0;K<Count;++K)
                        Add(Person(),S+Path.Run*(K+R.FRandRange(.17f,.747f))/Count,R.FRandRange(.939f,1.39f));
                }
                const int32 SideCount=Hero ? 3 : R.RandRange(1,3);
                for (int32 K=0;K<SideCount;++K)
                    Add(Person(),S+Path.Run+Path.Quadrant+Path.Vertical*(K+R.FRandRange(.16f,.89f))/SideCount,R.FRandRange(.961f,1.463f));
            }
            Walkers.Last().Next=First;
            if (Hero || R.FRand()<.695f)
            {
                const double Sign=J<0 ? 1. : -1.;
                Waiting.Add(FStop{Person(),FVector(X+.569,Y+32.+Sign*22.131,CurbZ),-Sign*128.,0.});
            }
            if ((I==0 && J==0) || (J>=-Rings && R.FRand()<.563f))
            {
                const double Sign=((I+J)%2==0) ? 1. : -1.;
                Waiting.Add(FStop{Person(),FVector(X+Sign*29.111,Y,0.),Sign*90.,R.FRandRange(.21f,.977f)});
                if (Hero)
                    Waiting.Add(FStop{Person(3,2,0),FVector(X-Sign*30.327,Y,0.),-Sign*90.,1.092});
            }
        }
        UE_LOG(LogTemp,Display,TEXT("ASTRA_PAVEMENT routes=%d commuters=%d stopping=%d"),Routes.Num(),Walkers.Num(),Waiting.Num());
    }

    void Walk(FCityMotion& City)
    {
        using namespace Promenade;
        const double Dt=FMath::Clamp(City.T-Previous,0.,.181);
        Previous=City.T;
        const bool Report=Trace && City.T>=NextSample;
        if (Report) NextSample+=1.;
        double Nearest=500.;
        for (auto& W : Walkers)
        {
            const auto& Path=Routes[W.Loop];
            const double Dist=Walkers[W.Next].Along-W.Along;
            const double Gap=Dist>=0. ? Dist : Dist+Path.Length;
            Nearest=FMath::Min(Nearest,Gap);
            double Want=FMath::Min(W.Pace+.061*FMath::Sin(.681*City.T+W.Guest.Offset),FMath::Max(0.,1.749*(Gap-1.527)));
            auto Here=Path.At(W.Along);
            const FVector ToEye=City.Camera-Here.Pos;
            if (City.Camera.Z<2.61 && ToEye.SizeSquared2D()<6.25 &&
                FVector::DotProduct(ToEye,FRotator(0,Here.Yaw,0).Vector())>.0)
                Want*=FMath::SmoothStep(1.01,1.87,ToEye.Size2D());
            W.Speed=FMath::FInterpTo(W.Speed,Want,Dt,6.17);
            W.Along=FMath::Fmod(W.Along+W.Speed*Dt,Path.Length);
            W.Distance+=W.Speed*Dt;
            Here=Path.At(W.Along);
            const double Side=.064*FMath::Sin(W.Guest.Offset+W.Distance*.331);
            Here.Pos+=Side*FRotator(0,Here.Yaw+90.,0).Vector();
            if (Report && FMath::Abs(Here.Pos.Y)<6. && FMath::Abs(Here.Pos.X)<26.)
                UE_LOG(LogTemp,Display,TEXT("ASTRA_WALKER t=%.2f model=%d xy=%.3f,%.3f yaw=%.1f height=%.2f"),
                    City.T,W.Guest.Model,Here.Pos.X,Here.Pos.Y,Here.Yaw,W.Guest.Scale*1.767);
            Draw(City,W.Guest,Here.Pos,Here.Yaw,W.Distance,FMath::SmoothStep(.057,.817,W.Speed));
        }
        if (Report) UE_LOG(LogTemp,Display,TEXT("ASTRA_PEDESTRIANS t=%.2f spacing=%.3f"),City.T,Nearest);
        City.Crossings.Reset();
        for (auto& W : Waiting)
        {
            FVector Origin=W.Origin;
            double Yaw=W.Yaw;
            double Walk=0., Travel=0.;
            if (W.CrossDelay>0.)
            {
                // A stopped car can occupy the far lane even during red. Reserve at amber
                // and skip a cycle when there is no longer time to cross safely.
                const double Clock=City.T+4.96;
                const int32 Cycle=FMath::FloorToInt(Clock/25.);
                const double Phase=FMath::Fmod(Clock,25.);
                if (Phase>=14.325 || W.Start>=0.) City.Crossings.Add(W.Origin);
                if (Phase>=16.375+W.CrossDelay && Phase<18.3 && Cycle!=W.LastCycle && City.RoadClear(W.Origin))
                {
                    W.Start=City.T;
                    W.LastCycle=Cycle;
                }
                if (W.Start>=0. && City.T-W.Start>=6.38)
                {
                    W.Start=-1.;
                    W.bReverse=!W.bReverse;
                }
                const double Sign=W.bReverse ? -1. : 1.;
                const double T=W.Start<0. ? 0. : FMath::Clamp((City.T-W.Start)/6.38,0.,1.);
                if (Report && W.Start>=0.)
                    UE_LOG(LogTemp,Display,TEXT("ASTRA_CROSS t=%.2f x=%.2f y=%.2f clear=%d"),City.T,W.Origin.X,W.Origin.Y,City.RoadClear(W.Origin)?1:0);
                Travel=9.187*T;
                Walk=FMath::SmoothStep(0.,.085,T)*(1.-FMath::SmoothStep(.925,1.,T));
                Origin.Y+=Sign*FMath::Sign(W.Yaw)*(Travel-4.5935);
                // Turn to face the next signal as the person reaches the opposite kerb.
                Yaw+=(Sign<0. ? 180. : 0.)+180.*FMath::SmoothStep(.919,1.,T);
            }
            else
            {
                Yaw+=11.76*FMath::Sin(City.T*.558+W.Guest.Offset);
            }
            Draw(City,W.Guest,Origin,Yaw,Travel,Walk);
        }
    }
};

void FCityMotion::Foot()
{
    if (bInit)
    {
        Crowd=MakeShared<FRainCrowd>();
        Crowd->Populate(*this);
    }
    Crowd->Walk(*this);
}
