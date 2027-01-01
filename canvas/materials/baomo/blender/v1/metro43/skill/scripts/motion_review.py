import json,csv
from pathlib import Path
def validate(rows,legs,projection):
    report={}
    for t in range(611,616):
        a,b=legs[str(t)]
        l,r=[float(rows[t][k]) for k in ('foot1','foot2')]
        if not (b[0]>a[0] and b[1]<a[1] and b[2]>a[2] and r>l>=-.003):
            raise ValueError(('wrong side or penetration',t))
        report[t]=dict(left_mm=round(l*1000,2),right_mm=round(r*1000,2))
    gaps={}
    for t in range(22,31):
        a,b=projection[str(t)][8:10]
        gaps[t]=dict(dx=round(b[0]-a[0],2),visible=all(0<=x<640 and 0<=y<360 for x,y in (a,b)))
    Path('motion-review.json').write_text(json.dumps(dict(feet=report,knees=gaps),indent=2))
    if any(abs(gaps[t]['dx'])<.5*abs(gaps[t-1]['dx']) for t in range(23,31)):
        print('Manual review required: abrupt knee convergence at 26, see pending.json')
    if any(report[t]['left_mm']>2 for t in range(611,616)):
        print('Manual review required: left foot landing',report)
if __name__=='__main__':
    with open('contact.csv') as f: rows={int(x['t']):x for x in csv.DictReader(f)}
    validate(rows,json.loads(Path('leg-proof.json').read_text()),json.loads(Path('projected.json').read_text()))


