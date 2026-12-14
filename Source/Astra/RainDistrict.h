#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RainDistrict.generated.h"

/** The PCG bake is serialized as Nanite instancing batches. No procedural startup hitch. */
UCLASS()
class ASTRA_API ARainDistrict : public AActor
{
    GENERATED_BODY()
public:
    ARainDistrict();
    virtual void BeginPlay() override;

    UFUNCTION(BlueprintCallable, Category="Rain Line")
    int32 Bake(int32 Seed, int32 Rings);

    UPROPERTY(VisibleAnywhere, Category="Rain Line")
    int32 CitySeed = 0;

    UPROPERTY(VisibleAnywhere, Category="Rain Line")
    int32 DistrictRings = 0;

    UPROPERTY(VisibleAnywhere, Category="Rain Line")
    TArray<FVector> SteamSockets;

    UPROPERTY(VisibleAnywhere, Category="Rain Line")
    TArray<FVector> DripSockets;
};

/** Shared exposure and atmospheric state for the player, Sequencer and MRQ. */
UCLASS()
class ASTRA_API ARainLight : public AActor
{
    GENERATED_BODY()
public:
    ARainLight();

    UPROPERTY(VisibleAnywhere, Category="Rain Line")
    TObjectPtr<class USkyLightComponent> Fill;

    UPROPERTY(VisibleAnywhere, Category="Rain Line")
    TObjectPtr<class UDirectionalLightComponent> Key;

    UPROPERTY(VisibleAnywhere, Category="Rain Line")
    TObjectPtr<class UExponentialHeightFogComponent> Haze;

    UPROPERTY(VisibleAnywhere, Category="Rain Line")
    TObjectPtr<class UPostProcessComponent> Grade;
};
