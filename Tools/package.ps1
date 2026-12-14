param([switch]$SkipBuild, [switch]$Iterate, [string]$Destination="Builds")
. "$PSScriptRoot\env.ps1"
$Options = @('-skipzenstore')
if (!$SkipBuild) {
    Build-AstraEditor
    $Options += '-build'
}
if ($Iterate) { $Options += '-iterate' }
$Archive = Join-Path $Root $Destination
$CookLog = Join-Path $Work 'last-cook.txt'
& $UAT BuildCookRun "-project=$Proj" -noP4 -unattended -NoCompileEditor -skipbuildeditor -utf8output -platform=Win64 -clientconfig=Development -cook -map=/Game/Maps/RainLine -stage -pak -iostore -compressed -archive "-archivedirectory=$Archive" -nodebuginfo @Options | Tee-Object -FilePath $CookLog
if ($LASTEXITCODE) { throw "BuildCookRun failed with $LASTEXITCODE" }
if (Select-String -Path $CookLog -Pattern "Failed to compile Material|doesn't have a valid ShaderMap|Failed to load '/Game/|Can't find file '/Game/" -Quiet) {
    throw "Packaged assets failed validation. See $CookLog"
}
if (!(Test-Path -LiteralPath "$Archive\Windows\Astra.exe")) { throw 'Missing bootstrap executable' }
Write-Host "Astra package ready at $Archive\Windows\Astra.exe"
