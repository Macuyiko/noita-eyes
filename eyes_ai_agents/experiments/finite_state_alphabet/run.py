"""Finite reversible machines with an explicit input-code budget."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OLD=ROOT/"experiments/finite_permutation_state"
sys.path.insert(0,str(OLD))
from run import graph,ties


def replay(rows,groups,encode,move):
    k,m=len(encode),len(encode[0])
    assert all(len(set(row))==m for row in encode)
    assert all(sorted(col)==list(range(k)) for col in zip(*move))
    read=[{c:u for u,c in enumerate(row)} for row in encode]
    words={}
    for n,seq in rows.items():
        state=0
        word=[]
        for c in seq[1:]:
            u=read[state][c]
            assert encode[state][u]==c
            word.append(u)
            state=move[state][u]
        words[n]=word
    assert all(len({words[n][i-1] for n,i in group})==1 for group in groups)
    return words


def solve(rows,g,k,m,hint=None):
    node,ids,bad,_=graph(rows,g,1)
    mdl=cp_model.CpModel()
    def v(n,name):
        return mdl.new_int_var(0,n-1,name)
    state=[v(k,f"s{i}") for i in range(len(ids))]
    mdl.add(state[0]==0)
    for a,b in bad:
        mdl.add(state[a]!=state[b])
    enc=[[v(83,f"e{s}_{u}") for u in range(m)] for s in range(k)]
    mov=[[v(k,f"t{s}_{u}") for u in range(m)] for s in range(k)]
    dec=[[v(m+1,f"d{s}_{c}") for c in range(83)] for s in range(k)]
    out=[[v(k,f"o{s}_{c}") for c in range(83)] for s in range(k)]
    active=[[mdl.new_bool_var(f"a{s}_{c}") for c in range(83)] for s in range(k)]
    for u in range(m):
        mdl.add_all_different([mov[s][u] for s in range(k)])
        if u:
            mdl.add(enc[0][u-1]<enc[0][u])
    for s in range(k):
        mdl.add_all_different(enc[s])
        mdl.add(sum(active[s])==m)
        for u in range(m):
            mdl.add_element(enc[s][u],dec[s],u)
        for c in range(83):
            mdl.add(dec[s][c]!=m).only_enforce_if(active[s][c])
            mdl.add(dec[s][c]==m).only_enforce_if(active[s][c].Not())
            mdl.add_element(dec[s][c],mov[s]+[0],out[s][c])
    edges={(node[n,i],seq[i],node[n,i+1]) for n,seq in rows.items() for i in range(1,len(seq))}
    for a,c,b in sorted(edges):
        mdl.add_element(state[a],[out[s][c] for s in range(k)],state[b])
        mdl.add_element(state[a],[active[s][c] for s in range(k)],1)
    for j,group in enumerate(g):
        u=v(m,f"g{j}")
        for n,i in group:
            mdl.add_element(state[node[n,i]],[dec[s][rows[n][i]] for s in range(k)],u)
    if hint:
        for table,truth in zip((enc,mov),hint):
            for row,values in zip(table,truth):
                for cell,value in zip(row,values):
                    mdl.add_hint(cell,value)
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=45
    solver.parameters.num_search_workers=2
    status=solver.solve(mdl)
    result=dict(status=solver.status_name(status),seconds=solver.wall_time,branches=solver.num_branches)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        encode,move=[[[solver.value(x) for x in row] for row in table] for table in (enc,mov)]
        words=replay(rows,g,encode,move)
        result.update(encode=encode,move=move,words=words,
                      inputs=len({u for w in words.values() for u in w}))
    return result


def plant(rows,g):
    rng=Random(51237)
    enc=[rng.sample(range(83),37) for _ in range(5)]
    columns=[rng.sample(range(5),5) for _ in range(37)]
    order=sorted(range(37),key=lambda u:enc[0][u])
    enc=[[r[u] for u in order] for r in enc]
    mov=[[columns[u][s] for u in order] for s in range(5)]
    group={(n,i):j%37 for j,a in enumerate(g) for n,i in a}
    output={}
    for n,r in rows.items():
        a=r[:1]
        state=0
        for i in range(1,len(r)):
            u=group.get((n,i),rng.randrange(37))
            a.append(enc[state][u])
            state=mov[state][u]
        output[n]=a
    replay(output,g,enc,mov)
    return output,(enc,mov)


def main():
    source=ROOT/"data/corpus.json"
    rel=ROOT/"experiments/marker_policy_dependence/result.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows=json.loads(rel.read_bytes())["maximal"]
    for name in sys.argv[1:]:
        if name.startswith("plant"):
            g=ties(windows,11,False)
            data,truth=plant(rows,g)
            k,m=5,37
            hint=truth if name=="plant_hint" else None
        else:
            gap,k,m=map(int,name.split("_"))
            g=ties(windows,gap,k==4)
            data=rows
            hint=None
        r=solve(data,g,k,m,hint)
        paths=(source,rel,HERE/"PLAN.md",OLD/"run.py",Path(__file__))
        r.update(states=k,cap=m,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                        for p in paths})
        (HERE/(name+".json")).write_text(json.dumps(r,separators=(",",":"))+"\n")
        print(name,r["status"],r.get("inputs"),r["seconds"],flush=True)


if __name__=="__main__":
    main()
