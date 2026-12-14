#include "AstraArt.h"

#if WITH_EDITOR
#include "AssetRegistry/AssetRegistryModule.h"
#include "Materials/MaterialInterface.h"
#include "Misc/PackageName.h"
#include "NiagaraSystem.h"
#include "NiagaraSystemFactoryNew.h"
#include "NiagaraSpriteRendererProperties.h"
#include "Stateless/NiagaraStatelessEmitter.h"
#include "Stateless/NiagaraStatelessEmitterTemplate.h"
#include "Stateless/Modules/NiagaraStatelessModule_InitializeParticle.h"
#include "Stateless/Modules/NiagaraStatelessModule_AddVelocity.h"
#include "Stateless/Modules/NiagaraStatelessModule_GravityForce.h"
#include "Stateless/Modules/NiagaraStatelessModule_DynamicMaterialParameters.h"
#include "Stateless/Modules/NiagaraStatelessModule_ShapeLocation.h"
#include "UObject/SavePackage.h"
#include "UObject/StrongObjectPtr.h"

namespace RainFX
{
    // Values are centimetres, seconds and particles per second. Six distinct source volumes.
    struct FRecipe
    {
        const TCHAR* Name;
        FVector3f Area;
        FVector3f VMin, VMax;
        FVector2f Thin, Thick;
        FVector2f Life;
        float Rate;
        float Gravity;
        bool Streak;
    };

    static const FRecipe Presets[] = {
        { TEXT("Drops"),  {1250,1250,1950}, {63,-98,-1230}, {181,-14,-788}, {.47f,9}, {1.36f,31}, {.412f,.78f}, 7020, 0, true },
        { TEXT("Sheet"),  {3300,3300,3970}, {64,-81,-992}, {152,34,-638}, {176,332}, {456,632}, {.52f,1.218f}, 219, 0, true },
        { TEXT("Mist"),   {10600,10600,6340}, {61,-80,-130}, {246,24,-49}, {963,1424}, {2370,2880}, {1.54f,3.12f}, 71, 0, false },
        { TEXT("Impact"), {860,860,1.1f}, {-19,-12,7}, {19,19,28}, {4.73f,3.22f}, {13.64f,7.52f}, {.079f,.179f}, 813, -296, false },
        { TEXT("Runoff"), {243,3,3}, {-6,-5,-135}, {22,11,-52}, {.49f,4}, {1.39f,12}, {.501f,.673f}, 42, -956, true },
        { TEXT("Vapour"), {21,25,6}, {-6,-13,26}, {21,14,62}, {36,43}, {77,96}, {1.16f,2.37f}, 21, 7, false }
    };

    static void Flag(UObject* Obj, FName Name)
    {
        auto* F = FindFProperty<FBoolProperty>(Obj->GetClass(),Name);
        check(F);
        F->SetPropertyValue_InContainer(Obj,true);
    }

    template<class T>
    static T* Enable(UNiagaraStatelessEmitter* Emitter)
    {
        T* M = CastChecked<T>(Emitter->GetModule(T::StaticClass()));
        M->SetIsModuleEnabled(true);
        return M;
    }

