#include "CityMotion.h"
#include "DistrictCircuit.h"
#include "RainLife.h"
#include "RainPlayer.h"
#include "RainDistrict.h"
#include "Components/BoxComponent.h"
#include "Components/SpotLightComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

namespace MotorPool
{
    using MarketRoutes::FRound;

    static bool Occupies(const FVector& Centre,const FVector& Crossing)
    {
        return FMath::Abs(Centre.X-Crossing.X)<3.578 && FMath::Abs(Centre.Y-Crossing.Y)<5.846;
    }

    struct FDriver
    {
        int32 Loop = 0, Next = 0, Model = 0;
        double Along = 0., Speed = 0., Limit = 0., Wheel = 0., Steering = 0.;
        float Style = 0.f;
        UBoxComponent* Hull = nullptr;
        USpotLightComponent* Lamp[2] = {};
        UPointLightComponent* Tail[2] = {};
        double Nose() const { return Model==2 ? 2.46 : 2.36; }
    };
}

struct FRainRoads
{
    TArray<MotorPool::FRound> Loops;
    TArray<MotorPool::FDriver> Drivers;
    double NextSample = 0.;
    bool Trace = false;
    bool Optics = true;

    void Build(FCityMotion& City)
    {
        using namespace MotorPool;
        ARainLife& Actor=City.Owner;
        const int32 R = Actor.District->DistrictRings;
        Trace = FParse::Param(FCommandLine::Get(),TEXT("RoadTrace"));
        Optics = !FParse::Param(FCommandLine::Get(),TEXT("StockLamps"));
        FRandomStream Dice(Actor.District->CitySeed+71347);
        auto Circuit = [&](double A,double B,int32 Y)
        {
            const int32 Loop=Loops.Emplace(A,B,Y*64.);
            const FRound& Path=Loops[Loop];
            const int32 Start=Drivers.Num();
            auto Vehicle = [&](double S,int32 Model=-1,double Speed=0.)
            {
                auto& Car = Drivers.AddDefaulted_GetRef();
                Car.Loop=Loop;
                Car.Next=Drivers.Num();
                Car.Along=S;
                Car.Model = Model>=0 ? Model : (Dice.FRand()<.247f ? 2 : Dice.RandRange(0,1));
                Car.Limit = Speed>0. ? Speed : Dice.FRandRange(5.8f,8.277f);
                Car.Speed = Path.At(S).Turn ? 3.337 : Car.Limit;
                Car.Wheel = Dice.FRand()*360.;
                Car.Style = Dice.RandRange(0,31) + (Car.Model==2 ? Dice.FRandRange(.242f,.455f) : Dice.FRandRange(.005f,.993f));
                Car.Hull = NewObject<UBoxComponent>(&Actor);
                auto& Hull = *Car.Hull;
                Hull.SetMobility(EComponentMobility::Movable);
                Hull.SetupAttachment(Actor.GetRootComponent());
                Hull.SetCanEverAffectNavigation(false);
                Hull.SetGenerateOverlapEvents(false);
                Hull.SetCollisionEnabled(ECollisionEnabled::QueryOnly);
                Hull.SetCollisionObjectType(ECC_WorldDynamic);
                Hull.SetCollisionResponseToAllChannels(ECR_Ignore);
                Hull.SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
                Hull.SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
                Hull.CanCharacterStepUpOn=ECB_No;
                const double Tall = Car.Model==2 ? 109. : 71.;
                Hull.SetBoxExtent(FVector(Car.Nose()*96.,89.,Tall));
                const auto Begin = Path.At(S);
                Hull.SetRelativeLocationAndRotation(Begin.Pos*100.+FVector(0.,0.,Tall),FRotator(0,Begin.Yaw,0));
                Actor.AddInstanceComponent(&Hull);
                Hull.RegisterComponent();
                for (int32 K=0;K<2;++K)
                {
                    Car.Lamp[K] = CastChecked<USpotLightComponent>(City.Lamp(FLinearColor(.793f,.898f,1.f),
                        Optics?14.78f:12.64f,.087f,.098f,Optics?.485f:.442f,true));
                    Car.Lamp[K]->SetInnerConeAngle(13.f);
                    Car.Lamp[K]->SetOuterConeAngle(35.f);
                    Car.Tail[K] = City.Lamp(FLinearColor(1.f,.026f,.012f),3.91f,.097f,.113f,.319f,Optics);
                    if (Optics)
                    {
                        // The reflectors direct the stop lights out into the rain, away from the boot lid.
                        auto* Lens=CastChecked<USpotLightComponent>(Car.Tail[K]);
                        Lens->SetInnerConeAngle(37.f);
                        Lens->SetOuterConeAngle(82.f);
                    }
                }
            };
            for (int32 Side=0;Side<2;++Side)
            {
                const double Begin = Path.Half*Side;
                auto OnMain = [&](double X,int32 Model,double Speed)
                {
                    const double S = Side ? Path.East-X-Path.Radius : X-Path.West-Path.Radius;
                    if (S>=0. && S<Path.Run) Vehicle(Begin+S,Model,Speed);
                };
                if (Y==-1 && Side==0 && A<0. && B>0.)
                {
                    OnMain(-179.,2,7.4);
                    OnMain(-125.,1,7.89);
                    OnMain(-82.641,0,6.42);
                    OnMain(-5.21,1,7.679);
                    OnMain(21.3,2,6.918);
                }
                else if (Y==0 && Side==1 && A<0. && B>0.)
                {
                    OnMain(95.,2,7.383);
                    OnMain(49.72,0,7.84);
                    OnMain(7.58,1,6.379);
                }
                else
                {
                    // Keep enough headway to avoid a row of vehicles with identical spacing.
                    const int32 Total = FMath::Max(1,FMath::RoundToInt(Path.Run / Dice.FRandRange(48.f,69.f)));
                    for (int32 I=0;I<Total;++I) Vehicle(Begin+Path.Run*(I+Dice.FRandRange(.224f,.767f))/Total);
                }
                if (Dice.FRand()<.68f || (Path.East<39. && Path.East>30.))
                    Vehicle(Begin+Path.Run+Path.Quadrant+Dice.FRandRange(12.f,38.f));
            }
            Drivers.Last().Next=Start;
        };
        for (int32 J=-R;J<R;++J)
        {
            double Left = -80.*R-40.;
            for (int32 K=-R;K<R;++K)
            {
                const bool Cut = (J==-1) ? K==0 : ((K+J+13)%2==0);
                if (!Cut) continue;
                const double Mid = K*80.+40.;
                Circuit(Left,Mid,J);
                Left=Mid;
            }
            Circuit(Left,R*80.+40.,J);
        }
        UE_LOG(LogTemp,Display,TEXT("ASTRA_ROAD loops=%d vehicles=%d"),Loops.Num(),Drivers.Num());
    }

