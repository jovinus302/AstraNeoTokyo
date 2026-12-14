#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "RainPlayer.generated.h"

UCLASS()
class ASTRA_API ARainMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ARainMode();
};

UCLASS()
class ASTRA_API ARainWalker : public ACharacter
{
    GENERATED_BODY()
public:
    ARainWalker();

    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void CalcCamera(float DeltaTime, FMinimalViewInfo& OutResult) override;

    UPROPERTY(VisibleAnywhere, Category="Rain Line")
    TObjectPtr<class UCameraComponent> Lens;

    bool IsSurveying() const { return bDrone; }
    bool HasWeatherPanel() const { return bSlider; }
    bool IsChecking() const { return !Check.IsEmpty() && !bTestControls; }
    float GetRain() const { return Rain; }
    bool HasHelp() const { return bHelp; }
    float PromptAge = 0.f;

protected:
    void ToggleFlight(APlayerController* PC);
    void SetSlider(APlayerController* PC, bool Enabled);
    void SetRain(float Value);
    void UpdateCheck(float Dt);
    void ProbeControls(APlayerController* PC);
    void CheckCamera(FMinimalViewInfo& Result) const;

    bool bTestControls = false;
    int32 TestErrors = 0;
    bool bDrone = false;
    bool bHelp = false;
    bool bSlider = false;
    bool bDragging = false;
    float Rain = .86f;
    FVector LastStreet;
    FString Check;
    FString CapturePath;
    int32 Sample = -96;
    int32 CheckDuration = 96;
    int32 PauseFrames = 96;
    float Elapsed = 0.f;
    float BenchSeconds = 45.f;
    int32 ViewIndex = 0;
    float StillFOV = 78.f;
    FVector StillPoint = FVector(-2400.,-170.,142.);
    FRotator StillDirection = FRotator(4.,2.,0.);
};

UCLASS()
class ASTRA_API ARainHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};
