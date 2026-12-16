"""Find state visits first, then complete input names by edge coloring."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from ortools.sat.python import cp_model

from key import HERE,ROOT,P,graph,ties,plant,replay


def solver(seconds):
    s=cp_model.CpSolver()
    s.parameters.max_time_in_seconds=seconds
    s.parameters.num_search_workers=2
    return s


def recover(rows,groups,start,k):
    node,ids,bad,_=graph(rows,groups,start)
    model=cp_model.CpModel()
    def var(cap,label):
        return model.new_int_var(0,cap-1,label)
    state=[var(k,f"s{i}") for i in range(len(ids))]
    model.add(state[0]==0)
    for a,b in bad:
        model.add(state[a]!=state[b])
    dest=[[var(k,f"t{s}_{c}") for c in range(P)] for s in range(k)]
    tag=[[var(len(groups),f"tag{s}_{c}") for c in range(P)] for s in range(k)]
    target=[[] for _ in range(k)]
    for s in range(k):
        for c in range(P):
            for t in range(k):
                present=model.new_bool_var(f"p{s}_{c}_{t}")
                model.add(dest[s][c]==t).only_enforce_if(present)
                model.add(dest[s][c]!=t).only_enforce_if(present.Not())
                target[t].append(present)
    for bucket in target:
        model.add(sum(bucket)==P)
    edges={(node[n,i],rows[n][i],node[n,i+1])
           for n,seq in rows.items() for i in range(start,len(seq))}
    for a,c,b in sorted(edges):
        model.add_element(state[a],[dest[s][c] for s in range(k)],state[b])
    for j,g in enumerate(groups):
        move=[var(k,f"g{j}_move{s}") for s in range(k)]
        out=[var(P,f"g{j}_out{s}") for s in range(k)]
        model.add_all_different(move)
        for n,t in g:
            c=rows[n][t]
            before,after=state[node[n,t]],state[node[n,t+1]]
            model.add_element(before,out,c)
            model.add_element(before,move,after)
            model.add_element(before,[tag[s][c] for s in range(k)],j)
    engine=solver(30)
    s=engine.solve(model)
    result=dict(transitions=engine.status_name(s),seconds=engine.wall_time)
    if s not in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        return result
    table=[[engine.value(x) for x in r] for r in dest]
    read_model=cp_model.CpModel()
    code=[[read_model.new_int_var(0,P-1,f"code{s}_{c}") for c in range(P)] for s in range(k)]
    for line in code:
        read_model.add_all_different(line)
    for t in range(k):
        read_model.add_all_different([code[s][c] for s in range(k) for c in range(P) if table[s][c]==t])
    for j,g in enumerate(groups):
        for n,t in g:
            p=engine.value(state[node[n,t]])
            read_model.add(code[p][rows[n][t]]==j)
    color=solver(15)
    status=color.solve(read_model)
    result.update(color=color.status_name(status),color_seconds=color.wall_time)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        read=[[color.value(x) for x in r] for r in code]
        moves=[[None]*P for _ in range(k)]
        for s in range(k):
            for c in range(P):
                moves[s][read[s][c]]=table[s][c]
        words=replay(rows,groups,start,read,moves)
        result.update(read=read,moves=moves,words=words,
                      input_count=len({u for line in words.values() for u in line}))
    return result


def main():
    src=ROOT/"data/corpus.json"
    rel=ROOT/"experiments/marker_policy_dependence/result.json"
    data=json.loads(src.read_bytes())["full"]
    assert sum(map(len,data.values()))==1036
    windows=json.loads(rel.read_bytes())["maximal"]
    for mode in sys.argv[1:]:
        if mode=="plant":
            g=ties(windows,11,True)
            rows,_=plant(data,g,1)
            k=5
        else:
            gap,k=map(int,mode.split("_"))
            g=ties(windows,gap,True)
            rows=data
        r=recover(rows,g,1,k)
        paths=(src,rel,HERE/"FACTOR_PLAN.md",HERE/"run.py",HERE/"key.py",Path(__file__))
        r["hashes"]={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
        (HERE/("factor_"+mode+".json")).write_text(json.dumps(r,separators=(",",":"))+"\n")
        print(mode,r["transitions"],r.get("color"),r.get("input_count"),flush=True)


if __name__=="__main__":
    main()
