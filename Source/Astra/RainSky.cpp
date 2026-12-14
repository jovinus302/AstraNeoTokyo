#include "CityMotion.h"
#include "DistrictCircuit.h"
#include "RainLife.h"
#include "RainDistrict.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Engine/StaticMesh.h"

namespace AirPost
{
    struct FShuttle
    {
        bool East;
        int32 Shape;
        double Fixed;
        double Height;
        double Initial;
        double Rate;
        double Size;
        float Style;
    };
    struct FWatch
    {
        FVector Roof;
        double Offset;
        USpotLightComponent* Projector;
    };
}

struct FRainSky
{
    TArray<AirPost::FShuttle> Flights;
    TArray<AirPost::FWatch> Watch;
    TArray<UPointLightComponent*> Navigation;
    double Span = 0.;

    void Seed(FCityMotion& City)
    {
        using namespace AirPost;
        ARainDistrict* District=City.Owner.District;
        const int32 R = FMath::Max(1,District->DistrictRings);
        FRandomStream Dice(District->CitySeed+563);
        Span=1540.+FMath::Max(0,R-2)*160.;
        int32 Lanes=0;
        auto Corridor = [&](bool East,int32 Road,double Height,int32 Direction)
        {
            ++Lanes;
            const bool Market=(Road==0 && Height<75.);
            const double Base=East ? Road*64. : Road*80.+40.;
            const double Axis=Base+(East ? -Direction : Direction)*(East ? 1.43 : 1.928);
            const double Rate=Direction*(Market ? (East ? 22.3 : 19.51) : Dice.FRandRange(15.1f,32.16f));
            const int32 Total=Market ? 11 : (Height<92. ? Dice.RandRange(7,10) : Dice.RandRange(4,8));
            const double Step=Span/Total;
            const double Phase=Market ? -5.34*Rate+(East ? 26. : 0.) : Dice.FRandRange(-.5f,.5f)*Step;
            for (int32 N=0;N<Total;++N)
            {
                const double Stagger=Market && !N ? 0. : Dice.FRandRange(-.27f,.27f)*Step;
                const double Offset=N*Step+Stagger+Phase;
                int32 Kind = Dice.FRand()<.174f ? 1 : (Dice.FRand()<.68f ? 0 : 2);
                if (Market && !N) Kind=East ? 0 : 1;
                float Tint=Dice.RandRange(0,31)+Dice.FRandRange(.03f,.991f);
                const double Size=Dice.FRandRange(.853f,1.048f);
                Flights.Add(FShuttle{East,Kind,Axis,Height,Offset,Rate,Size,Tint});
            }
        };
        // Keep the two axes on separate levels. Leave the bridge decks and the East Gate clear.
        for (int32 I=-R;I<=R;++I)
        {
            const int32 D = I%2==0 ? 1 : -1;
            Corridor(true,I,43.9,D);
            Corridor(true,I,74.7,-D);
            Corridor(true,I,119.3,D);
            Corridor(true,I,162.7,-D);
            Corridor(true,I,224.7,D);
            Corridor(true,I,277.5,-D);
            Corridor(true,I,310.3,D);
            if (I%2==0) Corridor(true,I,346.26,-D);
        }
        for (int32 I=-R-1;I<=R;++I)
        {
            const int32 D = I%2==0 ? 1 : -1;
            Corridor(false,I,24.46,D);
            Corridor(false,I,52.84,-D);
            Corridor(false,I,89.61,D);
            Corridor(false,I,133.8,-D);
            Corridor(false,I,187.8,D);
            Corridor(false,I,245.3,-D);
            Corridor(false,I,296.7,D);
            if (I%2==0) Corridor(false,I,327.72,-D);
        }
        for (int32 I=0;I<5;++I)
        {
            auto* Light = City.Lamp(FLinearColor(.377f,.729f,1.f),8.73f,.374f,1.137f,.81f);
            Navigation.Add(Light);
        }
        // Discover sockets on the actual roof kit so the seed and district radius remain editable.
        TInlineComponentArray<UInstancedStaticMeshComponent*> Batches(District);
        TArray<FVector> Candidates;
        for (auto* Batch : Batches)
        {
            if (!Batch->GetStaticMesh() || Batch->GetStaticMesh()->GetFName()!=TEXT("Crown5")) continue;
            for (int32 I=0;I<Batch->GetInstanceCount();++I)
            {
                FTransform X;
                Batch->GetInstanceTransform(I,X,true);
                Candidates.Add(X.TransformPosition(FVector(-467.,83.,615.7))*.01);
            }
        }
        Candidates.Sort([](const FVector& A,const FVector& B)
        {
            return A.Z-.24*A.Size2D()>B.Z-.24*B.Size2D();
        });
        for (const FVector& Roof : Candidates)
        {
            if (Watch.Num()>=16) break;
            if (Watch.ContainsByPredicate([&](const FWatch& W){ return FVector::DistSquared2D(Roof,W.Roof)<FMath::Square(69.); })) continue;
            auto* Beam=CastChecked<USpotLightComponent>(City.Lamp(FLinearColor(.504f,.742f,1.f),93.64f,.39f,0.f,1.68f,true));
            Beam->SetInnerConeAngle(2.47f);
            Beam->SetOuterConeAngle(5.28f);
            const double Phase=Dice.FRandRange(.02f,11.4f);
            Watch.Add(FWatch{Roof,Phase,Beam});
            if (Watch.Num()<5) UE_LOG(LogTemp,Display,TEXT("ASTRA_PROJECTOR base=%s phase=%.2f"),*Roof.ToCompactString(),Phase);
        }
        UE_LOG(LogTemp,Display,TEXT("ASTRA_SKY lanes=%d shuttles=%d searchlights=%d"),Lanes+1,Flights.Num()+2,Watch.Num());
    }

