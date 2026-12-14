#include "RainPlayer.h"
#include "RainDistrict.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Engine/GameViewportClient.h"
#include "Widgets/SWindow.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformFileManager.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"
#include "ProfilingDebugging/CsvProfiler.h"
#include "UnrealClient.h"

ARainMode::ARainMode()
{
    DefaultPawnClass = ARainWalker::StaticClass();
    HUDClass = ARainHUD::StaticClass();
}

ARainWalker::ARainWalker()
{
    PrimaryActorTick.bCanEverTick = true;
    GetCapsuleComponent()->InitCapsuleSize(29.f,88.f);
    Lens = CreateDefaultSubobject<UCameraComponent>(TEXT("Street camera"));
    Lens->SetupAttachment(GetCapsuleComponent());
    Lens->SetRelativeLocation(FVector(0.,0.,72.));
    Lens->bUsePawnControlRotation = true;
    Lens->FieldOfView = 78.f;
    GetCharacterMovement()->MaxWalkSpeed = 212.f;
    GetCharacterMovement()->MaxAcceleration = 1050.f;
    GetCharacterMovement()->BrakingDecelerationWalking = 1090.f;
    GetCharacterMovement()->BrakingDecelerationFlying = 1220.f;
    GetCharacterMovement()->bRunPhysicsWithNoController = false;
    GetCharacterMovement()->MaxStepHeight = 31.f;
    bUseControllerRotationYaw = true;
}

void ARainWalker::BeginPlay()
{
    Super::BeginPlay();
    LastStreet = GetActorLocation();
    const TCHAR* Args = FCommandLine::Get();
    FParse::Value(Args,TEXT("AstraCheck="),Check);
    FParse::Value(Args,TEXT("Rain="),Rain);
    SetRain(Rain);
    if (IsChecking())
    {
        FParse::Value(Args,TEXT("CapturePath="),CapturePath);
        if (CapturePath.IsEmpty()) CapturePath = FPaths::ProjectSavedDir()/TEXT("Review")/Check;
        CapturePath = FPaths::ConvertRelativePathToFull(CapturePath);
        IFileManager::Get().MakeDirectory(*CapturePath,true);
        FParse::Value(Args,TEXT("Warm="),PauseFrames);
        FParse::Value(Args,TEXT("Frames="),CheckDuration);
        FParse::Value(Args,TEXT("AstraDuration="),BenchSeconds);
        if (Check==TEXT("Still"))
        {
            FParse::Value(Args,TEXT("EyeX="),StillPoint.X);
            FParse::Value(Args,TEXT("EyeY="),StillPoint.Y);
            FParse::Value(Args,TEXT("EyeZ="),StillPoint.Z);
            FParse::Value(Args,TEXT("EyePitch="),StillDirection.Pitch);
            FParse::Value(Args,TEXT("EyeYaw="),StillDirection.Yaw);
            FParse::Value(Args,TEXT("EyeFOV="),StillFOV);
            CheckDuration = FParse::Param(Args,TEXT("Burst")) ? FMath::Max(1,CheckDuration) : 1;
        }
        Sample = -FMath::Max(2,PauseFrames);
#if !UE_BUILD_SHIPPING
        bFilmProbe = Check==TEXT("Film") || Check==TEXT("Render") || Check==TEXT("Reel");
        bTestControls = Check==TEXT("Controls") || bFilmProbe;
#endif
        UE_LOG(LogTemp,Display,TEXT("ASTRA_CHECK %s :: %s"),*Check,*CapturePath);
    }
    UE_LOG(LogTemp,Display,TEXT("ASTRA_READY player at %s rain %.2f"),*GetActorLocation().ToString(),Rain);
}

