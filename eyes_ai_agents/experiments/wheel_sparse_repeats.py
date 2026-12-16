"""Local wheel fits with repeated-offset plaintext ties, including the intervening cells."""
import hashlib
import itertools
import json
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver

here=Path(__file__).resolve().parent
source=here/"private_trigger_nine.json"
corpus=here.parent/"data/corpus.json"
rows=json.loads(corpus.read_bytes())["full"]
wins=json.loads(source.read_bytes())["windows"][:7]

def build(ct,n,b,ties,cap,rare_limit=None):
    p=IDPool()
    clauses=[]
    ranks={c:[p.id() for _ in range(n)] for c in set(ct)}
    for vs in ranks.values():
        clauses.append(vs)
        clauses.extend(CardEnc.atmost(vs,bound=1,vpool=p).clauses)
    if len(ranks)>1:
        for vs in zip(*ranks.values()):
            clauses.extend(CardEnc.atmost(vs,bound=1,vpool=p).clauses)
    # Under a known phase, the label slot picks exactly one readable head.
    # Tie head bits across registered pairs; no unique-head assumption across
    # unrelated cells. Use only ties with disjoint endpoints in these windows.
    bits={}
    normal=(n+1)//2
    for u,v in ties:
        assert u not in bits and v not in bits
        bits[u]=bits[v]=[p.id() for _ in range((normal-1).bit_length())]
    states={0:p.id()};clauses.append([states[0]])
    rare=[p.id() for _ in ct] if rare_limit is not None else []
    if rare:clauses.extend(CardEnc.atmost(rare,bound=rare_limit,vpool=p).clauses)
    for t,c in enumerate(ct):
        nxt={}
        for s,on in states.items():
            opts=[ranks[c][(s+k)%n] for k in range(normal)]
            clauses.append([-on,*opts])
            if rare:
                clauses.append([-on,-opts[0],rare[t]])
                clauses.append([-on,opts[0],-rare[t]])
            if t in bits:
                # Encode each head bit with two disjoint support clauses.
                for j,bit in enumerate(bits[t]):
                    clauses.append([-on,-bit,*[x for h,x in enumerate(opts) if (h>>j)&1]])
                    clauses.append([-on,bit,*[x for h,x in enumerate(opts) if not ((h>>j)&1)]])
            if t+1<len(ct):
                a,z=(s+normal)%n,(s+b)%n
                if a not in nxt:nxt[a]=p.id()
                if z not in nxt:nxt[z]=p.id()
                clauses.extend(([-on,opts[0],nxt[a]],[-on,-opts[0],nxt[z]]))
        states=nxt
    with Solver(name="cadical195",bootstrap_with=clauses) as solver:
        solver.conf_budget(cap)
        result=solver.solve_limited()
        stats=solver.accum_stats()
        model=set(solver.get_model() or [])
    key=None
    if result:
        key={c:next(i for i,v in enumerate(vs) if v in model) for c,vs in ranks.items()}
        assert accepts(ct,n,b,ties,key)
        if rare:assert sum(v in model for v in rare)<=rare_limit
    return dict(result=result,chart=key,conflicts=stats["conflicts"])

def accepts(ct,n,b,ties,key):
    # Physical old-to-new coordinates; verify each actual emitted head.
    assert len(set(key.values()))==len(key)
    phase=0;heads=[]
    for c in ct:
        head=(n-1-2*key[c]+phase)%n
        if head%2:return False
        heads.append(head)
        phase=(phase+(2*b if head==n-1 else 1))%n
    return all(heads[u]==heads[v] for u,v in ties)

def case(window):
    panel,u,same,v,k=window
    assert panel==same and v>=u+k
    ct=rows[panel][u:v+k]
    left=ct[:k];right=ct[v-u:v-u+k]
    assert all((left[i]==left[j])==(right[i]==right[j]) for i,j in itertools.combinations(range(k),2))
    return ct,[(i,v-u+i) for i in range(k) if left.count(left[i])>1]

def job(args):
    label,ct,b,ties,cap,*limit=args
    return label,b,build(ct,83,b,ties,cap,*limit)

if __name__=="__main__":
    rng=random.Random(1714)
    for _ in range(40):
        ct=[rng.randrange(5) for i in range(8)]
        b=rng.choice((1,2))
        ties=[(1,5),(2,6)]
        exact=any(accepts(ct,5,b,ties,dict(enumerate(k))) for k in itertools.permutations(range(5)))
        assert build(ct,5,b,ties,10000)["result"]==exact
    deck=rng.sample(range(83),83)
    word=[rng.randrange(0,83,2) for _ in range(59)]
    word[35:59]=word[:24]
    ct=[]
    for h in word:
        ct.append(deck[h]);step=24 if h==82 else 1
        deck=deck[-step:]+deck[:-step]
    ties=[(i,i+35) for i in range(24) if ct[:24].count(ct[i])>1]
    assert ties
    out={"plant":build(ct,83,12,ties,8000)}
    assert out["plant"]["result"] is True
    cases={w[0]:case(w) for w in wins if w[0]==w[2]}
    tasks=[]
    for name,(ct,ties) in cases.items():
        for suffix,links in (("tied",ties),("free",[])):
            for b in range(1,42):
                tasks.append((name+suffix,ct,b,links,90000))
                for lim in (0,1,2):
                    tasks.append((name+suffix+str(lim),ct,b,links,8000,lim))
    random.Random(1714).shuffle(tasks)
    with ProcessPoolExecutor(max_workers=8) as pool:
        for name,b,rec in pool.map(job,tasks):out.setdefault(name,{})[b]=rec
    for name in sorted(set(k for k in out if k!="plant")):
        print(name,{str(v):sum(r["result"] is v for r in out[name].values()) for v in (True,False,None)},flush=True)
    out["scope"]="Separate W1 raw[34,90) and E2 raw[39,98) including gaps. Arbitrary local entry absorbed in chart. One guarded 41+1 cycle, normalized exceptional increment 2b. Each pair of tied endpoints lies at a repeated offset of its self-window; intervening and singleton plaintext free. Unrestricted counts 90000 conflicts, rare caps 0/1/2 separately 8000 per case. Target exposed."
    out["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,corpus,Path(__file__))}
    Path(__file__).with_suffix(".json").write_text(json.dumps(out))
