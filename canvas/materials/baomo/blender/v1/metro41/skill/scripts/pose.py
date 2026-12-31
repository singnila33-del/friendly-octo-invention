from pathlib import Path
import numpy as np,cv2 as c,onnxruntime as ort,zipfile,json
import sys; p=Path(sys.argv[2])
z=zipfile.ZipFile(p/'model.zip')
o=ort.SessionOptions();o.intra_op_num_threads=4
net=ort.InferenceSession(z.read(next(k for k in z.namelist() if k.endswith('.onnx'))),o,providers=['CPUExecutionProvider'])
print(net.get_inputs()[0].shape)
# frame, center x/y, crop height. Case-specific identity anchors, in upper-half coordinates.
def infer(a,x,y,h):
 s=256/h
 A=np.array([[s,0,96-x*s],[0,s,128-y*s]])
 b=c.warpAffine(a,A,(192,256))
 t=((b[:,:,::-1]-np.array([123.675,116.28,103.53]))/[58.395,57.12,57.375]).astype('f')
 u,v=[q[0] for q in net.run(None,{net.get_inputs()[0].name:t.transpose(2,0,1)[None]})]
 return np.stack([(u.argmax(1)/2-96)/s+x,(v.argmax(1)/2-128)/s+y,np.minimum(u.max(1),v.max(1))],1)

cap=c.VideoCapture(sys.argv[1])
with open('joints.jsonl','w') as out:
 for t in range(616):
  ok,a=cap.read();assert ok
  x,y,h= (275+min(t,25)*4,165,560) if t<55 else (366,180,434) if t>=480 else (425 if 55<=t<152 or 276<=t<368 else 330,209,630)
  pts=infer(a[:360,320:960],x,y,h)
  row=[None if score<.5 or not(0<=u<640 and 0<=v<360) else [round(float(k),3) for k in (u,v,score)] for u,v,score in pts]
  print(json.dumps([t,row]),file=out)