void ARainWalker::ToggleFlight(APlayerController* PC)
{
    UCharacterMovementComponent* Move = GetCharacterMovement();
    Move->StopMovementImmediately();
    bDrone = !bDrone;
    if (bDrone)
    {
        LastStreet = GetActorLocation();
        Move->SetMovementMode(MOVE_Flying);
        SetActorEnableCollision(false);
    }
    else
    {
        // Use a surface below the drone when it is safe. Over roofs return to the last walk point.
        FVector Desired = LastStreet;
        const FVector Above(GetActorLocation().X,GetActorLocation().Y,400.);
        FHitResult Hit;
        const FCollisionQueryParams Query(SCENE_QUERY_STAT(AstraLanding),false,this);
        bool WithinStreet = true;
        for (TActorIterator<ARainDistrict> It(GetWorld());It;++It)
        {
            const int32 Rings = It->DistrictRings;
            WithinStreet = FMath::Abs(Above.X)<(Rings+.5)*8000.+341. && FMath::Abs(Above.Y)<(Rings+1)*6400.-466.;
        }
        if (WithinStreet && GetWorld()->LineTraceSingleByChannel(Hit,Above,Above-FVector(0,0,500.),ECC_Visibility,Query) && Hit.ImpactPoint.Z<35.)
        {
            const FVector Try = Hit.ImpactPoint + FVector(0,0,93.);
            if (!GetWorld()->OverlapBlockingTestByChannel(Try,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(29.f,88.f),Query))
            {
                Desired = Try;
            }
        }
        SetActorLocation(Desired,false,nullptr,ETeleportType::TeleportPhysics);
        SetActorEnableCollision(true);
        Move->SetMovementMode(MOVE_Walking);
    }
    PromptAge = 2.6f;
    UE_LOG(LogTemp,Display,TEXT("ASTRA_MODE %s at %s"),bDrone ? TEXT("drone") : TEXT("walk"),*GetActorLocation().ToString());
}

void ARainWalker::SetSlider(APlayerController* PC, bool Enabled)
{
    bSlider = Enabled;
    bDragging = false;
    PC->SetShowMouseCursor(bSlider);
    if (bSlider)
    {
        FInputModeGameAndUI Mode;
        Mode.SetHideCursorDuringCapture(false);
        Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
        PC->SetInputMode(Mode);
    }
    else PC->SetInputMode(FInputModeGameOnly());
}

void ARainWalker::SetRain(float Value)
{
    Rain = FMath::Clamp(Value,0.f,1.f);
    for (TActorIterator<ARainLight> It(GetWorld());It;++It)
    {
        It->SetSpray(Rain);
        It->Haze->SetFogDensity(FMath::Lerp(.041f,.127f,Rain));
        It->Haze->SetVolumetricFogExtinctionScale(FMath::Lerp(.53f,1.42f,Rain));
    }
}

