#include "RainLife.h"
#include "CityMotion.h"
#include "RainDistrict.h"
#include "RainPlayer.h"
#include "AudioDevice.h"
#include "AudioDeviceManager.h"
#include "AudioThread.h"
#include "Containers/Ticker.h"
#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Sound/SoundWave.h"

namespace RainAudio
{
    struct FVoice
    {
        UAudioComponent* Voice = nullptr;
        float Gain = 0.f;
        float Pitch = 1.f;
        FVector Source = FVector::ZeroVector;
        float LastDistance = 1.e7f;

        void Begin(ARainLife& Owner,const TCHAR* Wave,bool Spatial=false)
        {
            const FString Path=FString::Printf(TEXT("/Game/Astra/Sound/%s.%s"),Wave,Wave);
            USoundWave* Recording=LoadObject<USoundWave>(nullptr,*Path);
            if (!Recording)
            {
                UE_LOG(LogTemp,Error,TEXT("ASTRA_MISSING %s"),*Path);
                return;
            }
            Voice=NewObject<UAudioComponent>(&Owner);
            Voice->SetupAttachment(Owner.GetRootComponent());
            Voice->bAutoActivate=false;
            Voice->bAutoDestroy=false;
            Voice->bAllowSpatialization=Spatial;
            Voice->bIsUISound=false;
            if (Spatial)
            {
                FSoundAttenuationSettings How;
                How.bSpatialize=true;
                How.bAttenuate=false;
                How.bEnableOcclusion=false;
                How.bEnableReverbSend=false;
                Voice->SetAttenuationOverrides(How);
            }
            Voice->SetSound(Recording);
            Voice->SetVolumeMultiplier(0.f);
            Owner.AddInstanceComponent(Voice);
            Voice->RegisterComponent();
            Voice->Play();
        }

        void Mix(float Dt,float Value,float NewPitch=1.f)
        {
            if (!Voice) return;
            float Level=FMath::FInterpTo(Gain,Value,Dt,9.41f);
            if (Value==0.f && Level<.0005f) Level=0.f;
            if (FMath::Abs(Level-Gain)>.00036f || (Level==0.f && Gain!=0.f))
            {
                Gain=Level;
                Voice->SetVolumeMultiplier(Gain);
            }
            const float Rate=FMath::FInterpTo(Pitch,NewPitch,Dt,5.41f);
            if (FMath::Abs(Rate-Pitch)>.00087f)
            {
                Pitch=Rate;
                Voice->SetPitchMultiplier(Pitch);
            }
        }

        // Sample the actual, post-update instance transforms. At a source
        // handover lose level briefly instead of panning a body across town.
        void Track(const FCityMotion& Motion,float Dt,const FName* Models,int32 N,float Reach,float Strength)
        {
            const FVector Ear=Motion.Owner.Eye;
            float D2=FMath::Square(Reach*100.f);
            FVector Closest=FVector::ZeroVector;
            bool Heard=false;
            for (int32 I=0; I<N; ++I)
            {
                if (const FMovingSet* Set=Motion.Moving.Find(Models[I]))
                {
                    for (const FTransform& Body : Set->Before)
                    {
                        const FVector World=Body.GetLocation();
                        const double Dist=FVector::DistSquared(Ear,World);
                        if (Dist<D2)
                        {
                            Closest=World;
                            D2=float(Dist);
                            Heard=true;
                        }
                    }
                }
            }
            if (!Heard || !Voice)
            {
                Mix(Dt,0.f);
                LastDistance=1.e7f;
                return;
            }
            const float Distance=FMath::Sqrt(D2)*.01f;
            const bool Near=FVector::DistSquared(Closest,Source)<FMath::Square(640.);
            const float Rate=Near && LastDistance<Reach ?
                FMath::Clamp((Distance-LastDistance)/FMath::Max(.001f,Dt),-40.f,40.f) : 0.f;
            // During a switch, complete the fade before moving the emitter.
            if (Near || Gain<.023f)
            {
                Source=Closest;
                Voice->SetWorldLocation(Closest);
                const float Range=Distance/Reach;
                const float Level=Strength*FMath::Square(1.f-Range)/(1.f+3.63f*Range);
                Mix(Dt,Level,343.f/(343.f+Rate));
            }
            else Mix(Dt,0.f);
            LastDistance=Distance;
        }
    };
}

