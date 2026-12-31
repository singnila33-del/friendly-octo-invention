import numpy as np,cv2 as c,json,sys
from scipy.ndimage import gaussian_filter1d as smooth
from pathlib import Path
exec(Path('select40.py').read_text().split('def metrics')[0])
def shifts(a,b,t):
 x,y=[mask(z,t>=480).astype('float32') for z in [a,b]]
 r=60 if t<55 else 18
 m=c.matchTemplate(np.pad(x,r),y,c.TM_CCORR)
 j,i=np.unravel_index(m.argmax(),m.shape)
 return [i-r,j-r]
src=c.VideoCapture(sys.argv[1]);base=c.VideoCapture(sys.argv[2])
offset=np.zeros((616,2))
for t in range(616):
 a,b=[v.read()[1][360:,320:960] for v in (src,base)]
 if t<55 or t>=480:offset[t]=shifts(a,b,t)
for a,b,s in [(0,55,1.4),(480,616,5)]:
 offset[a:b]=smooth(offset[a:b],s,axis=0,mode='nearest')
offset[43:55]*=np.linspace(1,0,12)[:,None]
offset[600:,0]*=np.linspace(1,0,16)
print(offset[[0,9,16,25,50,480,500,550,615]])
Path('offset.json').write_text(json.dumps(offset.tolist()))