void ARainWalker::Tick(float Dt)
{
    Super::Tick(Dt);
    if (IsChecking())
    {
        UpdateCheck(Dt);
        return;
    }
    APlayerController* PC = Cast<APlayerController>(Controller);
    if (!PC || !PC->IsLocalController()) return;
    if (bFilmProbe) ProbeFilm(PC);
    else if (bTestControls) ProbeControls(PC);
    auto Press = [&](const FKey& Key) { return PC->WasInputKeyJustPressed(Key); };
    auto Held = [&](const FKey& Key) { return PC->IsInputKeyDown(Key); };
    PromptAge += Dt;
    FilmNoteTime -= Dt;
    if (InFilm())
    {
        // MRQ disables the viewport at the beginning of each frame. Let
        // the player's cancel key through while gameplay is suspended.
        if (bRendering && GetWorld()->GetGameViewport())
        {
            if (TSharedPtr<SWindow> Window = GetWorld()->GetGameViewport()->GetWindow())
                Window->SetAcceptsInput(true);
        }
        if (Press(EKeys::Escape) || (bPlaying && Press(EKeys::P))) ExitFilm();
        return;
    }
    if (Press(EKeys::P) || Press(EKeys::R))
    {
        StartFilm(PC,Press(EKeys::R));
        return;
    }

    if (Press(EKeys::F1))
    {
        PC->ConsoleCommand(TEXT("stat gpu"));
        UE_LOG(LogTemp,Display,TEXT("ASTRA_TOGGLE_GPU"));
    }
    if (Press(EKeys::H)) bHelp = !bHelp;
    if (Press(EKeys::G)) SetSlider(PC,!bSlider);
    if (Press(EKeys::Escape))
    {
        if (bSlider) SetSlider(PC,false);
        else if (bHelp) bHelp = false;
        else UKismetSystemLibrary::QuitGame(this,PC,EQuitPreference::Quit,false);
        return;
    }
    if (Press(EKeys::Tab)) ToggleFlight(PC);
    const int32 Nudge = (Held(EKeys::RightBracket)?1:0)-(Held(EKeys::LeftBracket)?1:0);
    if (Nudge)
    {
        SetRain(Rain+Nudge*Dt*.52f);
        PromptAge = 3.2f;
    }
    if (bSlider)
    {
        int32 W=0,H=0;
        float X=0.f,Y=0.f;
        PC->GetViewportSize(W,H);
        bool Visible = PC->GetMousePosition(X,Y);
#if !UE_BUILD_SHIPPING
        if (bTestControls && ProbePointer.X>=0.)
        {
            X = float(ProbePointer.X*W);
            Y = float(ProbePointer.Y*H);
            Visible = true;
        }
#endif
        if (!Held(EKeys::LeftMouseButton)) bDragging = false;
        if (Visible && W>0 && H>0)
        {
            if (Press(EKeys::LeftMouseButton) && FMath::Abs(Y-.886f*H)<.038f*H && FMath::Abs(X-.5f*W)<.177f*W)
                bDragging = true;
            if (bDragging) SetRain((X/W-.34f)/.32f);
        }
        if (Press(EKeys::MouseScrollUp)) SetRain(Rain+.05f);
        if (Press(EKeys::MouseScrollDown)) SetRain(Rain-.05f);
        return;
    }

    float MX=0.f,MY=0.f;
    PC->GetInputMouseDelta(MX,MY);
    FRotator Rot = PC->GetControlRotation();
    Rot.Yaw += MX*1.67;
    Rot.Pitch = FMath::Clamp(FRotator::NormalizeAxis(Rot.Pitch)+MY*1.67,-88.,88.);
    Rot.Roll = 0.;
    PC->SetControlRotation(Rot);

    const bool Fast = Held(EKeys::LeftShift) || Held(EKeys::RightShift);
    UCharacterMovementComponent* Move = GetCharacterMovement();
    Move->MaxWalkSpeed = Fast ? 439.f : 212.f;
    Move->MaxFlySpeed = Fast ? 5040.f : 882.f;
    Move->MaxAcceleration = bDrone ? (Fast ? 15700.f : 3980.f) : 1050.f;
    Move->BrakingDecelerationFlying = Fast ? 17400.f : 4900.f;
    FRotator Forward = Rot;
    if (!bDrone) Forward.Pitch = 0.;
    const FVector Right = FRotationMatrix(Rot).GetUnitAxis(EAxis::Y);
    AddMovementInput(Forward.Vector(),float(Held(EKeys::W))-float(Held(EKeys::S)));
    AddMovementInput(Right,float(Held(EKeys::D))-float(Held(EKeys::A)));
    if (bDrone)
    {
        // Protect the lens at pavement level while keeping noclip for street-to-roof flight.
        const FVector P = GetActorLocation();
        if (P.Z< -38.)
        {
            SetActorLocation(FVector(P.X,P.Y,-38.),false,nullptr,ETeleportType::TeleportPhysics);
            Move->Velocity.Z = FMath::Max(0.,Move->Velocity.Z);
        }
        const bool Descend = P.Z> -37. && (Held(EKeys::LeftControl) || Held(EKeys::Q));
        AddMovementInput(FVector::UpVector,float(Held(EKeys::SpaceBar)||Held(EKeys::E))-float(Descend));
    }
    else if (GetActorLocation().Z < -240.)
    {
        SetActorLocation(LastStreet,false,nullptr,ETeleportType::TeleportPhysics);
    }
}

