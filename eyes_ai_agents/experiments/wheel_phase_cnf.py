"""Root chart and positive reachable phases for a guarded two-speed wheel."""
import hashlib
import itertools
import json
import random
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver

corpus=Path(__file__).resolve().parent.parent/"data/corpus.json"
full=json.loads(corpus.read_bytes())["full"]
names=list(full)
target=[r[1:] for r in full.values()]

def solver(rows,n,b,cap,ordered=False,certify=False):
    # In transformed coordinates r=(n-1-x)/2 and s=phase/2.
    # d=r-s=0 is the exceptional head; d=1..(n-1)/2 are ordinary.
    pool=IDPool()
    clauses=[]
    ordinal=(n+1)//2
    labels=sorted(set(itertools.chain.from_iterable(rows)))
    cell={c:[pool.id() for _ in range(n)] for c in labels}
    le={}
    if ordered:
        for c,vs in cell.items():
            v=[pool.id() for _ in range(n)]
            le[c]=v
            clauses.extend([[-v[0],vs[0]],[-vs[0],v[0]],[v[-1]]])
            for h in range(1,n):
                clauses.extend([[-v[h-1],v[h]],[-vs[h],v[h]],[-vs[h],-v[h-1]],[-v[h],v[h-1],vs[h]]])
    for vs in cell.values():
        clauses.append(vs)
        clauses.extend(CardEnc.atmost(vs,bound=1,vpool=pool).clauses)
    if len(labels)>1:
        for col in zip(*cell.values()):
            clauses.extend(CardEnc.atmost(col,bound=1,vpool=pool).clauses)
    # Any global cyclic origin is already fixed by s0=0. Prefixes shared by
    # multiple panels need just one sequence of deterministic phase decisions.
    trie={}
    for row in rows:
        node=trie
        for c in row:node=node.setdefault(c,{})
    root=pool.id()
    clauses.append([root])
    ordinary_masks={}
    def ordinary(c,s):
        key=(c,s)
        if key not in ordinary_masks:
            v=pool.id()
            vals=[cell[c][(s+j)%n] for j in range(1,ordinal)]
            clauses.append([-v,*vals])
            ordinary_masks[key]=v
        return ordinary_masks[key]
    def visit(trie,states):
        for c,sub in trie.items():
            after={}
            for s,active in states.items():
                special=cell[c][s]
                if ordered:
                    hi=(s+ordinal-1)%n
                    if hi<s:clauses.append([-active,le[c][hi],-le[c][s-1]])
                    else:
                        clauses.append([-active,le[c][hi]])
                        if s:clauses.append([-active,-le[c][s-1]])
                else:clauses.append([-active,special,ordinary(c,s)])
                if sub:
                    u,w=(s+ordinal)%n,(s+b)%n
                    if u not in after:after[u]=pool.id()
                    if w not in after:after[w]=pool.id()
                    clauses.append([-active,special,after[u]])
                    clauses.append([-active,-special,after[w]])
            if sub:visit(sub,after)
    visit(trie,{0:root})
    certificate=None
    with Solver(name="cadical195",bootstrap_with=clauses,with_proof=certify) as sat:
        sat.conf_budget(cap)
        result=sat.solve_limited()
        stats=sat.accum_stats()
        model=set(sat.get_model() or [])
        if certify and result is False:
            tool=Path(tempfile.gettempdir())/"eyes1465-drat.exe"
            assert hashlib.sha256(tool.read_bytes()).hexdigest()=="6345fcfd6477063d742c2d5998f556856ffb5a28a3370446872ff86a16f67918"
            with tempfile.TemporaryDirectory() as tmp:
                cnf,proof=[Path(tmp)/s for s in ("input.cnf","proof.drat")]
                cnf.write_text(f"p cnf {pool.top} {len(clauses)}\n"+"".join(" ".join(map(str,c))+" 0\n" for c in clauses))
                proof.write_text("\n".join(sat.get_proof())+"\n")
                check=subprocess.run([str(tool),str(cnf),str(proof)],capture_output=True,timeout=120)
                assert check.returncode==0 and b"VERIFIED" in check.stdout
                certificate={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (cnf,proof,tool)}
    chart=None
    if result:
        chart={c:next(i for i,v in enumerate(vs) if v in model) for c,vs in cell.items()}
        assert len(set(chart.values()))==len(chart)
        for row in rows:
            s=0
            for c in row:
                delta=(chart[c]-s)%n
                assert delta<ordinal
                s=(s+(b if delta==0 else ordinal))%n
    return dict(result=result,chart=chart,conflicts=stats["conflicts"],decisions=stats["decisions"],certificate=certificate)

def direct(rows,n,b,chart):
    for row in rows:
        phase=0
        for c in row:
            x=(n-1-2*chart[c]+phase)%n
            if x%2:return False
            phase=(phase+(2*b if x==n-1 else 1))%n
    return True

def planted(n,b,lengths,seed):
    rng=random.Random(seed)
    deck=rng.sample(range(n),n)
    out=[]
    for length in lengths:
        d=deck.copy();row=[]
        for _ in range(length):
            h=rng.randrange(0,n,2)
            row.append(d[h]);q=2*b if h==n-1 else 1
            d=d[-q:]+d[:-q]
        out.append(row)
    return out,deck

def job(args):
    rows,b,depth,cap,ordered=args
    return b,solver([r[:depth] for r in rows],83,b,cap,ordered)

if __name__=="__main__":
    rng=random.Random(1712)
    for _ in range(48):
        n=5;b=rng.randint(1,2)
        rows=[[rng.randrange(n) for _ in range(6)] for i in range(3)]
        truth=any(direct(rows,n,b,k) for k in itertools.permutations(range(n)))
        assert solver(rows,n,b,10000)["result"]==truth
        assert solver(rows,n,b,10000,True)["result"]==truth
    plant,key=planted(83,12,[len(r) for r in target],1712)
    out={}
    with ProcessPoolExecutor(max_workers=8) as pool:
        for name,rows,bs,depth,cap,ordered in (("plant",plant,[12],12,3000,False),
                                     ("prefix",target,range(1,42),16,3000,False),
                                     ("plant32",plant,[12],32,15000,False),
                                     ("prefix32",target,range(1,42),32,15000,False),
                                     ("orderedPlant32",plant,[12],32,60000,True),
                                     ("ordered32",target,range(1,42),32,45000,True)):
            out[name]=dict(pool.map(job,[(rows,b,depth,cap,ordered) for b in bs]))
            print(name,{str(k):sum(r["result"] is k for r in out[name].values()) for k in (True,False,None)},flush=True)
    out["scope"]="All nine raw[1,17) and [1,33) target prefixes. Common root chart, 83 slots, normalized ordinary+1, exceptional+2b. No cap on exceptional read count. SAT physical prefix witness; UNKNOWN conflict budget. 48 tiny full-enumeration oracles. Planted prefixes 12 and 32, known b=12, synthetic source key defined by seed1712. Exposed target."
    out["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__),corpus)}
    Path(__file__).with_suffix(".json").write_text(json.dumps(out))
