"""Local deterministic transition capacity after each emitted eye."""
from itertools import combinations
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
from threading import Timer
import json
from pysat.card import CardEnc,EncType
from pysat.solvers import Solver
from feedback_table_masks import source,rows,edges,plant

def deficiencies(tables,arcs):
    missing={}
    for c in range(83):
        incoming=[i for i,t in enumerate(tables) if c in t]
        outgoing=[i for i,t in enumerate(tables) if c not in t]
        followers={b for a,b in arcs if a==c}
        if not any(followers<=set().union(*(set(tables[q]) for q in dest))
                   for size in range(min(len(incoming),len(outgoing))+1)
                   for dest in combinations(outgoing,size)):
            missing[c]=sorted(followers)
    return missing

def solve(task):
    name,s,k,arcs=task
    avail=lambda c,q:1+c*s+q
    dest=lambda c,q:1+(83+c)*s+q
    top=166*s
    clauses=[]
    for c in range(83):
        for q in range(s):clauses.append([-avail(c,q),-dest(c,q)])
        enc=CardEnc.atmost([dest(c,q) for q in range(s)]+[-avail(c,q) for q in range(s)],bound=s,top_id=top)
        clauses.extend(enc.clauses);top=enc.nv
    for a,b in arcs:
        vs=[]
        for q in range(s):
            top+=1
            vs.append(top)
            clauses.extend([[-top,dest(a,q)],[-top,avail(b,q)]])
        clauses.append(vs)
    for q in range(1,s):clauses.append([-avail(0,q),avail(0,q-1)])
    if k:
        for q in range(s):
            enc=CardEnc.equals([avail(c,q) for c in range(83)],bound=k,top_id=top,encoding=EncType.seqcounter)
            clauses.extend(enc.clauses);top=enc.nv
    with Solver(name="g4",bootstrap_with=clauses) as sat:
        timer=Timer(30,sat.interrupt);timer.start()
        try: answer=sat.solve_limited(expect_interrupt=True)
        finally:timer.cancel();timer.join()
        result=dict(status=str(answer),stats=sat.accum_stats())
        if answer:
            values=set(sat.get_model())
            tables=[[c for c in range(83) if avail(c,q) in values] for q in range(s)]
            assert not deficiencies(tables,arcs)
            if k:assert all(len(p)==k for p in tables)
            result["tables"]=tables
    return name,result

if __name__=="__main__":
    prior=Path(__file__).with_name("feedback_table_masks.json")
    old=json.loads(prior.read_bytes())["results"]
    arcs=edges(rows)
    failed={k:sorted(deficiencies(old[k]["tables"],arcs)) for k in ("five_37","five_free")}
    tasks=[("plant",4,None,edges(plant())),("four_free",4,None,arcs),("five_37",5,37,arcs),("six_37",6,37,arcs)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        results=dict(pool.map(solve,tasks))
    print({k:v["status"] for k,v in results.items()},failed)
    paths=(source,prior,Path(__file__),Path(__file__).with_name("feedback_table_masks.py"))
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(results=results,failed=failed,
        coordinates="All raw[1,end), previously exposed; deterministic local capacity only. No temporal path fitting or PT ties.",
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})))
