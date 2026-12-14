#include "RainLife.h"
#include "CityMotion.h"
#include "RainDistrict.h"
#include "RainPlayer.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/SceneComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

void ARainDistrict::BeginPlay()
{
    Super::BeginPlay();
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
}

void ARainLife::Tick(float Dt)
{
    Super::Tick(Dt);
    const APlayerController* PC = GetWorld()->GetFirstPlayerController();
    if (PC && PC->PlayerCameraManager)
    {
        PC->PlayerCameraManager->GetCameraViewPoint(Eye,Look);
        if (const auto* Walker = Cast<ARainWalker>(PC->GetPawn()))
            Rain = Walker->GetRain();
    }
    Seconds += Dt;
    UpdateWeather(Dt);
    Motion->Step(Dt);
}
