param([Parameter(Mandatory)][ValidateSet("m-a","m-b","m-c","m-d")][string]$Tag)
. "$PSScriptRoot\env.ps1"
$From = Join-Path $Root 'Builds\Windows'
$To = Join-Path $Root "Builds\Milestones\$Tag\Windows"
if (!(Test-Path -LiteralPath "$From\Astra.exe")) { throw 'Build the game first' }
if (Test-Path -LiteralPath $To) { throw "Milestone already archived at $To" }
New-Item -ItemType Directory -Path $To -Force | Out-Null
# Copy the payload and manifests. Exclude local settings, profiling, logs and transient pipeline caches.
Get-ChildItem -LiteralPath $From -File -Recurse | ForEach-Object {
    $rel = $_.FullName.Substring($From.Length + 1)
    if ($rel -notlike 'Astra\Saved\*' -and $rel -notlike 'Engine\Saved\*') {
        $path = Join-Path $To $rel
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $path) | Out-Null
        Copy-Item -LiteralPath $_.FullName -Destination $path
        if ((Get-Item -LiteralPath $path).Length -ne $_.Length) { throw "Truncated file $rel" }
    }
}
$verify = @('Astra.exe','Astra\Binaries\Win64\Astra.exe')
$verify += Get-ChildItem -Path "$From\Astra\Content\Paks\*" -File | ForEach-Object { $_.FullName.Substring($From.Length + 1) }
foreach ($part in $verify) {
    $src = (Get-FileHash -LiteralPath "$From\$part" -Algorithm SHA256).Hash
    $dst = (Get-FileHash -LiteralPath "$To\$part" -Algorithm SHA256).Hash
    if ($src -ne $dst) { throw "Damaged copy of $part" }
    Write-Host "$part $dst"
}
Write-Host "Archive verified at $To\Astra.exe"
