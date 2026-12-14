#include "RainPlayer.h"
#include "Camera/PlayerCameraManager.h"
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
    // Feed viewport-relative coordinates at the same point as GetMousePosition.
    // Leave the hardware pointer alone. Every button still enters through InputKey.
    Button(EKeys::G,518,520);
    Button(EKeys::LeftMouseButton,524,531);
    if (Sample>=521 && Sample<528) ProbePointer=FVector2D(.372,.793);
    if (Sample>=528 && Sample<538) ProbePointer=FVector2D(.422,.886);
    Inspect(533,TEXT("off-track"),bSlider && !bDragging && Rain>.999f);
    Button(EKeys::LeftMouseButton,538,550);
    if (Sample>=538 && Sample<=550)
        ProbePointer=FVector2D(.42+.016*FMath::Min(Sample-538,10),.886);
    Inspect(544,TEXT("drag"),bDragging && Rain>.39f && Rain<.62f);
    if (Sample>550) ProbePointer=FVector2D(.367,.886);
    Inspect(554,TEXT("release"),!bDragging && FMath::IsNearlyEqual(Rain,.75f,.002f));
    Button(EKeys::MouseScrollDown,556,558);
    Inspect(561,TEXT("wheel"),FMath::IsNearlyEqual(Rain,.70f,.002f));
    Button(EKeys::Escape,564,566);
    Inspect(570,TEXT("dismiss"),!bSlider && !bDragging && !PC->ShouldShowMouseCursor());
    // The longer test starts where the basic check ends, against the shop wall.
    static const bool bNavigation = FParse::Param(FCommandLine::Get(),TEXT("NavigationTrace"));
    if (bNavigation && Sample>=572)
    {
        const auto Axis = [&](const FKey& Key,float Delta)
        {
            auto* Viewport = PC->GetWorld()->GetGameViewport()->Viewport;
            PC->InputKey(FInputKeyEventArgs(Viewport,FInputDeviceId::CreateFromInternalId(0),Key,
                Delta,GetWorld()->GetDeltaSeconds(),1,FPlatformTime::Cycles64()));
        };
        if (Sample==575 || Sample==581)
        {
            const float Sign = Sample==575 ? 1.f : -1.f;
            Axis(EKeys::MouseX,96.f*Sign);
            Axis(EKeys::MouseY,72.f*Sign);
        }
        const FRotator Aim = PC->GetControlRotation().GetNormalized();
        const FVector Here = GetActorLocation();
        const FVector Eye = PC->PlayerCameraManager->GetCameraLocation();
        if (Sample==579 || Sample==585 || Sample==650 || (Sample>=715 && Sample<=753))
            UE_LOG(LogTemp,Display,TEXT("ASTRA_NAV tick=%d yaw=%.3f pitch=%.3f z=%.3f eye=%.3f"),
                Sample,Aim.Yaw,Aim.Pitch,Here.Z,Eye.Z);
        Inspect(579,TEXT("look"),Aim.Yaw>4. && Aim.Pitch>2. && Aim.Yaw<24. && Aim.Pitch<22.);
        Inspect(585,TEXT("straight"),FMath::Abs(Aim.Yaw-2.)<.15 && FMath::Abs(Aim.Pitch)<.15);
        Button(EKeys::Tab,587,589);
        Button(EKeys::LeftShift,591,612);
        Button(EKeys::SpaceBar,592,606);
        Inspect(608,TEXT("climb"),bDrone && Here.Z>1750.);
        Button(EKeys::A,616,636);
        Inspect(645,TEXT("over-shop"),bDrone && Here.Y<-1150.);
        Button(EKeys::Tab,646,648);
        Inspect(657,TEXT("fallback"),!bDrone && GetActorEnableCollision() &&
            GetCharacterMovement()->IsMovingOnGround() && FVector::Dist(Here,LastStreet)<3.);
        Button(EKeys::Tab,660,662);
        Button(EKeys::D,666,684);
        Button(EKeys::LeftShift,692,751);
        Button(EKeys::E,694,707);
        Inspect(713,TEXT("over-road"),bDrone && Here.Y>-350. && Here.Y<350. && Here.Z>1850.);
        Button(EKeys::Q,715,748);
        if (Sample>=715 && Sample<=753 && Eye.Z<16.) ++TestErrors;
        Inspect(750,TEXT("low-flight"),bDrone && Eye.Z>=16. && Eye.Z<95.);
        Button(EKeys::Tab,756,758);
        Inspect(772,TEXT("road"),!bDrone && GetCharacterMovement()->IsMovingOnGround() &&
            FMath::Abs(Here.Y)<350. && Here.Z>87. && Here.Z<96.);
        Button(EKeys::S,774,798);
        Inspect(808,TEXT("back"),Here.X<LastStreet.X-140. && !bDrone && GetActorEnableCollision());
    }
    if (Sample==(bNavigation ? 813 : 575))
    {
        UE_LOG(LogTemp,Display,TEXT("ASTRA_CONTROL_CHECK complete errors=%d"),TestErrors);
        FPlatformMisc::RequestExit(false);
    }
#endif
}
