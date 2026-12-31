"""Metro v1. Input: reference split, candidate split, fit or check."""
import cv2 as cv,numpy as np,sys,csv,json
from pathlib import Path
ref,video,mode=sys.argv[1:]
caps=[cv.VideoCapture(x) for x in [ref,video]]
assert mode in ('fit','check') and all(v.get(7)==616 and v.get(5)==24 for v in caps)
joints=dict(json.loads(l) for l in open('joints.jsonl'))
assert len(joints)==616
cuts=[0,55,152,276,368,480,616]
def mask(a,blue):
 b,g,r=cv.split(a.astype('int16'))
 m=((b>r+35)&(b>g*1.2) if blue else (r>b+35)&(r>g*2.4)).astype('uint8')
 n,l,st,_=cv.connectedComponentsWithStats(cv.morphologyEx(m,cv.MORPH_CLOSE,np.ones((5,5),'uint8')))
 if n<2:raise ValueError('lost color at frame '+str(t))
 k=1+st[1:,4].argmax()
 return (l==k)&(m>0)
def traits(a,m,prev):
 y,x=np.where(m)
 d=cv.absdiff(a,prev).mean(2) if prev is not None else np.zeros(m.shape)
 return [len(x),x.min(),y.min(),np.ptp(x)+1,np.ptp(y)+1,d[:,:220].mean(),d[:,470:].mean(),d[:,220:470].mean(),d.mean()]
rows=[];prev=[None,None]
for t in range(616):
 if t in cuts:prev=[None,None]
 images=[v.read()[1][360:,320:960] for v in caps]
 masks=[mask(a,55<=t<152 or 276<=t<368 or t>=480) for a in images]
 a,b=masks
 iou=(a&b).sum()/(a|b).sum()
 rows.append([t,iou,sum(p is not None for p in joints[t])]+sum([traits(*x) for x in zip(images,masks,prev)],[]))
 prev=images
names='area x y w h left right middle total'.split()
with open(mode+'.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['frame','iou','valid_coco17']+[p+'_'+n for p in ('ref','out') for n in names]);w.writerows(rows)
z=np.array(rows);r=z[:,3:12];v=z[:,12:]
def ratio(x):return float(np.clip(x,.55,1.15))
bg=ratio(np.mean(r[481:,5:7])/np.mean(v[481:,5:7]))
crop=float(np.clip(np.sqrt(r[368,0]/v[368,0]),.96,1.04))
arm=float(np.clip((r[0,4]-v[0,4])/360,-.12,.12))
report={'iou':[round(z[a:b,1].mean(),4) for a,b in zip(cuts,cuts[1:])],'start':z[0,1],'area368':v[368,0],'target368':r[368,0],'run':v[481:,8].mean(),'target_run':r[481:,8].mean(),'background':v[481:,5:7].mean(),'target_background':r[481:,5:7].mean(),'joints':int(z[:,2].sum())}
if mode=='fit':
 # R4 camera calibration is frozen; motion30 controls the two target shots.
 print(bg,crop,arm,joints[0][5:11])
else:
 old=json.loads(Path('fit.json').read_text())
 report['regressions']=[k for k in ['run','background'] if abs(report[k]-report['target_'+k])>abs(old[k]-old['target_'+k])]
 if report['start']<old['start']:report['regressions'].append('start')
 if abs(report['area368']-report['target368'])>abs(old['area368']-old['target368']):report['regressions'].append('368')
 print('review required',report['regressions'])
print(report)
Path(mode+'.json').write_text(json.dumps(report,indent=2))
