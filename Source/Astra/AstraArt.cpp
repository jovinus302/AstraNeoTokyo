#include "AstraArt.h"

#if WITH_EDITOR
#include "RainDistrict.h"
#include "AssetCompilingManager.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "MaterialEditingLibrary.h"
#include "Materials/Material.h"
#include "Materials/MaterialExpressionCustom.h"
#include "Materials/MaterialExpressionCollectionParameter.h"
#include "Materials/MaterialExpressionPerInstanceCustomData.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialExpressionSubstrate.h"
#include "Materials/MaterialExpressionTextureObject.h"
#include "MeshDescription.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Serialization/MemoryReader.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshCompiler.h"
#include "UObject/SavePackage.h"

namespace RainArt
{
    template<typename T>
    T* Asset(const FString& Folder, const FString& Name)
    {
        const FString Path = TEXT("/Game/Astra/") + Folder / Name;
        if (FPackageName::DoesPackageExist(Path))
        {
            return LoadObject<T>(nullptr, *(Path + TEXT(".") + Name));
        }

        UPackage* Package = CreatePackage(*Path);
        Package->FullyLoad();
        T* Obj = NewObject<T>(Package, *Name, RF_Public | RF_Standalone | RF_Transactional);
        FAssetRegistryModule::AssetCreated(Obj);
        return Obj;
    }

    static bool Save(UObject* Obj)
    {
        Obj->MarkPackageDirty();
        UPackage* Package = Obj->GetOutermost();
        const FString File = FPackageName::LongPackageNameToFilename(Package->GetName(), FPackageName::GetAssetPackageExtension());
        FSavePackageArgs Args;
        Args.TopLevelFlags = RF_Public | RF_Standalone;
        Args.SaveFlags = SAVE_NoError;
        return UPackage::SavePackage(Package, Obj, *File, Args);
    }

    // Share weather and the nearest street shelters across materials in a world.
    // Preserve the parameter ids when regenerating the scene or part of the kit.
    static UMaterialParameterCollection* Weather()
    {
        auto* Collection=Asset<UMaterialParameterCollection>(TEXT("Surface"),TEXT("MPC_Shower"));
        if (Collection && (Collection->ScalarParameters.IsEmpty() || Collection->VectorParameters.Num()<ARainDistrict::CoverLimit))
        {
            Collection->PreEditChange(nullptr);
            if (Collection->ScalarParameters.IsEmpty())
            {
                for (const TCHAR* Key : {TEXT("RainLevel"),TEXT("WetFilm")})
                {
                    FCollectionScalarParameter& P=Collection->ScalarParameters.AddDefaulted_GetRef();
                    P.ParameterName=Key;
                    P.DefaultValue=.86f;
                }
            }
            for (int32 I=Collection->VectorParameters.Num();I<ARainDistrict::CoverLimit;++I)
            {
                FCollectionVectorParameter& P=Collection->VectorParameters.AddDefaulted_GetRef();
                P.ParameterName=ARainDistrict::CoverSlot(I);
                P.DefaultValue=FLinearColor(1000.f,1000.f,-1000.f,-1000.f);
            }
            Collection->PostEditChange();
            if (!Save(Collection)) return nullptr;
        }
        return Collection;
    }

    // All strings here are non-localized asset identifiers in ASCII.
    static FString ReadID(FMemoryReader& In)
    {
        uint8 Count = 0;
        In << Count;
        ANSICHAR Bytes[256] = {};
        In.Serialize(Bytes, Count);
        return FString(ANSI_TO_TCHAR(Bytes));
    }

