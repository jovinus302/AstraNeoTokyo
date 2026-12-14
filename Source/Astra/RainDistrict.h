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

    /** World-space min XY and max XY in cm. Shop axes are cardinal. */
    UPROPERTY(VisibleAnywhere, Category="Rain Line")
    TArray<FVector4> Shelters;

    static constexpr int32 CoverLimit = 16;
    static FName CoverSlot(int32 I) { return FName(*FString::Printf(TEXT("Cover%02d"),I)); }

    /** A food counter's left-hand pot defines the cook's origin and direction. */
    UPROPERTY(VisibleAnywhere, Category="Rain Line")
    TArray<FTransform> Kitchens;
    UPROPERTY(VisibleAnywhere, Category="Rain Line")
    TArray<FTransform> Diners;
};

/** Shared exposure and atmospheric state for the player, Sequencer and MRQ. */
UCLASS()
class ASTRA_API ARainLight : public AActor
{
    GENERATED_BODY()
public:
    ARainLight();
    void SetSpray(float Rain);

    UPROPERTY(VisibleAnywhere, Category="Rain Line")
    TObjectPtr<class USkyLightComponent> Fill;

    UPROPERTY(VisibleAnywhere, Category="Rain Line")
    TObjectPtr<class UDirectionalLightComponent> Key;

    UPROPERTY(VisibleAnywhere, Category="Rain Line")
    TObjectPtr<class UExponentialHeightFogComponent> Haze;

    UPROPERTY(VisibleAnywhere, Category="Rain Line")
    TObjectPtr<class UPostProcessComponent> Grade;
};
