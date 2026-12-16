"""Exact locally reversible finite-state transducers with input permutations."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from ortools.sat.python import cp_model

from run import HERE,ROOT,P,graph,ties,plant


def solve(rows,groups,start,k,seconds=30):
    node,ids,bad,_=graph(rows,groups,start)
    if any(a==b for a,b in bad):
        return dict(status="DIAGONAL_CONTRADICTION")
    model=cp_model.CpModel()
    def variable(size,label):
        return model.new_int_var(0,size-1,label)
    state=[variable(k,f"s{i}") for i in range(len(ids))]
    model.add(state[0]==0)
    for a,b in bad:
        model.add(state[a]!=state[b])
    decode=[[variable(P,f"read_{s}_{c}") for c in range(P)] for s in range(k)]
    update=[[variable(k,f"move_{s}_{u}") for u in range(P)] for s in range(k)]
    exit=[[variable(k,f"exit_{s}_{c}") for c in range(P)] for s in range(k)]
    for c in range(P):
        model.add(decode[0][c]==c)
        model.add_all_different([update[s][c] for s in range(k)])
    for s in range(k):
        model.add_all_different(decode[s])
        for c in range(P):
            model.add_element(decode[s][c],update[s],exit[s][c])
    edge={(node[n,t],rows[n][t],node[n,t+1])
          for n,r in rows.items() for t in range(start,len(r))}
    for before,c,after in sorted(edge):
        model.add_element(state[before],[exit[s][c] for s in range(k)],state[after])
    for j,g in enumerate(groups):
        u=variable(P,f"u{j}")
        for n,t in g:
            c=rows[n][t]
            model.add_element(state[node[n,t]],[decode[s][c] for s in range(k)],u)
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=seconds
    solver.parameters.num_search_workers=2
    result=solver.solve(model)
    report=dict(status=solver.status_name(result),seconds=solver.wall_time,
                conflicts=solver.num_conflicts,branches=solver.num_branches)
    if result in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        read=[[solver.value(u) for u in line] for line in decode]
        moves=[[solver.value(u) for u in line] for line in update]
        words=replay(rows,groups,start,read,moves)
        report.update(read=read,moves=moves,words=words,
                      input_count=len(set(u for line in words.values() for u in line)))
    return report


def replay(rows,groups,start,read,moves):
    k=len(read)
    assert all(set(r)==set(range(P)) for r in read)
    assert all({r[c] for r in moves}==set(range(k)) for c in range(P))
    enc=[{u:c for c,u in enumerate(r)} for r in read]
    inputs={}
    for n,row in rows.items():
        word=[]
        state=0
        for c in row[start:]:
            u=read[state][c]
            word.append(u)
            state=moves[state][u]
        state=0
        encoded=[]
        for u in word:
            encoded.append(enc[state][u])
            state=moves[state][u]
        assert encoded==row[start:]
        inputs[n]=word
    assert all(len({inputs[n][i-start] for n,i in g})==1 for g in groups)
    return inputs


def main():
    data=ROOT/"data/corpus.json"
    rel=ROOT/"experiments/marker_policy_dependence/result.json"
    rows=json.loads(data.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows=json.loads(rel.read_bytes())["maximal"]
    for mode in sys.argv[1:]:
        if mode=="plant":
            start=1
            g=ties(windows,11,True)
            synthetic,_=plant(rows,g,start)
            r=solve(synthetic,g,start,5)
        else:
            gap,trim,start,k=map(int,mode.split("_"))
            g=ties(windows,gap,bool(trim))
            r=solve(rows,g,start,k)
        paths=(data,rel,HERE/"KEY_PLAN.md",HERE/"run.py",Path(__file__))
        r["hashes"]={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
        (HERE/("key_"+mode+".json")).write_text(json.dumps(r,separators=(",",":"))+"\n")
        print(mode,r["status"],r.get("input_count"),r.get("seconds"),flush=True)


if __name__=="__main__":
    main()
