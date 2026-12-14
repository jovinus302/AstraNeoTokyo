#pragma once

#if WITH_EDITOR

#include "AssetRegistry/AssetRegistryModule.h"
#include "Data/PCGPointArrayData.h"
#include "Helpers/PCGHelpers.h"
#include "Metadata/PCGMetadata.h"
#include "Metadata/PCGMetadataAttributeTpl.h"
#include "Misc/PackageName.h"
#include "PCGDataAsset.h"
#include "UObject/SavePackage.h"
#include "UObject/StrongObjectPtr.h"

namespace RainGrid
{
    // All published PCG data is in UE centimetres, ready for Load PCG Data Asset.
    // The generated level has no dependency on this editor-side asset.
    struct FMarketPoints
    {
        TStrongObjectPtr<UPCGDataAsset> Asset;
        uint32 Signature = 0;
        int32 Total = 0;

        FMarketPoints()
        {
            const FString Path(TEXT("/Game/Authoring/MarketPlan"));
            if (FPackageName::DoesPackageExist(Path))
            {
                Asset.Reset(LoadObject<UPCGDataAsset>(nullptr,*(Path+TEXT(".MarketPlan"))));
                check(Asset.IsValid());
                Asset->Data.Reset();
            }
            else
            {
                UPackage* Package = CreatePackage(*Path);
                Package->FullyLoad();
                Asset.Reset(NewObject<UPCGDataAsset>(Package,TEXT("MarketPlan"),RF_Public|RF_Standalone|RF_Transactional));
                FAssetRegistryModule::AssetCreated(Asset.Get());
            }
            Asset->Name = TEXT("Rain Line Market");
            Asset->Description = FText::FromString(TEXT("Street plots, facade bays and placement points in world space. Tags name the kit mesh. Variant selects the print and light phase."));
            Asset->bExposeToLibrary = true;
            Asset->Category = FText::FromString(TEXT("Astra"));
        }

        UPCGPointArrayData* Layer(const FName Pin, const FString& Tag, int32 Count)
        {
            auto* Pts = NewObject<UPCGPointArrayData>(Asset.Get());
            Pts->SetNumPoints(Count);
            FPCGTaggedData& Set = Asset->Data.TaggedData.Emplace_GetRef();
            Set.Pin = Pin;
            Set.Tags.Add(Tag);
            Set.Data = Pts;
            Total += Count;
            return Pts;
        }

        static FName Family(const FString& Name)
        {
            if (Name.StartsWith(TEXT("Shop")) || Name.StartsWith(TEXT("Floor")) ||
                Name.StartsWith(TEXT("Awning")) || Name==TEXT("RoomsPanel") || Name==TEXT("Mass"))
                return TEXT("Facade");
            if (Name==TEXT("Crest") || Name==TEXT("Mural") || Name==TEXT("Projection") ||
                Name==TEXT("Blade") || Name==TEXT("Lintel") || Name.StartsWith(TEXT("Marquee")) ||
                Name.StartsWith(TEXT("Banner")) || Name.StartsWith(TEXT("Ribbon")) || Name==TEXT("AdRack"))
                return TEXT("Signs");
            if (Name.StartsWith(TEXT("Office")) || Name.StartsWith(TEXT("Crown")) ||
                Name.StartsWith(TEXT("Distant")) || Name.StartsWith(TEXT("Aerial")) || Name.StartsWith(TEXT("Plant")) ||
                Name.StartsWith(TEXT("Uplink")) || Name==TEXT("Spire")) return TEXT("Skyline");
            if (Name==TEXT("Asphalt") || Name==TEXT("Paving") || Name==TEXT("Stripe") || Name==TEXT("Ochre") ||
                Name==TEXT("Kerb") || Name==TEXT("Guard") || Name==TEXT("Pole") || Name==TEXT("StreetLamp") ||
                Name==TEXT("Signal") || Name==TEXT("Bollard") || Name==TEXT("Manhole")) return TEXT("Street");
            if (Name.StartsWith(TEXT("Rail")) || Name==TEXT("Skyway") || Name==TEXT("AeroLink")) return TEXT("Transit");
            return TEXT("Clutter");
        }

        // Convert a layout rule's candidates to PCG data. Bounds, position seed, selection mask
        // and variant are independent. The compact ISM payload is read back from these points.
        void Scatter(int32 CitySeed, const FString& Kit, const FBox& LocalBounds,
                     TArray<FTransform>& Positions, TArray<float>& Variants)
        {
            const int32 N = Positions.Num();
            auto* Points = Layer(Family(Kit),Kit,N);
            auto Transforms = Points->GetTransformValueRange();
            auto Min = Points->GetBoundsMinValueRange();
            auto Max = Points->GetBoundsMaxValueRange();
            auto Seeds = Points->GetSeedValueRange();
            auto Masks = Points->GetDensityValueRange();
            auto Keys = Points->GetMetadataEntryValueRange();
            UPCGMetadata* Meta = Points->MutableMetadata();
            auto* Variation = Meta->CreateAttribute<float>(FName(TEXT("Variant")),0.f,false,false);
            check(Variation);
            const int32 Group = PCGHelpers::ComputeSeed(CitySeed,static_cast<int32>(FCrc::StrCrc32(*Kit)));
            Signature = HashCombineFast(Signature,static_cast<uint32>(Group));
            for (int32 I=0; I<N; ++I)
            {
                const FVector P = Positions[I].GetLocation();
                Transforms[I] = Positions[I];
                Min[I] = LocalBounds.Min;
                Max[I] = LocalBounds.Max;
                Seeds[I] = PCGHelpers::ComputeSeed(Group^FMath::RoundToInt(P.Z),FMath::RoundToInt(P.X),FMath::RoundToInt(P.Y));
                Masks[I] = !Positions[I].ContainsNaN() && Positions[I].GetMinimumAxisScale()>0. ? 1.f : 0.f;
                Keys[I] = Meta->AddEntry();
                Variation->SetValue(Keys[I],Variants[I]);
            }
            Positions.Reset();
            Variants.Reset();
            for (int32 I=0; I<Points->GetNumPoints(); ++I)
            {
                if (Masks[I]<=0.f) continue;
                const float Value = Variation->GetValueFromItemKey(Keys[I]);
                Positions.Add(Transforms[I]);
                Variants.Add(Value);
                Signature = HashCombineFast(Signature,static_cast<uint32>(Seeds[I]));
                Signature = HashCombineFast(Signature,GetTypeHash(Value));
                Signature = HashCombineFast(Signature,GetTypeHash(Positions.Last().GetScale3D()));
                Signature = HashCombineFast(Signature,GetTypeHash(Positions.Last().GetRotation().Rotator().Yaw));
            }
            checkf(Positions.Num()==N,TEXT("Invalid market candidate for %s"),*Kit);
        }

        bool Publish()
        {
            Asset->MarkPackageDirty();
            UPackage* Package = Asset->GetOutermost();
            const FString File = FPackageName::LongPackageNameToFilename(Package->GetName(), FPackageName::GetAssetPackageExtension());
            FSavePackageArgs Args;
            Args.TopLevelFlags = RF_Public | RF_Standalone;
            const bool Saved = UPackage::SavePackage(Package,Asset.Get(),*File,Args);
            UE_LOG(LogTemp,Display,TEXT("ASTRA_PCG points=%d layers=%d pins=%d signature=%08x saved=%d"),
                   Total,Asset->Data.TaggedData.Num(),Asset->GetPins().Num(),Signature,Saved?1:0);
            return Saved;
        }
    };
}
#endif
