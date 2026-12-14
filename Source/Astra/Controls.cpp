#include "RainPlayer.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "UnrealClient.h"

// Development check. Send key edges to the normal player input stack and examine the resulting pawn.
// These paths do not assign position, mode, velocity or rain. They share the normal HUD and camera.
void ARainWalker::ProbeControls(APlayerController* PC)
{
#if !UE_BUILD_SHIPPING
    ++Sample;
    if (Sample<0) return;
    auto Button = [&](const FKey& Key, int32 PressAt, int32 ReleaseAt)
    {
        if (Sample!=PressAt && Sample!=ReleaseAt) return;
        FViewport* Viewport = PC->GetWorld()->GetGameViewport()->Viewport;
        const bool Down = Sample==PressAt;
        PC->InputKey(FInputKeyEventArgs(Viewport,FInputDeviceId::CreateFromInternalId(0),Key,Down?IE_Pressed:IE_Released,
                     Down?1.f:0.f,false,FPlatformTime::Cycles64()));
    };
    auto Inspect = [&](int32 Frame, const TCHAR* Purpose, bool Pass)
    {
        if (Sample!=Frame) return;
        if (!Pass) ++TestErrors;
        UE_LOG(LogTemp,Display,TEXT("ASTRA_PROBE %s %s at %s rain %.3f"),Purpose,Pass?TEXT("PASS"):TEXT("FAIL"),
               *GetActorLocation().ToString(),Rain);
        const FString Path = CapturePath/FString::Printf(TEXT("%04d.png"),ViewIndex++);
        // Non-UI screenshots suppress screen messages, which would hide the statistics table.
        FScreenshotRequest::RequestScreenshot(Path,Frame==281,false,false);
    };
    Button(EKeys::H,2,5);
    Inspect(9,TEXT("guide"),bHelp && !bDrone && GetCharacterMovement()->IsMovingOnGround());
    Button(EKeys::H,12,14);
    Button(EKeys::W,17,48);
    Inspect(52,TEXT("walk"),!bHelp && GetActorLocation().X>-2200 && GetActorLocation().Z<110.);
    Button(EKeys::G,54,56);
    Button(EKeys::LeftBracket,57,103);
    Inspect(106,TEXT("drizzle"),bSlider && Rain<.001f);
    Button(EKeys::RightBracket,108,158);
    Inspect(162,TEXT("downpour"),bSlider && Rain>.999f);
    Button(EKeys::G,164,167);
    Button(EKeys::Tab,169,172);
    Button(EKeys::E,174,215);
    Inspect(217,TEXT("drone"),!bSlider && bDrone && GetActorLocation().Z>900. && !GetActorEnableCollision());
    Button(EKeys::Tab,221,224);
    Inspect(236,TEXT("landing"),!bDrone && GetActorEnableCollision() && GetCharacterMovement()->IsMovingOnGround());
    Button(EKeys::F1,238,241);
    Inspect(281,TEXT("overlay-image"),!bHelp && !bSlider);
    Button(EKeys::F1,283,285);
    Button(EKeys::A,289,382);
    Inspect(385,TEXT("guard"),GetActorLocation().Y>-415. && GetActorLocation().Y<-391.);
    // Back away, follow the kerb and enter the gap after the last stanchion.
    Button(EKeys::D,389,396);
    Button(EKeys::W,402,424);
    Inspect(429,TEXT("gap"),GetActorLocation().X>-2017. && GetActorLocation().X<-1874.);
    Button(EKeys::A,431,504);
    Inspect(508,TEXT("wall"),GetActorLocation().Y>-760. && GetActorLocation().Y<-540.);
    if (Sample==516)
    {
        UE_LOG(LogTemp,Display,TEXT("ASTRA_CONTROL_CHECK complete errors=%d"),TestErrors);
        FPlatformMisc::RequestExit(false);
    }
#endif
}
