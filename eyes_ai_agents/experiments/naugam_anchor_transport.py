"""Common-fork to two anchored entries: min-plus one-card path projection."""
import hashlib,json,random
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
N=83
INF=10000
P=np.arange(N)

def forward(c,row,K,D,S):
    cost=np.full((N,N),INF,dtype=np.int32);np.fill_diagonal(cost,0)
    for symbol in row:
        if symbol==c:
            out=np.full_like(cost,INF);out[:,(P[:K]+D+S)%N]=cost[:,:K]
        else:
            out=np.roll(cost,S,axis=1)
            old=(P[:K]+D)%N;new=(P[:K]+S)%N
            out[:,new]=np.minimum(out[:,new],cost[:,old]+1)
        cost=out
    return cost

def future(c,row,K,D,S):
    ok=np.ones(N,dtype=bool)
    for symbol in row[::-1]:
        if symbol==c:
            v=np.zeros(N,dtype=bool);v[:K]=ok[(P[:K]+D+S)%N]
        else:
            v=ok[(P+S)%N];v[(P[:K]+D)%N]|=ok[(P[:K]+S)%N]
        ok=v
    return ok

def calculate(hist,tail,opening,K,D,S,span):
    mapping=dict(zip(tail[0][:span],tail[1][:span]))
    assert len(mapping)==len(set(mapping.values()))
    assert all(mapping[x]==y for x,y in zip(tail[0][:span],tail[1][:span]))
    inverse={y:x for x,y in mapping.items()}
    edge={};dest={};previous={}
    for c in range(N):
        left,right=[forward(c,row,K,D,S) for row in hist]
        starts=forward(c,opening,K,D,S).min(axis=0)<INF
        cost=np.minimum.reduce(left[starts,:,None]+right[starts,None,:],axis=0) if starts.any() else np.full((N,N),INF)
        cost[~future(c,tail[0],K,D,S),:]=INF
        cost[:,~future(c,tail[1],K,D,S)]=INF
        v=inverse.get(c,N+c)
        edge[c]=cost;dest[c]=v;previous[v]=c
    seen=set();components=[]
    for start in [v for v in edge if v not in previous]+list(edge):
        if start in seen:continue
        v=start;chain=[]
        while v in edge and v not in seen:
            chain.append(v);seen.add(v);v=dest[v]
        cycle=v==start
        cost=edge[start] if cycle else edge[start].min(axis=0)
        for c in chain[1:]:
            cost=(np.min(cost[:,:,None]+edge[c][None,:,:],axis=1) if cycle else
                  np.min(cost[:,None]+edge[c],axis=0))
        value=int(np.min(np.diag(cost) if cycle else cost))
        components.append(dict(cards=chain,cycle=cycle,cost=min(INF,value)))
    budget=sum(map(len,hist))
    lower=sum(v['cost'] for v in components)
    return dict(bound=lower if lower<INF else None,budget=budget,components=components)

def main():
    source=HERE.parent/'data/corpus.json';r=json.loads(source.read_bytes())['full']
    hist=[r['E4'][21:68],r['W4'][21:71]];tail=[r['E4'][68:],r['W4'][71:]]
    opening=r['E4'][1:21];assert opening==r['W4'][1:21]
    rng=random.Random(1877);deck=rng.sample(range(N),N);w=[rng.randrange(37) for _ in opening]
    shared=[rng.randrange(37) for _ in range(34)]
    def emit(heads):
        d=deck[:];out=[]
        for h in heads:
            out.append(d[h]);p=(h+33)%N;d[h],d[p]=d[p],d[h];d=d[-9:]+d[:-9]
        return out
    plant=[emit(w+[rng.randrange(37) for _ in past]+shared+[rng.randrange(37) for _ in rest[34:]]) for past,rest in zip(hist,tail)]
    gate=calculate([p[20:20+len(a)] for p,a in zip(plant,hist)],[p[20+len(a):] for p,a in zip(plant,hist)],plant[0][:20],37,33,9,34)
    assert gate['bound'] is not None and gate['bound']<=97
    cases={str(span):calculate(hist,tail,opening,37,33,9,span) for span in (0,27,34)}
    return dict(cases=cases,gate=gate,seed=1877,plantkey=hashlib.sha256(bytes(deck)).hexdigest(),
                frame='raw1 common reset; free common deck before raw21 constrained by 20 opening cells per label; all E4/W4 suffix reads used independently',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})

if __name__=='__main__':print(json.dumps(main()))
