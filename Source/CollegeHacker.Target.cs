// White Hat, Black Tricks — Harbor State College
// Unbuilt starter kit. Generate project files in Unreal Editor or with UnrealVersionSelector.

using UnrealBuildTool;
using System.Collections.Generic;

public class CollegeHackerTarget : TargetRules
{
	public CollegeHackerTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.V5;
		IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_4;
		ExtraModuleNames.Add("CollegeHacker");
	}
}
