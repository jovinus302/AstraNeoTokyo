#include "RainDistrict.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PostProcessComponent.h"
#include "Components/SceneComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/Texture2D.h"
#include "Misc/CommandLine.h"

ARainLight::ARainLight()
{
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Night")));
    Fill = CreateDefaultSubobject<USkyLightComponent>(TEXT("Overcast"));
    Fill->SetupAttachment(RootComponent);
    Fill->SetMobility(EComponentMobility::Movable);
    Fill->SkyDistanceThreshold = 210000.f;
    Fill->bRealTimeCapture = false;
    Fill->Intensity = 1.61f;
    Fill->bLowerHemisphereIsBlack = true;
    Fill->LowerHemisphereColor = FLinearColor(.008f,.014f,.027f);
    Fill->VolumetricScatteringIntensity = .42f;

    Key = CreateDefaultSubobject<UDirectionalLightComponent>(TEXT("Cloud break"));
    Key->SetupAttachment(RootComponent);
    Key->SetMobility(EComponentMobility::Movable);
    Key->SetRelativeRotation(FRotator(-64, -32, 0));
    Key->LightColor = FColor(155,196,255);
    Key->Intensity = .89f;
    Key->VolumetricScatteringIntensity = .58f;
    Key->LightSourceAngle = 5.7f;
    Key->CastShadows = true;
    Key->bAtmosphereSunLight = false;

    Haze = CreateDefaultSubobject<UExponentialHeightFogComponent>(TEXT("Cloudburst"));
    Haze->SetupAttachment(RootComponent);
    Haze->SetMobility(EComponentMobility::Movable);
    Haze->FogDensity = .118f;
    Haze->FogHeightFalloff = .036f;
    Haze->FogInscatteringLuminance = FLinearColor(.055f,.113f,.207f);
    Haze->FogMaxOpacity = .975f;
    Haze->FogCutoffDistance = 246000.f;
    Haze->StartDistance = 470.f;
    Haze->bEnableVolumetricFog = true;
    Haze->VolumetricFogDistance = 9600.f;
    Haze->VolumetricFogScatteringDistribution = .33f;
    Haze->VolumetricFogAlbedo = FColor(181,207,231);
    Haze->VolumetricFogExtinctionScale = 1.32f;
    Haze->VolumetricFogEmissive = FLinearColor(.000225f,.000514f,.001157f);

    Grade = CreateDefaultSubobject<UPostProcessComponent>(TEXT("Exposure"));
    Grade->SetupAttachment(RootComponent);
    Grade->bUnbound = true;
    FPostProcessSettings& P = Grade->Settings;
    P.bOverride_AutoExposureMethod = true;
    P.AutoExposureMethod = AEM_Manual;
    P.bOverride_AutoExposureApplyPhysicalCameraExposure = true;
    P.AutoExposureApplyPhysicalCameraExposure = false;
    P.bOverride_AutoExposureBias = true;
    P.AutoExposureBias = -.68f;
    P.bOverride_BloomIntensity = true;
    P.BloomIntensity = .57f;
    P.bOverride_BloomThreshold = true;
    P.BloomThreshold = .61f;
    P.bOverride_LensFlareIntensity = true;
    P.LensFlareIntensity = 0.f;
    P.bOverride_VignetteIntensity = true;
    P.VignetteIntensity = .29f;
    P.bOverride_FilmGrainIntensity = true;
    P.FilmGrainIntensity = 0.f;
    P.bOverride_ColorSaturation = true;
    P.ColorSaturation = FVector4(1.,1.,1.,.998);
    P.bOverride_MotionBlurAmount = true;
    P.MotionBlurAmount = 0.f;
    P.bOverride_DynamicGlobalIlluminationMethod = true;
    P.DynamicGlobalIlluminationMethod = EDynamicGlobalIlluminationMethod::Lumen;
    P.bOverride_ReflectionMethod = true;
    P.ReflectionMethod = EReflectionMethod::Lumen;
    P.bOverride_LumenMaxRoughnessToTraceReflections = true;
    P.LumenMaxRoughnessToTraceReflections = .39f;
}

void ARainLight::SetSpray(float Rain)
{
    int32 Glass=2;
    FParse::Value(FCommandLine::Get(),TEXT("StreetLens="),Glass);
    if (Glass<=0) return;

    FPostProcessSettings& P = Grade->Settings;
    P.bOverride_ColorContrast = true;
    P.ColorContrast = FVector4(1.,1.,1.,1.08);
    P.ColorSaturation = FVector4(1.,1.,1.,.923);
    P.BloomIntensity = .591f;
    P.BloomThreshold = .688f;
    P.VignetteIntensity = .346f;
    P.FilmGrainIntensity = .092f;
    if (Glass==1) return;

    // Spray modulates the engine's HDR bloom. Dark areas receive no image overlay.
    if (!P.BloomDirtMask)
    {
        P.BloomDirtMask=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Astra/Art/T_Filter_Data.T_Filter_Data"));
        UE_LOG(LogTemp,Display,TEXT("ASTRA_GLASS mode=%d source=%s"),Glass,*GetNameSafe(P.BloomDirtMask.Get()));
    }
    P.bOverride_BloomDirtMask = true;
    P.bOverride_BloomDirtMaskTint = true;
    P.bOverride_BloomDirtMaskIntensity = true;
    P.BloomDirtMaskTint = FLinearColor(.816f,.871f,.924f);
    P.BloomDirtMaskIntensity = (.11f+.786f*Rain)*(Glass==3?2.6f:1.f);
}
