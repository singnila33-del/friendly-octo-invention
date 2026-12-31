import cv2 as cv,numpy as np,sys
from pathlib import Path
split = len(sys.argv)>1
if split: cap=cv.VideoCapture(sys.argv[1])
ids=[0,9,16,25,50,54,55,85,98,115,125,150,152,180,200,220,247,275,276,295,310,330,350,367,368,399,420,450,465,479,480,500,505,550,580,615]
sheet=[]; pos=[]; delta=[]; flow=[]
for t in range(616):
 if split:
  ok,pair=cap.read();assert ok
  pair=pair[:,320:960];im=pair[360:]
 else:
  file='frames/v1_%04d.png'%(t+1)
  if not Path(file).exists():break
  im=cv.imread(file)
  if im is None:break
  pair=im
 if t in ids:
  small=cv.resize(pair,(192,216 if split else 108),interpolation=cv.INTER_AREA)
  cv.putText(small,str(t),(2,15),0,.46,(0,255,255),1,cv.LINE_AA);sheet.append(small)
 b,g,r=cv.split(im.astype('int16'))
 mask=((b-r>32) if 55<=t<152 or 276<=t<368 or t>=480 else ((r-b>32)&(r.astype(float)>g*2.4)))
 y,x=np.where(mask);assert len(x)>50,t
 pos.append([t,np.median(x)/640,y.min(),y.max(),len(x)])
 if t:delta.append(cv.absdiff(im,prev).mean())
 if 276<t<=367:
  a=cv.cvtColor(prev[:,:300],cv.COLOR_BGR2GRAY);z=cv.cvtColor(im[:,:300],cv.COLOR_BGR2GRAY)
  v=cv.calcOpticalFlowFarneback(a,z,None,.5,3,19,3,5,1.2,0)
  edges=abs(cv.Sobel(a,cv.CV_32F,1,0))>55
  flow.append(np.median(v[:,:,0][edges]))
 prev=im
if split:assert not cap.read()[0]
if sheet:
 while len(sheet)%6:sheet.append(sheet[0]*0)
 cv.imwrite('split-review.jpg' if split else 'pre.jpg',np.vstack([np.hstack(sheet[i:i+6]) for i in range(0,len(sheet),6)]))
print('frames',len(pos),'largest cuts',sorted(np.argsort(delta)[-5:]+1))
if len(pos)>=152: print('02 x percentiles',np.percentile(np.array(pos)[55:152,1],[0,50,100]))
if flow: print('04 median edge px per frame',np.nanmedian(flow),'rightward',sum(x>0 for x in flow),len(flow))
for i in [368,479,480,615]:
 if i<len(pos):print(pos[i])
np.savetxt('positions.csv',pos,fmt='%.5f',delimiter=',')

