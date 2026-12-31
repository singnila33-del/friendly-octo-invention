import cv2 as c,numpy as np,sys
src=c.VideoCapture(sys.argv[1]);vid=c.VideoCapture('split.mp4')
ids=[0,9,16,25,50,54,55,85,98,115,125,150,152,180,200,220,247,275,276,295,310,330,350,367,368,399,420,450,465,479,480,500,505,550,580,615]
cells=[];score=[];diff=[];width=[]
for i in range(616):
 ok,x=src.read();assert ok
 ok,y=vid.read();assert ok
 x=x[:,320:960];y=y[:,320:960]
 score.append(c.PSNR(x[:360],y[:360]))
 if i:diff.append(c.absdiff(y[:360],prev).mean())
 prev=y[:360].copy()
 if i in [152,220,275]:
  b,g,r=c.split(y[360:].astype(np.int16))
  rows=(r-b>45)[:85]
  widths=[np.ptp(np.where(row)[0])+1 for row in rows if row.any()]
  width.append((i,max(widths)/640))
 if i in ids:
  cell=c.resize(np.vstack([x,y[360:]]),(320,540),interpolation=c.INTER_AREA)
  c.putText(cell,str(i),(4,20),0,.6,(0,255,255),2);cells.append(cell)
  if len(cells)==6:
   c.imwrite('shot%02d.jpg'%(ids.index(i)//6+1),np.vstack([np.hstack(cells[:3]),np.hstack(cells[3:])]),[1,94]);cells=[]
assert not vid.read()[0]
print('top min PSNR',min(score),'cuts',sorted(np.argsort(diff)[-5:]+1),'head widths',width)