void ARainWalker::UpdateCheck(float Dt)
{
    ++Sample;
    if (Sample<0) return;
    if (Check==TEXT("Bench"))
    {
#if CSV_PROFILER
        auto* Profiler = FCsvProfiler::Get();
        if (Sample==0)
        {
            UE_LOG(LogTemp,Display,TEXT("ASTRA_BENCH_START"));
            Profiler->BeginCapture(-1,CapturePath,TEXT("RainLine.csv"));
        }
        if (Elapsed<BenchSeconds)
        {
            Elapsed += Dt;
            if (Elapsed>=BenchSeconds)
            {
                Profiler->EndCapture();
                UE_LOG(LogTemp,Display,TEXT("ASTRA_BENCH_FINISH %d ticks %.3f seconds"),Sample,Elapsed);
                ViewIndex = Sample;
            }
        }
        else if (Sample>ViewIndex+18 && !Profiler->IsWritingFile() && !Profiler->IsEndCapturePending())
        {
            FPlatformMisc::RequestExit(false);
        }
#else
        UE_LOG(LogTemp,Error,TEXT("Bench requires a Development build with CSV profiling."));
        FPlatformMisc::RequestExit(false);
#endif
        return;
    }
    const bool Gallery = Check==TEXT("Gallery") || Check==TEXT("District");
    if (Gallery)
    {
        CheckDuration = 11*52;
        ViewIndex = FMath::Min(Sample/52,10);
    }
    if (Sample<CheckDuration && (!Gallery || Sample%52==49))
    {
        const FString File = CapturePath/FString::Printf(TEXT("%04d.png"),Gallery?ViewIndex:Sample);
        FScreenshotRequest::RequestScreenshot(File,false,false,false);
    }
    if (Sample>CheckDuration+4)
    {
        UE_LOG(LogTemp,Display,TEXT("ASTRA_CAPTURE_COMPLETE %s %d"),*Check,CheckDuration);
        FPlatformMisc::RequestExit(false);
    }
}

