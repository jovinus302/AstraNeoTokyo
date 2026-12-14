#include "CityMotion.h"
#include "RainLife.h"
#include "RainDistrict.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Engine/StaticMesh.h"

void FMovingSet::Commit(ARainLife& Actor,FName Name)
{
    if (Before.IsEmpty())
    {
        const FString Id = Name.ToString();
        const FString Path = FString::Printf(TEXT("/Game/Astra/Kit/%s.%s"),*Id,*Id);
        UStaticMesh* Asset = LoadObject<UStaticMesh>(nullptr,*Path);
        if (!Asset)
        {
            UE_LOG(LogTemp,Error,TEXT("ASTRA_MISSING %s"),*Path);
        }
        else
        {
            Mesh = NewObject<UInstancedStaticMeshComponent>(&Actor);
            Mesh->SetMobility(EComponentMobility::Movable);
            Mesh->SetupAttachment(Actor.GetRootComponent());
            Mesh->SetStaticMesh(Asset);
            Mesh->SetCanEverAffectNavigation(false);
            Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Mesh->SetGenerateOverlapEvents(false);
            Mesh->bAffectDistanceFieldLighting = false;
            if (Id.StartsWith(TEXT("Wake")) || Id.StartsWith(TEXT("Windscreen")) || Id.StartsWith(TEXT("ShuttlePane")) ||
                Id==TEXT("Spume") || Id==TEXT("Shaft") || Id.EndsWith(TEXT("print")))
                Mesh->SetCastShadow(false);
            if (Id==TEXT("Spume") || Id.EndsWith(TEXT("print"))) Mesh->SetCullDistances(7780,7880);
            if (Id==TEXT("Wiper")) Mesh->SetCullDistances(7200,8900);
            if (Id.StartsWith(TEXT("Cook")) || Id.StartsWith(TEXT("Baker")) ||
                Id.StartsWith(TEXT("Stir")) || Id.StartsWith(TEXT("Guest")) || Id==TEXT("Skimmer"))
                Mesh->SetCullDistances(6700,8100);
            if (Id.StartsWith(TEXT("Ped")) || Id.StartsWith(TEXT("PVC")) || Id==TEXT("Sleeve") || Id==TEXT("Trouser") || Id==TEXT("Calf") || Id==TEXT("Shoe"))
                Mesh->SetCullDistances(14100,17300);
            if (Id.StartsWith(TEXT("Shuttle")) || Id.StartsWith(TEXT("Wake")))
                Mesh->SetCullDistances(59700,63000);
            Mesh->SetNumCustomDataFloats(LampCodes.IsEmpty()?1:2);
            Mesh->AddInstances(Now,false,false,false);
            for (int32 I=0;I<Livery.Num();++I)
                Mesh->SetCustomDataValue(I,0,Livery[I],false);
            for (int32 I=0;I<LampCodes.Num();++I)
                Mesh->SetCustomDataValue(I,1,LampCodes[I],false);
            Mesh->SetHasPerInstancePrevTransforms(true);
            Actor.AddInstanceComponent(Mesh);
            Mesh->RegisterComponent();
        }
    }
    else if (Mesh && ensure(Before.Num()==Now.Num()))
    {
        // A wrap at the edge of the district has no motion vector running across the city.
        for (int32 I=0;I<Now.Num();++I)
        {
            if (FVector::DistSquared(Before[I].GetLocation(),Now[I].GetLocation())>FMath::Square(1200.))
                Before[I]=Now[I];
        }
        Mesh->BatchUpdateInstancesTransforms(0,Now,Before,false,false,true);
        Mesh->MarkRenderInstancesDirty();
    }
    Swap(Before,Now);
    Now.Reset();
}

FCityMotion::FCityMotion(ARainLife& Actor)
    : Owner(Actor)
{
    FParse::Value(FCommandLine::Get(),TEXT("MotionMask="),Mask);
}

void FCityMotion::Place(FName Key,const FVector& Position,const FRotator& Rot,float Style,const FVector& Size)
{
    Place(Key,FTransform(Rot,Position,Size),Style);
}

void FCityMotion::Place(FName Key,const FTransform& Pose,float Style,int32 LampCode)
{
    auto& Batch = Moving.FindOrAdd(Key);
    if (bInit) Batch.Livery.Add(Style);
    // Keep fleet colours and the wiper phase stationary when a brake or indicator toggles.
    if (LampCode!=INDEX_NONE)
    {
        const int32 I=Batch.Now.Num();
        if (bInit) Batch.LampCodes.Add(uint8(LampCode));
        else if (Batch.Mesh && Batch.LampCodes.IsValidIndex(I) && Batch.LampCodes[I]!=LampCode)
        {
            Batch.LampCodes[I]=uint8(LampCode);
            Batch.Mesh->SetCustomDataValue(I,1,float(LampCode),false);
        }
    }
    FTransform Cm = Pose;
    Cm.ScaleTranslation(100.);
    Batch.Now.Add(Cm);
}