struct FRainAcoustics
{
    RainAudio::FVoice Water, Runoff, Traffic, Wind, Counter, Tyres, Trains, Flyers;
    bool bSuspended = false;
    bool bTrace = false;
    float Clock=0.f;

    void Start(ARainLife& Scene)
    {
        Water.Begin(Scene,TEXT("Rain"));
        Runoff.Begin(Scene,TEXT("Eaves"));
        Traffic.Begin(Scene,TEXT("Blocks"));
        Wind.Begin(Scene,TEXT("HighWind"));
        Counter.Begin(Scene,TEXT("Griddle"));
        Tyres.Begin(Scene,TEXT("Tyres"),true);
        Trains.Begin(Scene,TEXT("Viaduct"),true);
        Flyers.Begin(Scene,TEXT("Turbine"),true);
        bTrace=FParse::Param(FCommandLine::Get(),TEXT("AudioTrace"));
        UE_LOG(LogTemp,Display,TEXT("ASTRA_SOUND env=5 tracked=3"));
    }

    void Step(ARainLife& Scene,const FCityMotion& Motion,float Dt,bool Film)
    {
        if (Film!=bSuspended)
        {
            bSuspended=Film;
            // Sequencer has an independent camera mix. The game bed must
            // never bleed into the first rendered frame or continue under P.
            for (auto* F : {&Water,&Runoff,&Traffic,&Wind,&Counter,&Tyres,&Trains,&Flyers})
            {
                if (F->Voice)
                {
                    F->Gain=0.f;
                    F->Voice->SetVolumeMultiplier(0.f);
                    F->Voice->SetPaused(Film);
                }
            }
            if (bTrace) UE_LOG(LogTemp,Display,TEXT("ASTRA_AUDIO_CAMERA active=%d"),Film);
        }
        if (Film) return;
        const float Height=FMath::Max(0.f,float(Scene.Eye.Z*.01));
        const float Rain=Scene.Rain;
        const float Ground=FMath::Exp(-Height/20.41f);
        float Distance=1000000.f;
        for (const FTransform& Bay : Scene.District->Kitchens)
        {
            const FVector Pan=Bay.GetLocation()+FVector(0.,0.,134.);
            Distance=FMath::Min(Distance,float(FVector::DistSquared(Pan,Scene.Eye)));
        }
        const float Heat=1.f-FMath::SmoothStep(1.6f,9.8f,.01f*FMath::Sqrt(Distance));
        Water.Mix(Dt,(.114f+.576f*Rain)*(.576f+.42f*Ground),.924f+.084f*Rain);
        Runoff.Mix(Dt,(.091f+.374f*Rain)*Ground,.847f+.162f*Rain);
        Traffic.Mix(Dt,.139f+.457f*FMath::Exp(-Height/89.f));
        Wind.Mix(Dt,(.066f+.47f*(1.f-Ground))*(.844f+.195f*Rain));
        Counter.Mix(Dt,.46f*Heat);
        static const FName Vehicles[]={TEXT("Motor0"),TEXT("Motor1"),TEXT("Motor2")};
        static const FName Cars[]={TEXT("Railcar0"),TEXT("Railcar1"),TEXT("Railcar2")};
        static const FName Craft[]={TEXT("Shuttle0"),TEXT("Shuttle1"),TEXT("Shuttle2")};
        Tyres.Track(Motion,Dt,Vehicles,3,39.f,.811f+.45f*Rain);
        Trains.Track(Motion,Dt,Cars,3,174.f,1.74f);
        Flyers.Track(Motion,Dt,Craft,3,79.f,.936f);
        Clock+=Dt;
        if (bTrace && Clock>.69f)
        {
            Clock=0.f;
            UE_LOG(LogTemp,Display,TEXT("ASTRA_LEVEL z=%.1f rain=%.3f water=%.3f eaves=%.3f kitchen=%.3f tyre=%.3f rail=%.3f jet=%.3f wind=%.3f"),
                Height,Rain,Water.Gain,Runoff.Gain,Counter.Gain,Tyres.Gain,Trains.Gain,Flyers.Gain,Wind.Gain);
        }
    }
};

