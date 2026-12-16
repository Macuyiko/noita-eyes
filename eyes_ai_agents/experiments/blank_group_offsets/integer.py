"""Post-result unit-pivot integer collision certificates, no refit."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
receipt=json.loads((HERE/'result.json').read_bytes());results=[]
for case in receipt['results']:
    M=case['matrix'];a=[row[:] for row in M];weights=[{i:1} for i in range(len(M))]
    pivots=[];rank=0
    for col in range(84):
        pivot=next((i for i in range(rank,len(a)) if abs(a[i][col])==1),None)
        if pivot is None:
            continue
        a[rank],a[pivot]=a[pivot],a[rank];weights[rank],weights[pivot]=weights[pivot],weights[rank]
        if a[rank][col]==-1:
            a[rank]=[-x for x in a[rank]];weights[rank]={i:-c for i,c in weights[rank].items()}
        for i in range(len(a)):
            if i==rank or not a[i][col]:
                continue
            scale=a[i][col];a[i]=[x-scale*y for x,y in zip(a[i],a[rank])]
            w=weights[i]
            for j,c in weights[rank].items():
                w[j]=w.get(j,0)-scale*c
                if not w[j]:
                    del w[j]
        pivots.append(col);rank+=1
    certificate=None;seen={}
    for token in range(84):
        v=[int(j==token) for j in range(84)];w={}
        for i,col in enumerate(pivots):
            scale=v[col]
            if not scale:
                continue
            v=[x-scale*y for x,y in zip(v,a[i])]
            for j,c in weights[i].items():
                w[j]=w.get(j,0)+scale*c
                if not w[j]:
                    del w[j]
        signature=tuple(v)
        if signature in seen:
            anchor,old=seen[signature]
            weights={j:w.get(j,0)-old.get(j,0) for j in w.keys()|old.keys()}
            weights={j:c for j,c in weights.items() if c}
            check=[sum(c*M[j][k] for j,c in weights.items()) for k in range(84)]
            assert check==[int(k==token)-int(k==anchor) for k in range(84)]
            certificate=dict(tile=token-1,token=token,other_token=anchor,weights=weights)
            break
        seen[signature]=(token,w)
    results.append(dict(payload_raw_offset=case['payload_raw_offset'],window_count=case['window_count'],
                        unit_rank=rank,certificate=certificate))
out=dict(scope='Integer row combinations from unchanged target matrix; no new input hypotheses or fitting',
         receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
         script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),results=results)
(HERE/'integer.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print([(x['payload_raw_offset'],x['window_count'],x['certificate'] and
        (x['certificate']['tile'],len(x['certificate']['weights']))) for x in results])
