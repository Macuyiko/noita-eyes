"""Diagnose rank recovery when the complete homophonic codebook is known."""
import json
from collections import defaultdict

from ortools.sat.python import cp_model
from run import HERE,PRIOR,sha,samples,literal


def main():
    earlier=PRIOR.read_bytes()
    a=json.loads(earlier)["plants"]["ratio"]
    rows,text=a["rows"],a["truth"]["plaintext"]
    chart=a["chart"]
    scale=pow((chart[1]-chart[0])%83,-1,83)
    truth=[(x-chart[0])*scale%83 for x in chart]
    pools=defaultdict(list)
    meaning=a["truth"]["meaning"]
    for code,letter in enumerate(meaning,1):
        pools[letter].append(code)
    model=cp_model.CpModel()
    q=[model.new_int_var(0,82,f"rank_{i}") for i in range(83)]
    model.add_all_different(q)
    model.add(q[0]==0)
    model.add(q[1]==1)
    branches=0
    for i,((a,b,c),letter) in enumerate(sorted(samples(rows[:7],text[:7]).items())):
        if a==c:
            assert 82 in pools[letter]
            continue
        seen=[]
        for r in pools[letter]:
            if r==82:
                continue
            chosen=model.new_bool_var(f"choice_{i}_{r}")
            wrap=model.new_int_var(-r-1,r+1,f"multiple_{i}_{r}")
            model.add(q[c]+r*q[a]-(r+1)*q[b]==83*wrap).only_enforce_if(chosen)
            model.add(wrap==0).only_enforce_if(~chosen)
            seen.append(chosen)
        branches+=len(seen)
        model.add_exactly_one(seen)
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=60
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    solver.parameters.random_seed=114400
    path=HERE/"known-table.log"
    with path.open("w",encoding="utf-8") as out:
        def log(msg):
            out.write(msg+"\n")
            if "Starting search" in msg:
                out.flush()
                print(msg.strip(),flush=True)
        solver.log_callback=log
        status=solver.solve(model)
    result=dict(status=solver.status_name(status),wall=solver.wall_time,conflicts=solver.num_conflicts,
                branches=solver.num_branches,choices=branches,log_sha256=sha(path.read_bytes()),
                model_sha256=sha(str(model.proto).encode()),prior=sha(earlier),
                code_sha256=sha((HERE/"known_table.py").read_bytes()))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        got=[solver.value(r) for r in q]
        found=["".join(meaning[x-1] for x in row) for row in literal(rows,got)]
        assert found[:7]==text[:7]
        result.update(chart=got,chart_sha256=sha(bytes(got)),true_positions=sum(x==y for x,y in zip(got,truth,strict=True)),
                      reserved=sum(x==y for row,wanted in zip(found[7:],text[7:],strict=True)
                                   for x,y in zip(row,wanted,strict=True)))
    (HERE/"known-table.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(result,flush=True)


if __name__=="__main__":
    main()
