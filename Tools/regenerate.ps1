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
    Invoke-KitProgram posters python @('Tools\posters.py')
    Invoke-KitProgram patina python @('Tools\patina.py')
    Invoke-KitProgram commute python @('Tools\commute.py')
    $env:ASTRA_BLEND = if ($BlendFile) { '1' } else { '0' }
    Invoke-KitProgram kit blender ($factory + 'Tools\kit.py')
}
Build-AstraEditor
$env:ASTRA_SEED = [string]$Seed
$env:ASTRA_RINGS = [string]$Rings
$env:ASTRA_ONLY = ''
$env:ASTRA_STEPS = if ($AllArt) { 'art,surface,kit,weather,level' } else { 'level' }
if (!(Test-Path -LiteralPath "$Root\Content\Maps\RainLine.umap")) {
    Invoke-AstraScript prepare ASTRA_PREPARED -NullRHI
}
Invoke-AstraScript assemble ASTRA_ASSEMBLED -NullRHI
if ($Package) { & "$PSScriptRoot\package.ps1" }