    void Fly(FCityMotion& City)
    {
        static const FName Hulls[] = {TEXT("Shuttle0"),TEXT("Shuttle1"),TEXT("Shuttle2")};
        static const FName Wakes[] = {TEXT("Wake0"),TEXT("Wake1"),TEXT("Wake2")};
        static const FName Glazing[] = {TEXT("ShuttlePane0"),TEXT("ShuttlePane1"),TEXT("ShuttlePane2")};
        TArray<TPair<double,FVector>,TInlineAllocator<12>> Near;
        const double Time=City.T;
        for (const auto& Flight : Flights)
        {
            const int32 Style=Flight.Shape;
            const double Phase=Flight.Style*37.1;
            const double D=FMath::Fmod(Time*Flight.Rate+Flight.Initial,Span);
            const double Along=D>Span*.5 ? D-Span : (D< -Span*.5 ? D+Span : D);
            const double Fixed=Flight.Fixed+.147*FMath::Sin(Phase+Time*.471);
            const double Alt=Flight.Height+.259*FMath::Sin(Phase+Time*.715);
            const double Direction=Flight.Rate>0. ? 0. : 180.;
            const FRotator Rot(.535*FMath::Cos(Phase+Time*.72),Direction+(Flight.East?0.:90.),1.89*FMath::Sin(Phase+Time*.55));
            const FVector Here(Flight.East?Along:Fixed,Flight.East?Fixed:Along,Alt);
            const FVector Size(Flight.Size);
            City.Place(Hulls[Style],Here,Rot,Flight.Style,Size);
            City.Place(Glazing[Style],Here,Rot,Flight.Style,Size);
            City.Place(Wakes[Style],Here,Rot,Flight.Style,Size);
            const double Range = FVector::Distance(Here,City.Camera);
            if (Range<52.) Near.Emplace(Range,Here);
        }
        // The low postal circuit banks at the station before reaching the physical
        // billboard. The other corridors run above its top or down the cross-street.
        const MarketRoutes::FRound Post(-40.,40.,-64.,2.436,1.278,9.332);
        for (int32 J=0;J<2;++J)
        {
            constexpr double Speed=8.419;
            const double S=FMath::Fmod(Time*Speed+Post.Length-16.53+J*Post.Half,Post.Length);
            const auto Lane=Post.At(S);
            const FVector Here(Lane.Pos.X,Lane.Pos.Y,19.65+.274*FMath::Sin(Time*1.476+J*2.81));
            const double Delta=FRotator::NormalizeAxis(Post.At(S+3.672).Yaw-Post.At(S-3.672).Yaw);
            const FRotator Rot(2.42*FMath::Cos(Time*1.476+J*2.81),Lane.Yaw,Delta*.389);
            const int32 Kind=J ? 0 : 2;
            const float Tint=J ? 14.497f : 6.679f;
            const double Scale=J ? .822 : .763;
            City.Place(Hulls[Kind],Here,Rot,Tint,FVector(Scale));
            City.Place(Glazing[Kind],Here,Rot,Tint,FVector(Scale));
            // A short plume fits inside a curved service lane.
            const double Stretch=1.-FMath::Min(.603,FMath::Abs(Delta)*.014);
            const double Mount = (Kind ? 2.93 : 2.581);
            City.Place(Wakes[Kind],Here-Rot.Vector()*(Mount*(1.-Stretch)*Scale),Rot,Tint,
                       FVector(Stretch*Scale,Scale,Scale));
            if (FVector::Distance(City.Camera,Here)<52.) Near.Emplace(FVector::Distance(City.Camera,Here),Here);
        }
        Near.Sort([](const auto& A,const auto& B){ return A.Key<B.Key; });
        for (int32 I=0;I<Navigation.Num();++I)
        {
            if (!Near.IsValidIndex(I))
            {
                Navigation[I]->SetIntensity(0.f);
                continue;
            }
            Navigation[I]->SetWorldLocation(Near[I].Value*100.-FVector(0,0,91.));
            Navigation[I]->SetIntensity(float(662.*(1.-FMath::SmoothStep(29.,51.,Near[I].Key))));
        }
        for (auto& W : Watch)
        {
            const double Yaw = W.Offset*137.7+55.*FMath::Sin(Time*.172+W.Offset)+Time*4.43;
            const double Pitch = 58.1+23.27*FMath::Sin(Time*.264+W.Offset*1.936);
            const FRotator Rot(Pitch,Yaw,0.);
            const FVector Pivot = W.Roof+FVector(0,0,2.076);
            const FVector Lens=Pivot+Rot.Vector()*.894;
            City.Place(TEXT("SearchBase"),W.Roof,FRotator(0,Yaw,0),W.Offset);
            City.Place(TEXT("SearchHead"),Pivot,Rot,W.Offset);
            City.Place(TEXT("Shaft"),Lens,Rot,W.Offset);
            W.Projector->SetWorldLocationAndRotation(Lens*100.,Rot);
            W.Projector->SetIntensity(float(12114.*(1.-FMath::SmoothStep(65.,144.,FVector::Distance(Lens,City.Camera)))));
        }
    }
};

void FCityMotion::Fleet()
{
    if (bInit)
    {
        Sky = MakeShared<FRainSky>();
        Sky->Seed(*this);
    }
    Sky->Fly(*this);
}
