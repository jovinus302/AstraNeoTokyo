#include "RainPlayer.h"
#include "RenderSlate.h"
#include "Camera/PlayerCameraManager.h"
#include "CineCameraComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "InputKeyEventArgs.h"
#include "LevelSequence.h"
#include "LevelSequenceActor.h"
#include "LevelSequencePlayer.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"
#include "MoviePipelineAntiAliasingSetting.h"
#include "MoviePipelineDeferredPasses.h"
#include "MoviePipelineGameOverrideSetting.h"
#include "MoviePipelineMP4EncoderOutput.h"
#include "MoviePipelineOutputSetting.h"
#include "MoviePipelinePrimaryConfig.h"
#include "MoviePipelineQueueEngineSubsystem.h"
#include "UnrealClient.h"

namespace RainFilm
{
    constexpr int32 Length = 1440;

    template<class T>
    T* Setting(UMoviePipelinePrimaryConfig* Config)
    {
        return Cast<T>(Config->FindOrAddSettingByClass(T::StaticClass()));
    }

    UMoviePipelineQueueEngineSubsystem* Queue()
    {
        return GEngine ? GEngine->GetEngineSubsystem<UMoviePipelineQueueEngineSubsystem>() : nullptr;
    }
}

// Exercise the same input and callback paths that an interactive session uses.
void ARainWalker::ProbeFilm(APlayerController* PC)
{
#if !UE_BUILD_SHIPPING
    ++Sample;
    if (Sample<0) return;
    auto Key = [&](FKey Button,bool Down)
    {
        PC->InputKey(FInputKeyEventArgs(PC->GetWorld()->GetGameViewport()->Viewport,
            FInputDeviceId::CreateFromInternalId(0),Button,Down?IE_Pressed:IE_Released,
            Down?1.f:0.f,false,FPlatformTime::Cycles64()));
    };
    auto Shot = [&](const TCHAR* Prefix,int32 Index)
    {
        const FString File = CapturePath/FString::Printf(TEXT("%s%04d.png"),Prefix,Index);
        FScreenshotRequest::RequestScreenshot(File,false,false,false);
    };
    const bool Render = Check==TEXT("Render");
    const bool Flight = Check==TEXT("Reel");
    const bool Interrupt = Render && FParse::Param(FCommandLine::Get(),TEXT("AbortRender"));
    const bool Retry = Interrupt && FParse::Param(FCommandLine::Get(),TEXT("RetryRender"));
    const int32 FinalTake = Retry ? 3 : 2;
    if (Flight)
    {
        if (Sample==0 || Sample==2) Key(EKeys::Tab,Sample==0);
        if (Sample==4 || Sample==33) Key(EKeys::E,Sample==4);
    }
    const int32 Trigger = Flight ? 48 : 2;
    if (Sample==Trigger || Sample==Trigger+1) Key(Render ? EKeys::R : EKeys::P,Sample==Trigger);
    if (InFilm())
    {
        const int32 Since = Sample-MovieStart;
        if (Since>=1 && Since%24==4)
        {
            FVector At;
            FRotator Aim;
            PC->PlayerCameraManager->GetCameraViewPoint(At,Aim);
            UE_LOG(LogTemp,Display,TEXT("ASTRA_SHOT tick=%d time=%.4f xyz=%.2f,%.2f,%.2f pitch=%.2f yaw=%.2f fov=%.2f"),
                Since,FilmSeconds(),At.X*.01,At.Y*.01,At.Z*.01,Aim.Pitch,Aim.Yaw,PC->PlayerCameraManager->GetFOVAngle());
            if (const AActor* ActiveCamera = PC->GetViewTarget())
            {
                if (const auto* ShotLens = ActiveCamera->FindComponentByClass<UCineCameraComponent>())
                {
                    UE_LOG(LogTemp,Display,TEXT("ASTRA_LENS tick=%d time=%.4f focus_cm=%.3f fstop=%.4f mm=%.3f"),
                        Since,FilmSeconds(),ShotLens->CurrentFocusDistance,ShotLens->CurrentAperture,ShotLens->CurrentFocalLength);
                }
            }
            if (!bRendering)
            {
                Shot(TakeCount==1?TEXT(""):TEXT("replay-"),ViewIndex++);
                if (Since==28 && At.Z>160.) ++TestErrors;
            }
        }
        if (bRendering && Since==74 && FParse::Param(FCommandLine::Get(),TEXT("ProgressCapture")))
            FScreenshotRequest::RequestScreenshot(CapturePath/TEXT("monitor.png"),true,false,false);
        if ((bRendering && Interrupt && TakeCount==1 && Since==83) || (!bRendering && (Flight || TakeCount>1) && Since==48))
            Key(EKeys::Escape,true);
    }
    if (MovieFinish>=0)
    {
        const int32 After = Sample-MovieFinish;
        if (After==1 && bCancel) Key(EKeys::Escape,false);
        if (After==6)
        {
            const bool Finish = (TakeCount==1 && !Flight && !Interrupt) || (TakeCount==2 && Retry);
            const bool Expected = Finish ? bLastFilmSuccess : (bCancel && !bLastFilmSuccess);
            const bool Restored = PC->GetViewTarget()==this && bDrone==Flight &&
                PC->GetControlRotation().Equals(ReturnAim,.5);
            if (!Expected || !Restored) ++TestErrors;
            UE_LOG(LogTemp,Display,TEXT("ASTRA_BACK take=%d expected=%d restored=%d mode=%d"),TakeCount,Expected,Restored,bDrone);
            Shot(TEXT("return-"),TakeCount);
        }
        if (TakeCount<FinalTake && After==12) Key(Retry && TakeCount==1?EKeys::R:EKeys::P,true);
        if (TakeCount==FinalTake && After==12)
        {
            UE_LOG(LogTemp,Display,TEXT("ASTRA_MOVIE_CHECK complete errors=%d"),TestErrors);
            FPlatformMisc::RequestExit(false);
        }
    }
    if (TakeCount>1 && Sample==MovieStart+1) Key(Retry && TakeCount==2?EKeys::R:EKeys::P,false);
    if (Sample>14500 || (!InFilm() && Sample>Trigger+150 && TakeCount==0))
    {
        UE_LOG(LogTemp,Error,TEXT("ASTRA_MOVIE_CHECK timeout"));
        FPlatformMisc::RequestExit(false);
    }
#endif
}

