from hashlib import sha256
import json
from pathlib import Path
import z3

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
rows = json.loads(source.read_bytes())["full"]
saved = json.loads((here/"result.json").read_bytes())
for path,digest in saved["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest


def check(pairs,start,stop=None):
    relevant = {name for pair in pairs for name,t in pair}
    solver = z3.SolverFor("QF_BV")
    solver.set(timeout=10000)
    front = {}
    rank = {}
    for name in relevant:
        row = rows[name][:stop]
        for t in range(start,len(row)):
            front[name,t] = z3.Bool(f"F_{name}_{t}")
            rank[name,t] = z3.BitVec(f"R_{name}_{t}",7)
            solver.add(z3.UGE(rank[name,t],1),z3.ULE(rank[name,t],81))
        for t in range(start,len(row)):
            prior = next((j for j in range(t-1,start-1,-1) if row[j]==row[t]),None)
            if prior is None:
                continue
            latest = {row[j]:j for j in range(prior+1,t)}
            k = sum(z3.If(front[name,j],z3.BitVecVal(1,7),z3.BitVecVal(0,7)) for j in latest.values())
            solver.add(rank[name,t]==z3.If(front[name,prior],k,82-len(latest)+k))
    for a,b in pairs:
        solver.add(front[a]==front[b],rank[a]==rank[b])
    return solver.check()


output = {}
for name,item in saved["results"].items():
    pairs = [tuple(map(tuple,pair)) for pair in item["core"]]
    statuses = [str(check(pairs,start)) for start in (0,1)]
    assert "sat" not in statuses, statuses
    removals = [str(check(pairs[:i]+pairs[i+1:],1)) for i in range(len(pairs))]
    assert all(s!="unsat" for s in removals)
    local = str(check(pairs,20,92)) if name=="caboose_w1" else None
    output[name] = dict(framings=statuses,removals=removals,local=local)
    print(name,output[name],flush=True)
(here/"audit.json").write_text(json.dumps(output,indent=2)+"\n")
