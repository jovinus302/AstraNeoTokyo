using UnrealBuildTool;

public class Astra : ModuleRules
{
    public Astra(ReadOnlyTargetRules target) : base(target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new [] { "Core", "CoreUObject", "Engine", "InputCore", "PCG" });
        PrivateDependencyModuleNames.AddRange(new [] {
            "Niagara", "LevelSequence", "MovieScene", "MovieSceneTracks", "CinematicCamera",
            "MovieRenderPipelineCore", "MovieRenderPipelineRenderPasses", "MovieRenderPipelineMP4Encoder",
            "RHI", "RenderCore", "Slate", "SlateCore", "ImageWrapper"
        });
        if (target.bBuildEditor)
        {
            PrivateDependencyModuleNames.AddRange(new [] {
                "UnrealEd", "AssetRegistry", "MeshDescription", "StaticMeshDescription",
                "MaterialEditor", "AssetTools"
            });
        }
    }
}
