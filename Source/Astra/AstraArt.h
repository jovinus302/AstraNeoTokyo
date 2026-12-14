#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "AstraArt.generated.h"

/** Editor entry points for Tools/assemble.py. No imported art dependencies at run time. */
UCLASS()
class ASTRA_API UAstraArt : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()

public:
    UFUNCTION(BlueprintCallable, Category="Astra|Art")
    static bool ImportKit(const FString& File);

    UFUNCTION(BlueprintCallable, Category="Astra|Art")
    static bool MakeSurface(const FString& Name, const FString& Shader, const TArray<FString>& Textures, int32 Mode);

    UFUNCTION(BlueprintCallable, Category="Astra|Art")
    static void FinishArt();

    UFUNCTION(BlueprintCallable, Category="Astra|Art")
    static bool MakeWeather();
};
