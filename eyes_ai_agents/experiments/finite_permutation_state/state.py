"""Independent pairwise-state check of the four-state boundary."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations,product
import json
from pathlib import Path

from ortools.sat.python import cp_model
from run import HERE, ROOT, ties


def solve(rows,g,start):
    model=cp_model.CpModel()
    states={():model.new_constant(0)}
    occurrences={}
    for n,row in rows.items():
        p=()
        for i in range(start,len(row)):
            q=p+(row[i],)
            if q not in states:
                states[q]=model.new_int_var(0,3,f"s{len(states)}")
            occurrences[n,i]=(states[p],states[q])
            p=q
    equal={}
    def same(a,b):
        if a.index==b.index:
            return model.new_constant(1)
        pair=tuple(sorted((a.index,b.index)))
        if pair not in equal:
            x=model.new_bool_var(f"eq{pair}")
            model.add(a==b).only_enforce_if(x)
            model.add(a!=b).only_enforce_if(x.Not())
            equal[pair]=x
        return equal[pair]
    for group in g:
        for x,y in combinations(group,2):
            a,c=occurrences[x]
            b,d=occurrences[y]
            before,after=same(a,b),same(c,d)
            model.add(before==after)
            if rows[x[0]][x[1]]!=rows[y[0]][y[1]]:
                model.add(before==0)
    reads=defaultdict(list)
    for (n,i),edge in occurrences.items():
        reads[rows[n][i]].append(edge)
    for bucket in reads.values():
        unique={ (a.index,b.index):(a,b) for a,b in bucket }
        for (a,c),(b,d) in combinations(unique.values(),2):
            model.add_implication(same(a,b),same(c,d))
    engine=cp_model.CpSolver()
    engine.parameters.max_time_in_seconds=30
    engine.parameters.num_search_workers=2
    state=engine.solve(model)
    return dict(status=engine.status_name(state),seconds=engine.wall_time,
                branches=engine.num_branches)


def main():
    data=ROOT/"data/corpus.json"
    rel=ROOT/"experiments/marker_policy_dependence/result.json"
    rows=json.loads(data.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    w=json.loads(rel.read_bytes())["maximal"]
    results={}
    for gap,start in product((11,12),(0,1)):
        result=solve(rows,ties(w,gap,False),start)
        results[f"{gap}_{start}"]=result
        print(gap,start,result,flush=True)
    paths=(data,rel,HERE/"STATE_PLAN.md",HERE/"run.py",Path(__file__))
    payload=dict(results=results,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                        for p in paths})
    (HERE/"state_result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
