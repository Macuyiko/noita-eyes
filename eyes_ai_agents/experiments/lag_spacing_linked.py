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
from collections import defaultdict
def components():
    nodes=[];idx={}
    for b in plan():
        for j in range(len(b[0][1])):
            group=len(nodes)
            for k,ix in b:
                t=int(ix[j])
                for g in range(2,9):
                    if t+g<len(data[k]) and data[k][t]==data[k][t+g]:
                        nodes.append((k,t,g,data[k][t],group))
                        idx[k,t,g]=set(i-t for i in map(int,ix) if i+g<len(data[k]))
    ids=list(range(len(nodes)))
    for i,(k,t,g,c,q) in enumerate(nodes):
        for j,(l,u,h,v,r) in enumerate(nodes[:i]):
            if (k==l and c==v) or q==r or (k=='E1' and l=='W1' and g==h and t in (40,42,44,68,70,72) and u==t+2*(t>=68)):
                x,y=ids[i],ids[j];ids=[x if a==y else a for a in ids]
    parts=defaultdict(list)
    for i,(k,t,g,c,q) in enumerate(nodes):parts[ids[i]].append((k,t,g))
    options=[]
    for part in parts.values():
        shift=sorted(set.intersection(*(idx[x] for x in part)))
        assert 0 in shift
        options.append(shift)
    return list(parts.values()),options
def run(parts,opts,seed):
    # Independent chains, uniform updates over legal translations, holding other components still.
    rng=np.random.default_rng(seed)
    n=4096
    offset=np.zeros((len(parts),n),dtype=np.int16)
    panels=list(data);base={k:200*i for i,k in enumerate(panels)}
    occ=np.zeros((n,len(data)*200),dtype=bool)
    col=np.arange(n)[:,None]
    coordinates=[]
    for i,part in enumerate(parts):
        z=np.array(sorted({base[k]+t+u for k,t,g in part for u in [0,g]}))
        assert not occ[:,z].any()
        occ[:,z]=True;coordinates.append(z)
    # Select one occurrence per aligned (component, lag), reusing identical selection in controls.
    chosen=[]
    for part in parts:
        for g in sorted(set(h for k,t,h in part)):
            pairs=[(k,t) for k,t,h in part if h==g]
            which=rng.integers(len(pairs),size=n)
            chosen.extend(which==i for i in range(len(pairs)))
    def score(once=False):
        y=defaultdict(list)
        j=0
        for i,part in enumerate(parts):
            for k,t,g in sorted(part,key=lambda v:v[2]):
                y[k,g].append(np.where(chosen[j],t+offset[i],1000+300*j) if once else t+offset[i])
                j+=1
        dist=np.full((7,n),200)
        for (k,g),vs in y.items():
            if len(vs)>1:dist[g-2]=np.minimum(dist[g-2],np.diff(np.sort(vs,axis=0),axis=0).min(axis=0))
        return dist
    target=score()[:,0]
    assert list(target)==[18,28,13,12,12,28,32]
    orig=score(True).min(0)
    results=[]
    for sweep in range(24):
        for j in rng.permutation(len(parts)):
            z=coordinates[j]
            occ[col,z+offset[j,:,None]]=False
            left=np.arange(n)
            opt=np.array(opts[j])
            while len(left):
                move=rng.choice(opt,len(left))
                legal=~occ[left[:,None],z+move[:,None]].any(axis=1)
                offset[j,left[legal]]=move[legal]
                left=left[~legal]
            occ[col,z+offset[j,:,None]]=True
        if sweep in (3,11,23):
            d=score()
            results.append([sweep+1,int((d.min(0)>=12).sum()),int((d[2]>=13).sum()),int((score(True).min(0)>=orig).sum()),int((orig==12).sum())])
    return results
parts,opts=components()
print(len(parts),sum(map(len,parts)),list(map(len,opts)),flush=True)
results=[run(parts,opts,2110+i) for i in range(4)]
print(results)
p.with_suffix('.json').write_text(json.dumps(dict(preselected=False,coordinates='raw zero-based header-inclusive. (panel,start,lag)',parts=parts,options=opts,results=results,columns=['sweeps','all 2..8 separated by >=12','lag4 separated by >=13','one per component-lag at least observed distance','one per component-lag observed min=12'],seeds=[2110,2111,2112,2113],chains=4096,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (p,src)}),indent=1))
