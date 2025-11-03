// Copyright Epic Games, Inc. All Rights Reserved.

using UnrealBuildTool;

public class AI_3D_PipelineEditor : ModuleRules
{
	public AI_3D_PipelineEditor(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = ModuleRules.PCHUsageMode.UseExplicitOrSharedPCHs;
		
		PublicDependencyModuleNames.AddRange(
			new string[]
			{
				"Core",
				"CoreUObject",
				"Engine",
				"EditorStyle",
				"EditorWidgets",
				"ToolMenus",
				"EditorSubsystem",
				"UnrealEd",
				"PythonScriptPlugin",
				"AI_3D_Pipeline"
			}
		);
			
		PrivateDependencyModuleNames.AddRange(
			new string[]
			{
				"Projects",
				"InputCore",
				"ToolMenus",
				"CoreUObject",
				"Engine",
				"Slate",
				"SlateCore",
				"EditorStyle",
				"EditorWidgets",
				"ToolMenus",
				"UnrealEd",
				"AI_3D_Pipeline",
				"PythonScriptPlugin",
				"AssetTools",
				"ContentBrowser",
				"PropertyEditor",
				"WorkspaceMenuStructure",
				"EditorWidgets",
				"ToolWidgets",
				"Json",
				"JsonUtilities",
				"HTTP"
			}
		);
	}
}

