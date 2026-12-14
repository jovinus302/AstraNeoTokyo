$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$UE = if ($env:ASTRA_ENGINE) { $env:ASTRA_ENGINE } else { 'C:\Users\siheon.ryu\Epic Games\UE_5.9\Engine' }
$Proj = Join-Path $Root 'Astra.uproject'
$UBT = Join-Path $UE 'Build\BatchFiles\Build.bat'
$UAT = Join-Path $UE 'Build\BatchFiles\RunUAT.bat'
$Editor = Join-Path $UE 'Binaries\Win64\UnrealEditor-Cmd.exe'
$Game = Join-Path $Root 'Builds\Windows\Astra.exe'
$Work = Join-Path $Root 'Work'
New-Item -ItemType Directory -Path $Work -Force | Out-Null
Set-Location -LiteralPath $Root

function Build-AstraEditor {
    & $UBT AstraEditor Win64 Development "-Project=$Proj" -WaitMutex -NoHotReloadFromIDE -MaxParallelActions=14
    if ($LASTEXITCODE) { throw "Editor target returned $LASTEXITCODE" }
}

function Invoke-AstraScript ([string]$Script, [string]$Marker, [switch]$NullRHI) {
    $Log = Join-Path $Work "$Script.log"
    $Extra = @()
    if ($NullRHI) { $Extra += '-nullrhi' }
    & $Editor $Proj "-ExecutePythonScript=$Root\Tools\$Script.py" -NoSplash -NoSound -Unattended -NoP4 -NoLiveCoding -RenderOffscreen -NoWrite "-abslog=$Log" @Extra
    if ($LASTEXITCODE -or !(Select-String -LiteralPath $Log -SimpleMatch $Marker -Quiet)) {
        Get-Content -LiteralPath $Log -Tail 55
        throw "Editor script $Script failed. See $Log"
    }
}