float ARainWalker::FilmSeconds() const
{
    // The runtime executor owns its own level sequence actor while the job runs.
    const ALevelSequenceActor* Active = Playback;
    if (bRendering)
    {
        for (TActorIterator<ALevelSequenceActor> It(GetWorld());It;++It)
        {
            if (It->GetSequence()==Journey) { Active = *It; break; }
        }
    }
    if (IsValid(Active) && Active->GetSequencePlayer())
        return FMath::Clamp(float(Active->GetSequencePlayer()->GetCurrentTime().AsSeconds()),0.f,60.f);
    return 0.f;
}

void ARainWalker::FilmError(const FString& Reason)
{
    UE_LOG(LogTemp,Error,TEXT("ASTRA_FILM_ERROR %s"),*Reason);
    FilmNote = Reason;
    FilmNoteTime = 10.f;
    ReturnToStreet(false);
}

void ARainWalker::StartFilm(APlayerController* PC,bool Render)
{
    if (InFilm()) return;
    ReturnAim = PC->GetControlRotation();
    GetCharacterMovement()->StopMovementImmediately();
    SetSlider(PC,false);
    bHelp = false;
    bCancel = false;
    bLastFilmSuccess = false;
    FilmNoteTime = 0.f;
    MovieStart = Sample;
    MovieFinish = -1;
    ViewIndex = 0;
    ++TakeCount;
    if (!Journey)
        Journey = LoadObject<ULevelSequence>(nullptr,TEXT("/Game/Astra/Film/LastTrain.LastTrain"));
    if (!Journey) { FilmError(TEXT("Last Train sequence unavailable")); return; }

    if (!Render)
    {
        FMovieSceneSequencePlaybackSettings Options;
        Options.FinishCompletionStateOverride = EMovieSceneCompletionModeOverride::ForceRestoreState;
        ALevelSequenceActor* Rig = nullptr;
        ULevelSequencePlayer* Player = ULevelSequencePlayer::CreateLevelSequencePlayer(this,Journey,Options,Rig);
        if (!Player || !Rig) { FilmError(TEXT("Could not create camera player")); return; }
        Playback = Rig;
        bPlaying = true;
        Player->OnFinished.AddDynamic(this,&ARainWalker::OnFilmEnd);
        Player->Play();
        UE_LOG(LogTemp,Display,TEXT("ASTRA_FILM_PLAY take=%d length=%.3f"),TakeCount,
            Player->GetDuration().AsSeconds());
        return;
    }

    using namespace RainFilm;
    auto* System = Queue();
    if (!System || System->IsRendering()) { FilmError(TEXT("Render queue unavailable or busy")); return; }
    const FString Folder = bFilmProbe ? CapturePath : FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Movies"));
    if (!IFileManager::Get().MakeDirectory(*Folder,true)) { FilmError(TEXT("Cannot create the movie directory")); return; }
    const FString Base = bFilmProbe ? TEXT("Astra_RainLine") : FString::Printf(TEXT("LastTrain_%s"),*FDateTime::Now().ToString(TEXT("%Y%m%d_%H%M%S")));
    FString Take = Base;
    for (int32 N=2; IFileManager::Get().FileExists(*(Folder/(Take+TEXT(".mp4")))) ||
         IFileManager::Get().FileExists(*(Folder/(Take+TEXT(".mp4.partial")))); ++N)
        Take = FString::Printf(TEXT("%s_%02d"),*Base,N);
    ExportPath = Folder/(Take+TEXT(".mp4"));

    auto* Job = System->AllocateJob(Journey);
    if (!Job || !Job->GetConfiguration()) { FilmError(TEXT("Could not allocate movie job")); return; }
    // The engine subsystem's outer is the engine, so AllocateJob can leave Map empty.
    Job->Map = FSoftObjectPath(GetWorld());
    auto* Config = Job->GetConfiguration();
    auto* Out = Setting<UMoviePipelineOutputSetting>(Config);
    auto* Frames = Setting<UMoviePipelineDeferredPassBase>(Config);
    auto* Encoder = Setting<UMoviePipelineMP4EncoderOutput>(Config);
    auto* AA = Setting<UMoviePipelineAntiAliasingSetting>(Config);
    auto* Override = Setting<UMoviePipelineGameOverrideSetting>(Config);
    if (!(Out && Frames && Encoder && AA && Override))
    {
        FilmError(TEXT("Movie Render Queue settings unavailable"));
        return;
    }
    // A 6 GB adapter cannot afford MRQ's implicit switch to cinema scalability,
    // pinned textures, maximum shadows and forced LOD 0 on top of the 4K target.
    Override->SetIsEnabled(false);
    Override->bCinematicQualitySettings = false;
    Override->TextureStreaming = EMoviePipelineTextureStreamingMethod::None;
    Override->bUseLODZero = false;
    Override->bDisableHLODs = false;
    Override->bUseHighQualityShadows = false;
    Override->bOverrideViewDistanceScale = false;
    Override->bFlushStreamingManagers = false;
    Override->bDisableGPUTimeout = false;
    Override->SoftGameModeOverride = nullptr;

    Out->OutputDirectory.Path = Folder;
    Out->FileNameFormat = Take;
    Out->bOverrideExistingOutput = false;
    Out->bAutoVersion = false;
    Out->OutputResolution = FIntPoint(3840,2160);
    Out->bUseCustomFrameRate = true;
    Out->OutputFrameRate = FFrameRate(24,1);
    Out->bUseCustomPlaybackRange = false;
    if (bFilmProbe)
    {
        int32 First = 0, Count = Length;
        FParse::Value(FCommandLine::Get(),TEXT("FirstFrame="),First);
        FParse::Value(FCommandLine::Get(),TEXT("MovieFrames="),Count);
        if (First!=0 || Count!=Length)
        {
            Out->bUseCustomPlaybackRange = true;
            Out->CustomStartFrame = FMath::Clamp(First,0,Length-1);
            Out->CustomEndFrame = FMath::Min(Length,Out->CustomStartFrame+FMath::Clamp(Count,1,Length));
        }
    }
    AA->SpatialSampleCount = 1;
    // Five evenly spaced time samples across the 72 degree shutter. At 4K,
    // TAA leaves more of the 6 GB board available for MRQ and the encoder.
    int32 Temporal = 5;
    if (bFilmProbe) FParse::Value(FCommandLine::Get(),TEXT("MovieSamples="),Temporal);
    AA->TemporalSampleCount = FMath::Clamp(Temporal,1,8);
    AA->EngineWarmUpCount = 32;
    AA->RenderWarmUpCount = 8;
    AA->bRenderWarmUpFrames = true;
    AA->bUseCameraCutForWarmUp = false;
    AA->bOverrideAntiAliasing = true;
    AA->AntiAliasingMethod = AAM_TemporalAA;
    if (bFilmProbe && FParse::Param(FCommandLine::Get(),TEXT("MovieTSR"))) AA->AntiAliasingMethod = AAM_TSR;
    if (bFilmProbe && FParse::Param(FCommandLine::Get(),TEXT("MovieNoAA"))) AA->AntiAliasingMethod = AAM_None;
    Encoder->bIncludeAudio = PrepareFilmSound();
    UE_LOG(LogTemp,Display,TEXT("ASTRA_MIX include=%d"),Encoder->bIncludeAudio);
    Encoder->ConstantRateFactor = 17;

    bRendering = true;
    EncodingJob = Job;
    System->SetConfiguration(URenderSlate::StaticClass(),false);
    UE_LOG(LogTemp,Display,TEXT("ASTRA_SHUTTER temporal=%d AA=%d"),AA->TemporalSampleCount,int32(AA->AntiAliasingMethod));
    System->OnRenderFinished.AddUniqueDynamic(this,&ARainWalker::OnExportEnd);
    UE_LOG(LogTemp,Display,TEXT("ASTRA_EXPORT_START %dx%d output=%s"),
        Out->OutputResolution.X,Out->OutputResolution.Y,*ExportPath);
    System->RenderJob(Job);
}

