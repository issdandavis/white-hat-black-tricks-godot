// White Hat, Black Tricks — Harbor State College
// Editor target. Required so the Unreal Editor can load this game module.

using UnrealBuildTool;
using System.Collections.Generic;

public class CollegeHackerEditorTarget : TargetRules
{
	public CollegeHackerEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.V5;
		IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_4;
		ExtraModuleNames.Add("CollegeHacker");
	}
}
