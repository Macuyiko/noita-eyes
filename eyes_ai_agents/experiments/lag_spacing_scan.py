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
# Keep all panels in an aligned column. Preserve each lag's eligibility at panel ends.
limit=20
def plan():
    unused={k:set(range(len(r)-2)) for k,r in data.items()}
    for b,n in zip(blocks,widths):
        for k,t in b:
            assert set(range(t,t+n))<=unused[k]
            unused[k]-=set(range(t,t+n))
        yield [(k,np.arange(t,t+n)) for k,t in b]
    for k,s in unused.items():
        if s:yield [(k,np.array(sorted(s)))]
def hits(k,ix,g):
    r=data[k]
    return np.array([i+g<len(r) and r[i]==r[i+g] for i in ix])
def compile_plan():
    info=[];counts=[];starts={}
    for g in range(2,limit+1):
        a={k:np.flatnonzero(hits(k,np.arange(len(row)),g)) for k,row in data.items()}
        starts[g]=a
        counts.append([sum(map(len,a.values())),0])
    for b in plan():
        maps=[]
        for g in starts:
            # Group by eligibility mask, permute jointly for each such group.
            v=np.stack([hits(k,ix,g) for k,ix in b])
            counts[g-2][1]+=int(v.any(0).sum())
            elig=np.stack([ix+g<len(data[k]) for k,ix in b])
            for sel in np.unique(elig,axis=1).T:
                cols=np.flatnonzero(np.all(elig==sel[:,None],axis=0))
                local=v[:,cols]
                if not local.any():continue
                maps.append((g,cols,[(k,ix,local[j].nonzero()[0]) for j,(k,ix) in enumerate(b) if local[j].any()]))
        info.append((len(b[0][1]),maps))
    return starts,counts,info
def simulate(n,rng,joint):
    result={g:{k:[] for k in data} for g in starts}
    for size,maps in info:
        if not maps:continue
        uniform=rng.random((n,size))
        perms={}
        for g,cols,lst in maps:
            key=tuple(cols) if joint else (g,tuple(cols))
            if key not in perms:
                pr=uniform[:,cols] if joint else rng.random((n,len(cols)))
                perms[key]=cols[pr.argsort(axis=1)]
            for k,ix,indices in lst:result[g][k].append(ix[perms[key][:,indices]])
    y=np.full((n,len(starts)),200)
    for g,rows in result.items():
        for k,col in rows.items():
            if len(starts[g][k])<2:continue
            u=np.sort(np.concatenate(col,axis=1),axis=1)
            assert u.shape[1]==len(starts[g][k]) and u.max()+g<len(data[k])
            y[:,g-2]=np.minimum(y[:,g-2],np.diff(u,axis=1).min(1))
    return y
def tails(y):
    # Rank the observation and every random draw identically, including ties.
    q=[]
    for col in y.T:
        hist=np.bincount(col,minlength=201)
        q.append(hist[::-1].cumsum()[::-1][col]/len(col))
    return np.stack(q,axis=1)
def analyze(y):
    report={}
    for name,z in [('single',y),('prefix',np.minimum.accumulate(y,axis=1))]:
        t=tails(z)
        best=t.min(1)
        report[name]=dict(observed=z[0].tolist(),prob=t[0].tolist(),best=int(2+t[0].argmin()),scan=float(np.mean(best<=best[0])))
    return report
starts,counts,info=compile_plan()
obs=np.array([min((int(h) for v in rows.values() for h in np.diff(v)),default=200) for rows in starts.values()])
print(counts,obs)
out={}
for j,mode in enumerate(('joint','separate')):
    rng=np.random.default_rng(2108+j)
    y=np.vstack([obs]+[simulate(1000,rng,j==0) for _ in range(24)])
    out[mode]=analyze(y)
    print(mode,[(name,d['best'],min(d['prob']),d['scan'],d['prob'][6]) for name,d in out[mode].items()],flush=True)
p.with_suffix('.json').write_text(json.dumps(dict(results=out,counts=counts,coordinates='raw zero-based header-inclusive. Lags 2..20; 200 means no pair. Counts: total, distinct aligned start columns.',blocks=blocks,widths=widths,seeds=[2108,2109],trials=24000,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (p,src)}),indent=1))
