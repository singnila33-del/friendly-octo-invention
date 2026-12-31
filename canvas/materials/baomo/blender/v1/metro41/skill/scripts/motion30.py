import numpy as np,cv2 as c,sys,json,csv
from pathlib import Path
def read(path):
 v=c.VideoCapture(path)
 assert int(v.get(7))==616 and v.get(5)==24
 masks=[];features=[];change=[];bg=[];old=None
 for t in range(616):
  ok,a=v.read();assert ok and a.shape==(720,1280,3)
  if t>25 and t<480:continue
  a=a[360:,320:960];b,g,r=c.split(a.astype('int16'))
  m=((b>r+35)&(b>g*1.2) if t>=480 else (r>b+35)&(r>g*2.4)).astype('uint8')
  n,l,st,cent=c.connectedComponentsWithStats(c.morphologyEx(m,c.MORPH_CLOSE,np.ones((5,5),'uint8')))
  k=1+st[1:,4].argmax();x,y,w,h,_=st[k]
  m=(l==k).astype('uint8')
  if t<26:masks.append(m);continue
  cx=int(cent[k,0]);roi=m[y:y+h,cx-80:cx+80]
  features.append([cx,h,*c.resize(roi.astype('f'),(8,16),interpolation=c.INTER_AREA).ravel()])
  if old is not None:
   d=c.absdiff(a,last).mean(2);fg=c.dilate(m|old,np.ones((15,15),'uint8'))>0
   change.append(d[fg].mean());bg.append(d[~fg].mean())
  old=m;last=a
 return masks,np.array(features),np.mean(change),np.mean(bg)
def smooth(v,n):
 return np.convolve(np.pad(v,n,mode='edge'),np.ones(2*n+1)/(2*n+1),'valid')
def align(A,B):
 # DTW with fixed contact anchors and bounded phase drift
 anchors=[0,16,20,25,70,112,135];out=np.arange(136,dtype=float)
 def scale(x):return (x-x.mean(0))/(x.std(0)+.12)
 a,b=scale(A[:,2:]),scale(B[:,2:])
 for lo,hi in zip(anchors,anchors[1:]):
  cost={(lo-1,lo-1):0};prev={}
  for i in range(lo,hi+1):
   for j in range(max(lo,i-4),min(hi,i+4)+1):
    loss=np.mean((a[i]-b[j])**2)+.004*(i-j)**2
    def transition(k):return cost.get(k,np.inf)+(loss if k==(i-1,j-1) else .5*loss+.014)
    step=min([(i-1,j-1),(i-1,j),(i,j-1)],key=transition)
    prev[i,j]=step;cost[i,j]=transition(step)
  i=j=hi;path={}
  while i>=lo and j>=lo:
   path.setdefault(i,[]).append(j);i,j=prev[i,j]
  delta=np.array([np.mean(path[k])-k for k in range(lo,hi+1)])
  delta[[0,-1]]=0
  out[lo:hi+1]+=.55*smooth(delta,3)*np.sin(np.linspace(0,np.pi,len(delta)))
 assert np.all(np.diff(out)>.2)
 return out
a,A,ma,ba=read(sys.argv[1]);b,B,mb,bb=read(sys.argv[2])
shifts=[]
for x,y in zip(a,b):
 def score(dx,dy):
  z=np.roll(y,(dy,dx),axis=(0,1))
  return (x&z).sum()/(x|z).sum()
 shifts.append(max([(score(i,j),i,j) for i in range(-24,25,4) for j in range(-20,21,4)]))
warp=align(A,B)
Path(sys.argv[3]+'-region.json').write_text(json.dumps(dict(body=mb,ref_body=ma,bg=bb,ref_bg=ba,center_error=float(np.mean(abs(A[:,0]-B[:,0]))))))
cx=np.clip(smooth(A[:,0]-B[:,0],9),-24,24)*np.minimum(1,np.arange(135,-1,-1)/24)
d=dict(phase=warp.tolist(),pan=cx.tolist(),move=float(np.clip(ba/bb,.8,1.05)),swing=float(np.clip(np.sqrt(ma/mb),.76,1)),rise=(smooth(np.array(shifts)[:,2],2)*np.maximum(0,1-np.arange(26)/16)).tolist())
print('before',ma,mb,ba,bb,'phase range',min(warp-np.arange(136)),max(warp-np.arange(136)),'pan',cx.mean(),'rise',shifts[:3])
if sys.argv[3]=='fit':
 Path('suggested.json').write_text(json.dumps(d))
with open(sys.argv[3]+'-phase.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['frame','matched_frame','reference_center','render_center','reference_height','render_height'])
 for i in range(136):w.writerow([480+i,480+warp[i],A[i,0],B[i,0],A[i,1],B[i,1]])

