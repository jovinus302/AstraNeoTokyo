param(
    [int]$Seed=620431, [ValidateRange(0,6)][int]$Rings=2,
    [switch]$AllArt, [switch]$ReuseStudio, [switch]$BlendFile, [switch]$Package
)
. "$PSScriptRoot\env.ps1"

function Invoke-KitProgram ([string]$Name,[string]$Program,[string[]]$Options) {
    $logPath = Join-Path $Work "$Name.txt"
    $errPath = Join-Path $Work "$Name-errors.txt"
    $proc = Start-Process -FilePath $Program -ArgumentList $Options -PassThru -Wait -WindowStyle Hidden -RedirectStandardOutput $logPath -RedirectStandardError $errPath
    if ($proc.ExitCode) {
        Get-Content $logPath -Tail 16
        Get-Content $errPath -Tail 16
        throw "$Name returned $($proc.ExitCode)"
    }
    Get-Content $logPath -Tail 4
}

if ($AllArt) {
    $factory = @('--background','--factory-startup','--python-exit-code','1','--python')
    if (!$ReuseStudio) { Invoke-KitProgram studio blender ($factory + 'Tools\studio.py') }
    Invoke-KitProgram letterpress python @('Tools\letterpress.py')
    Invoke-KitProgram bottles python @('Tools\bottles.py')
    Invoke-KitProgram acoustics python @('Tools\acoustics.py')
    Invoke-KitProgram afterhours python @('Tools\afterhours.py')
    Invoke-KitProgram dockets python @('Tools\dockets.py')
    Invoke-KitProgram posters python @('Tools\posters.py')
    Invoke-KitProgram patina python @('Tools\patina.py')
    Invoke-KitProgram residence python @('Tools\residence.py')
    Invoke-KitProgram complexion python @('Tools\complexion.py')
    Invoke-KitProgram filterglass python @('Tools\filterglass.py')
    Invoke-KitProgram reflections python @('Tools\reflections.py')
    Invoke-KitProgram commute python @('Tools\commute.py')
    $env:ASTRA_BLEND = if ($BlendFile) { '1' } else { '0' }
    Invoke-KitProgram kit blender ($factory + 'Tools\kit.py')
}
Build-AstraEditor
$env:ASTRA_SEED = [string]$Seed
$env:ASTRA_RINGS = [string]$Rings
$env:ASTRA_ONLY = ''
$env:ASTRA_STEPS = if ($AllArt) { 'art,audio,surface,kit,weather,level,sequence' } else { 'level,sequence' }
if (!(Test-Path -LiteralPath "$Root\Content\Maps\RainLine.umap")) {
    Invoke-AstraScript prepare ASTRA_PREPARED -NullRHI
}
Invoke-AstraScript assemble ASTRA_ASSEMBLED -NullRHI
if ($Package) { & "$PSScriptRoot\package.ps1" }
