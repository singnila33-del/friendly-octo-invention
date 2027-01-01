from pathlib import Path
import subprocess as sp,sys
import repair
if repair.main("check"): raise SystemExit("Repair review pending")
for shot in range(1,7): sp.run([sys.executable,"pending.py",str(shot)],check=True)
source=Path(sys.argv[1])
assert source.is_file()
assert all(Path('frames/v1_%04d.png'%f).is_file() for f in range(1,617))
base=['ffmpeg','-loglevel','error','-y']
codec=['-c:v','libx264','-preset','fast','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart']
sp.run(base+['-framerate','24','-start_number','1','-i','frames/v1_%04d.png','-frames:v','616']+codec+['white.mp4'],check=True)
sp.run(base+['-i',str(source),'-framerate','24','-start_number','1','-i','frames/v1_%04d.png','-filter_complex','[0:v]crop=1280:360:0:0,setpts=PTS-STARTPTS[top];[1:v]pad=1280:360:320:0:black[bottom];[top][bottom]vstack=shortest=1[out]','-map','[out]','-map','0:a?','-c:a','copy','-t','25.666667']+codec+['split.mp4'],check=True)

sp.run([sys.executable,'evidence.py',str(source),'6'],check=True)

