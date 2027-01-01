param($Blender,$Python)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
& $Blender -b -t 8 --python-exit-code 1 -P final42.py *> build.log
if($LASTEXITCODE){throw 'See build.log'}
& $Blender -b Metro.blend -t 8 --python-exit-code 1 -P rig.py -P camera42.py -P framed42.py -P contacts.py -P floor.py -P audit.py -P leg42.py -P knee_space.py -P contact_surface.py *> audit.log
if($LASTEXITCODE){throw 'See audit.log'}
Copy-Item Framed.blend Metro.blend -Force
& $Python motion_review.py
if($LASTEXITCODE){throw 'See motion-review.json'}


