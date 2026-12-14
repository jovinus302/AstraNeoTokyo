#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RainLife.generated.h"

/** Camera-aware, world-space effects. A single manager serves the walk, drone and movie cameras. */
UCLASS(NotPlaceable)
class ASTRA_API ARainLife : public AActor
{
    GENERATED_BODY()
public:
    ARainLife();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;

    UPROPERTY(Transient)
    TObjectPtr<class ARainDistrict> District;

    FVector Eye = FVector(-2400.,-170.,142.);
    FRotator Look = FRotator(4,2,0);
    float Rain = .86f;
    double Seconds = 0.;
    double ExpressClock = 0.;

private:
    void StartSound();
    void StepSound(float Dt,bool Film);
    TSharedPtr<struct FRainAcoustics> Acoustics;
    void StartWeather();
    void UpdateWeather(float Dt);
    TSharedPtr<struct FRainWeather> Weather;
    TSharedPtr<struct FCityMotion> Motion;
};