void ARainWalker::CheckCamera(FMinimalViewInfo& Result) const
{
    const double T = FMath::Clamp(static_cast<double>(Sample)/FMath::Max(1,CheckDuration-1),0.,1.);
    if (Check==TEXT("Street"))
    {
        Result.Location = FMath::Lerp(FVector(-2400,-170,142),FVector(-1400,-70,166),T);
        Result.Rotation = FRotator(4,2,0);
        Result.FOV = 78.f;
    }
    else if (Check==TEXT("Air"))
    {
        Result.Location = FMath::Lerp(FVector(-3600,100,3400),FVector(-1800,-100,4600),T);
        Result.Rotation = FRotator(-38,1,0);
        Result.FOV = 80.f;
    }
    else if (Check==TEXT("Gallery") || Check==TEXT("District"))
    {
        struct FPicture { FVector Eye; FRotator Rotation; float LensAngle; };
        static const FPicture Pictures[] = {
            {{-24.,-1.7,1.42},{4,2,0},78},
            {{-21.71,-2.42,.23},{.92,5.,0},71},
            {{-18.3,4.8,1.63},{1.2,34.,0},74},
            {{-19.4,-5.68,1.57},{-.3,-18.,0},67},
            {{-5.8,.24,1.73},{58,6,0},85},
            {{.21,-6.67,1.62},{3,-89,0},80},
            {{9.74,2.12,1.28},{6,-7,0},77},
            {{31.,-1.77,.77},{3.,183.,0},79},
            {{-26.,.4,39.6},{-38,1,0},80},
            {{16.,-1.,137.},{-31,-14,0},83},
            {{-37.,0.,314.},{-21.,26.,0},83}
        };
        static const FPicture District[] = {
            {{38.3,2.8,1.42},{8.,98.,0},76},
            {{34.7,12.35,12.3},{-1.,79.,0},84},
            {{88.,66.,1.58},{4.,163.,0},71},
            {{80.12,54.6,1.79},{3.,-89.,0},78},
            {{153.3,-64.,1.59},{1.,-3.,0},77},
            {{-37.04,3.11,2.34},{9.,-116.,0},87},
            {{8.19,32.08,1.67},{4.,7.,0},73},
            {{0.,2.,93.},{-13.,-33.,0},82},
            {{42.7,-1.4,247.},{-31.,92.,0},76},
            {{-55.,-2.1,302.},{-4.7,21.,0},73},
            {{-110.,-75.,385.},{-35.,39.,0},74}
        };
        static_assert(UE_ARRAY_COUNT(Pictures)==UE_ARRAY_COUNT(District) && UE_ARRAY_COUNT(District)==11);
        const FPicture& Shot = Check==TEXT("District") ? District[ViewIndex] : Pictures[ViewIndex];
        Result.Location = Shot.Eye*100.;
        Result.Rotation = Shot.Rotation;
        Result.FOV = Shot.LensAngle;
    }
    else if (Check==TEXT("Bench"))
    {
        // Piecewise linear positions, physically timed along the same route on all adapters.
        struct FBeat { double T; FVector Position; FRotator Aim; };
        static const FBeat Path[] = {
            {0.,{-24,-1.7,1.42},{4,2,0}},
            {.18,{-3,.65,1.61},{2,-12,0}},
            {.37,{21,-.48,1.71},{12,8,0}},
            {.47,{33,.45,3.1},{21,-4,0}},
            {.58,{28,1.78,13.2},{21,-39,0}},
            {.74,{7,0,53},{-32,-18,0}},
            {.88,{-21,-2,156},{-27,8,0}},
            {1.,{-46,0,303},{-21,31,0}}
        };
        const double Time = FMath::Clamp(Elapsed/BenchSeconds,0.f,1.f);
        int32 I = 1;
        while (I<UE_ARRAY_COUNT(Path)-1 && Time>Path[I].T) ++I;
        const FBeat& A=Path[I-1];
        const FBeat& B=Path[I];
        const double K = (Time-A.T)/(B.T-A.T);
        Result.Location = FMath::Lerp(A.Position,B.Position,K)*100.;
        Result.Rotation = FMath::Lerp(A.Aim,B.Aim,K);
        Result.FOV = 78.f;
    }
    else
    {
        Result.Location = StillPoint;
        Result.Rotation = StillDirection;
        Result.FOV = StillFOV;
    }
}

void ARainWalker::CalcCamera(float Dt, FMinimalViewInfo& Result)
{
    Super::CalcCamera(Dt,Result);
    if (IsChecking()) CheckCamera(Result);
    else if (bDrone) Result.Location.Z = FMath::Max(31.,Result.Location.Z);
}

