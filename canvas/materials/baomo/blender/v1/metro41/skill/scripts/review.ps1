param([string]$Source,[string]$Baseline,[string]$Runtime,[string]$Python)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
function Invoke-MetroTest { & $Python @args; if($LASTEXITCODE){throw "Failed $args"} }
Invoke-MetroTest validate.py $Source
Invoke-MetroTest compare.py $Source
Invoke-MetroTest inspect_frames.py split.mp4
Invoke-MetroTest calibrate.py $Source split.mp4 check
Invoke-MetroTest motion30.py $Source split.mp4 check
Invoke-MetroTest diagnostic.py $Source $Baseline split.mp4
Invoke-MetroTest joints40.py $Runtime
Invoke-MetroTest sheet.py $Source
& $Python report30.py $Source $Baseline review
if($LASTEXITCODE -eq 2){Write-Warning 'Review required. See result.json.'}elseif($LASTEXITCODE){throw 'Metrics failed'}
if((Get-Content check.json -Raw|ConvertFrom-Json).regressions.Count){Write-Warning 'Review required. See check.json.'}
