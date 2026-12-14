# Capture our own built map without moving traffic or weather particles.
# Rebuild the street or skyline environment seen in the moving windows.
param([int]$Size=992,[switch]$Air)
$Prefix = if ($Air) { "CloudSky" } else { "StreetSky" }
$Option = if ($Air) { "--capture-air" } else { "--capture" }
$Centre = if ($Air) { "-EyeX=-568 -EyeY=-163 -EyeZ=21396" } else { "-EyeX=-832 -EyeY=33 -EyeZ=126" }
$ErrorActionPreference='Stop'
$Faces=@(@(0,0),@(0,90),@(0,180),@(0,-90),@(90,0),@(-90,0))
for ($i=0;$i -lt 6;++$i) {
    $Yaw=$Faces[$i][1]
    $Pitch=$Faces[$i][0]
    $View="$Centre -EyePitch=$Pitch -EyeYaw=$Yaw -EyeFOV=96 -MotionMask=0 -RainMask=0"
    & "$PSScriptRoot\view.ps1" -Path Still -Name "$Prefix$i" -Warm 102 -Width $Size -Height $Size -More $View
}
python "$PSScriptRoot\reflections.py" $Option
if ($LASTEXITCODE) { throw 'Game panorama projection failed' }