void ARainHUD::DrawHUD()
{
    Super::DrawHUD();
    ARainWalker* P = Cast<ARainWalker>(GetOwningPawn());
    if (!P || !Canvas || P->IsChecking()) return;
    const float W = Canvas->SizeX, H = Canvas->SizeY;
    const float Scale = FMath::Clamp(FMath::Min(W/1490.f,H/921.f),.78f,2.8f);
    const FLinearColor Ice(.41f,.91f,.97f);
    const FLinearColor Paper(.83f,.88f,.89f);
    const FLinearColor Dark(.006f,.012f,.023f,.89f);
    auto Label = [&](const FString& Str,float X,float Y,float Mult,FLinearColor Tint)
    {
        DrawText(Str,Tint,X,Y,GEngine->GetMediumFont(),Scale*Mult,false);
    };

    if (P->InFilm()) return;
    auto Align = [&](const FString& Str,float X,float Y,float Mult,FLinearColor Tint,float Anchor=1.f)
    {
        float Width=0.f,Height=0.f;
        GetTextSize(Str,Width,Height,GEngine->GetMediumFont(),Mult*Scale);
        Label(Str,X-Width*Anchor,Y,Mult,Tint);
    };
    const FLinearColor Mist(.431f,.543f,.632f);
    if (P->FilmNoteTime>0.f && !P->HasWeatherPanel())
    {
        DrawRect(Dark,34*Scale,H-132*Scale,606*Scale,40*Scale);
        Label(P->FilmNote,47*Scale,H-121*Scale,.96f,Ice);
    }
    if (P->HasWeatherPanel())
    {
        DrawRect(Dark,.318f*W,.805f*H,.364f*W,.147f*H);
        Label(TEXT("RAIN"),W*.34f,H*.827f,1.13f,Paper);
        Align(FString::Printf(TEXT("%02d%%"),FMath::RoundToInt(100.f*P->GetRain())),W*.66f,H*.827f,1.13f,Ice);
        Align(TEXT("Drag or scroll     /     G to close"),W*.5f,H*.831f,.91f,Mist,.5f);
        DrawRect(FLinearColor(.108f,.167f,.205f),.34f*W,.885f*H,.32f*W,2.5f*Scale);
        DrawRect(Ice,.34f*W,.885f*H,.32f*W*P->GetRain(),2.5f*Scale);
        for (int32 J=0;J<=8;++J)
        {
            DrawRect(Mist,(.34f+.04f*J)*W,.893f*H,Scale,(J%4?2.f:5.f)*Scale);
        }
        DrawRect(Paper,(.34f+.32f*P->GetRain())*W-3*Scale,.877f*H,6*Scale,.019f*H);
        Label(TEXT("Drizzle"),W*.34f,H*.907f,.95f,Paper);
        Align(TEXT("Downpour"),W*.66f,H*.907f,.95f,Paper);
    }
    if (P->HasHelp())
    {
        DrawRect(Dark,34*Scale,39*Scale,351*Scale,432*Scale);
        DrawRect(Ice,34*Scale,39*Scale,2*Scale,432*Scale);
        Label(TEXT("RAIN LINE"),56*Scale,57*Scale,1.29f,Ice);
        Align(P->IsSurveying()?TEXT("DRONE"):TEXT("WALK"),362*Scale,61*Scale,.93f,Mist);
        float Y = 88.f;
        auto Rule = [&]()
        {
            DrawRect(FLinearColor(.087f,.132f,.173f),56*Scale,Y*Scale,306*Scale,Scale);
            Y+=12.f;
        };
        auto Action = [&](const TCHAR* Keys,const TCHAR* Meaning)
        {
            Label(Keys,56*Scale,Y*Scale,.965f,Ice);
            Label(Meaning,151*Scale,Y*Scale,1.04f,Paper);
            Y+=27.f;
        };
        Rule();
        Action(TEXT("MOUSE"),TEXT("Look around"));
        Action(TEXT("W A S D"),TEXT("Move"));
        Action(TEXT("SHIFT"),TEXT("Move faster"));
        Action(TEXT("TAB"),TEXT("Fly or land"));
        Action(TEXT("Q  /  E"),TEXT("Descend or climb"));
        Rule();
        Action(TEXT("G"),TEXT("Rain slider"));
        Action(TEXT("[   ]"),TEXT("Drizzle to downpour"));
        Action(TEXT("P"),TEXT("Play Last Train   /   60 s"));
        Action(TEXT("R"),TEXT("Render 4K MP4"));
        Rule();
        Action(TEXT("F1"),TEXT("GPU timings"));
        Action(TEXT("H"),TEXT("Hide guide"));
        Action(TEXT("ESC"),TEXT("Stop film, close or exit"));
    }
    else if (P->PromptAge<5.4f && !P->HasWeatherPanel())
    {
        const float A = FMath::Clamp(5.4f-P->PromptAge,0.f,1.f);
        const FString Status = FString::Printf(TEXT("%s      /      RAIN %02d%%      /      H   GUIDE"),
            P->IsSurveying()?TEXT("DRONE"):TEXT("WALK"),FMath::RoundToInt(P->GetRain()*100));
        DrawRect(FLinearColor(.005f,.011f,.024f,.72f*A),34*Scale,H-74*Scale,287*Scale,38*Scale);
        DrawRect(FLinearColor(.39f,.9f,.95f,A),34*Scale,H-74*Scale,2*Scale,38*Scale);
        Label(Status,48*Scale,H-63*Scale,.9f,FLinearColor(.86f,.93f,.98f,A));
    }
}
