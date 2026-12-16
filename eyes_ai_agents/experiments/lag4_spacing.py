from pathlib import Path
import numpy as np,json
from hashlib import sha256
p=Path(__file__)
src=p.parent.parent/'data/corpus.json'
data=json.loads(src.read_bytes())['full']
# Shuffle columns of lag-four equality indicators, keeping aligned panels together.
blocks=[
 [('E1',0),('W1',0),('E2',0)], [('W2',0),('E3',0),('W3',0)],
 [('W1',29),('W1',59),('E2',34),('E2',69)],
 [('E4',0),('W4',0),('E5',0)],
 [('E4',35),('W4',36),('E5',35)],
 [('E4',68),('W4',71),('E5',69)]]
widths=[29,24,30,35,31,30]
def build():
    edges={k:set(range(len(r)-4)) for k,r in data.items()}
    plan=[]
    for b,n in zip(blocks,widths):
        for k,t in b:
            assert set(range(t,t+n))<=edges[k]
            edges[k]-=set(range(t,t+n))
        plan.append([(k,np.arange(t,t+n)) for k,t in b])
    for k,s in edges.items():
        if s:plan.append([(k,np.array(sorted(s)))])
    return plan
def trial(rng,m,plan):
    y={k:[] for k in data}
    for b in plan:
        n=len(b[0][1])
        actual=[np.array([data[k][i]==data[k][i+4] for i in ix]) for k,ix in b]
        positions=np.flatnonzero(np.any(actual,axis=0))
        if not len(positions):continue
        perm=rng.permuted(np.broadcast_to(np.arange(n),(m,n)),axis=1)[:,positions]
        for (k,ix),mask in zip(b,actual):
            y[k].append(ix[perm[:,mask[positions]]])
    z=np.full(m,200)
    for k,a in y.items():
        u=np.concatenate(a,axis=1)
        assert u.shape[1]==len(hits[k])
        z=np.minimum(z,np.diff(np.sort(u,axis=1),axis=1).min(axis=1))
    return z
hits={k:[i for i in range(len(r)-4) if r[i]==r[i+4]] for k,r in data.items()}
obs=min(b-a for v in hits.values() for a,b in zip(v,v[1:]))
out={}
for j,plan in enumerate([build(),[[(k,np.arange(len(r)-4))] for k,r in data.items()]]):
    rng=np.random.default_rng(2108+j)
    dist=np.concatenate([trial(rng,5000,plan) for _ in range(40)])
    out[['paired','panel'][j]]=dict(seed=2108+j,atleast=int((dist>=obs).sum()),n=len(dist),hist=np.bincount(dist).tolist())
print(obs,out)
p.with_suffix('.json').write_text(json.dumps(dict(results=out,hits=hits,coordinates='raw zero-based header-inclusive. Blocks refer to lag4 start columns only.',blocks=blocks,widths=widths,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (p,src)}),indent=1))
