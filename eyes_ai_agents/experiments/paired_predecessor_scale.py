"""Two observed predecessor pairs calibrate a relative step on the native 83-cycle."""
import hashlib
import json
from pathlib import Path

here=Path(__file__).parent
corpus=here.parent/'data/corpus.json'
data=json.loads(corpus.read_bytes())['full']

def predict(left_prev,right_prev,left_train,right_train,left_now):
    gain=(right_train-right_prev)*pow((left_train-left_prev)%83,-1,83)%83
    return (right_prev+gain*(left_now-left_prev))%83

for a,b in [(0,82),(82,0),(19,49)]:
    for ka,kb in [(1,82),(16,37)]:
        for p,q in [(1,2),(82,1),(31,31)]:
            assert predict(a,b,(a+ka*p)%83,(b+kb*p)%83,(a+ka*q)%83)==(b+kb*q)%83
w,e=data['W1'],data['E2']
cal={}
for i in range(12):
    pair=w[31+i],e[36+i]
    cal.setdefault(pair,i)
calls=[]
for t in range(12,25):
    pair=w[31+t],e[36+t]
    if pair not in cal:continue
    i=cal[pair]
    calls.append(dict(calibration_offset=i,raw_W1=32+t,raw_E2=37+t,
        predecessors=pair,donor=w[32+t],predicted=predict(*pair,w[32+i],e[37+i],w[32+t]),actual=e[37+t]))
print(calls)
Path(__file__).with_suffix('.json').write_text(json.dumps(dict(calls=calls,scope='Exposed W1[32:57), E2[37:62), native chart. First 12 offsets calibrate, remaining 13 eligible. Teacher-forced preceding observed symbol and donor current symbol supplied. Same input at the two panels for each used offset.',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (corpus,Path(__file__))}),indent=1))
