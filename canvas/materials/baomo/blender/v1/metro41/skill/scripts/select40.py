import numpy as np,cv2 as c,json,sys
from pathlib import Path
from coach40 import cost_matrix
ids=[0,3,6,9,12,16,*range(495,502),*range(549,552),*range(605,613)]
def clips(path):
 v=c.VideoCapture(path);d={}
 for t in range(613):
  ok,a=v.read();assert ok
  if t in ids:d[t]=a[360:,320:960]
 return d
def mask(a,t):
 b,g,r=c.split(a.astype('int16'))
 m=((b>r+35)&(b>g*1.2) if t>=480 else (r>b+35)&(r>g*2.4)).astype('uint8')
 _,l,st,_=c.connectedComponentsWithStats(c.morphologyEx(m,c.MORPH_CLOSE,np.ones((5,5),'uint8')))
 return (l==1+st[1:,4].argmax()).astype('uint8')
def metrics(d):
 m={t:mask(d[t],t) for t in ids}
 seq=[]
 for t in ids:
  if t-1 not in m:continue
  x,y=m[t],m[t-1];area=c.dilate(x|y,np.ones((15,15),'uint8'))>0
  seq.append([c.absdiff(d[t],d[t-1])[area].mean(),*(100*(x[a:b]^y[a:b]).sum()/max(1,(x[a:b]|y[a:b]).sum()) for a,b in [(100,210),(210,360)])])
 return m,np.array(seq)
ref,seq=metrics(clips(sys.argv[1]))
scores=[]
for k in range(4):
 d={t:c.imread(str(Path(sys.argv[2]).parent/'frames'/('v1_%04d.png'%(t+1)))) for t in ids} if not k and (Path(sys.argv[2]).parent/'frames').is_dir() else clips(sys.argv[2]) if not k else {t:c.imread(f'probe{k}/{t:03d}.png') for t in ids}
 m,q=metrics(d)
 iou=np.array([(m[t]&ref[t]).sum()/(m[t]|ref[t]).sum() for t in ids])
 change=np.diag(cost_matrix(seq,q,np.array([5,4,5]))).mean()
 scores.append(dict(rise=float(1-iou[:6].mean()),run=float(1-iou[6:].mean()+.24*change),start=float(iou[0]),run_iou=float(iou[6:].mean()),delta=float(change)))
print(scores)
winner={key:min(range(4),key=lambda i:scores[i][key] if key=='run' or scores[i]['start']>=scores[0]['start'] else 10) for key in ['rise','run']}
Path('candidates.json').write_text(json.dumps(scores,indent=2))
Path('choice.json').write_text(json.dumps(winner))
print(winner)


