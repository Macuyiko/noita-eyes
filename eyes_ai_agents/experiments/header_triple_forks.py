"""Header-induced three-eye relabelings: exact prefix gain and leave-one-panel-out forks."""
import hashlib
import itertools
import json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
def lcp(a,b,move):
    for i,(x,y) in enumerate(zip(a,b)):
        if move.get(x,x)!=y:return i
    return min(len(a),len(b))


def predict(rows,n=83):
    pairs=list(itertools.combinations(range(len(rows)),2))
    base=np.array([lcp(rows[i],rows[j],{}) for i,j in pairs])
    candidates=set()
    for (i,j),k in zip(pairs,base):
        if k==min(len(rows[i]),len(rows[j])):continue
        x,y=rows[i][k],rows[j][k]
        old=set(rows[i][:k])
        if x in old or y in old:continue
        for z in set(range(n))-old-{x,y}:candidates.add(tuple(sorted((x,y,z))))
    # Orient every triple cyclically in sorted order. Complementing the
    # class vector tests the reverse direction, so retain BOTH complements.
    flags=np.array(list(itertools.product((0,1),repeat=len(rows))),dtype=np.int8)
    lhs,rhs=np.array(pairs).T
    signs=(flags[:,rhs]-flags[:,lhs]).astype(np.int32)
    pos=(signs==1).astype(np.int32);neg=(signs==-1).astype(np.int32)
    ca=[None]+sorted(candidates)
    changes=[]
    for tri in ca:
        direct={} if tri is None else dict(zip(tri,tri[1:]+tri[:1]))
        inv={y:x for x,y in direct.items()}
        changes.append([[lcp(rows[i],rows[j],m)-v for (i,j),v in zip(pairs,base)] for m in (direct,inv)])
    changes=np.array(changes,dtype=np.int32)
    def scores(sel):
        return changes[:,0,sel]@pos[:,sel].T + changes[:,1,sel]@neg[:,sel].T
    allscores=scores(np.arange(len(pairs)))
    idx,fidx=np.unravel_index(allscores.argmax(),allscores.shape)
    winners=np.flatnonzero(allscores.max(axis=1)==allscores.max())
    out=[]
    for k in range(len(rows)):
        train=np.flatnonzero((lhs!=k)&(rhs!=k))
        # Only positive-gain training fits can justify a new correction.
        # Every such fit's triple necessarily gains on at least one TRAIN pair,
        # so the first-mismatch candidate reduction is complete without the holdout.
        fit=scores(train)
        best=int(fit.max())
        near=[(i if j==k else j,int(v)) for (i,j),v in zip(pairs,base) if k in (i,j)]
        depth=max(v for donor,v in near)
        voters=[d for d,v in near if v==depth]
        forecasts=set()
        if best>0:
            ii,jj=np.where(fit==best)
            for x,y in zip(ii,jj):
                tri=ca[x];direct=dict(zip(tri,tri[1:]+tri[:1]))
                for d in voters:
                    if depth>=min(len(rows[d]),len(rows[k])):continue
                    s=int(flags[y,k])-int(flags[y,d])
                    m=direct if s==1 else {v:u for u,v in direct.items()} if s==-1 else {}
                    if all(m.get(u,u)==v for u,v in zip(rows[d][:depth],rows[k][:depth])):
                        c=rows[d][depth]
                        forecasts.add(m.get(c,c))
        literals={rows[d][depth] for d in voters if depth<len(rows[d])}
        # Test was selected as a divergence. Literal proposals cannot solve it.
        alternatives=sorted(forecasts-literals)
        truth=rows[k][depth] if depth<len(rows[k]) else None
        out.append(dict(panel=k,depth=depth,donors=voters,training_gain=best,alternatives=alternatives,
                        correct=len(alternatives)==1 and alternatives[0]==truth,truth=truth))
    return dict(base=base.tolist(),pairs=pairs,gain=int(allscores.max()),triple=ca[idx],flags=flags[fidx].tolist(),
                closest=out,candidates=len(ca),abs_pair_gain=int(changes.max()),pair_gain=changes.max(axis=(0,1)).tolist(),
                optimum_count=len(winners),optimal_triples=[ca[i] for i in winners])

def main():
    source=ROOT/'data/corpus.json'
    data=json.loads(source.read_text())
    rows=[r[1:] for r in data['full'].values()]
    target=predict(rows)
    rng=np.random.default_rng(1922);controls=[]
    # Shared 16-cell blocks preserve local patterns and synchronized panel structure.
    for _ in range(12):
        order=rng.permutation(6).tolist()
        ctrl=[sum((r[16*j:16*j+16] for j in order),[])+r[96:] for r in rows]
        result=predict(ctrl)
        controls.append(dict(order=order,gain=result['gain'],hits=sum(x['correct'] for x in result['closest'])))
    # Paired siblings; a common context plus a pair-specific tail. Fork trigrams
    # cycle across sibling pairs so the held-out fork is identifiable in training.
    plants=[]
    for rep in range(12):
        tri=rng.choice(83,3,replace=False).tolist();m=dict(zip(tri,tri[1:]+tri[:1]))
        spare=[x for x in range(83) if x not in tri]
        prefix=rng.choice(spare,10,replace=False).tolist()
        sample=[]
        for i in range(4):
            marker=spare[i]
            w=prefix+[marker,tri[i%3]]+rng.choice(83,32).tolist()
            sample.extend([w,[m.get(x,x) for x in w]])
        r=predict(sample)
        assert set(r['triple'])==set(tri) and r['gain']>0
        plants.append(dict(triple=tri,gain=r['gain'],hits=sum(x['correct'] for x in r['closest']),
                           two_option_hits=sum(x['truth'] in x['alternatives'] and len(x['alternatives'])<=2 for x in r['closest']),
                           hash=hashlib.sha256(bytes(tri+sum(sample,[]))).hexdigest()))
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(target=target,controls=controls,plants=plants,panels=data['names'],frame='header raw0 inputs under common root; body raw1:end. Closest donor and exact fork depth selected retrospectively. Each fit holds out that panel; repeated donor pairs are dependent.',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,source)})))
    print('target',target['gain'],target['abs_pair_gain'],target['triple'],target['flags'],target['closest'])
    print('controls',[(c['gain'],c['hits']) for c in controls],'plants',[p['hits'] for p in plants])
if __name__=='__main__':main()

