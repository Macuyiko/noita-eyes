"""Free reserve tapes under the N1379 fixed training inputs; incremental Boolean circuit."""
import argparse
import hashlib
from pysat.card import CardEnc
import json
from itertools import combinations
from pathlib import Path
from pysat.solvers import Solver
from pysat.card import ITotalizer
from pysat.formula import IDPool

here=Path(__file__).resolve().parent
src=here.parent/"data/corpus.json"
key=here/"faro_mirrors/joint_key.json"
rows=json.loads(src.read_bytes())["full"]
w=json.loads(key.read_bytes())["witness"]
initial=w["initial"];special=set(w["special"])
assert not w["pivot"] and w["d"]==2
fit={"E1":49,"W1":49,"E2":28}
parser=argparse.ArgumentParser()
parser.add_argument("--untrained",action="store_true")
parser.add_argument("--shape",action="store_true")
args=parser.parse_args()
training_lengths=fit.copy()
if args.untrained or args.shape:fit={}
pinned=set().union(*(set(rows[n][1:k+1]) for n,k in fit.items()))
free_slots=[i for i,x in enumerate(initial) if x not in pinned]

def decode(deck):
    result={}
    for n,line in rows.items():
        state=deck.copy();heads=[]
        for c in line[1:]:
            h=state.index(c);heads.append(h)
            if h in special:state[0],state[2]=state[2],state[0]
            state=state[1:]+state[:1]
        result[n]=heads
    return result

def encrypt(deck,text):
    state=deck.copy();output=[]
    for h in text:
        output.append(state[h])
        if h in special:state[0],state[2]=state[2],state[0]
        state=state[1:]+state[:1]
    return output

truth=decode(initial)
seen=sorted(set(rows["E4"][1:43]+rows["E5"][1:43]).union(*(set(rows[n][1:k+1]) for n,k in training_lengths.items() if args.shape)))
pool=IDPool()
T=pool.id();F=-T
cnf=[[T]]
root={(x,i):pool.id() for x in seen if x not in pinned for i in free_slots}
for x in seen:
    if x in pinned:continue
    opts=[root[x,i] for i in free_slots]
    cnf.append(opts)
    cnf.extend([-u,-v] for u,v in combinations(opts,2))
for i in free_slots:
    cnf.extend([-u,-v] for u,v in combinations([root[x,i] for x in seen if x not in pinned],2))
cache={}
def either(values):
    s=frozenset(v for v in values if v!=F)
    if T in s or any(-v in s for v in s):return T
    if not s:return F
    if len(s)==1:return next(iter(s))
    key=("or",s)
    if key not in cache:
        z=cache[key]=pool.id()
        cnf.extend([z,-v] for v in s)
        cnf.append([-z,*s])
    return cache[key]
def mux(g,a,b):
    if g==T or a==b:return a
    if g==F:return b
    key=("mux",g,a,b)
    if key not in cache:
        z=cache[key]=pool.id()
        cnf.extend(([-g,-a,z],[-g,a,-z],[g,-b,z],[g,b,-z]))
    return cache[key]

def run(n,length=42):
    columns={x:[root.get((x,i),T if initial[i]==x else F) for i in range(83)] for x in seen}
    emitted=[]
    for x in rows[n][1:length+1]:
        v=columns[x].copy()
        emitted.append(v)
        trigger=either(v[s] for s in special)
        for col in columns.values():
            a,b=col[0],col[2]
            col[0]=mux(trigger,b,a);col[2]=mux(trigger,a,b)
            col.append(col.pop(0))
    return emitted
A=run("E4");B=run("E5")
def mismatch(u,v):
    return -either(-either([-a,-b]) for a,b in zip(u,v))
if args.shape:
    tapes={n:run(n,k) for n,k in training_lengths.items()}
    for pairs,bound in (([(tapes["E1"][i],tapes["W1"][i]) for i in range(49)],4),
                        ([(tapes[n][i],tapes[m][i]) for n,m in combinations(tapes,2) for i in range(24,28)],8)):
        ms=[mismatch(u,v) for u,v in pairs]
        proxies=[]
        for v in ms:
            z=pool.id();proxies.append(z);cnf.extend(([-z,v],[z,-v]))
        cnf.extend(CardEnc.atmost(proxies,bound=bound,vpool=pool).clauses)