    void Run(FCityMotion& City,float Dt)
    {
        using namespace MotorPool;
        const bool Check = Trace && City.T>=NextSample;
        if (Check) NextSample+=1.;
        const FVector Eye=City.Camera;
        // Same offset and 25 s programme as the lenses on the physical signals.
        const double Phase=FMath::Fmod(City.T+8.*.62,25.);
        int32 Waiting=0, Yield=0;
        double Nearest=1.e8;
        for (auto& Car : Drivers)
        {
            const auto& Path = Loops[Car.Loop];
            const auto& Front = Drivers[Car.Next];
            const auto Current = Path.At(Car.Along);
            double Delta = Front.Along-Car.Along;
            if (Delta<0.) Delta+=Path.Length;
            const double Space = Delta-Car.Nose()-Front.Nose();
            Nearest=FMath::Min(Nearest,Space);
            double Gap = Space-2.087;
            if (!Current.Turn && (Current.Yaw==0. || Current.Yaw==180.))
            {
                const double Forward = Current.Yaw==0. ? Current.Pos.X : -Current.Pos.X;
                const double Line = FMath::Fmod(27.42-Forward+1600.,80.)-Car.Nose()-.712;
                const bool Red = Phase>=16.375;
                const bool Amber = Phase>=14.325 && Line>Car.Speed*.952;
                if (Line>-.016 && Line<25. && (Amber || Red))
                {
                    Gap=FMath::Min(Gap,Line);
                    if (Line<.11) ++Waiting;
                }
            }
            // Reserve both directions during a walk request. A vehicle that was already
            // inside at amber can clear the markings before a pedestrian steps off the kerb.
            for (const FVector& Gate : City.Crossings)
            {
                if (FVector::DistSquared2D(Current.Pos,Gate)>FMath::Square(25.) || Occupies(Current.Pos,Gate)) continue;
                for (double D=.201;D<17. && D<Gap+1.;D+=.309)
                {
                    if (!Occupies(Path.At(Car.Along+D).Pos,Gate)) continue;
                    Gap=FMath::Min(Gap,FMath::Max(0.,D-.587));
                    break;
                }
            }
            // Braking for a walker is independent of the signals. Sample the turning arc as
            // well as the straight. This also keeps a low moving film camera clear of bonnets.
            if (Eye.Z<3. && FVector::DistSquared2D(Eye,Current.Pos)<FMath::Square(23.))
            {
                for (double D=.125;D<20. && D<Gap+6.;D+=.46)
                {
                    const FVector P=Path.At(Car.Along+D).Pos;
                    if (FVector::DistSquared2D(Eye,P)<FMath::Square(1.586))
                    {
                        Gap=FMath::Min(Gap,D-Car.Nose()-1.324);
                        if (Gap<.6) ++Yield;
                        break;
                    }
                }
            }
            double Target = Car.Limit;
            bool Indicate = Current.Turn;
            if (Current.Turn) Target=3.697;
            else for (int32 N=1;N<=11;N++)
            {
                if (!Path.At(Car.Along+N).Turn) continue;
                Indicate=true;
                Target=FMath::Min(Target,FMath::Sqrt(12.5+4.11*N));
                break;
            }
            Target=FMath::Min(Target,FMath::Sqrt(7.066*FMath::Max(0.,Gap)));
            const double Old=Car.Speed;
            Car.Speed=FMath::Clamp(Target,Car.Speed-4.37*Dt,Car.Speed+2.427*Dt);
            double Move=FMath::Clamp((Old+Car.Speed)*.5*Dt,0.,FMath::Max(0.,Gap));
            if (Move+.0001<Car.Speed*Dt*.63) Car.Speed=0.;
            Car.Along=FMath::Fmod(Car.Along+Move,Path.Length);
            const auto Pose=Path.At(Car.Along);
            const FName Model=Car.Model==0 ? TEXT("Motor0") : Car.Model==1 ? TEXT("Motor1") : TEXT("Motor2");
            const FRotator Rot(0,Pose.Yaw,0);
            const FTransform Body(Rot,Pose.Pos);
            const bool Braking = Car.Speed<.3 || (Old-Car.Speed)>.12*Dt;
            const double Clock = (City.T+.702*FMath::Frac(Car.Style))/.727;
            const bool Blink = Indicate && FMath::Frac(Clock)<.48;
            const int32 Code=Optics ? 1+int32(Braking)+2*int32(Blink) : 0;
            City.Place(Model,Body,Car.Style,Code);
            if (Car.Model!=2)
            {
                const bool Cab=Car.Model==0;
                City.Place(Cab ? TEXT("Windscreen0") : TEXT("Windscreen1"),Body,Car.Style);
                // The two parallel brush arms ride just above the curved glass.
                // Sync with the clear arc in M_AutoPane using the material clock.
                const double WorldTime=City.Owner.GetWorld()->GetTimeSeconds();
                const double Wipe=WorldTime*(3.724+.98*FMath::Frac(Car.Style))+Car.Style*16.27;
                const double Rake=.147+1.394*(.5-.5*FMath::Cos(Wipe));
                const FVector Slope=FVector(Cab?-.752:-.934,0.,Cab?.567:.449).GetSafeNormal();
                const FVector Normal(Slope.Z,0.,-Slope.X);
                const FVector Reach=Slope*FMath::Sin(Rake)-FVector::RightVector*FMath::Cos(Rake);
                const FQuat PoseOnGlass=FRotationMatrix::MakeFromXZ(Reach,Normal).ToQuat();
                for (double Y : {-.021,.637})
                {
                    const FVector Bearing=FVector(1.32,Y,.971)+Normal*.034;
                    City.Place(TEXT("Wiper"),FTransform(PoseOnGlass,Bearing)*Body,Car.Style);
                }
            }
            City.Place(TEXT("Footprint"),Body,Car.Style);
            const double Spray = FMath::SmoothStep(.51,6.8,Car.Speed)*(.143+.857*City.Owner.Rain);
            City.Place(TEXT("Spume"),Pose.Pos,Rot,Car.Style,FVector(1,1,FMath::Max(.001,Spray)));
            Car.Wheel=FMath::Fmod(Car.Wheel-FMath::RadiansToDegrees(Move/.317),360.);
            Car.Steering=FMath::FInterpTo(Car.Steering,Pose.Turn?-27.1:0.,double(Dt),8.);
            for (double Side : {-1.,1.})
                for (double End : {-1.,1.})
                {
                    const FTransform Wheel(FRotator(Car.Wheel,End>0.?Car.Steering:0.,0.),FVector(1.454*End,.81*Side,.317));
                    City.Place(TEXT("Radial"),Wheel*Body,Car.Style);
                }
            Car.Hull->SetWorldLocationAndRotation(Pose.Pos*100.+FVector(0,0,Car.Model==2?109.:71.),Rot,
                false,nullptr,ETeleportType::TeleportPhysics);
            const double Dist = FVector::Distance(Eye,Pose.Pos);
            const double Visibility=1.-FMath::SmoothStep(32.,67.,Dist);
            for (int32 K=0;K<2;++K)
            {
                const double S = K ? 1. : -1.;
                if (Visibility>0.)
                {
                    Car.Lamp[K]->SetWorldLocationAndRotation(Body.TransformPosition(FVector(Car.Nose()+.082,.678*S,.753))*100.,
                        FRotator(-9.82,Pose.Yaw+2.4*S,0.));
                    Car.Tail[K]->SetWorldLocationAndRotation(Body.TransformPosition(FVector(-Car.Nose()-.204,.692*S,.719))*100.,
                        FRotator(-17.1,Pose.Yaw+180.-2.7*S,0.));
                }
                Car.Lamp[K]->SetIntensity(float(Visibility*(Optics?712.:494.)));
                const double TailLumens=Optics ? (Braking ? 59. : 19.) : (Braking ? 93. : 32.);
                Car.Tail[K]->SetIntensity(float(Visibility*TailLumens));
            }
            if (Check && FMath::Abs(Pose.Pos.Y)<4.1 && FMath::Abs(Pose.Pos.X)<36.)
                UE_LOG(LogTemp,Display,TEXT("ASTRA_CAR t=%.2f type=%d xy=%.3f,%.3f v=%.3f lamp=%d turn=%d"),
                    City.T,Car.Model,Pose.Pos.X,Pose.Pos.Y,Car.Speed,Code,int32(Indicate));
        }
        if (Check) UE_LOG(LogTemp,Display,TEXT("ASTRA_SPACING t=%.2f headway=%.3f red=%d yielding=%d"),City.T,Nearest,Waiting,Yield);
    }
};

bool FCityMotion::RoadClear(const FVector& Crossing) const
{
    if (!Roads) return true;
    for (const auto& Car : Roads->Drivers)
    {
        const auto Pose = Roads->Loops[Car.Loop].At(Car.Along);
        if (MotorPool::Occupies(Pose.Pos,Crossing)) return false;
    }
    return true;
}

void FCityMotion::Street(float Dt)
{
    if (bInit)
    {
        Roads=MakeShared<FRainRoads>();
        Roads->Build(*this);
    }
    Roads->Run(*this,Dt);
}
