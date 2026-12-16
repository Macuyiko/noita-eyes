"""Common directed path under arbitrary permutations, universal guard."""
from pathlib import Path
import json,itertools,random,hashlib
from concurrent.futures import ProcessPoolExecutor
from pysat.solvers import Cadical195
from pysat.formula import IDPool
from pysat.card import CardEnc
P=Path(__file__);C=P.parents[1]/'data/corpus.json'
D=json.loads(C.read_bytes())['full']
def solve(data,n,m,cap=120000):
    p=IDPool();s=Cadical195();add=s.add_clause
    # j steps to final vertex
    H=[p.id() for _ in range(m)]
    for a,b in zip(H,H[1:]):add([-a,-b])
    times=[set() for _ in range(n)]
    for row in data:
        for i,c in enumerate(row[:m]):times[c].add(i)
    choices=[[]for _ in range(n)];slots=[]
    for j in reversed(range(m)):
        line={};slots.append(line)
        for c,T in enumerate(times):
            if any(t<=j and t-1 in T for t in T):continue
            v=p.id();line[c]=v;choices[c].append(v)
            for t in T:
                if t<=j:add([-v,H[j-t]])
        add(list(line.values()))
    for line in choices:
        if len(line)>1:s.append_formula(CardEnc.atmost(line,1,vpool=p).clauses)
    s.conf_budget(cap);a=s.solve_limited();key=None
    if a:
        model=set(s.get_model())
        key=[next(c for c,v in line.items() if v in model) for line in slots]
        assert valid(data,key)
    stats=s.accum_stats();s.delete()
    return dict(m=m,status=str(a),key=key,stats=stats)
def valid(data,key):
    assert len(key)==len(set(key))
    where={c:i for i,c in enumerate(key)}
    used={where[c]+t for row in data for t,c in enumerate(row) if c in where and where[c]+t<len(key)}
    return not any(x+1 in used for x in used)
def search(start):
    rows=[r[start:] for r in D.values()]
    lo=0;hi=84;log=[]
    while hi>lo+1:
        m=(lo+hi)//2
        a=solve(rows,83,m);log.append(a);print(start,m,a['status'],a['stats']['conflicts'],flush=True)
        if a['status']=='True':lo=m
        elif a['status']=='False':hi=m
        else:break
    return dict(start=start,lo=lo,hi=hi,log=log)
def controls():
    r=random.Random(2208)
    for _ in range(60):
        n=r.randrange(3,8);m=r.randint(1,n)
        rows=[[r.randrange(n) for t in range(n)] for _ in range(4)]
        assert solve(rows,n,m)['status']==str(any(valid(rows,k) for k in itertools.permutations(range(n),m)))
    for _ in range(12):
        deck=r.sample(range(83),83);rows=[]
        for row in D.values():
            state=deck[:];out=[];rows.append(out)
            for t in row:
                h=2*r.randrange(40);out.append(state[h])
                if h%4:state[80],state[82]=state[82],state[80]
                state=state[-1:]+state[:-1]
        assert valid(rows,deck[:81])
        print('plant',solve(rows,83,81)['status'],flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool:
        jobs=[pool.submit(search,i) for i in [0,1]]
        controls()
        results=[j.result() for j in jobs]
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [P,C]},coordinates='raw start 0/1 to end; path prefix only',results=results,seed=2208))+'\n')
