#include "RainLife.h"
#include "RainDistrict.h"
#include "NiagaraComponent.h"
#include "NiagaraSystem.h"
#include "Misc/CommandLine.h"
#include "Engine/World.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"

namespace Monsoon
{
    enum ELayer { Drops, Sheet, Mist, Impact, Runoff, Vapour, Count };
    constexpr const TCHAR* Labels[] = { TEXT("Drops"), TEXT("Sheet"), TEXT("Mist"), TEXT("Impact"), TEXT("Runoff"), TEXT("Vapour") };
    constexpr int32 PoolSizes[] = { 18, 9, 1, 15, 22, 24 };
    const FName Emission(TEXT("User.Emission"));
    const FName Light(TEXT("User.Light"));

    struct FSlot
    {
        UNiagaraComponent* FX = nullptr;
        int32 Socket = INDEX_NONE;
        float Rate = -1.f;
        FLinearColor Tint = FLinearColor::Black;

        void Place(const FVector& Pos, float InRate, FLinearColor Color, double Yaw=0., FVector Scale=FVector::OneVector)
        {
            if (!FX) return;
            if (InRate<.001f)
            {
                if (FX->IsActive()) FX->DeactivateImmediate();
                return;
            }
            if (!FX->GetComponentLocation().Equals(Pos,.01) || !FX->IsActive())
            {
                FX->SetWorldTransform(FTransform(FRotator(0,Yaw,0),Pos,Scale),false,nullptr,ETeleportType::TeleportPhysics);
            }
            if (!FMath::IsNearlyEqual(InRate,Rate,.005f))
            {
                FX->SetVariableFloat(Emission,InRate);
                Rate = InRate;
            }
            if (!Tint.Equals(Color,.00001f))
            {
                FX->SetVariableLinearColor(Light,Color);
                Tint = Color;
            }
            if (!FX->IsActive()) FX->Activate(true);
        }
    };

    // Positive modulus gives each world cell a stable emitter while the camera crosses a boundary.
    static int32 Tile(int32 X,int32 Y)
    {
        return (X%3+3)%3+3*((Y%3+3)%3);
    }
}

struct FRainWeather
{
    TArray<Monsoon::FSlot> Pool[Monsoon::Count];
    FVector LastSearch = FVector(1.e8);
    int32 Mask = 63;
    bool Diagnostics = false;
    bool OpenSky = false;
    int32 Covered = 0;
    int32 MaxCovered = 0;
    double NextReport = .964;
    TWeakObjectPtr<UMaterialParameterCollectionInstance> Surface;
    float LastRate = -1.f;
    float Film = -1.f;

    // Near drops and splashes fade out at 12.36 m. Include the one-metre
    // search interval and wind drift so a shelter enters outside that range.
    void Shelters(const FVector& Eye,const TArray<FVector4>& Sites)
    {
        auto* Instance=Surface.Get();
        if (!Instance || OpenSky) return;
        TArray<TPair<double,int32>,TInlineAllocator<24>> Near;
        if (Eye.Z<1750.)
        {
            for (int32 I=0;I<Sites.Num();++I)
            {
                const FVector4& R=Sites[I];
                const double X=Eye.X-FMath::Clamp(Eye.X,R.X,R.Z);
                const double Y=Eye.Y-FMath::Clamp(Eye.Y,R.Y,R.W);
                const double D=X*X+Y*Y;
                if (D<1440.*1440.) Near.Emplace(D,I);
            }
            Near.Sort([](const auto& A,const auto& B){return A.Key<B.Key;});
        }
        MaxCovered=FMath::Max(MaxCovered,Near.Num());
        const int32 N=FMath::Min(Near.Num(),ARainDistrict::CoverLimit);
        for (int32 I=0;I<FMath::Max(N,Covered);++I)
        {
            FLinearColor Box(1000.f,1000.f,-1000.f,-1000.f);
            if (I<N)
            {
                const FVector4& R=Sites[Near[I].Value];
                Box=FLinearColor(R.X,R.Y,R.Z,R.W);
            }
            Instance->SetVectorParameterValue(ARainDistrict::CoverSlot(I),Box);
        }
        Covered=N;
    }

    void Wetness(float Rain, float Dt)
    {
        auto* Instance = Surface.Get();
        if (!Instance) return;
        const float Previous = Film;
        if (Film<0.f) Film = Rain;
        // The changing sky affects ripples now. Filled hollows recharge
        // faster than they drain. The base course remains wet in drizzle.
        const float Response = Rain>Film ? 1.31f : .642f;
        Film = FMath::Lerp(Film,Rain,1.f-FMath::Exp(-Dt*Response));
        if (FMath::Abs(Rain-Film)<.0005f) Film=Rain;
        if (Rain!=LastRate)
        {
            Instance->SetScalarParameterValue(TEXT("RainLevel"),Rain);
            LastRate=Rain;
        }
        if (Previous!=Film) Instance->SetScalarParameterValue(TEXT("WetFilm"),Film);
        if (Diagnostics && (Previous!=Film || Previous<0.f))
        {
            float Rate=-1.f, Water=-1.f;
            Instance->GetScalarParameterValue(TEXT("RainLevel"),Rate);
            Instance->GetScalarParameterValue(TEXT("WetFilm"),Water);
            UE_LOG(LogTemp,Display,TEXT("ASTRA_SURFACE rain=%.4f water=%.4f"),Rate,Water);
        }
    }

