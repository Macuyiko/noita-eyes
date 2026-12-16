"""Exact two-card check for the E4/E5 header fork with variable alphabet width."""
from pathlib import Path
import json,hashlib,itertools
from concurrent.futures import ThreadPoolExecutor
from naugam_anchor_pairs import relation,native
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json';rows=json.loads(src.read_bytes())['full']
prior=here/'naugam_root_cost_scan.json'
def prefix_points(row,d,s,k,start):
    states={start};trace=[]
    for c in row:
        trace.append(sorted(states))
        nxt=set()
        for a,b in states:
            for h in range(k):
                if (c==33)!=(a==h) or (c==77)!=(b==h):continue
                j=(h+d)%83
                def update(p):return ((j if p==h else h if p==j else p)+s)%83
                nxt.add((update(a),update(b)))
        states=nxt
    trace.append(sorted(states))
    return trace
def possible(d,s,k):
    # For K<=41 and reflected d<=41, every successive constrained head
    # remains before slot 83. The direct and two-step cases use offsets d/2d.
    if d>=k:return False
    ab=relation([rows[n][:22] for n in ('E4','W4','E5')],d,s,33,77,k)
    return any(ab[p,p+step] for step in (d,2*d) for p in range(k-step))
def test(pair):
    d,s=pair
    upper=min((s+d)%83,83-(s+d)%83)
    lo,hi=d+1,upper+1
    while lo<hi:
        mid=(lo+hi)//2
        if possible(d,s,mid):hi=mid
        else:lo=mid+1
    return dict(d=d,s=s,geometric_min=d+1,maximum=upper,first=lo if lo<=upper else None)
pairs=json.loads(prior.read_bytes())['pairs']
with ThreadPoolExecutor(max_workers=8) as pool:res=list(pool.map(test,pairs))
certificate={}
for n in ('E4','W4','E5'):
    trace=prefix_points(rows[n][:22],36,4,37,(0,36))
    target=1 if n=='E4' else 0
    certificate[n]=dict(before21=len(trace[21]),after21=len(trace[22]),
                         positions_before21=sorted({v[target] for v in trace[21]}))
    assert bool(trace[-1])==bool(relation([rows[n][:22]],36,4,33,77,37)[0,36])
print('excess',sum(r['first'] is None or r['first']>r['geometric_min'] for r in res if r['geometric_min']<=r['maximum']))
print('all widths ruled out beyond geometry',[(r['d'],r['s']) for r in res if r['first'] is None and r['geometric_min']<=r['maximum']])
print('certificate',certificate)
(here/'naugam_header_width.json').write_text(json.dumps(dict(results=res,certificate=certificate,coords='raw0 E4/W4/E5[0:22); conditional on partner chain; two-card necessary lower bounds',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,prior,native,Path(__file__))})))
