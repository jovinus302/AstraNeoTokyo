#pragma once

#include "CoreMinimal.h"
#include "MovieRenderDebugWidget.h"
#include "RenderSlate.generated.h"

/** Displayed by MRQ on the player's window only, never added to its render passes. */
UCLASS()
class URenderSlate final : public UMovieRenderDebugWidget
{
    GENERATED_BODY()
protected:
    virtual void NativeConstruct() override;
    virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Cull,
        FSlateWindowElementList& Elements, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
private:
    TWeakObjectPtr<class UMoviePipeline> Source;
    mutable FSlateBrush Preview;
    mutable bool bReported = false;
};
