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
            "RHI", "RenderCore", "Slate", "SlateCore", "UMG", "ImageWrapper"
        });
        // UE 5.9's MP4 output header includes the per-platform writer by short name.
        // Match the Win64 module's include search path when configuring that output.
        string writer = System.IO.Path.Combine(EngineDirectory,
            "Plugins/MovieScene/MovieRenderPipeline/Source/MovieRenderPipelineMP4Encoder/Private");
        PrivateIncludePaths.Add(writer);
        PrivateIncludePaths.Add(System.IO.Path.Combine(writer,"Windows"));
        if (target.bBuildEditor)
        {
            PrivateDependencyModuleNames.AddRange(new [] {
                "UnrealEd", "AssetRegistry", "MeshDescription", "StaticMeshDescription",
                "MaterialEditor", "AssetTools", "NiagaraEditor", "NiagaraShader", "ContentBrowser", "ContentBrowserData"
            });
            // 5.9 keeps the lightweight emitter authoring headers internal to the Niagara plugin.
            // Only the editor builds these assets. Runtime consumes normal cooked Niagara systems.
            PrivateIncludePaths.Add(System.IO.Path.Combine(EngineDirectory,"Plugins/FX/Niagara/Source/Niagara/Internal"));
            PrivateIncludePaths.Add(System.IO.Path.Combine(EngineDirectory,"Plugins/FX/Niagara/Source/NiagaraShader/Internal"));
        }
    }
}
