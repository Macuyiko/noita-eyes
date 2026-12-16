import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.affine_eye_drift.run import inspect,pairs,rules

FILES = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/affine_eye_drift/result.json","experiments/affine_eye_drift/run.py",
         "experiments/eye_weight_drift/run.py","experiments/affine_lag_swap/PLAN.md",
         "experiments/affine_lag_swap/run.py"]


def all_states(rows, table, lag):
    result = {}
    for n,row in rows.items():
        ancestry = list(range(83))
        phase = 0
        scale = 1
        offsets = {}
        for t,v in enumerate(row[1:],1):
            result[n,t] = (phase,{ancestry[v]:scale,**offsets})
            if t>lag:
                earlier = row[t-lag]
                ancestry[v],ancestry[earlier] = ancestry[earlier],ancestry[v]
            m = table[phase*83+v]
            scale = scale*m%83
            offsets = {i:w*m%83 for i,w in offsets.items()}
            index = 83+phase*83+v
            new = (offsets.get(index,0)+1)%83
            if new:
                offsets[index] = new
            else:
                offsets.pop(index,None)
            phase ^= v==27
    return result


def fixture(table, lag):
    body = [27,5,1,5,3,2,1,27,6,2,3]
    states = all_states({"a":[0,*body]},table,lag)
    key = [(7*i+2)%83 for i in range(249)]
    positions = key[:83]
    phase = 0
    for t,v in enumerate(body):
        q,expr = states["a",t+1]
        assert phase==q
        assert sum(key[i]*w for i,w in expr.items())%83==positions[v]
        if t>=lag:
            earlier = body[t-lag]
            positions[v],positions[earlier] = positions[earlier],positions[v]
        positions = [(p*table[phase*83+v]+key[83+phase*83+v])%83 for p in positions]
        phase ^= v==27


def main():
    corpus,policy,prior = [json.loads((ROOT/p).read_bytes()) for p in FILES[:3]]
    rows = {n:corpus["full"][n] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1036
    policies = {p["name"]:p["groups"] for p in policy["policies"]
                if p["name"] in ("full139","P4","P4_data")}
    candidates = {tuple(x["rule"]) for x in prior["results"]
                  if x["witnesses"]["full139"] is None}
    tables = [(r,t) for r,t in rules() if tuple(r) in candidates and set(t)<={1,82}]
    assert len(tables)==9
    results = []
    links = None
    for rule,table in tables:
        for lag in range(1,5):
            fixture(table,lag)
            states = all_states(rows,table,lag)
            if links is None:
                links = {p:tuple(pairs(states,g)) for p,g in policies.items()}
            checked = {}
            for p,edge in links.items():
                if edge not in checked:
                    checked[edge] = inspect(states,edge)
            witnesses = {p:checked[edge] for p,edge in links.items()}
            print(rule,lag,[p for p,w in witnesses.items() if w is None],flush=True)
            results.append(dict(rule=rule,lag=lag,witnesses=witnesses))
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")


if __name__ == "__main__":
    main()
