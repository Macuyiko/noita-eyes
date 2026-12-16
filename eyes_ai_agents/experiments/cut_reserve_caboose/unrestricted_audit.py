from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Glucose4

here = Path(__file__).resolve().parent
root = here.parents[1]
main = json.loads((here/"unrestricted_bridge_result.json").read_bytes())
core = json.loads((here/"unrestricted_core_result.json").read_bytes())
for record in (main,core):
    for path,digest in record["hashes"].items():
        assert sha256((root/path).read_bytes()).hexdigest()==digest
raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
rows = [raw["W1"][25:98],raw["E2"][25:106]]
assert core["core"]==[4,6]


def formula_for(seed,offsets):
    n,k = 83,39
    pool = IDPool()
    clauses = CNF()
    first = {}
    read_heads = {d:[pool.id() for _ in range(k)] for d in offsets}
    for h in read_heads.values():
        clauses.append(h)
        clauses.extend(CardEnc.atmost(h,vpool=pool,encoding=EncType.seqcounter).clauses)
    maps = []
    for reverse in (False,True):
        deck = list(range(n))
        for _ in range(k):
            deck.insert(0,deck.pop())
        if reverse:
            deck[k:] = deck[k:][::-1]
        maps.append([deck.index(card) for card in range(n)])
    for p,(row,word,width) in enumerate(zip(rows,seed,(15,20))):
        deck = list(range(n))
        frames = []
        domains = {eye:set(range(n)) for eye in row}
        for t,eye in enumerate(row[width:]):
            frames.append(deck[:k])
            domains[eye].intersection_update(frames[-1])
            for _ in range(k):
                deck.insert(0,deck.pop())
            if word>>t&1:
                deck[k:] = deck[k:][::-1]
        possible = [None]*width+[domains]
        for t in range(width-1,-1,-1):
            possible[t] = {eye:{x for x in range(n) if any(m[x] in slots for m in maps)}
                           for eye,slots in possible[t+1].items()}
            possible[t][row[t]].intersection_update(range(k))
        states = []
        for t,position in enumerate(possible):
            variables = {}
            for eye,slots in position.items():
                if t==0:
                    if eye not in first:
                        first[eye] = {x:pool.id() for x in range(n)}
                    ids = first[eye]
                    clauses.extend([-v] for x,v in ids.items() if x not in slots)
                    variables[eye] = {x:ids[x] for x in sorted(slots)}
                else:
                    variables[eye] = {x:pool.id() for x in sorted(slots)}
                lits = list(variables[eye].values())
                clauses.append(lits)
                if len(lits)>1:
                    clauses.extend(CardEnc.atmost(lits,vpool=pool,encoding=EncType.seqcounter).clauses)
            states.append(variables)
        for before,after in zip(states,states[1:]):
            flip = pool.id()
            for eye,slots in before.items():
                for x,v in slots.items():
                    for sign,m in zip((flip,-flip),maps):
                        nxt = after[eye].get(m[x])
                        clauses.append([sign,-v]+([nxt] if nxt else []))
        for d,h in read_heads.items():
            for t in (d,d+(30 if p==0 else 35)):
                eye = row[width+t]
                for j,slot in enumerate(frames[t]):
                    if slot in states[-1][eye]:
                        clauses.append([-states[-1][eye][slot],h[j]])
    return clauses


results = {}
for seed,name in [(tuple(map(int,key.strip("()").split(","))),key) for key in main["results"]]:
    cnf = formula_for(seed,core["core"])
    with Glucose4(bootstrap_with=cnf.clauses) as solver:
        solver.conf_budget(25_000)
        status = solver.solve_limited()
        assert status is not True
        results[name] = dict(status="UNSAT" if status is False else "UNKNOWN",
                             variables=cnf.nv,clauses=len(cnf.clauses))
        print(name,results[name]["status"],flush=True)
paths = (root/"data/corpus.json",here/"unrestricted_bridge_result.json",
         here/"unrestricted_core_result.json",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"unrestricted_audit_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                                                indent=2)+"\n")