different=[-either(-either([-a,-b]) for a,b in zip(u,v)) for u,v in zip(A,B)]
used={}
def witness(solver):
    model={i for i in solver.get_model() if i>0}
    deck=[x if x in pinned else -1 for x in initial]
    for (x,i),v in root.items():
        if v in model:deck[i]=x
    remaining=iter(sorted(set(range(83))-set(deck)))
    deck=[next(remaining) if x<0 else x for x in deck]
    assert sorted(deck)==list(range(83))
    text=decode(deck)
    assert all(text[n][:k]==truth[n][:k] for n,k in fit.items())
    assert all(encrypt(deck,heads)==rows[n][1:] for n,heads in text.items())
    if args.shape:
        assert sum(a!=b for a,b in zip(text["E1"][:49],text["W1"][:49]))<=4
        assert sum(text[n][i]!=text[m][i] for n,m in combinations(training_lengths,2) for i in range(24,28))<=8
    diffs=[i+1 for i,(a,b) in enumerate(zip(text["E4"][:42],text["E5"][:42])) if a!=b]
    assert diffs==[i+1 for i,v in enumerate(different) if (abs(v) in model)==(v>0)]
    h=hashlib.sha256(bytes(deck)).hexdigest();used[h]=dict(deck=deck,differences=diffs)
    return h

def optimize(lits):
    # Unique proxies retain multiplicity and handle repeated or constant inputs.
    proxies=[];clauses=list(cnf)
    for v in lits:
        z=pool.id();proxies.append(z);clauses.extend(([-z,v],[z,-v]))
    with ITotalizer(lits=proxies,ubound=len(lits),top_id=pool.top) as total:
        with Solver(name="cadical195",bootstrap_with=clauses+total.cnf.clauses) as solver:
            lo,hi=0,len(lits)
            while lo<hi:
                m=(lo+hi)//2
                if solver.solve(assumptions=[-total.rhs[m]]):hi=m
                else:lo=m+1
            assert solver.solve(assumptions=[-total.rhs[lo]] if lo<len(lits) else [])
            return lo,witness(solver)
if __name__=="__main__":
    statuses=[]
    with Solver(name="cadical195",bootstrap_with=cnf) as solver:
        for i,v in enumerate(different):
            old=truth["E4"][i]!=truth["E5"][i]
            assumptions=[-v if old else v]
            if args.shape:
                solver.set_phases([z if initial[i]==x else -z for (x,i),z in root.items()])
                solver.conf_budget(3000)
                outcome=solver.solve_limited(assumptions=assumptions)
            else:outcome=solver.solve(assumptions=assumptions)
            if outcome is None:statuses.append(["unknown",None])
            elif outcome:
                statuses.append(["variable",witness(solver)])
            else:statuses.append(["different" if old else "equal",None])
    if args.untrained or args.shape:
        print([(tag,[i+1 for i,s in enumerate(statuses) if s[0]==tag]) for tag in ("equal","different","variable")],flush=True)
        (here/("joint_key_shape.json" if args.shape else "joint_key_untrained.json")).write_text(json.dumps(dict(statuses=statuses,roots=used,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,key,Path(__file__))}),separators=(",",":")))
        raise SystemExit
    mi,low=optimize(different)
    same,high=optimize([-v for v in different]);ma=42-same
    assert len(used[low]["differences"])==mi and len(used[high]["differences"])==ma
    print(mi,ma,[(tag,[i+1 for i,s in enumerate(statuses) if s[0]==tag]) for tag in ("equal","different","variable")],flush=True)
    (here/"joint_key_free_reserve.json").write_text(json.dumps(dict(statuses=statuses,extrema=[mi,ma],low=low,high=high,roots=used,
        fit=fit,coordinates="raw1 common body reset. E4/E5 raw1:43 exposed, both tapes unknown",
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,key,Path(__file__))}),separators=(",",":")))
