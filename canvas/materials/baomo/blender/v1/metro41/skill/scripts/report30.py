from pathlib import Path
import cv2 as cv, numpy as np,sys,json,hashlib,csv
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
source,baseline,mode=sys.argv[1:]
if mode=='plan':
 v=cv.VideoCapture(source);changes=[]
 for t in range(616):
  ok,x=v.read();assert ok and x.shape==(720,1280,3)
  if t:changes.append(cv.absdiff(x[:360],last).mean())
  last=x[:360].copy()
 cuts=sorted((np.argsort(changes)[-5:]+1).tolist())
 assert cuts==[55,152,276,368,480],cuts
 marks=[0,*cuts,616]
 actions=['侧卧撑手，屈膝转身，起立，仰拍跟近','蓝人举手遮脸，保持眼条可见','红人抬头，保持头顶留白','蓝人迎面移动，肩部起伏','裁顶特写，保留双肩','正面跟拍，交替抬腿，长椅向后移动']
 with open('shot-plan.md','w',encoding='utf8') as f:
  print('# V1 | 24 fps | 零基帧，时间右端不含\n',file=f)
  for i,(a,b) in enumerate(zip(marks,marks[1:])):
   print(f'- {i+1:02d} | {a}–{b-1} | {a/24:.3f}–{b/24:.3f} s | {actions[i]}',file=f)
  print('\n切点由上屏帧差检测并按 R4 核验。动作来自分镜约束，遮挡肢体及纵深由模板估计。',file=f)
 print(cuts);sys.exit()
old=json.load(open('fit.json'));now=json.load(open('check.json'))
stats={}
for name in ['fit','check']:
 rows=list(csv.DictReader(open(name+'.csv')))
 stats[name]=[round(np.mean([float(r['iou']) for r in rows[a:b]]),5) for a,b in [(0,26),(480,616)]]
data={'sha256':{Path(p).name if p!=baseline else 'baseline':sha(p) for p in [source,baseline,'Metro.blend','split.mp4','white.mp4']},'overlap':stats}
flags=[]
for k in range(2):
 if stats['check'][k]<stats['fit'][k]:flags.append(['rise','run'][k])
if now['start']<old['start']:flags.append('first')
if abs(now['run']-now['target_run'])>abs(old['run']-old['target_run']):flags.append('motion')
if abs(now['area368']-old['area368'])>.005*old['area368']:flags.append('unmodified shot 05')
for name in ['fit','check']:
 d=json.load(open(name+'-region.json'))
 data[name]=d
for k in ['body','bg']:
 if abs(data['check'][k]-data['check']['ref_'+k])>abs(data['fit'][k]-data['fit']['ref_'+k]):flags.append(k)
data['review']=flags
Path('result.json').write_text(json.dumps(data,indent=2))
print(data)
if flags:sys.exit(2)
