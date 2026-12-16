from collections import defaultdict
import hashlib
import itertools
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.eye_weight_drift.run import basis_for, equation, forced, subtract

FILES = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
         "experiments/eye_weight_drift/run.py", "experiments/affine_eye_drift/PLAN.md",
         "experiments/affine_eye_drift/run.py"]
MOD = 83


def compile_states(rows, multipliers):
    states = {}
    for n,row in rows.items():
        scale = 1
        phase = 0
        offset = {}
        seen = set()
        for t,v in enumerate(row[1:],1):
            if v not in seen:
                states[n,t] = (phase, {v:scale, **offset})
                seen.add(v)
            m = multipliers[phase*MOD+v]
            scale = m*scale % MOD
            offset = {i:m*c % MOD for i,c in offset.items()}
            i = MOD+phase*MOD+v
            offset[i] = (offset.get(i,0)+1)%MOD
            if not offset[i]:
                del offset[i]
            phase ^= v == 27
    return states


def pairs(states, groups):
    for g in groups:
        buckets = defaultdict(list)
        for n,t in g:
            c = n,t+1
            if c in states:
                buckets[states[c][0]].append(c)
        for items in buckets.values():
            for c in items[1:]:
                yield items[0],c


def inspect(states, links):
    rows = [equation(states[a][1],states[b][1]) for a,b in links]
    basis = basis_for(rows)
    for a,b in itertools.combinations(range(MOD),2):
        vector = {a:1,b:MOD-1}
        proof = forced(vector,basis)
        if proof is not None:
            replay = {}
            for i,w in proof.items():
                subtract(replay,rows[i],-w)
            assert replay == vector
            return dict(cards=[a,b], proof=[[links[i],w] for i,w in proof.items()])
    return None


def rules():
    seen = set()
    for rule,table in itertools.chain(
        ((["constant",m],(m,)*(2*MOD)) for m in range(1,MOD)),
        ((["phase",mask],tuple(82 if mask>>p&1 else 1 for p in range(2) for v in range(MOD)))
         for mask in range(4)),
        ((["digit",place,mask],tuple(82 if mask>>(v//place%5)&1 else 1
                                    for p in range(2) for v in range(MOD)))
         for place in (1,5,25) for mask in range(32))):
        if table not in seen:
            seen.add(table)
            yield rule,table


def main():
    toy = compile_states({"a":[0,27,5,1]}, (82,)*(2*MOD))
    assert toy["a",3] == (1, {1:1,110:82,171:1})
    corpus,policy = [json.loads((ROOT/p).read_bytes()) for p in FILES[:2]]
    rows = {n:corpus["full"][n] for n in corpus["names"]}
    assert sum(map(len,rows.values())) == 1036
    policies = {p["name"]:p["groups"] for p in policy["policies"]
                if p["name"] in ("full139","P4","P4_data")}
    results = []
    links = {}
    for rule,table in rules():
        states = compile_states(rows,table)
        if not links:
            links = {p:list(pairs(states,g)) for p,g in policies.items()}
            assert len(links["full139"]) == 172
        witnesses = {p:inspect(states,edge) for p,edge in links.items()}
        if rule == ["constant",1]:
            assert all(w["cards"] == [22,42] for w in witnesses.values())
        results.append(dict(rule=rule,witnesses=witnesses))
    print(len(results),{p:sum(r["witnesses"][p] is None for r in results) for p in policies})
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")


if __name__ == "__main__":
    main()
