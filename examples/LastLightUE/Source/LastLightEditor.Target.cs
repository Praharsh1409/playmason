using UnrealBuildTool;

public class LastLightEditorTarget : TargetRules
{
    public LastLightEditorTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V7;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_8;
        ExtraModuleNames.Add("LastLight");
    }
}
