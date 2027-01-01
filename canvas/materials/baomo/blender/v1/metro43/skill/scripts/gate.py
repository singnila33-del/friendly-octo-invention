import sys,cv2 as c,numpy as np,json
from pathlib import Path
v=c.VideoCapture(sys.argv[1]);n=int(sys.argv[2]);a,b=[(0,55),(55,152),(152,276),(276,368),(368,480),(480,616)][n-1]
v.set(1,a);rows=[];gaps=[];changes=[];blue=[];dt=[]
for t in range(a,b):
 ref=v.read()[1][:360,320:960]
 im=c.imread(f'frames/v1_{t+1:04d}.png')
 assert im is not None and im.shape==(360,640,3),t
 if t>a:
  delta=float(c.absdiff(last,im).mean());changes.append((round(delta,3),t))
  dt.append(float(c.absdiff(prev,ref).mean()))
  assert delta<55,(t,delta)
 prev=ref.copy();last=im
 f=Path('reference42')/Path(f'open{t}.png' if t<=16 else f'probe{t}.png')
 if f.exists():
  d=c.absdiff(c.imread(str(f)),im).mean()
  gaps.append((round(float(d),4),t))
  if t<=16:assert d<.1,(t,d)
  if n>=2:assert d<1.5,(t,d)
 if t in (220,275,368,479,505,615):
  B,G,R=c.split(im.astype('i2'))
  mask=((B>R+35)&(B>G*1.2) if t>=480 else (R>B+35)&(R>G*2.4)).astype('uint8')
  X,Y,W,H=c.boundingRect(mask)
  print(t,'box',X,Y,W,H)
  if t in (220,275):assert Y>0
  if t in (368,479):assert Y==0
  if t in (505,615):assert abs(H/360-(.833 if t==505 else .811))<.04
 if t in [25,50]:
  B,G,R=c.split(im.astype('i2'));mask=((B>R+35)&(B>G*1.2)).astype('uint8')
  blue.append([t,*c.boundingRect(mask)])
 if t in np.linspace(a,b-1,12).astype(int):
  x=c.resize(np.hstack([ref,im]),(440,124),interpolation=c.INTER_AREA);c.putText(x,str(t),(4,18),0,.51,(0,255,255),2);rows.append(x)
c.imwrite(f'QC{n}.jpg',np.hstack([np.vstack(rows[:6]),np.vstack(rows[6:])]))
out=dict(shot=n,frames=b-a,peaks=sorted(changes,reverse=True)[:5],blue=blue,proof_deltas=gaps,source_motion=np.mean(dt),output_motion=np.mean([x[0] for x in changes]))
print(out)
Path(f'QC{n}.json').write_text(json.dumps(out))