    static bool MakeSystem(const FRecipe& Item)
    {
        const FString Name = FString(TEXT("NS_"))+Item.Name;
        const FString Path = TEXT("/Game/Astra/Weather/")+Name;
        const FString Shade = FString(TEXT("M_"))+Item.Name;
        const FString MaterialPath = TEXT("/Game/Astra/Surface/")+Shade+TEXT(".")+Shade;
        UMaterialInterface* Material = LoadObject<UMaterialInterface>(nullptr,*MaterialPath);
        if (!Material) return false;

        TStrongObjectPtr<UNiagaraSystem> System;
        if (FPackageName::DoesPackageExist(Path))
        {
            System.Reset(LoadObject<UNiagaraSystem>(nullptr,*(Path+TEXT(".")+Name)));
            if (!System.IsValid()) return false;
            System->WaitForCompilationComplete(false,false);
            TSet<FGuid> Old;
            for (const FNiagaraEmitterHandle& H : System->GetEmitterHandles()) Old.Add(H.GetId());
            System->RemoveEmitterHandlesById(Old);
        }
        else
        {
            UPackage* Pkg = CreatePackage(*Path);
            Pkg->FullyLoad();
            System.Reset(NewObject<UNiagaraSystem>(Pkg,*Name,RF_Public|RF_Standalone|RF_Transactional));
            FAssetRegistryModule::AssetCreated(System.Get());
            UNiagaraSystemFactoryNew::InitializeSystem(System.Get(),true);
        }

        auto* E = NewObject<UNiagaraStatelessEmitter>(System.Get(), NAME_None, RF_Transactional);
        E->SetUniqueEmitterName(Item.Name);
        UClass* Type = FindObject<UClass>(nullptr,TEXT("/Script/Niagara.NiagaraStatelessEmitterDefault"));
        if (!Type) return false;
        E->SetEmitterTemplate(static_cast<UNiagaraStatelessEmitterTemplate*>(Type->GetDefaultObject()));
        const FVector Extent = FVector(Item.Area)*.62 + FVector(Item.Thick.X,Item.Thick.X,Item.Thick.Y) +
            (FVector(Item.VMax).GetAbs().ComponentMax(FVector(Item.VMin).GetAbs()))*Item.Life.Y +
            FVector(0,0,.5*FMath::Abs(Item.Gravity)*FMath::Square(Item.Life.Y)) + FVector(35.);
        const FBox Bounds(-Extent,Extent);
        auto* Box = FindFProperty<FStructProperty>(E->GetClass(),TEXT("FixedBounds"));
        check(Box);
        *Box->ContainerPtrToValuePtr<FBox>(E) = Bounds;
        System->SetFixedBounds(Bounds);
        Flag(System.Get(),TEXT("bFixedBounds"));

        FNiagaraVariable Rate(FNiagaraTypeDefinition::GetFloatDef(),TEXT("User.Emission"));
        FNiagaraVariable Light(FNiagaraTypeDefinition::GetColorDef(),TEXT("User.Light"));
        auto& Params = System->GetExposedParameters();
        Params.SetParameterValue<float>(Item.Rate,Rate,true);
        Params.SetParameterValue<FLinearColor>(FLinearColor::White,Light,true);
        FNiagaraStatelessSpawnInfo& Spawn = E->AddSpawnInfo();
        Spawn.Type = ENiagaraStatelessSpawnInfoType::Rate;
        Spawn.Rate.InitConstant(Item.Rate);
        Spawn.Rate.Mode = ENiagaraDistributionMode::Binding;
        Spawn.Rate.ParameterBinding = Rate;

        auto* Init = Enable<UNiagaraStatelessModule_InitializeParticle>(E);
        Init->LifetimeDistribution.InitRange(Item.Life.X,Item.Life.Y);
        Init->ColorDistribution.Mode = ENiagaraDistributionMode::Binding;
        Init->ColorDistribution.ParameterBinding = Light;
        auto& Size = Init->SpriteSizeDistribution;
        Size.Mode = ENiagaraDistributionMode::NonUniformRange;
        Size.Min = Item.Thin;
        Size.Max = Item.Thick;
        Size.ChannelConstantsAndRanges = {Item.Thin.X,Item.Thin.Y,Item.Thick.X,Item.Thick.Y};
        if (!Item.Streak && Item.Gravity>0) Init->SpriteRotationDistribution.InitRange(-75.f,75.f);
        // The lightweight template computes normalized age for curves but does not export
        // Particles.NormalizedAge to the vertex factory. Route that same time through parameter zero.
        auto* Dynamic = Enable<UNiagaraStatelessModule_DynamicMaterialParameters>(E);
        Dynamic->Parameter0.XChannelDistribution.InitCurve({0.f,1.f});
        // Per-particle seeds don't swim in screen space as a sprite moves.
        Dynamic->Parameter0.bYChannelEnabled = Name==TEXT("NS_Drops") || Name==TEXT("NS_Impact");
        if (Dynamic->Parameter0.bYChannelEnabled)
        {
            auto& Seed=Dynamic->Parameter0.YChannelDistribution;
            Seed.Mode=ENiagaraDistributionMode::UniformRange;
            Seed.ChannelConstantsAndRanges={0.f,1.f};
            Seed.UpdateValuesFromDistribution();
        }
        Dynamic->Parameter0.bZChannelEnabled = false;
        Dynamic->Parameter0.bWChannelEnabled = false;
        auto* Cloud = Enable<UNiagaraStatelessModule_ShapeLocation>(E);
        Cloud->ShapePrimitive = ENSM_ShapePrimitive::Box;
        Cloud->BoxSize.InitConstant(Item.Area);
        auto* Velocity = Enable<UNiagaraStatelessModule_AddVelocity>(E);
        Velocity->LinearVelocityDistribution.InitRange(Item.VMin,Item.VMax);
        if (Item.Gravity!=0.f)
            Enable<UNiagaraStatelessModule_GravityForce>(E)->GravityDistribution.InitConstant(FVector3f(0,0,Item.Gravity));

        auto* Sprite = NewObject<UNiagaraSpriteRendererProperties>(E,NAME_None,RF_Transactional);
        Sprite->Material = Material;
        Sprite->Alignment = Item.Streak ? ENiagaraSpriteAlignment::VelocityAligned : ENiagaraSpriteAlignment::Unaligned;
        Sprite->SortMode = ENiagaraSortMode::None;
        E->AddRenderer(Sprite,FGuid());
        FNiagaraEmitterHandle Handle(*E);
        System->AddEmitterHandleDirect(Handle);
        System->MarkPackageDirty();
        System->RequestCompile(true);
        System->WaitForCompilationComplete(true,false);

        const FString File = FPackageName::LongPackageNameToFilename(Path,FPackageName::GetAssetPackageExtension());
        FSavePackageArgs Args;
        Args.TopLevelFlags = RF_Public|RF_Standalone;
        const bool Success = System->GetNumEmitters()==1 &&
            UPackage::SavePackage(System->GetOutermost(),System.Get(),*File,Args);
        UE_LOG(LogTemp,Display,TEXT("ASTRA_WEATHER %s emitter=%d modules=%d renderers=%d saved=%d"),
            *Name,System->GetNumEmitters(),E->GetModules().Num(),E->GetRenderers().Num(),Success);
        return Success;
    }
}
#endif

bool UAstraArt::MakeWeather()
{
#if WITH_EDITOR
    for (const auto& Item : RainFX::Presets)
    {
        if (!RainFX::MakeSystem(Item)) return false;
    }
    return true;
#else
    return false;
#endif
}