UPointLightComponent* FCityMotion::Lamp(const FLinearColor& Color,float Reach,float Size,float Spread,float Volume,bool bSpot)
{
    UPointLightComponent* Light = bSpot ? NewObject<USpotLightComponent>(&Owner) : NewObject<UPointLightComponent>(&Owner);
    Light->SetupAttachment(Owner.GetRootComponent());
    Light->SetMobility(EComponentMobility::Movable);
    Light->SetCastShadows(false);
    Light->SetIntensityUnits(ELightUnits::Lumens);
    Light->SetIntensity(0.f);
    Light->SetLightColor(Color);
    Light->SetSourceLength(Spread*100.f);
    Light->SetSourceRadius(Size*100.f);
    Light->SetAttenuationRadius(Reach*100.f);
    Light->SetVolumetricScatteringIntensity(Volume);
    Light->SetCanEverAffectNavigation(false);
    Owner.AddInstanceComponent(Light);
    Light->RegisterComponent();
    return Light;
}

void FCityMotion::Rapid()
{
    if (bInit)
    {
        Locomotive = Lamp(FLinearColor(.664f,.852f,1.f),14.f,.22f,1.627f,1.36f,true);
        auto* LampSpot = CastChecked<USpotLightComponent>(Locomotive);
        LampSpot->SetInnerConeAngle(12.f);
        LampSpot->SetOuterConeAngle(31.f);
        LastCar = Lamp(FLinearColor(1.f,.029f,.012f),4.623f,.22f,1.141f,1.32f);
    }
    // Three expresses on a single endless guideway. A train reaches Y=0 every 30 s.
    constexpr double Pitch = 576.;
    constexpr double Speed = 19.2;
    constexpr double Travel = Pitch*3.;
    double Near = 0., Distance = 1.e8;
    for (int32 I=0;I<3;++I)
    {
        const double Centre = FMath::Fmod(T*Speed+Travel*.5+I*Pitch-123.84,Travel)-Travel*.5;
        if (FMath::Abs(Camera.Y-Centre)<Distance)
        {
            Near = Centre;
            Distance = FMath::Abs(Camera.Y-Centre);
        }
        if (LastNose<0. && Centre+31.842>=0. && Centre+31.842<5.)
            UE_LOG(LogTemp,Display,TEXT("ASTRA_RAPID t=%.4f nose=%.3f speed=%.2f"),T,Centre+31.842,Speed);
        for (int32 J=0;J<4;++J)
        {
            const FName Body = J==0 ? TEXT("Railcar1") : J==3 ? TEXT("Railcar2") : TEXT("Railcar0");
            Place(Body,FVector(40.,Centre+24.-16.*J,8.43),FRotator(0,J==3?-90.:90.,0),
                7*J+2*I+.187f+.103f*J);
        }
    }
    LastNose = FMath::Fmod(T*Speed+Pitch*.5-123.84,Pitch)-Pitch*.5+31.842;
    const FVector Beam(40.,Near+32.174,10.231);
    const FVector Red(40.,Near-32.063,10.173);
    Locomotive->SetWorldLocationAndRotation(Beam*100.,FRotator(-11.,90.,0.));
    LastCar->SetWorldLocation(Red*100.);
    Locomotive->SetIntensity(3451.f*(1.f-FMath::SmoothStep(53.f,88.f,float(FVector::Distance(Camera,Beam)))));
    LastCar->SetIntensity(271.f*(1.f-FMath::SmoothStep(35.f,67.f,float(FVector::Distance(Camera,Red)))));
}

void FCityMotion::Step(float Dt)
{
    Camera = Owner.Eye*.01;
    T = Owner.ExpressClock;
    if (Mask&1) Rapid();
    if (Mask&4) Fleet();
    T = Owner.Seconds;
    if (Mask&2) Street(Dt);
    if (Mask&8)
    {
        Foot();
        Service();
    }
    int32 Count=0;
    for (auto& Item : Moving)
    {
        Count+=Item.Value.Now.Num();
        Item.Value.Commit(Owner,Item.Key);
    }
    if (bInit)
        UE_LOG(LogTemp,Display,TEXT("ASTRA_LIFE mask=%d batches=%d placements=%d"),Mask,Moving.Num(),Count);
    bInit = false;
}
