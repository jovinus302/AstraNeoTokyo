#include "RenderSlate.h"
#include "RainPlayer.h"
#include "Engine/Texture.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "MoviePipeline.h"
#include "MoviePipelineBlueprintLibrary.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "UObject/UObjectIterator.h"

void URenderSlate::NativeConstruct()
{
    Super::NativeConstruct();
    // The base class only exposes the pipeline to Blueprint. Match our own
    // queue job once at construction and hold a weak reference until removal.
    if (const APlayerController* PC = GetWorld()->GetFirstPlayerController())
    {
        if (const auto* Camera = Cast<ARainWalker>(PC->GetPawn()))
        {
            for (TObjectIterator<UMoviePipeline> It; It; ++It)
            {
                if (Camera->EncodingJob && It->GetCurrentJob()==Camera->EncodingJob)
                {
                    Source = *It;
                    break;
                }
            }
        }
    }
    Preview.DrawAs = ESlateBrushDrawType::Image;
    SetVisibility(ESlateVisibility::HitTestInvisible);
    UE_LOG(LogTemp,Display,TEXT("ASTRA_MONITOR pipeline=%d"),Source.IsValid());
}

int32 URenderSlate::NativePaint(const FPaintArgs& Args,const FGeometry& Geometry,const FSlateRect& Cull,
    FSlateWindowElementList& Elements,int32 Layer,const FWidgetStyle& Style,bool bEnabled) const
{
    const UMoviePipeline* Pipe = Source.Get();
    int32 Current=0,Total=0;
    if (Pipe) UMoviePipelineBlueprintLibrary::GetOverallOutputFrames(Pipe,Current,Total);
    Current = FMath::Clamp(Current,0,Total);
    const float Progress = Total>0 ? FMath::Clamp(float(Current)/Total,0.f,1.f) : 0.f;

    const FVector2D Size = Geometry.GetLocalSize();
    const float W = Size.X;
    const float H = Size.Y;
    const float S = FMath::Clamp(FMath::Min(W/1600.f,H/900.f),.54f,3.5f);
    const float Width = FMath::Min(W*.854f,H*1.2089f);
    const float Height = Width*9.f/16.f;
    const float X = (W-Width)*.5f;
    const float Y = (H-Height)*.5f-13.f*S;
    const FLinearColor Flood(.312f,.819f,.912f);
    const FLinearColor Pale(.814f,.883f,.903f);
    const FLinearColor Muted(.423f,.547f,.627f);
    const FLinearColor Rule(.059f,.107f,.134f);
    const FLinearColor Ink(.004f,.009f,.014f);
    const FSlateBrush* Flat = FCoreStyle::Get().GetBrush(TEXT("WhiteBrush"));
    auto Bounds = [&](float Left,float Top,float A,float B)
    {
        return Geometry.ToPaintGeometry(FVector2f(A,B),FSlateLayoutTransform(FVector2f(Left,Top)));
    };
    auto Rect = [&](float Left,float Top,float A,float B,FLinearColor Color)
    {
        FSlateDrawElement::MakeBox(Elements,++Layer,Bounds(Left,Top,A,B),Flat,ESlateDrawEffect::None,Color);
    };
    auto Label = [&](float Left,float Top,const FString& Text,float HeightPt,FLinearColor Color,bool Heavy=false)
    {
        auto Font = FCoreStyle::GetDefaultFontStyle(Heavy ? TEXT("Bold") : TEXT("Regular"),
            FMath::Max(7,FMath::RoundToInt(HeightPt*S)));
        FSlateDrawElement::MakeText(Elements,++Layer,Bounds(Left,Top,W,H),Text,Font,ESlateDrawEffect::None,Color);
    };
    Rect(0,0,W,H,Ink);
    Label(X,Y-59*S,TEXT("ASTRA     /     LAST TRAIN"),19,Pale,true);
    Label(X+Width-252*S,Y-53*S,TEXT("3840 × 2160     /     24 fps     /     MP4"),11,Muted);
    Rect(X,Y,Width,Height,FLinearColor(.011f,.024f,.035f));
    if (Pipe && Pipe->GetPreviewTexture() && Pipe->GetPreviewTexture()->GetResource())
    {
        Preview.SetResourceObject(Pipe->GetPreviewTexture());
        // MRQ stores coverage in alpha. Its RGB preview must be drawn opaque.
        FSlateDrawElement::MakeBox(Elements,++Layer,Bounds(X,Y,Width,Height),&Preview,
            ESlateDrawEffect::IgnoreTextureAlpha,FLinearColor::White);
        if (!bReported)
        {
            UE_LOG(LogTemp,Display,TEXT("ASTRA_MONITOR preview=1 frames=%d"),Total);
            bReported=true;
        }
    }
    else Label(X+Width*.5f-71*S,Y+Height*.5f-9*S,TEXT("Preparing preview"),12,Pale);
    const float Row = Y+Height+21.f*S;
    Rect(X,Row,Width,3.f*S,Rule);
    if (Progress>0.f) Rect(X,Row,Width*Progress,3.f*S,Flood);
    const FString State = Current<=0 ? TEXT("Preparing the camera") :
        FString::Printf(TEXT("Rendering     %d%%"),FMath::FloorToInt(100.f*Progress));
    Label(X,Row+17*S,State,13,Flood,true);
    if (Total>0)
        Label(X+Width*.37f,Row+18*S,FString::Printf(TEXT("Frame  %04d  /  %04d"),Current,Total),12,Pale);
    FTimespan Remaining;
    if (Current>6 && Pipe && UMoviePipelineBlueprintLibrary::GetEstimatedTimeRemaining(Pipe,Remaining))
    {
        const int32 Sec = FMath::Max(0,FMath::RoundToInt(Remaining.GetTotalSeconds()));
        Label(X+Width*.605f,Row+18*S,FString::Printf(TEXT("About  %d:%02d  left"),Sec/60,Sec%60),12,Muted);
    }
    Label(X+Width-102*S,Row+18*S,TEXT("Esc   Cancel"),12,Muted);
    return Layer;
}
