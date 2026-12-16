"""Freeze fitted availability tables and test one deterministic transition per state and eye."""
from pathlib import Path
from hashlib import sha256
from threading import Timer
import json
from pysat.solvers import Solver
from feedback_table_masks import rows,source,plant

def fit(data,tables,end):
    allowed={c:[i for i,t in enumerate(tables) if c in t] for c in range(83)}
    clauses=[]
    top=0
    def exactly(options):
        nonlocal top
        d={}
        for q in options:
            top+=1
            d[q]=top
        clauses.append(list(d.values()))
        clauses.extend([-a,-b] for a in d.values() for b in d.values() if a<b)
        return d
    moves={(q,c):exactly(set(range(len(tables)))-set(allowed[c])) for c in allowed for q in allowed[c]}
    paths={}
    for n,r in data.items():
        prev={}
        for t,c in enumerate(r[1:end+1],1):
            cur=exactly(allowed[c])
            if t>1:
                for q,v in prev.items():
                    for p,w in moves[q,r[t-1]].items():
                        clauses.append([-v,-w]+([cur[p]] if p in cur else []))
            prev=cur
            paths[n,t]=cur
    with Solver(name="g4",bootstrap_with=clauses) as sat:
        timer=Timer(10,sat.interrupt);timer.start()
        try: answer=sat.solve_limited(expect_interrupt=True)
        finally:timer.cancel();timer.join()
        if answer:
            vals=set(sat.get_model())
            for n,r in data.items():
                state=next(q for q,v in paths[n,1].items() if v in vals)
                for c in r[1:end+1]:
                    assert c in tables[state]
                    state=next(q for q,v in moves[state,c].items() if v in vals)
                    assert c not in tables[state]
        return answer

if __name__=="__main__":
    prior=Path(__file__).with_name("feedback_table_destinations.json")
    tables=json.loads(prior.read_bytes())["results"]["six_37"]["tables"]
    pairs=[(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]
    known=[[c for c in range(83) if s in pairs[c%6]] for s in range(4)]
    control=fit(plant(),known,136)
    runs={}
    for end in [136,8,16,24,32,48]:
        runs[end]=fit(rows,tables,end)
    print("known plant",control,"frozen six",runs)
    paths=[source,prior,Path(__file__),Path(__file__).with_name("feedback_table_masks.py")]
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(control=control,results=runs,
        coordinates="All nine panels raw[1,end+1) capped at panel length. Fitted six tables frozen; transitions shared, independent starting states. Previously exposed.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})))
