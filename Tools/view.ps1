param(
    [string]$Path = 'Street', [string]$Name = 'Preview',
    [int]$Frames = 96, [int]$Warm = 96, [int]$Width = 1920, [int]$Height = 1080,
    [float]$Seconds = 45, [float]$Rain = .86,
    [string]$More = '', [string]$Exec = '', [switch]$EditorGame, [switch]$Presented
)
. "$PSScriptRoot\env.ps1"
$Folder = Join-Path $Work $Name
New-Item -ItemType Directory -Path $Folder -Force | Out-Null
$Log = Join-Path $Folder 'play.log'
$Target = $Game
$ArgsList = @()
if ($EditorGame) {
    $Target = $Editor
    $ArgsList += @($Proj,'-game')
}
$ArgsList += @('-unattended','-nosplash','-nosound','-NoP4','-NoLiveCoding','-NoWrite',
    '-windowed','-ForceRes',"-ResX=$Width","-ResY=$Height",'-NoVSync',"-AstraCheck=$Path",
    "-Rain=$Rain","-Warm=$Warm","-Frames=$Frames","-AstraDuration=$Seconds","-CapturePath=$Folder","-abslog=$Log")
if ($More -match '-CheckSound|-LiveMix') {
    $ArgsList = @($ArgsList | Where-Object { $_ -ne '-nosound' })
    $ArgsList += '-AudioMixer'
    if ($More -match '-CheckSound') { $ArgsList += '-DeterministicAudio' }
}
if ($Path -ne 'Controls') { $ArgsList += '-NoScreenMessages' }
if (!$Presented) { $ArgsList += '-RenderOffscreen' }
if ($Path -ne 'Bench' -and $More -notmatch '-WallTime') { $ArgsList += @('-UseFixedTimeStep','-fps=24') }
else { $ArgsList += '-csvGpuStats' }
if ($More.Trim()) { $ArgsList += ($More.Trim() -split ' +') }
if ($Exec) { $ArgsList += ('-ExecCmds="' + $Exec + '"') }
$Process = Start-Process -FilePath $Target -ArgumentList $ArgsList -WindowStyle Hidden -PassThru -Wait -RedirectStandardOutput "$Folder\play.out" -RedirectStandardError "$Folder\play.err"
if (!(Test-Path -LiteralPath $Log)) { throw "Game failed to start ($($Process.ExitCode))" }
Select-String -Path $Log -CaseSensitive -Pattern 'ASTRA_|Fatal error|Assertion failed|Failed to compile|LogMaterial: Warning|LogWindows: Error: Error' | Select-Object -Last 20 | ForEach-Object Line
if ($Process.ExitCode -ne 0) { throw "Game returned $($Process.ExitCode)" }
if (Select-String -LiteralPath $Log -Pattern 'Failed to compile Material|Default Material will be used in game|Fatal error|Assertion failed' -Quiet) {
    throw "Render check failed. See $Log"
}
if ($Path -eq 'Controls' -and !(Select-String -LiteralPath $Log -Pattern 'ASTRA_CONTROL_CHECK complete errors=0' -Quiet)) {
    throw "Controls check failed. See $Log"
}
if ($Path -in @('Film','Render','Reel')) {
    if (!(Select-String -LiteralPath $Log -Pattern 'ASTRA_MOVIE_CHECK complete errors=0' -Quiet)) {
        throw "Film or control restoration check failed. See $Log"
    }
    if ($Path -eq 'Render' -and $More -match '-RetryRender') {
        if (!(Select-String -LiteralPath $Log -Pattern 'ASTRA_EXPORT_END ok=0' -Quiet) -or
            !(Select-String -LiteralPath $Log -Pattern 'ASTRA_EXPORT_END ok=1' -Quiet) -or
            !(Test-Path -LiteralPath "$Folder\Astra_RainLine.mp4.partial") -or
            !(Test-Path -LiteralPath "$Folder\Astra_RainLine_02.mp4")) {
            throw "Render retry lost the partial file or failed to create a fresh movie. See $Log"
        }
    } elseif ($Path -eq 'Render' -and $More -match '-AbortRender') {
        if (!(Select-String -LiteralPath $Log -Pattern 'ASTRA_EXPORT_END ok=0' -Quiet) -or
            (Get-ChildItem -LiteralPath $Folder -Filter '*.mp4' -File)) {
            throw "Render cancellation check failed. See $Log"
        }
    } elseif ($Path -eq 'Render' -and !(Select-String -LiteralPath $Log -Pattern 'ASTRA_EXPORT_END ok=1' -Quiet)) {
        throw "MP4 export failed. See $Log"
    }
} elseif ($Path -eq 'Bench') {
    if (!(Test-Path -LiteralPath "$Folder\RainLine.csv")) { throw "No CSV file in $Folder" }
} elseif (!(Test-Path -LiteralPath "$Folder\0000.png")) {
    throw "No frame in $Folder"
}
