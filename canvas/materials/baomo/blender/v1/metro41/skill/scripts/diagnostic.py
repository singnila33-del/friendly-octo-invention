import numpy as np,cv2 as c,csv,sys,json
from pathlib import Path
def extract(path):
 v=c.VideoCapture(path);v.set(1,480)
 assert v.get(7)==616 and v.get(5)==24
 rows=[]
 for t in range(480,616):
  ok,a=v.read();assert ok
  a=a[360:,320:960];b,g,r=c.split(a.astype('int16'))
  m=((b>r+35)&(b>g*1.2)).astype('uint8')
  n,l,st,cent=c.connectedComponentsWithStats(c.morphologyEx(m,c.MORPH_CLOSE,np.ones((5,5),'uint8')))
  k=1+st[1:,4].argmax();x,y,w,h,_=st[k];m=(l==k).astype('uint8')
  c.drawContours(m,c.findContours(m,c.RETR_EXTERNAL,c.CHAIN_APPROX_SIMPLE)[0],-1,1,-1)
  head=np.where(m[y+5:y+40])[1];cx=int(np.median(head))
  z=c.resize(m[y:y+h,cx-90:cx+90],(180,300),interpolation=c.INTER_NEAREST)
  if t>480:
   def turnover(q,r):return 100*(q^r).sum()/(q|r).sum()
   d=c.absdiff(a,last).mean(2)
   area=c.dilate(m|old,np.ones((15,15),'uint8'))>0
   edge=(m^old)>0
   rows.append([t,d[area].mean(),turnover(m,old),turnover(z,prev),turnover(z[55:165],prev[55:165]),turnover(z[165:],prev[165:]),d[edge].sum()/area.sum(),d[area&~edge].sum()/area.sum(),abs(cx-px),abs(y-py)])
  old=m;prev=z;last=a;px=cx;py=y
 return np.array(rows)
with open('diagnostic.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('clip frame rgb raw normalized mid lower edge_rgb rest_rgb dx dy'.split())
 for label,path in zip(['ref','v4','v41'],sys.argv[1:]):
  a=extract(path);print(label,a.mean(0).round(3),a[a[:,1].argsort()[-5:],0])
  for row in a:w.writerow([label,*row])
if Path('joints.jsonl').exists():
 j=dict(json.loads(l) for l in open('joints.jsonl'))
 for lo,hi in [(0,10),(10,17),(17,26)]:
  print(lo,hi,'hip knee ankle observed',np.sum([[p is not None for p in j[t][11:17]] for t in range(lo,hi)],0))

