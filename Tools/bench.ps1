param([string]$Name="Benchmark",[float]$Seconds=45,[int]$Warm=280,[string]$Exec="",[switch]$Presented,
      [switch]$LiveSound,[switch]$TraceSound,[int]$TaskLights=-1,[ValidateRange(0,1)][float]$Rain=.86,
      [switch]$TraceService)
. "$PSScriptRoot\env.ps1"
$PathToSamples = Join-Path $Work $Name
New-Item -ItemType Directory -Path $PathToSamples -Force | Out-Null
$Sampler = Start-Process -FilePath nvidia-smi -WindowStyle Hidden -PassThru -ArgumentList '--query-gpu=timestamp,memory.used,utilization.gpu,power.draw,clocks.gr --format=csv,noheader,nounits -lms 250' -RedirectStandardOutput "$PathToSamples\Board.csv" -RedirectStandardError "$PathToSamples\Board.err"
try {
    $Sound = if ($LiveSound) { '-LiveMix' } else { '' }
    if ($TraceSound) { $Sound += ' -AudioTrace' }
    if ($TraceService) { $Sound += ' -RoadTrace -CrowdTrace -WeatherTrace' }
    if ($TaskLights -ge 0) { $Sound += " -TaskLights=$TaskLights" }
    & "$PSScriptRoot\view.ps1" -Path Bench -Name $Name -Warm $Warm -Seconds $Seconds -Rain $Rain -Exec $Exec -Presented:$Presented -More $Sound
} finally {
    if (!$Sampler.HasExited) { Stop-Process -InputObject $Sampler }
}
Get-Content -LiteralPath "$PathToSamples\RainLine.csv" -First 1 | ForEach-Object { $_.Substring(0,[Math]::Min(512,$_.Length)) }
Get-Content -LiteralPath "$PathToSamples\Board.csv" -Last 1
