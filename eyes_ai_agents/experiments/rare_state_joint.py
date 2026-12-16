"""Joint full-panel paths and regular transition completion, with a necessary E2 tie condition."""
import hashlib,json
from pathlib import Path
from ortools.sat.python import cp_model
from rare_state_e2_refit import here,source,rows,charts

def run(record,width,separate,tag,forced=()):
    m=cp_model.CpModel()
    states=range(6)
    root=record['table']['root']
    dom={c:{s for s,row in enumerate(record['table']['table']) if str(c) in row} for c in range(83)}
    emit={(s,c):m.new_bool_var("") for s in states for c in dom}
    edge={}
    incoming=[[] for _ in states]
    for s in states:
        for c in dom:
            choices=[]
            for t in states:
                if t==s:continue
                e=m.new_bool_var("")
                edge[s,c,t]=e
                choices.append(e)
                incoming[t].append(e)
                m.add(e+emit[t,c]<=1)
            m.add(sum(choices)==emit[s,c])
        m.add(sum(emit[s,c] for c in dom)==width)
    for choices in incoming:m.add(sum(choices)==width)
    for e in forced:m.add(edge[tuple(e)]==1)
    path={}
    for n,row in rows.items():
        for j in range(len(row)+1):
            opts={root} if j==0 else set(states)-dom[row[j-1]]
            if j<len(row):opts &= dom[row[j]]
            path[n,j]={s:m.new_bool_var("") for s in opts}
            m.add_exactly_one(path[n,j].values())
        for j,c in enumerate(row):
            for s,x in path[n,j].items():
                for t,y in path[n,j+1].items():
                    m.add_bool_or([x.Not(),y.Not(),edge[s,c,t]])
    if separate:
        for j in range(33):
            a=path['E2',39+j]
            b=path['E2',74+j]
            for s in a.keys() & b.keys():m.add(a[s]+b[s]<=1)
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=60
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    with (here/f"rare_state_joint_{tag}.log").open("w") as f:
        solver.log_callback=f.write
        st=solver.solve(m)
        f.write(solver.response_stats())
    status=solver.status_name(st)
    result=dict(status=status,wall=solver.wall_time,branches=solver.num_branches,conflicts=solver.num_conflicts)
    if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        result['paths']={n:[next(s for s,x in path[n,j].items() if solver.value(x)) for j in range(len(r)+1)] for n,r in rows.items()}
        result['table']=[{c:t for (a,c,t),e in edge.items() if a==s and solver.value(e)} for s in states]
    return result

if __name__=='__main__':
    src=here/'rare_state_e2_domains.json'
    old=next(r for r in json.loads(src.read_bytes())['results'] if r['index']==25)
    records={r['index']:r for r in json.loads(charts.read_bytes())['results']}
    res={'control':run(records[8],59,False,'control')}
    assert 'paths' in res['control']
    for w in (59,60,61):
        res[str(w)]=run(records[25],w,True,w,old['capacity_tests'][str(w)]['forced'])
    print({k:(v['status'],v['wall']) for k,v in res.items()})
    (here/'rare_state_joint.json').write_text(json.dumps(dict(results=res,coords='full raw0 shared reset, retrospective',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__),source,charts,src,here/'rare_state_e2_refit.py')})))
