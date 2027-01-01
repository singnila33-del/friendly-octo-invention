param($Python,$Blender,$Source,[int]$From=1,[int]$To=6)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
& $Python repair.py check; if($LASTEXITCODE){throw "Repair review pending"}
$cuts=1,56,153,277,369,481,617
foreach($n in $From..$To){
 & $Python pending.py $n; if($LASTEXITCODE){throw "Manual review pending"}
 $range="$($cuts[$n-1])..$($cuts[$n]-1)"
 & $Blender -b Metro.blend -t 8 -o "$PSScriptRoot/frames/v1_" -f $range *> "render$n.log"
 if($LASTEXITCODE){throw "Blender failed in shot $n"}
 & $Python gate.py $Source $n
 if($LASTEXITCODE){& $Python repair.py fail "shot-$n" "Shot gate failed"; throw "Shot $n requires correction"}
}


