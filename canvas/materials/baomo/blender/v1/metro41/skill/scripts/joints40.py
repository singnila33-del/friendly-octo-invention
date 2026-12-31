import csv,json,sys,numpy as np
from pathlib import Path
from coach40 import smooth_nan,cost_matrix
home=Path(sys.argv[1])
sys.path.insert(0,str(home/'mov2rig'/'scripts'))
from source import probe,digest
raw=dict(json.loads(x) for x in open('joints.jsonl'))
pred=json.load(open('projected.json'))
names='shoulder elbow wrist hip knee ankle'.split()
with open('joints40.csv','w',newline='') as file:
 w=csv.writer(file);w.writerow('frame side joint source_x source_y score rig_x rig_y error_px motionbert_relative_x motionbert_relative_y motionbert_relative_z origin speed_px_frame acceleration_px_frame2'.split())
 for start,end in [(0,55),(480,616)]:
  prior=np.load('prior%d.npz'%start)['xyz']
  rig=np.array([pred[str(t)] for t in range(start,end)])
  obs=np.array([[p if p else [np.nan,np.nan,0] for p in raw[t][5:]] for t in range(start,end)])
  # One left/right assignment over each shot. Never swap on individual frames.
  costs=[np.nanmedian(np.linalg.norm(rig[:,np.arange(12)^k]-obs[:,:,:2],axis=2)) for k in [0,1]]
  rig=rig[:,np.arange(12)^int(np.argmin(costs))]
  vel=np.gradient(rig,axis=0);acc=np.gradient(vel,axis=0)
  errors=np.linalg.norm(rig-obs[:,:,:2],axis=2)
  print(start,'estimated pairing',costs,'median errors',np.nanmedian(errors,axis=0).round(1))
  for i,t in enumerate(range(start,end)):
   for k,h in enumerate([11,14,12,15,13,16,4,1,5,2,6,3]):
    w.writerow([t,'LR'[k%2],names[k//2],*obs[i,k],*rig[i,k],errors[i,k],*prior[i,h],'detected' if obs[i,k,2] else 'inferred_only',np.linalg.norm(vel[i,k]),np.linalg.norm(acc[i,k])])
for v in ['white.mp4','split.mp4']:
 info=probe(v)
 assert int(info['streams'][0]['nb_frames'])==616
 print(v,digest(v))
