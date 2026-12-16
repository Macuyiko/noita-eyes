"""Sparse private deck changes under a shared arbitrary time-dependent guarded schedule."""
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import numpy as np
from numba import njit
from ortools.sat.python import cp_model

root=Path(__file__).resolve().parents[1]


def graph(rows):
    edges=set()
    for a,b in itertools.combinations(range(len(rows)),2):
        for i,c in enumerate(rows[a]):
            for j in (i-1,i+1):
                if 0<=j<len(rows[b]):edges.add((83*a+c,83*b+rows[b][j]))
    return sorted(edges)


def cover(edges,n):
    m=cp_model.CpModel()
    x=[m.new_bool_var('') for _ in range(n*83)]
    maximum=m.new_int_var(0,83,'max')
    for i,j in edges:
        if i%83==j%83:m.add_bool_or([x[i],x[j]])
    for a in range(n):m.add(sum(x[a*83:a*83+83])<=maximum)
    m.minimize(maximum)
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=16
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    log=[]
    solver.log_callback=log.append
    assert solver.solve(m)==cp_model.OPTIMAL
    return solver.value(maximum),'\n'.join(log)


@njit
def trial(neighbors,degrees,n,cap,seed,steps):
    np.random.seed(seed)
    colors=np.arange(n*83)%83
    bad=np.zeros((n*83,83),dtype=np.int16)
    used=np.zeros(n,np.int64)
    for i in range(len(colors)):
        for k in range(degrees[i]):bad[i,colors[neighbors[i,k]]]+=1
    score=0
    for i in range(len(colors)):
        score+=bad[i,colors[i]]
    score//=2
    best=score
    saved=colors.copy()
    for tick in range(steps):
        active=np.random.randint(len(colors))
        if np.random.random()<0.94:
            while bad[active,colors[active]]==0:
                active=(active+1)%len(colors)
        p=active//83
        start=p*83
        u=active%83
        v=np.random.randint(83)
        if u==v:continue
        # Replace pairs touching u or v by the proposed transposition. If both
        # were fixed in a saturated panel, release a random existing pair.
        old_u,old_v=colors[start+u],colors[start+v]
        touched=np.empty(6,np.int64)
        touched[0],touched[1]=u,v
        size=2
        if old_u!=u and old_u!=v:
            touched[size]=old_u; size+=1
        if old_v!=v and old_v!=u:
            touched[size]=old_v; size+=1
        if old_u==u and old_v==v and used[p]==cap:
            z=np.random.randint(83)
            while colors[start+z]==z:z=(z+1)%83
            touched[size],touched[size+1]=z,colors[start+z]; size+=2
        dest=touched.copy()
        if old_u!=v:
            dest[0],dest[1]=v,u
        delta=0
        change=0
        for k in range(size):
            i=start+touched[k]
            delta+=bad[i,dest[k]]-bad[i,colors[i]]
            change+=(dest[k]!=touched[k])-(colors[i]!=touched[k])
        temp=0.1+0.9*(1-(tick%5000)/5000)**2
        if delta>0 and np.random.random()>=np.exp(-delta/temp):continue
        for k in range(size):
            i=start+touched[k]
            old=colors[i]
            for j in range(degrees[i]):
                b=neighbors[i,j]
                bad[b,old]-=1
                bad[b,dest[k]]+=1
            colors[i]=dest[k]
        used[p]+=change//2
        score+=delta
        if score<best:
            best,saved=score,colors.copy()
            if best==0:break
    return best,saved


def schedule(rows,colors,k):
    required=[{int(colors[a*83+r[t]]) for a,r in enumerate(rows) if t<len(r)}
              for t in range(max(map(len,rows)))]
    prev=set()
    schedule=[]
    for t,req in enumerate(required):
        nxt=required[t+1] if t+1<len(required) else set()
        assert not req&prev and not req&nxt
        options=sorted(set(range(83))-req-prev-nxt)
        read=sorted(req|set(options[:k-len(req)]))
        assert len(read)==k
        prev=set(read)
        schedule.append(read)
    for a,r in enumerate(rows):
        inverse={int(colors[83*a+c]):c for c in range(83)}
        assert len(inverse)==83
        for t,c in enumerate(r):
            heads=schedule[t]
            h=heads.index(int(colors[a*83+c]))
            assert inverse[heads[h]]==c
    return schedule


if __name__=='__main__':
    src=root/'data/corpus.json'
    full=json.loads(src.read_bytes())['full']
    rows=[r[1:] for r in full.values()]
    edges=graph(rows)
    n=len(rows)
    lower,log=cover(edges,n)
    with gzip.open(Path(__file__).with_suffix('.log.gz'),'wt',encoding='utf8') as f:f.write(log)
    adj=[[] for _ in range(n*83)]
    for i,j in edges:adj[i].append(j);adj[j].append(i)
    degrees=np.array(list(map(len,adj)))
    neighbors=np.zeros((len(adj),degrees.max()),np.int64)
    for i,row in enumerate(adj):neighbors[i,:len(row)]=row
    trials={}
    witness=None
    for cap in range((lower+1)//2,lower+2):
        scores=[]
        for seed in range(8):
            cost,colors=trial(neighbors,degrees,n,cap,1977000+seed,200000)
            assert cost==sum(colors[i]==colors[j] for i,j in edges)
            scores.append(int(cost))
            if cost==0:
                perms=colors.reshape((n,83))
                assert all(sorted(p.tolist())==list(range(83)) and all(p[p[i]]==i for i in range(83))
                           and sum(i!=p[i] for i in range(83))<=2*cap for p in perms)
                witness=dict(permutations=perms.tolist(),read_sets=schedule(rows,colors,37))
                break
        trials[cap]=scores
        print(lower,cap,scores,flush=True)
        if witness:break
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(cover_lower=lower,trials=trials,witness=witness,
        key_hash=hashlib.sha256(json.dumps(witness,sort_keys=True).encode()).hexdigest() if witness else None,
        equal_edges=[(i,j) for i,j in edges if i%83==j%83],
        coordinates='All raw[1,end), external first symbol. Arbitrary common positional schedule, K37, universally disjoint adjacent read sets, private root permutations. No PT equalities; fully fitted.',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))}),indent=1))