    void Streets(const FVector& Eye, const TArray<FVector>& Sources, Monsoon::ELayer Type, bool Search, float Rain)
    {
        using namespace Monsoon;
        auto& Slots = Pool[Type];
        const bool Steam = Type==Vapour;
        if (Search)
        {
            // Keep assignments for nearby sockets. Only recycle an emitter when its source leaves the pool.
            TArray<TPair<double,int32>> Nearest;
            const double Reach = Steam ? 3100. : 2380.;
            for (int32 I=0;I<Sources.Num();++I)
            {
                const double D = FVector::DistSquared(Eye,Sources[I]);
                if (D<FMath::Square(Reach)) Nearest.Emplace(D,I);
            }
            for (auto& Pair : Nearest)
            {
                if (Slots.ContainsByPredicate([&](const auto& S){ return S.Socket==Pair.Value; }))
                    Pair.Key*=.76;
            }
            Nearest.Sort([](const auto& A,const auto& B){ return A.Key<B.Key; });
            Nearest.SetNum(FMath::Min(Nearest.Num(),Slots.Num()));
            TArray<int32> Targets;
            for (const auto& Pair : Nearest) Targets.Add(Pair.Value);
            for (FSlot& S : Slots)
            {
                if (!Targets.Remove(S.Socket)) S.Socket = INDEX_NONE;
            }
            for (FSlot& S : Slots)
            {
                if (S.Socket==INDEX_NONE && !Targets.IsEmpty()) S.Socket=Targets.Pop(EAllowShrinking::No);
            }
        }
        for (FSlot& S : Slots)
        {
            if (!Sources.IsValidIndex(S.Socket))
            {
                S.Place(Eye,0,FLinearColor::Black);
                continue;
            }
            const FVector Socket = Sources[S.Socket];
            const double Dist = FVector::Distance(Eye,Socket);
            if (Steam)
            {
                const bool Warm = Socket.Z>100.;
                const float Level = 1.f-FMath::SmoothStep(1630.f,3050.f,static_cast<float>(Dist));
                const FLinearColor Color = Warm ? FLinearColor(.37f,.273f,.181f) : FLinearColor(.179f,.298f,.42f);
                S.Place(Socket,Warm?19.3f:12.2f,Color*(Level*(.477f+.079f*(S.Socket%5))));
            }
            else
            {
                // Frontages on cross-streets rotate the trough through 90 degrees.
                const double X = FMath::Abs(Socket.X-FMath::GridSnap(Socket.X,8000.));
                const bool Rotate = FMath::Abs(X-58.)<.1 || FMath::Abs(X-3317.)<.1;
                const float Level = 1.f-FMath::SmoothStep(1460.f,2300.f,static_cast<float>(Dist));
                S.Place(Socket,3.2f+43.f*Rain,FLinearColor(.513f,.639f,.74f)*Level,Rotate?90.:0.);
            }
        }
    }
};

