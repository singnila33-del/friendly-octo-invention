import cv2 as c,sys,numpy as np,json
from pathlib import Path
ids=[0,9,16,25,50,54,98,115,150,152,220,275,310,368,450,479,480,496,500,505,550,592,605,615]
src=c.VideoCapture(sys.argv[1]);out=c.VideoCapture('split.mp4')
cells=[]
for t in ids:
 src.set(1,t)
 a=src.read()[1][360:,320:960]
 if out.isOpened():
  out.set(1,t)
  b=out.read()[1][360:,320:960]
 else:
  if not Path(f'frames/v1_{t+1:04d}.png').exists():break
  b=c.imread(f'frames/v1_{t+1:04d}.png')
 x=c.resize(np.hstack([a,b]),(512,144),interpolation=c.INTER_AREA)
 c.putText(x,str(t),(5,18),0,.54,(0,255,255),2)
 cells.append(x)
 if len(cells)%6==0:c.imwrite(f'pair{len(cells)//6}.jpg',np.vstack(cells[-6:]),[1,93])
