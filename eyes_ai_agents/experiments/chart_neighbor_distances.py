"""Do panel-external adjacency distances forecast unseen pairs of a local relabeling?"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CORES = [("E2",39,"E2",74,32,["E1","W1","E2"]),("E4",68,"W4",71,34,["E4","W4","E5"])]
N=83


def distances(rows):
    d=np.full((N,N),4)
    np.fill_diagonal(d,0)
    for row in rows:
        for x,y in zip(row,row[1:]):
            if x!=y:
                d[x,y]=d[y,x]=1
    for k in range(N):
        d=np.minimum(d,d[:,k,None]+d[k,None,:])
    return d


def assess(pairs,d,rng):
    counts=Counter(pairs)
    anchors=[p for p,n in counts.items() if n>1]
    left,right=map(np.array,zip(*(p for p,n in counts.items() if n==1)))
    a,b=map(np.array,zip(*anchors))
    X=d[left[:,None],a]
    Y=d[right[:,None],b]
    cost=((X[:,None,:]-Y[None,:,:])**2).sum(axis=2)
    # Pairwise comparison against every wrong partner; ties get half a point.
    scores=((cost[:,:,None]<cost[:,None,:]).sum(axis=2)+
            .5*((cost[:,:,None]==cost[:,None,:]).sum(axis=2)-1))/(len(left)-1)
    def score(p):
        return float(scores[np.arange(len(left)),p].mean())
    obs=score(np.arange(len(left)))
    controls=[score(rng.permutation(len(left))) for _ in range(999)]
    return dict(anchors=anchors,tests=len(left),auc=obs,controls_ge=sum(v>=obs for v in controls),
                controls=controls,winning_partners=[int((v==v.min()).sum()) for v in cost],
                singleton_pairs=list(map(list,zip(left.tolist(),right.tolist()))))


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    rng=np.random.default_rng(1911)
    cases=[]
    for p,i,q,j,n,omit in CORES:
        pairs=list(zip(rows[p][i:i+n],rows[q][j:j+n]))
        assert len(dict(pairs))==len(set(y for x,y in pairs))==len(set(pairs))
        other=[row[1:] for name,row in rows.items() if name not in omit]
        target=assess(pairs,distances(other),rng)
        # Exact hidden-cycle isometry; shuffle the root and learn the graph
        # only from walks the same lengths as the available background panels.
        key=rng.permutation(N)
        bg=[]
        for row in other:
            start=rng.integers(N)
            steps=rng.choice([-1,1],size=len(row)-1)
            bg.append(key[(start+np.r_[0,np.cumsum(steps)])%N].tolist())
        # Preserve repeats in the donor, use a physical rotation for its partner.
        plant=[(int(key[x]),int(key[(x+19)%N])) for x,y in pairs]
        cases.append(dict(target=target,plant=assess(plant,distances(bg),rng),
                    key_hash=hashlib.sha256(bytes(key.tolist()+[19])).hexdigest(),
                    plant_distinct=len(set(sum(bg,[])))))
    return dict(cases=cases,coordinates=CORES,background="raw[1,end), six panels exterior to the whole selected cluster, no joins; undirected lag1 distances capped at 4",seed=1911,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})


if __name__=="__main__":
    result=main()
    Path(__file__).with_suffix(".json").write_text(json.dumps(result))
    for c in result["cases"]:
        print([(k,c[k]["tests"],c[k]["auc"],c[k]["controls_ge"]) for k in ("target","plant")])
