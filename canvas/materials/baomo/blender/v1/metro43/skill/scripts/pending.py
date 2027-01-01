import cv2 as cv,sys,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
def fingerprint(file):
 im=cv.imread(str(file))
 if im is None:raise SystemExit('Missing '+str(file))
 return hashlib.sha256(im.tobytes()).hexdigest()
if __name__=='__main__':
 n=int(sys.argv[1])
 flags=json.loads((root/'pending.json').read_text(encoding='utf-8'))
 for item in flags:
  if item['shot']!=n:continue
  t=item['frame']
  proof=root/'reference42'/(('open' if t<=16 else 'probe')+str(t)+'.png')
  if fingerprint(proof)==item['blocked'] or not item.get('reviewer') or not item.get('reason') or item.get('approved')!=fingerprint(proof):
   raise SystemExit(f"STOP shot {n}, frame {t}: "+item['issue'])