void ARainWalker::ExitFilm()
{
    if (bCancel) return;
    bCancel = true;
    if (bPlaying)
    {
        if (Playback && Playback->GetSequencePlayer()) Playback->GetSequencePlayer()->Stop();
        ReturnToStreet(false);
    }
    else if (bRendering)
    {
        auto* System = RainFilm::Queue();
        if (System && System->GetActiveExecutor()) System->GetActiveExecutor()->CancelAllJobs();
    }
}

void ARainWalker::OnFilmEnd()
{
    ReturnToStreet(true);
}

void ARainWalker::OnExportEnd(FMoviePipelineOutputData Results)
{
    if (auto* System = RainFilm::Queue())
        System->OnRenderFinished.RemoveDynamic(this,&ARainWalker::OnExportEnd);
    const int64 Size = IFileManager::Get().FileSize(*ExportPath);
    const bool Complete = Results.bSuccess && !bCancel && Size>0;
    if (!Complete && Size>=0)
    {
        const FString Incomplete = ExportPath+TEXT(".partial");
        const bool Renamed = IFileManager::Get().Move(*Incomplete,*ExportPath,false);
        UE_LOG(LogTemp,Display,TEXT("ASTRA_INCOMPLETE renamed=%d path=%s"),Renamed,*Incomplete);
    }
    RestoreFilmSound();
    EncodingJob = nullptr;
    UE_LOG(LogTemp,Display,TEXT("ASTRA_EXPORT_END ok=%d bytes=%lld shots=%d %s"),
        Complete,Size,Results.ShotData.Num(),*ExportPath);
    FilmNote = Complete ? TEXT("Saved    /    Saved/Movies/")+FPaths::GetCleanFilename(ExportPath)
                        : (bCancel ? TEXT("Render cancelled") : TEXT("Render failed. See Saved/Logs/Astra.log"));
    FilmNoteTime = 10.f;
    ReturnToStreet(Complete);
}

void ARainWalker::ReturnToStreet(bool Succeeded)
{
    if (IsValid(Playback))
    {
        if (auto* Player = Playback->GetSequencePlayer())
            Player->OnFinished.RemoveDynamic(this,&ARainWalker::OnFilmEnd);
        Playback->Destroy();
        Playback = nullptr;
    }
    bPlaying = bRendering = false;
    if (auto* PC = Cast<APlayerController>(Controller))
    {
        PC->SetViewTarget(this);
        PC->SetControlRotation(ReturnAim);
        if (PC->PlayerCameraManager) PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    }
    bLastFilmSuccess = Succeeded;
    MovieFinish = Sample;
    PromptAge = 2.5f;
    UE_LOG(LogTemp,Display,TEXT("ASTRA_FILM_RETURN take=%d complete=%d cancel=%d elapsed=%d"),
        TakeCount,Succeeded,bCancel,Sample-MovieStart);
}
