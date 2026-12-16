"""Private-entry commuting-shuffle obstruction on four W1/E2 passage maps."""
from collections import Counter,defaultdict,deque
from itertools import product
from pathlib import Path
import hashlib
import json
import random
import numpy as np
from private_period_clock import analyze,pack,P

HERE=Path(__file__).resolve().parent
FULL=[('W1',1,'E2',1,24),('E2',39,'E2',74,32),('W1',33,'W1',63,33),('W1',29,'E2',34,28)]

def trim(data,win):
    p,t,q,s,n=win
    raw=data[p][t:t+n];counts=Counter(raw)
    ids=[i for i,v in enumerate(raw) if counts[v]>1]
    lo,hi=min(ids),max(ids)+1
    return (p,t+lo,q,s+lo,hi-lo)

def relations(data,wins):
    adj=defaultdict(list);projected=[]
    for j,(p,t,q,s,n) in enumerate(wins):
        for i in range(n):
            u,v=(p,data[p][t+i]),(q,data[q][s+i])
            detail=(j,p,t+i,q,s+i,u[1],v[1])
            adj[u].append((v,1,detail));adj[v].append((u,-1,detail))
            # The opening joins two independent charts. A translation of one
            # coordinate origin makes its displacement zero without loss.
            projected.append((u,max(0,j-1),v,j))
    return adj,projected

def path_certificate(adj):
    best=None
    for start in adj:
        origin=(0,0,0,0);queue=deque([(start,origin,[])])
        seen={(start,origin)}
        while queue:
            u,x,path=queue.popleft()
            if len(path)>=(len(best) if best else 10):break
            for v,sgn,detail in adj[u]:
                vals=list(x);vals[detail[0]]+=sgn
                y=tuple(vals);pp=path+[(sgn,detail)]
                if y==origin and v[0]==start[0] and v!=start:
                    best=pp;queue.clear();break
                if (v,y) not in seen:
                    seen.add((v,y));queue.append((v,y,pp))
    return best

def chart(data,wins,links):
    b,parts,conflict=analyze(links,3)
    if conflict:return dict(status='collision',cards=conflict)
    gen=np.random.default_rng(1679);rng=random.Random(1679)
    for _ in range(1000):
        c=gen.integers(P,size=b.shape[1]);steps=(b@c%P).tolist()
        fit=pack({p:data[p] for p in ('W1','E2')},parts,steps,c,rng)
        if fit:
            roots=fit['charts'];moves=[0]+steps
            for j,(p,t,q,s,n) in enumerate(wins):
                for i in range(n):
                    assert (roots[q][data[q][s+i]]-roots[p][data[p][t+i]])%P==moves[j]
            return dict(status='chart',positions=roots,moves=moves)
    return dict(status='unknown')

def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    records=[]
    for bits in product(range(2),repeat=3):
        wins=[FULL[0]]+[w if bit else trim(data,w) for bit,w in zip(bits,FULL[1:])]
        adj,links=relations(data,wins);res=chart(data,wins,links)
        if res['status']=='collision':
            cert=path_certificate(adj)
            if cert:
                balance=[0]*4;u=None
                for sign,(j,p,t,q,s,c,e) in cert:
                    assert data[p][t]==c and data[q][s]==e
                    left,right=(p,c),(q,e)
                    if sign<0:left,right=right,left
                    if u is None:start=left
                    else:assert left==u
                    balance[j]+=sign;u=right
                assert not any(balance) and u[0]==start[0] and u!=start
                res['balanced_path']=cert
        records.append(dict(full=bits,windows=wins,result=res))
        print(bits,res['status'],len(res.get('balanced_path',[])),flush=True)
    # Reduce the premises to contiguous intervals actually traversed by the
    # certificate with the two W1-related passage maps already trimmed.
    compact=[]
    for n in (10,11):
        wins=[('W1',11,'E2',11,6),('E2',58,'E2',93,n),
              ('W1',37,'W1',67,3),('W1',33,'E2',38,5)]
        adj,links=relations(data,wins)
        fit=chart(data,wins,links)
        fit['balanced_path']=path_certificate(adj)
        compact.append(dict(windows=wins,result=fit))
    assert compact[0]['result']['status']=='chart'
    assert compact[1]['result']['balanced_path']
    # Independent positive trajectories: private decks, one disjoint 37-cycle
    # and one 46-cycle. All moves are powers of the same permutation.
    rng=random.Random(1680);plants=[]
    for _ in range(16):
        charts={p:rng.sample(range(83),83) for p in ('W1','E2')}
        moves=[rng.randrange(37*46) for _ in range(4)]
        adj=defaultdict(list)
        for j,(p,t,q,s,n) in enumerate(FULL):
            for i in range(n):
                c=data[p][t+i];slot=charts[p][c]
                y=(slot+moves[j])%37 if slot<37 else 37+(slot-37+moves[j])%46
                e=charts[q].index(y);detail=(j,p,t+i,q,s+i,c,e)
                adj[p,c].append(((q,e),1,detail));adj[q,e].append(((p,c),-1,detail))
        assert path_certificate(adj) is None
        plants.append([charts,moves])
    out=dict(records=records,compact_boundary=compact,scope='Raw W1/E2, four conditional contiguous PT matches; private position charts. Chart passes realize only partial relative maps, no plaintext/key. Target preexposed.',
             plant_sha256=hashlib.sha256(json.dumps(plants).encode()).hexdigest(),
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),HERE/'private_period_clock.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
if __name__=='__main__':main()