    // Blender emits indexed positions and three independent corners for each triangle.
    // A corner carries a split normal, UV and RGBA paint. Preserve bevels and hard edges.
    static bool ReadMesh(FMemoryReader& In)
    {
        const FString Name = ReadID(In);
        uint32 VertCount = 0, TriCount = 0, MatCount = 0;
        float DistanceFieldScale = 0;
        uint8 Nanite = 0;
        In << VertCount << TriCount << MatCount << DistanceFieldScale << Nanite;
        if (!VertCount || !TriCount || !MatCount || MatCount > 64 || VertCount > 5000000 || TriCount > 5000000 || In.IsError())
        {
            return false;
        }

        UStaticMesh* Mesh = Asset<UStaticMesh>(TEXT("Kit"), Name);
        if (!Mesh) return false;
        Mesh->PreEditChange(nullptr);
        Mesh->GetStaticMaterials().Reset();
        Mesh->SetNumSourceModels(1);
        FMeshBuildSettings& Settings = Mesh->GetSourceModel(0).BuildSettings;
        Settings.bGenerateLightmapUVs = false;
        Settings.bRecomputeNormals = false;
        Settings.bRecomputeTangents = true;
        Settings.bUseMikkTSpace = true;
        Settings.bUseFullPrecisionUVs = true;
        Settings.bRemoveDegenerates = true;
        Settings.DistanceFieldResolutionScale = DistanceFieldScale;
        Mesh->GetNaniteSettings().bEnabled = Nanite != 0;
        // Reserve fine clusters on repeated, eye-level silhouettes at spawn.
        // Limit the allocation per distinct mesh, independent of instance count.
        const bool bAtStreet = Name.StartsWith(TEXT("Motor")) || Name.StartsWith(TEXT("Ped"))
            || Name.StartsWith(TEXT("Shop")) || Name.StartsWith(TEXT("Cook")) || Name.StartsWith(TEXT("Guest"));
        const bool bFittings = Name.StartsWith(TEXT("Vend")) || Name.StartsWith(TEXT("Marquee"))
            || Name.StartsWith(TEXT("Lantern")) || Name == TEXT("Bollard") || Name == TEXT("Cone")
            || Name == TEXT("Guard") || Name == TEXT("CrestCoin") || Name == TEXT("Marker");
        Mesh->GetNaniteSettings().TargetMinimumResidencyInKB = Nanite && (bAtStreet || bFittings) ? 512u : 0u;

        FMeshDescription Desc;
        FStaticMeshAttributes Attrib(Desc);
        Attrib.Register();
        Desc.ReserveNewVertices(VertCount);
        Desc.ReserveNewVertexInstances(TriCount * 3);
        Desc.ReserveNewTriangles(TriCount);
        Desc.ReserveNewPolygons(TriCount);
        Desc.ReserveNewEdges(TriCount * 2);
        auto Pos = Attrib.GetVertexPositions();
        auto Normals = Attrib.GetVertexInstanceNormals();
        auto UVs = Attrib.GetVertexInstanceUVs();
        UVs.SetNumChannels(1);
        auto Paint = Attrib.GetVertexInstanceColors();
        auto Slots = Attrib.GetPolygonGroupMaterialSlotNames();
        for (uint32 M = 0; M < MatCount; ++M)
        {
            const FString Slot = ReadID(In);
            const FString MatPath = FString::Printf(TEXT("/Game/Astra/Surface/%s.%s"), *Slot, *Slot);
            UMaterialInterface* Material = LoadObject<UMaterialInterface>(nullptr, *MatPath);
            if (!Material)
            {
                UE_LOG(LogTemp, Error, TEXT("Astra missing material %s for %s"), *Slot, *Name);
                return false;
            }
            Mesh->GetStaticMaterials().Emplace(Material, FName(*Slot), FName(*Slot));
            Slots[Desc.CreatePolygonGroup()] = FName(*Slot);
        }
        for (uint32 Index = 0; Index < VertCount; ++Index)
        {
            FVector3f V;
            In << V.X << V.Y << V.Z;
            Pos[Desc.CreateVertex()] = V;
        }
        for (uint32 Tri = 0; Tri < TriCount; ++Tri)
        {
            uint8 Group;
            In << Group;
            if (Group >= MatCount || In.IsError()) return false;
            FVertexInstanceID Corners[3];
            for (int32 Corner = 0; Corner < 3; ++Corner)
            {
                uint32 Index;
                FVector3f N;
                FVector2f UV;
                FColor ByteColor;
                In << Index << N.X << N.Y << N.Z << UV.X << UV.Y;
                In << ByteColor.R << ByteColor.G << ByteColor.B << ByteColor.A;
                if (Index >= VertCount || In.IsError()) return false;
                FVertexInstanceID ID = Desc.CreateVertexInstance(FVertexID(Index));
                Corners[2 - Corner] = ID; // UE faces wind clockwise.
                Normals[ID] = N;
                UVs.Set(ID, 0, UV);
                const FLinearColor C = FLinearColor::FromSRGBColor(ByteColor);
                Paint[ID] = FVector4f(C.R, C.G, C.B, C.A);
            }
            Desc.CreateTriangle(FPolygonGroupID(Group), MakeArrayView(Corners));
        }

        Mesh->CreateMeshDescription(0, MoveTemp(Desc));
        Mesh->CommitMeshDescription(0);
        Mesh->CreateBodySetup();
        Mesh->PostEditChange();
        FStaticMeshCompilingManager::Get().FinishCompilation({ Mesh });
        UE_LOG(LogTemp, Display, TEXT("Astra kit %s :: %u triangles, %u slots, Nanite %d"), *Name, TriCount, MatCount, Nanite);
        return Save(Mesh);
    }

