import sys,json,hashlib
from pathlib import Path
import numpy as np,torch
from coach40 import smooth_nan
home=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(home/'MotionBERT'))
from lib.model.DSTformer import DSTformer
torch.set_num_threads(4)
w=home/'h36m.bin'
assert hashlib.sha256(w.read_bytes()).hexdigest()=='597c708bd585646cc6961df057ef73634edb83a4d5c1155d98a4cc0c04e81b98'
state=torch.load(w,map_location='cpu',weights_only=True)
model=DSTformer(dim_feat=512,dim_rep=512,depth=5,num_heads=8,mlp_ratio=2)
model.load_state_dict({k.removeprefix('module.'):v for k,v in state['model_pos'].items()})
model.eval()
raw=dict(json.loads(l) for l in open('joints.jsonl'))
for a,b in [(0,55),(480,616)]:
 x=np.array([[p if p else [np.nan,np.nan,0] for p in raw[t]] for t in range(a,b)])
 y=x[:,[11,12,14,16,11,13,15,11,5,0,0,5,7,9,6,8,10]].copy()
 for k,i,j in [(0,11,12),(8,5,6),(10,3,4)]:
  y[:,k]=(x[:,i]+x[:,j])/2;y[:,k,2]=np.minimum(x[:,i,2],x[:,j,2])
 y[:,7]=(y[:,0]+y[:,8])/2
 obs=np.isfinite(y[:,:,0]);y[:,:,2]*=obs
 y[:,:,:2]=(y[:,:,:2]-[320,180])/320
 sm=smooth_nan(y[:,:,:2],5)
 y[:,:,:2]=np.where(obs[:,:,None],y[:,:,:2],np.nan_to_num(sm))
 with torch.inference_mode():z=model(torch.tensor(y[None],dtype=torch.float32))[0].numpy()
 z-=z[:,0:1].copy()
 assert np.isfinite(z).all()
 np.savez_compressed('prior%d.npz'%a,xyz=z,observed=obs)
 print(torch.__version__,a,z.shape,obs.mean(),z[0,6])
