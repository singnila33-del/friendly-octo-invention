import cv2 as cv, numpy as np,sys
from pathlib import Path
root=Path(__file__).resolve().parent
shots=[[*range(17),*range(17,31),32,40,50,54],[55,98,115,150],[152,220,275],[276,310,367],[368,450,479],[480,496,500,505,550,592,*range(611,616)]]
source,n,mode=sys.argv[1:]
if int(n) not in range(1,7):raise SystemExit('Bad shot')
ids=shots[int(n)-1]
if mode=='zero' and n=='1': ids=[0];mode='verify'
if mode=='plan':
 print(','.join(str(i+1) for i in ids))
 sys.exit()
if mode!='verify':raise SystemExit('Bad mode')
v=cv.VideoCapture(source)
errors=[]
for t in ids:
 v.set(cv.CAP_PROP_POS_FRAMES,t)
 ok,ref=v.read()
 im=cv.imread(f'frames/v1_{t+1:04d}.png')
 proof=cv.imread(str(root/'reference42'/(('open' if t<=16 else 'probe')+str(t)+'.png')))
 if not ok or im is None or ref.shape!=(720,1280,3) or im.shape!=(360,640,3):
  raise SystemExit(f'Missing or invalid evidence at {t}')
 delta=cv.absdiff(im,proof).mean() if proof is not None and proof.shape==im.shape else float('inf')
 if delta>=(.1 if t<=16 else 1.5):errors.append((t,float(delta)))
 pair=np.hstack([ref[:360,320:960],im])
 if t==0:
  pair=np.vstack([pair,cv.resize(np.hstack([pair[155:280,75:325],pair[155:280,715:965]]),(1280,320))])
 if not cv.imwrite(f'trial-{t:03}.png',pair):raise IOError(t)
v.release()
if errors:raise SystemExit(f'Recheck before rendering: {errors}')
print('Review trial images for shot',n)





