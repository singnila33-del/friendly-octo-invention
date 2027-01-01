import cv2 as cv,numpy as np,json,sys
from pathlib import Path
def seq(ids,cols,file):
 frames=[]
 for t in ids:
  src.set(1,t)
  ref=cv.convertScaleAbs(src.read()[1][:360,320:960],alpha=1.7)
  img=cv.imread(f'frames/v1_{t+1:04}.png')
  pair=cv.resize(np.hstack([ref,img]),(400,112),interpolation=cv.INTER_AREA)
  cv.putText(pair,str(t),(3,16),0,.48,(0,255,255),1)
  frames.append(pair)
 cv.imwrite(file,np.vstack([np.hstack(frames[i:i+cols]) for i in range(0,len(frames),cols)]))
src=cv.VideoCapture(sys.argv[1])
if sys.argv[2]=='1':
 seq(range(26),2,'first26.jpg')
else:
 seq(range(611,616),1,'last5.jpg')
 x=cv.VideoCapture('split.mp4')
 out=[]
 for t in range(616):
  ok,z=x.read()
  assert ok
  if t>=611:
   crop=z[360:,320:960]
   b,g,r=cv.split(crop.astype('int16'))
   mask=(b>r+35)&(b>1.2*g)
   bottoms=[np.where(mask[245:,i:j])[0].max()+245 for i,j in [(364,386),(390,414)]]
   print(t,bottoms)
   assert bottoms[0]>bottoms[1]
   out.append([t,*map(int,bottoms)])
 Path('decoded-legs.json').write_text(json.dumps(out))

