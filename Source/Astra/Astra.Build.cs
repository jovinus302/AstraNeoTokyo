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
                "MaterialEditor", "AssetTools", "NiagaraEditor", "NiagaraShader", "ContentBrowser", "ContentBrowserData"
            });
            // 5.9 keeps the lightweight emitter authoring headers internal to the Niagara plugin.
            // Only the editor builds these assets. Runtime consumes normal cooked Niagara systems.
            PrivateIncludePaths.Add(System.IO.Path.Combine(EngineDirectory,"Plugins/FX/Niagara/Source/Niagara/Internal"));
            PrivateIncludePaths.Add(System.IO.Path.Combine(EngineDirectory,"Plugins/FX/Niagara/Source/NiagaraShader/Internal"));
        }
    }
}
