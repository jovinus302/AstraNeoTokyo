param(
    [string]$Name="FilmCheck", [ValidateSet("Film","Reel","Render")][string]$Path="Film",
    [ValidateRange(0,1439)][int]$FirstFrame=0, [ValidateRange(1,1440)][int]$Count=1440,
    [int]$PreviewWidth=1920, [int]$PreviewHeight=1080,
    [switch]$Presented, [string]$Exec="", [string]$Extra="", [switch]$EditorGame
)
. "$PSScriptRoot\env.ps1"
$Dir = Join-Path $Work $Name
New-Item -ItemType Directory -Path $Dir -Force | Out-Null
$Sampler = Start-Process -FilePath nvidia-smi -WindowStyle Hidden -PassThru -ArgumentList '--query-gpu=timestamp,memory.used,utilization.gpu,power.draw,clocks.gr --format=csv,noheader,nounits -lms 250' -RedirectStandardOutput "$Dir\Board.csv" -RedirectStandardError "$Dir\Board.err"
$Timer = [Diagnostics.Stopwatch]::StartNew()
try {
    & "$PSScriptRoot\view.ps1" -Path $Path -Name $Name -Warm 84 -Exec $Exec -Presented:$Presented -EditorGame:$EditorGame -Width $PreviewWidth -Height $PreviewHeight -More "-MovieFrames=$Count -FirstFrame=$FirstFrame $Extra"
} finally {
    $Timer.Stop()
    if (!$Sampler.HasExited) { Stop-Process -InputObject $Sampler }
    $Usage = Get-Content -LiteralPath "$Dir\Board.csv" | ForEach-Object { if ($_ -match '^[^,]+,\s*(\d+),') { [int]$Matches[1] } }
    $Peak = $Usage | Measure-Object -Maximum
    Write-Host ("Movie check with startup {0:N1} s, {1} board samples, peak {2} MiB" -f $Timer.Elapsed.TotalSeconds,$Peak.Count,$Peak.Maximum)
}
if ($Path -eq "Render" -and ($Extra -notmatch "-AbortRender" -or $Extra -match "-RetryRender")) {
    $Movie = Get-ChildItem -LiteralPath $Dir -File -Filter '*.mp4' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (!$Movie) { throw "No movie produced in $Dir" }
    $Info = & ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,profile,width,height,duration,nb_frames,avg_frame_rate,bit_rate -of json $Movie.FullName
    if ($LASTEXITCODE) { throw 'Invalid MP4 container' }
    $Info | Set-Content -Encoding ASCII "$Dir\probe.json"
    $Info
    $Stream = ($Info | ConvertFrom-Json).streams[0]
    if ($Stream.codec_name -ne 'h264' -or [int]$Stream.nb_frames -ne [Math]::Min($Count,1440-$FirstFrame)) {
        throw "Incorrect encoded format or number of frames"
    }
}
