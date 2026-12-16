"""Header fork bound using a shared root deck and distinct fixed-offset partners."""
from itertools import combinations,product
from pathlib import Path
import hashlib,json
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json'
rows=json.loads(src.read_bytes())['full']
def apply(h,p,c):
    return p if c==h else h if c==p else c
def scan(a,b):
    x,y=rows[a],rows[b]
    h,k=x[0],y[0]
    literal=next(j for j in range(1,min(len(x),len(y))) if x[j]!=y[j])
    best=0;options=[]
    for p,q in product(range(83),repeat=2):
        if p==h or q==k or p==q or (p==k and q==h):continue
        end=next((j for j in range(1,min(len(x),len(y))) if apply(h,p,x[j])!=apply(k,q,y[j])),min(len(x),len(y)))
        if end>best:best=end;options=[]
        if end==best:options.append((p,q))
    return dict(a=a,b=b,literal_end=literal,end=best,partners=options if best>literal else [],count=len(options))
res=[scan(a,b) for a,b in combinations(rows,2)]
print([(r['a'],r['b'],r['literal_end'],r['end'],r['count']) for r in res if r['end']!=r['literal_end']])
print([(r['a'],r['b'],r['partners'][:8]) for r in res if r['partners']])
(here/'naugam_header_fork_bound.json').write_text(json.dumps(dict(results=res,coords='full raw0; same inputs raw[1,end); first discrepant output at literal_end; D nonzero, no read-window assumption; all exposed',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})))
