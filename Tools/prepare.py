"""Editor probe and empty map bootstrap. Run in a fresh editor process."""
import os
import unreal as ue

root = os.path.abspath(ue.Paths.project_dir())
ue.log("Astra editor ready in " + root)
ue.log("Astra APIs: " + str([n for n in dir(ue.AstraArt) if not n.startswith("_")]))
editor = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
if not ue.EditorAssetLibrary.does_asset_exist("/Game/Maps/RainLine"):
    assert editor.new_level("/Game/Maps/RainLine")
    assert editor.save_current_level()
ue.log("ASTRA_PREPARED")
