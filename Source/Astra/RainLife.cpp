#include "RainLife.h"
#include "CityMotion.h"
#include "RainDistrict.h"
#include "RainPlayer.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/SceneComponent.h"
#include "Components/SpotLightComponent.h"
#include "Misc/CommandLine.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

void ARainDistrict::BeginPlay()
{
    Super::BeginPlay();

    // Use the warm counter lights on the market street for contact shadows.
    // Distant storefronts and the rest of the light grid stay inexpensive.
    int32 TaskLights=3;
    FParse::Value(FCommandLine::Get(),TEXT("TaskLights="),TaskLights);
    TInlineComponentArray<USpotLightComponent*> Canopies(this);
    int32 Shadowed=0;
    for (USpotLightComponent* Down : Canopies)
    {
        const FVector Pos = Down->GetComponentLocation()*.01;
        const bool Kitchen = Down->LightColor == FColor(255,164,94);
        const bool Centre = FMath::Abs(Pos.X+14.65)<1. && Pos.Y<0.;
        if (Kitchen && TaskLights>0 && (Centre || TaskLights>=2))
        {
            Down->SetCastShadows(true);
            Down->SetSourceRadius(TaskLights>=3?23.2f:11.7f);
            Down->SetSourceLength(TaskLights>=3?33.f:13.f);
            if (TaskLights>=3) Down->SetIndirectLightingIntensity(1.29f);
            Down->SetShadowBias(.423f);
            Down->SetMaxDrawDistance(2180.f);
            Down->SetMaxDistanceFadeRange(731.f);
            ++Shadowed;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("ASTRA_CANOPIES fittings=%d shadowed=%d"),Canopies.Num(),Shadowed);
    FActorSpawnParameters Info;
    Info.Owner = this;
    Info.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    GetWorld()->SpawnActor<ARainLife>(FVector::ZeroVector,FRotator::ZeroRotator,Info);
}

ARainLife::ARainLife()
{
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Street life")));
    RootComponent->SetMobility(EComponentMobility::Movable);
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickGroup = TG_PostUpdateWork;
}

void ARainLife::BeginPlay()
{
    Super::BeginPlay();
    District = CastChecked<ARainDistrict>(GetOwner());
    StartWeather();
    Motion = MakeShared<FCityMotion>(*this);
    StartSound();
}

void ARainLife::Tick(float Dt)
{
    Super::Tick(Dt);
    const APlayerController* PC = GetWorld()->GetFirstPlayerController();
    bool Film = false;
    if (PC && PC->PlayerCameraManager)
    {
        PC->PlayerCameraManager->GetCameraViewPoint(Eye,Look);
        if (const auto* Walker = Cast<ARainWalker>(PC->GetPawn()))
        {
            Rain = Walker->GetRain();
            Film = Walker->InFilm();
            // Run the train and flight lanes on Sequencer time during the shot.
            // Local traffic and people stay on world time with the traffic lights.
            ExpressClock = Walker->InFilm() ? 10.1875+Walker->FilmSeconds() : ExpressClock+Dt;
        }
        else ExpressClock += Dt;
    }
    Seconds += Dt;
    UpdateWeather(Dt);
    Motion->Step(Dt);
    StepSound(Dt,Film);
}
