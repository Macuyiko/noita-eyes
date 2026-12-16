from pathlib import Path
from itertools import product
import sys,json
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus

def feasible(domains,used):
    if not domains:return True
    active=sorted((d-used for d in domains),key=len)
    first,*rest=active
    return any(feasible(rest,used|{x}) for x in sorted(first))

def supports(row,s,k,target):
    origins=set()
    for history in product((False,True),repeat=len(row)):
        mapping=list(range(83));allowed={}
        for c,z in zip(row,history):
            pos=set(mapping[:1] if z else mapping[1:k])
            allowed[c]=allowed.get(c,pos)&pos
            mapping=mapping[s:]+mapping[:s]
            if z:mapping[:27]=mapping[:27][::-1]
        opts=allowed.pop(target)
        origins|={p for p in opts if feasible(list(allowed.values()),{p})}
    return sorted(origins)

raw=load_corpus()
rows=[raw[p][25:29] for p in ('W1','E2')]
assert rows==[[29,11,30,52],[69,76,52,9]]
answer={}
for s,k in ((44,39),(45,38),(47,36)):
    a,b=[supports(r,s,k,52) for r in rows]
    assert not set(a)&set(b)
    assert not set(a)&set(supports(rows[1][:3],s,k,52))
    answer[s]=[a,b]
    print(s,k,(a[0],a[-1]),(b[0],b[-1]),len(a),len(b))
(HERE/'short.json').write_text(json.dumps(answer,indent=2))

