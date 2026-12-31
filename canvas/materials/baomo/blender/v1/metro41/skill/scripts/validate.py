import cv2 as cv, numpy as np,sys
from pathlib import Path
v=cv.VideoCapture('split.mp4')
sample=cv.VideoCapture(sys.argv[1])
w=cv.VideoCapture('white.mp4')
cuts=[0,55,152,276,368,480,616]
stats=[];scores=[];head=[]
for t in range(616):
 ok,a=v.read();assert ok and a.shape==(720,1280,3)
 ok,b=w.read();assert ok and b.shape==(360,640,3)
 ok,ref=sample.read();assert ok
 image=a[360:,320:960]
 scores.append([cv.PSNR(a[:360],ref[:360]),cv.PSNR(image,b)])
 if t:stats.append([cv.absdiff(p,q).mean() for p,q in zip(prev,[ref[360:,320:960],image])])
 prev=[ref[360:,320:960],image]
 if t in [220,275,368,479,505,615]:
  B,G,R=image.astype(float).transpose(2,0,1)
  y,x=np.where((R>B+35)&(R>G*2.4) if t<480 else (B>R+35)&(B>G*1.2))
  print('frame',t,'top bottom',y.min(),y.max(),'visible height',round((np.ptp(y)+1)/360,3))
assert not v.read()[0] and not w.read()[0]
print('min PSNR top and bottom',np.min(scores,axis=0))
for a,b in zip(cuts,cuts[1:]):
 s=np.array(stats[a:b-1]); print(a,'mean ref/R4',s.mean(0),'min/max R4',s[:,1].min(),s[:,1].max(),'peak',a+1+np.argmax(s[:,1]))
import subprocess,json
def probe(path):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))['streams']
video,audio=probe('split.mp4')
assert video['r_frame_rate']=='24/1' and video['nb_frames']=='616'
assert audio['codec_name']=='aac' and abs(float(audio['duration'])-25.687)<.01
reader=cv.VideoCapture('split.mp4')
jumps=[]
for i in range(616):
 ok,im=reader.read();assert ok
 if i:jumps.append(cv.absdiff(im[:360],previous).mean())
 previous=im[:360].copy()
assert sorted((np.argsort(jumps)[-5:]+1).tolist())==cuts[1:-1]
print('Timing and cuts OK')
