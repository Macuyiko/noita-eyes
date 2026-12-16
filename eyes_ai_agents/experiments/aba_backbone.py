from aba_rank import choices,D,C
from pathlib import Path
import json,itertools,hashlib
P=Path(__file__)
def run(start):
    rows=[[choices('W1',44+x,'W1',74+x,start) for x in [0,4]],
          [choices('W3',26+x,'E3',27+x,start) for x in [0,2]]]
    common=[(1<<90)-1]*6
    count=0
    for r in sorted(set.intersection(*(set(row) for group in rows for row in group))):
        ok=True;forced=[]
        for group in rows:
            pool=[]
            for a,b in itertools.product(*(row[r] for row in group)):
                sig=[x|y for x,y in zip(a,b)]
                for i in range(0,len(sig),2):
                    m=sig[i]
                    for _ in range(13):m&=m>>1
                    if m&sig[i]>>14 or sig[i]&sig[i+1]:break
                    sig[i+1]|=(m>>1)|(m<<14)
                else:pool.append(sig)
            if not pool:ok=False;break
            masks=pool[0][:]
            for item in pool:masks=[a&b for a,b in zip(masks,item)]
            forced+=masks
        if ok:
            count+=1;common=[a&b for a,b in zip(common,forced)]
    assert count==24-2*start
    return {k:[[(t,D[k][t]) for t in range(start,len(D[k])) if common[i+j]>>(t-start)&1]for j in range(2)] for i,k in zip([0,2,4],['W1','W3','E3'])}
out=[run(start) for start in range(2)]
print(out)
P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [P,C,P.with_name('aba_rank.py')]},coordinates='raw zero based. start 0 then 1, each panel [required swaps, required ordinary], (index,label)',results=out))+'\n')
