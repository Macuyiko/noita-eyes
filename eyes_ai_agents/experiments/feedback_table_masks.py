"""Necessary directed adjacent-pair coverage by guarded hidden-state read tables."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from random import Random
from threading import Timer
import json
from pysat.card import CardEnc,EncType
from pysat.solvers import Solver

here=Path(__file__).parent
source=here.parent/"data/corpus.json"
rows=json.loads(source.read_bytes())["full"]
def edges(data):
    return sorted({(x,y) for row in data.values() for x,y in zip(row[1:],row[2:])})

def solve(task):
    name,s,k,arcs=task
    var=lambda c,q:1+c*s+q
    top=83*s
    clauses=[]
    for a,b in arcs:
        witnesses=[]
        for q in range(s):
            top+=1
            witnesses.append(top)
            clauses.extend([[-top,-var(a,q)],[-top,var(b,q)]])
        clauses.append(witnesses)
    # Break state-name symmetry using the membership mask of the first label.
    for q in range(1,s):clauses.append([-var(0,q),var(0,q-1)])
    if k:
        for q in range(s):
            enc=CardEnc.equals([var(c,q) for c in range(83)],bound=k,top_id=top,encoding=EncType.seqcounter)
            clauses.extend(enc.clauses)
            top=enc.nv
    with Solver(name="g4",bootstrap_with=clauses) as sat:
        timer=Timer(20,sat.interrupt)
        timer.start()
        try: answer=sat.solve_limited(expect_interrupt=True)
        finally:timer.cancel();timer.join()
        result=dict(status=str(answer),stats=sat.accum_stats())
        if answer:
            values=set(sat.get_model())
            tables=[sorted(c for c in range(83) if var(c,q) in values) for q in range(s)]
            assert all(any(a not in t and b in t for t in tables) for a,b in arcs)
            if k:assert all(len(t)==k for t in tables)
            result["tables"]=tables
    return name,result

def plant():
    rng=Random(1993)
    # Actual four-state encoder: assign 83 eyes among six two-state masks,
    # then from state q choose a legal eye and jump to a fixed excluding state.
    pairs=[(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]
    masks={c:pairs[c%6] for c in range(83)}
    move={(q,c):rng.choice([p for p in range(4) if p not in masks[c]]) for c in masks for q in masks[c]}
    data={}
    for n,r in rows.items():
        state=0
        data[n]=[r[0]]
        for _ in r[1:]:
            eye=rng.choice([c for c in masks if state in masks[c]])
            data[n].append(eye)
            state=move[state,eye]
    return data

if __name__=="__main__":
    arcs=edges(rows)
    tasks=[("plant",4,None,edges(plant())),("four_free",4,None,arcs),("four_26",4,26,arcs),("four_37",4,37,arcs),("five_37",5,37,arcs),("five_free",5,None,arcs)]
    with ProcessPoolExecutor(max_workers=6) as pool:
        results=dict(pool.map(solve,tasks))
    print({k:v["status"] for k,v in results.items()})
    out=dict(results=results,coordinates="All nine body-bigrams raw[1,end), previously exposed. Tables shared across panels; arbitrary prior-state dependence. Directed-edge tests necessary only, no whole path claim.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})
    Path(__file__).with_suffix(".json").write_text(json.dumps(out))