void ARainLife::StartSound()
{
    if (!FApp::CanEverRenderAudio() || !GetWorld()->GetAudioDeviceRaw()) return;
    Acoustics=MakeShared<FRainAcoustics>();
    Acoustics->Start(*this);
}

void ARainLife::StepSound(float Dt,bool Film)
{
    if (Acoustics) Acoustics->Step(*this,*Motion,Dt,Film);
}

// Unreal's Windows Movie Render Queue captures the master submix only
// when the world uses a non-realtime device. Keep the interactive device
// alive and route only this world to a new mixer for the duration of R.
struct FRainOffline
{
    // The submix and non-realtime buffer advance synchronously on the game
    // thread. Release the handles before handing work back to threaded audio.
    FAudioThreadSuspendContext Synchronous;
    FAudioDeviceHandle Play;
    FAudioDeviceHandle Record;
};

bool ARainWalker::PrepareFilmSound()
{
    FAudioDeviceManager* Manager=FAudioDeviceManager::Get();
    if (!FApp::CanEverRenderAudio() || !Manager) return false;
    const FAudioDeviceHandle Device=GetWorld()->GetAudioDevice();
    if (!Device.IsValid()) return false;
    if (Device->GetRenderMode()!=Audio::EDeviceRenderMode::Realtime &&
        !FParse::Param(FCommandLine::Get(),TEXT("FreshMixer"))) return true;
    FAudioDeviceParams Request;
    Request.AssociatedWorld=GetWorld();
    Request.Scope=EAudioDeviceScope::Unique;
    Request.RenderMode=Audio::EDeviceRenderMode::Deterministic;
    Request.BufferSizeOverride=256;
    TSharedPtr<FRainOffline> Offline=MakeShared<FRainOffline>();
    const FAudioDeviceHandle Mixer=Manager->RequestAudioDevice(Request);
    if (!Mixer.IsValid() || Mixer->GetRenderMode()==Audio::EDeviceRenderMode::Realtime) return false;
    FilmSound=MoveTemp(Offline);
    FilmSound->Play=Device;
    FilmSound->Record=Mixer;
    GetWorld()->SetAudioDevice(Mixer);
    UE_LOG(LogTemp,Display,TEXT("ASTRA_MIX start old=%u new=%u"),Device.GetDeviceID(),Mixer.GetDeviceID());
    return true;
}

void ARainWalker::RestoreFilmSound()
{
    if (!FilmSound) return;
    if (GetWorld()->GetAudioDevice().GetDeviceID()==FilmSound->Record.GetDeviceID())
    {
        // Some worlds inherit the main device without having a local binding.
        if (FilmSound->Play.GetWorld()==GetWorld()) GetWorld()->SetAudioDevice(FilmSound->Play);
        else GetWorld()->SetAudioDevice(FAudioDeviceHandle());
    }
    UE_LOG(LogTemp,Display,TEXT("ASTRA_MIX end active=%u restored=%d"),GetWorld()->GetAudioDevice().GetDeviceID(),
        GetWorld()->GetAudioDevice().GetDeviceID()==FilmSound->Play.GetDeviceID());
    // CancelAllJobs can deliver this inside an input/tick task. Final device
    // teardown drains game-thread work and cannot re-enter that task queue.
    FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda(
        [Offline=MoveTemp(FilmSound)](float) mutable
        {
            Offline.Reset();
            UE_LOG(LogTemp,Display,TEXT("ASTRA_MIX released"));
            return false;
        }));
}
