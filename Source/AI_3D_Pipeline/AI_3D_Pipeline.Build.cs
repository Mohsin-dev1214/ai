// Copyright Epic Games, Inc. All Rights Reserved.

using UnrealBuildTool;

public class AI_3D_Pipeline : ModuleRules
{
	public AI_3D_Pipeline(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = ModuleRules.PCHUsageMode.UseExplicitOrSharedPCHs;
		
		PublicIncludePaths.AddRange(
			new string[] {
			}
		);
				
		PrivateIncludePaths.AddRange(
			new string[] {
			}
		);
			
		PublicDependencyModuleNames.AddRange(
			new string[]
			{
				"Core",
				"CoreUObject",
				"Engine",
				"InputCore",
				"HeadMountedDisplay",
				"Slate",
				"SlateCore",
				"EditorStyle",
				"EditorWidgets",
				"ToolMenus",
				"EditorSubsystem",
				"UMG",
				"RenderCore",
				"RHI",
				"UnrealEd",
				"PythonScriptPlugin",
				"Json",
				"JsonUtilities",
				"HTTP",
				"LevelSequence",
				"CinematicCamera"
			}
		);
			
		PrivateDependencyModuleNames.AddRange(
			new string[]
			{
				"Projects",
				"EditorStyle",
				"EditorWidgets",
				"ToolMenus",
				"UnrealEd",
				"ToolMenus",
				"CoreUObject",
				"Engine",
				"Slate",
				"SlateCore",
				"PythonScriptPlugin",
				"Json",
				"JsonUtilities",
				"HTTP",
				"LevelSequence",
				"CinematicCamera",
				"MovieScene",
				"MovieRenderQueue",
				"MovieSceneTools",
				"AssetTools",
				"ContentBrowser",
				"PropertyEditor",
				"WorkspaceMenuStructure",
				"EditorWidgets",
				"ToolWidgets"
			}
		);
		
		DynamicallyLoadedModuleNames.AddRange(
			new string[]
			{
			}
		);
	}
}

