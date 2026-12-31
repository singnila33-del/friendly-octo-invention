param([string]$Source,[string]$Baseline,[string]$Python,[string]$Runtime,[string]$Blender,[string]$ModelDir)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$env:PYTHONPATH=''
$env:PYTHONOPTIMIZE='0'
function Invoke-MetroStage {param($program) & $program @args; if($LASTEXITCODE){throw "Stage failed $args"} }
& $Python repair.py check; if($LASTEXITCODE){throw "Repair review pending"}
New-Item -ItemType Directory frames |Out-Null
Invoke-MetroStage $Python report30.py $Source $Baseline plan
Invoke-MetroStage $Python pose.py $Source $ModelDir
Invoke-MetroStage $Python prior40.py $Runtime
Invoke-MetroStage $Python calibrate.py $Source $Baseline fit
Invoke-MetroStage $Python motion30.py $Source $Baseline fit
Invoke-MetroStage $Python offset.py $Source $Baseline
Invoke-MetroStage $Blender -b -t 8 --python-exit-code 1 -P final41.py *> build.log
Invoke-MetroStage $Blender -b Metro.blend -t 8 --python-exit-code 1 -P rig.py -P contacts.py -P floor.py -P audit.py *> audit.log
foreach($n in 1..6){
 $ids=& $Python checkpoint.py $Source $n plan
 if($LASTEXITCODE){throw 'Reference check failed'}
 Invoke-MetroStage $Blender -b Metro.blend -t 8 -o "$PSScriptRoot/frames/v1_" -f $ids *> "trial$n.log"
 & $Python checkpoint.py $Source $n verify; if($LASTEXITCODE){& $Python repair.py fail "shot-$n" "Checkpoint failed"; throw "Checkpoint failed"}
 if((Read-Host "逐张查看 trial-*.png 与原片，确认第 $n 镜姿势和接触无误后输入 OK") -ne 'OK'){& $Python repair.py fail "shot-$n" "Rejected at visual review"; throw '暂停返修'}
 Invoke-MetroStage $Python pending.py $n
 & ./shots.ps1 $Python $Blender $Source $n $n
 & $Python checkpoint.py $Source $n verify; if($LASTEXITCODE){& $Python repair.py fail "shot-$n" "Checkpoint failed"; throw "Checkpoint failed"}
 if((Read-Host "检查 QC$n.jpg、相邻帧和切点，通过后输入 OK") -ne 'OK'){& $Python repair.py fail "shot-$n" "Rejected at visual review"; throw '暂停返修'}
}
Invoke-MetroStage $Python compose.py $Source
& ./review.ps1 -Source $Source -Baseline $Baseline -Runtime $Runtime -Python $Python


