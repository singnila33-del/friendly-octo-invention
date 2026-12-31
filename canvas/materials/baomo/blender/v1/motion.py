import cv2 as c,numpy as np,sys
from pathlib import Path
ids=[0,9,16,25,35,50,54,98,115,150,152,220,250,275,310,450,500,505,550,615]
frames=[];blue=[]
for i in range(616):
 n=Path('frames/v1_%04d.png'%(i+1))
 if not n.exists():break
 if i>54 and i not in ids:continue
 a=c.imread(str(n))
 if a is None:break
 if i<=54:
  b,g,r=c.split(a.astype(float));y,x=np.where((b-r>35)&(b>g*1.2))
  blue.append(len(x))
  if i in [25,50] and len(x):print(i,len(x),x.mean(),np.ptp(y))
 if i in ids:
  a=c.resize(a,(240,135));c.putText(a,str(i),(5,16),0,.5,(0,255,255),1);frames.append(a)
print('blue',len(blue),min(blue),[i for i,n in enumerate(blue) if n<10])
while len(frames)%4:frames.append(frames[0]*0)
c.imwrite('motion.jpg',np.vstack([np.hstack(frames[j:j+4]) for j in range(0,len(frames),4)]))