void ARainLife::StartWeather()
{
    using namespace Monsoon;
    Weather = MakeShared<FRainWeather>();
    auto* Params=LoadObject<UMaterialParameterCollection>(nullptr,TEXT("/Game/Astra/Surface/MPC_Shower.MPC_Shower"));
    if (Params) Weather->Surface = GetWorld()->GetParameterCollectionInstance(Params);
    if (!Weather->Surface.IsValid()) UE_LOG(LogTemp,Error,TEXT("ASTRA_MISSING MPC_Shower"));
    FParse::Value(FCommandLine::Get(),TEXT("RainMask="),Weather->Mask);
    Weather->Diagnostics = FParse::Param(FCommandLine::Get(),TEXT("WeatherTrace"));
    Weather->OpenSky = FParse::Param(FCommandLine::Get(),TEXT("OpenSky"));
    if (Weather->OpenSky && Weather->Surface.IsValid())
        Weather->Surface->SetVectorParameterValue(ARainDistrict::CoverSlot(0),FLinearColor(1.e6f,1.e6f,-1.e6f,-1.e6f));
    int32 Total = 0;
    for (int L=0;L<Count;++L)
    {
        auto& Slots = Weather->Pool[L];
        Slots.SetNum(PoolSizes[L]);
        if ((Weather->Mask & (1<<L))==0) continue;
        const FString Path = FString::Printf(TEXT("/Game/Astra/Weather/NS_%s.NS_%s"),Labels[L],Labels[L]);
        UNiagaraSystem* System = LoadObject<UNiagaraSystem>(nullptr,*Path);
        if (!System)
        {
            UE_LOG(LogTemp,Error,TEXT("ASTRA_MISSING %s"),*Path);
            continue;
        }
        for (FSlot& S : Slots)
        {
            auto* FX = NewObject<UNiagaraComponent>(this);
            FX->SetAutoActivate(false);
            FX->SetupAttachment(GetRootComponent());
            FX->SetAsset(System);
            FX->SetAutoDestroy(false);
            FX->SetRandomSeedOffset(1013+(Total+1)*17137);
            FX->SetAllowScalability(false);
            FX->SetCanEverAffectNavigation(false);
            AddInstanceComponent(FX);
            FX->RegisterComponent();
            S.FX = FX;
            ++Total;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("ASTRA_CLOUDS mask=%d components=%d steam sources=%d runoff sources=%d"),
        Weather->Mask,Total,District->SteamSockets.Num(),District->DripSockets.Num());
}

void ARainLife::UpdateWeather(float Dt)
{
    using namespace Monsoon;
    if (!Weather || !District) return;
    auto& W = *Weather;
    W.Wetness(Rain,Dt);
    const float Strength = Rain*(.68f+.32f*Rain);
    auto Cells = [&](double Size,auto Callback)
    {
        const int32 A = FMath::RoundToInt(Eye.X/Size);
        const int32 B = FMath::RoundToInt(Eye.Y/Size);
        for (int32 X=A-1;X<=A+1;++X)
        {
            for (int32 Y=B-1;Y<=B+1;++Y) Callback(Tile(X,Y),X*Size,Y*Size);
        }
    };

    Cells(1250.,[&](int32 I,double X,double Y)
    {
        const int32 Height = FMath::FloorToInt(Eye.Z/1950.);
        for (int32 Z=Height;Z<=Height+1;++Z)
        {
            const int32 Index = I+9*((Z%2+2)%2);
            const FVector Pos(X-26.,Y+13.,Z*1950.+321.);
            const float Rate = (Pos.Z< -920.) ? 0.f : 294.f+9510.f*Strength;
            W.Pool[Drops][Index].Place(Pos,Rate,FLinearColor(.437f,.518f,.669f)*(.58f+.536f*Rain));
        }
    });
    Cells(3300.,[&](int32 I,double X,double Y)
    {
        W.Pool[Sheet][I].Place(FVector(X,Y,Eye.Z+343.),16.f+188.f*Strength,
            FLinearColor(.103f,.164f,.246f)*(.28f+.94f*Rain));
    });
    W.Pool[Mist][0].Place(Eye+FVector(0,0,142.),11.f+67.f*Strength,
        FLinearColor(.023f,.041f,.079f)*(.31f+.813f*Rain));

    const float Rate = (Eye.Z>1630.) ? 0.f : 67.f+1423.f*Strength;
    const FLinearColor Spray(.472f,.559f,.681f);
    Cells(860.,[&](int32 I,double X,double Y)
    {
        W.Pool[Impact][I].Place(FVector(X,Y,2.79),Rate,Spray);
    });
    const double Walk = FMath::GridSnap(Eye.Y,6400.);
    for (int I=0;I<3;++I)
    {
        const int32 X=FMath::RoundToInt(Eye.X/860.)+I-1;
        const int32 K=(X%3+3)%3;
        for (int Side=0;Side<=1;++Side)
        {
            W.Pool[Impact][9+K+3*Side].Place(FVector(X*860.,Walk+(Side?541.:-541.),15.17),
                Rate*.291f,Spray,0.,FVector(1.,.311,1.));
        }
    }
    const bool Search = FVector::DistSquared(W.LastSearch,Eye)>FMath::Square(97.);
    if (Search)
    {
        W.LastSearch=Eye;
        W.Shelters(Eye,District->Shelters);
    }
    W.Streets(Eye,District->SteamSockets,Vapour,Search,Rain);
    W.Streets(Eye,District->DripSockets,Runoff,Search,Rain);
    if (W.Diagnostics && Seconds>=W.NextReport)
    {
        FString Str=FString::Printf(TEXT(" shelters=%d peak=%d available=%d"),W.Covered,W.MaxCovered,District->Shelters.Num());
        for (int L=0;L<Count;++L)
        {
            int32 Active = 0;
            float Total=0;
            for (const auto& S : W.Pool[L])
            {
                if (S.FX && S.FX->IsActive()) { ++Active; Total+=S.Rate; }
            }
            Str+=FString::Printf(TEXT(" %s=%d/%.0f"),Labels[L],Active,Total);
        }
        UE_LOG(LogTemp,Display,TEXT("ASTRA_CLOUD_ACTIVITY t=%.3f rain=%.2f eye=%s%s"),Seconds,Rain,*Eye.ToCompactString(),*Str);
        W.NextReport=Seconds+1.97;
    }
}