    static UMaterialExpression* Node(UMaterial* Mat, const TCHAR* Type, int X, int Y)
    {
        const FString Path = FString(TEXT("/Script/Engine.MaterialExpression")) + Type;
        UClass* Class = FindObject<UClass>(nullptr, *Path);
        checkf(Class, TEXT("Unknown expression %s"), Type);
        return UMaterialEditingLibrary::CreateMaterialExpression(Mat, Class, X, Y);
    }
}
#endif

bool UAstraArt::ImportKit(const FString& File)
{
#if WITH_EDITOR
    TArray<uint8> Data;
    if (!FFileHelper::LoadFileToArray(Data, *File)) return false;
    FMemoryReader In(Data);
    uint32 Magic = 0;
    In << Magic;
    if (Magic != 0x31545341) return false;
    while (!In.AtEnd() && !In.IsError())
    {
        if (!RainArt::ReadMesh(In)) return false;
    }
    return !In.IsError();
#else
    return false;
#endif
}

bool UAstraArt::MakeSurface(const FString& Name, const FString& Shader, const TArray<FString>& Textures, int32 Mode)
{
#if WITH_EDITOR
    using namespace RainArt;
    UMaterial* Mat = Asset<UMaterial>(TEXT("Surface"), Name);
    if (!Mat) return false;
    Mat->PreEditChange(nullptr);
    UMaterialEditingLibrary::DeleteAllMaterialExpressions(Mat);
    Mat->TwoSided = (Mode & 1) != 0;
    Mat->SetUsageByFlag(MATUSAGE_InstancedStaticMeshes, !(Mode & 4));
    Mat->SetUsageByFlag(MATUSAGE_Nanite, !(Mode & (2|4|16)));
    Mat->SetUsageByFlag(MATUSAGE_NiagaraSprites, (Mode & 4) != 0);
    Mat->bTangentSpaceNormal = true;
    Mat->BlendMode = (Mode & 16) ? BLEND_TranslucentGreyTransmittance : ((Mode & 2) ? BLEND_Additive : BLEND_Opaque);
    Mat->bIsSky = (Mode & 8) != 0;
    // This thin shadow multiplies pavement that has already received fog.
    // Fogging its clear margin a second time lights the entire bounding quad.
    if (Name == TEXT("M_Contact")) Mat->bUseTranslucencyVertexFog = false;

    auto* Custom = CastChecked<UMaterialExpressionCustom>(Node(Mat, TEXT("Custom"), -750, -180));
    // Some exposed installations have flexible illuminated threads. Keep
    // the vertex motion separate so the pixel graph can still use derivatives.
    FString Pixel, Deformation;
    const bool bMoves = Shader.Split(TEXT("// ASTRA_VERTEX"), &Pixel, &Deformation);
    Custom->Code = bMoves ? Pixel : Shader;
    Mat->MaxWorldPositionOffsetDisplacement = bMoves ? 245.f : 0.f;
    Custom->Description = Name;
    Custom->OutputType = CMOT_Float3;
    Custom->Inputs.Empty();
    int32 Y = -580;
    auto Input = [&](const TCHAR* Label, const TCHAR* Type, int Output = 0) -> UMaterialExpression*
    {
        UMaterialExpression* E = Node(Mat, Type, -1240, Y);
        Y += 178;
        FCustomInput& I = Custom->Inputs.AddDefaulted_GetRef();
        I.InputName = FName(Label);
        I.Input.Connect(Output, E);
        return E;
    };
    Input(TEXT("UV"), TEXT("TextureCoordinate"));
    if (Shader.Contains(TEXT("VCol"), ESearchCase::CaseSensitive)) Input(TEXT("VCol"), TEXT("VertexColor"));
    if (Shader.Contains(TEXT("VAlpha"), ESearchCase::CaseSensitive)) Input(TEXT("VAlpha"), TEXT("VertexColor"), 4);
    if (Shader.Contains(TEXT("ClockT"), ESearchCase::CaseSensitive)) Input(TEXT("ClockT"), TEXT("Time"));
    if (Shader.Contains(TEXT("InWorld"), ESearchCase::CaseSensitive)) Input(TEXT("InWorld"), TEXT("WorldPosition"));
    if (Shader.Contains(TEXT("EyePos"), ESearchCase::CaseSensitive)) Input(TEXT("EyePos"), TEXT("CameraPositionWS"));
    if (Shader.Contains(TEXT("ObjPos"), ESearchCase::CaseSensitive)) Input(TEXT("ObjPos"), TEXT("ObjectPositionWS"));
    if (Shader.Contains(TEXT("Selector"), ESearchCase::CaseSensitive)) Input(TEXT("Selector"), TEXT("PerInstanceCustomData"));
    if (Shader.Contains(TEXT("LampCode"), ESearchCase::CaseSensitive))
    {
        auto* Switches=CastChecked<UMaterialExpressionPerInstanceCustomData>(
            Input(TEXT("LampCode"),TEXT("PerInstanceCustomData")));
        Switches->DataIndex=1;
    }
    if (Shader.Contains(TEXT("PartRGB"), ESearchCase::CaseSensitive)) Input(TEXT("PartRGB"), TEXT("ParticleColor"));
    if (Shader.Contains(TEXT("PartA"), ESearchCase::CaseSensitive)) Input(TEXT("PartA"), TEXT("ParticleColor"), 4);
    if (Shader.Contains(TEXT("LifeT"), ESearchCase::CaseSensitive)) Input(TEXT("LifeT"), TEXT("DynamicParameter"));
    if (Shader.Contains(TEXT("BeadSeed"), ESearchCase::CaseSensitive)) Input(TEXT("BeadSeed"), TEXT("DynamicParameter"), 1);
    for (const TCHAR* Key : {TEXT("RainLevel"),TEXT("WetFilm")})
    {
        if (!Shader.Contains(Key, ESearchCase::CaseSensitive)) continue;
        UMaterialParameterCollection* Collection=RainArt::Weather();
        if (!Collection) return false;
        const FCollectionScalarParameter* Parameter=Collection->ScalarParameters.FindByPredicate(
            [Key](const FCollectionScalarParameter& Item) { return Item.ParameterName==Key; });
        if (!Parameter) return false;
        auto* Param=CastChecked<UMaterialExpressionCollectionParameter>(Input(Key,TEXT("CollectionParameter")));
        Param->Collection=Collection;
        Param->ParameterName=Key;
        Param->ParameterId=Parameter->Id;
    }
    if (Shader.Contains(TEXT("Cover00"),ESearchCase::CaseSensitive))
    {
        UMaterialParameterCollection* Collection=RainArt::Weather();
        if (!Collection) return false;
        for (const FCollectionVectorParameter& P : Collection->VectorParameters)
        {
            auto* Param=CastChecked<UMaterialExpressionCollectionParameter>(
                Input(*P.ParameterName.ToString(),TEXT("CollectionParameter")));
            Param->Collection=Collection;
            Param->ParameterName=P.ParameterName;
            Param->ParameterId=P.Id;
        }
    }
    for (int32 T = 0; T < Textures.Num(); ++T)
    {
        const FString Label = FString::Printf(TEXT("Art%d"), T);
        auto* Tex = CastChecked<UMaterialExpressionTextureObject>(Input(*Label, TEXT("TextureObject")));
        const FString TexturePath = FString::Printf(TEXT("/Game/Astra/Art/%s.%s"), *Textures[T], *Textures[T]);
        Tex->Texture = LoadObject<UTexture2D>(nullptr, *TexturePath);
        if (!Tex->Texture) return false;
        Tex->SamplerType = Tex->Texture->SRGB ? SAMPLERTYPE_Color : SAMPLERTYPE_LinearColor;
    }

    if (bMoves)
    {
        auto* Move = CastChecked<UMaterialExpressionCustom>(Node(Mat, TEXT("Custom"), -710, 610));
        Move->Code = Deformation;
        Move->Description = TEXT("Swim");
        Move->OutputType = CMOT_Float3;
        Move->Inputs.Empty();
        for (const auto& Source : Custom->Inputs)
        {
            if (Deformation.Contains(Source.InputName.ToString(),ESearchCase::CaseSensitive))
                Move->Inputs.Add(Source);
        }
        Mat->GetEditorOnlyData()->WorldPositionOffset.Connect(0,Move);
    }

    if (Mode & (2|8|16))
    {
        auto* Unlit = CastChecked<UMaterialExpressionSubstrateUnlitBSDF>(Node(Mat, TEXT("SubstrateUnlitBSDF"), -350, -160));
        if (Mode & 16)
        {
            Unlit->TransmittanceColor.Connect(0, Custom);
            if (Mode & 32)
            {
                auto& Glint = Custom->AdditionalOutputs.AddDefaulted_GetRef();
                Glint.OutputName = TEXT("Glint");
                Glint.OutputType = CMOT_Float3;
                Custom->RebuildOutputs();
                Unlit->EmissiveColor.Connect(1, Custom);
            }
        }
        else Unlit->EmissiveColor.Connect(0, Custom);
        Mat->GetEditorOnlyData()->FrontMaterial.Connect(0, Unlit);
    }
    else
    {
        auto Out = [&](const TCHAR* Label, ECustomMaterialOutputType Type)
        {
            FCustomOutput& Pin = Custom->AdditionalOutputs.AddDefaulted_GetRef();
            Pin.OutputName = FName(Label);
            Pin.OutputType = Type;
        };
        Out(TEXT("Spec"), CMOT_Float3);
        Out(TEXT("Micro"), CMOT_Float1);
        Out(TEXT("Bump"), CMOT_Float3);
        Out(TEXT("Glow"), CMOT_Float3);
        Custom->RebuildOutputs();
        auto* Slab = CastChecked<UMaterialExpressionSubstrateSlabBSDF>(Node(Mat, TEXT("SubstrateSlabBSDF"), -350, -160));
        Slab->DiffuseAlbedo.Connect(0, Custom);
        Slab->F0.Connect(1, Custom);
        Slab->Roughness.Connect(2, Custom);
        Slab->Normal.Connect(3, Custom);
        Slab->EmissiveColor.Connect(4, Custom);
        Mat->GetEditorOnlyData()->FrontMaterial.Connect(0, Slab);
    }
    Mat->PostEditChange();
    UE_LOG(LogTemp, Display, TEXT("Astra surface %s, %d samples"), *Name, Textures.Num());
    return Save(Mat);
#else
    return false;
#endif
}

void UAstraArt::FinishArt()
{
#if WITH_EDITOR
    FAssetCompilingManager::Get().FinishAllCompilation();
#endif
}
