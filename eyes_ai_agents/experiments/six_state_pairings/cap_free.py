from hashlib import sha256
import json
from pathlib import Path

from ortools.sat.python import cp_model
from run import HERE,V


def solve(rows,scope,seconds):
    n=6
    m=cp_model.CpModel()
    off=n
    neighbours=[((s-1)%n,(s+1)%n) for s in range(n)]
    table=[[m.new_int_var_from_domain(cp_model.Domain.from_values([*neighbours[s],off]),
              f'edge_{s}_{c}') for s in range(n)] for c in range(V)]
    for c in range(V):
        for s in range(n):
            for t in neighbours[s]:
                m.add_forbidden_assignments([table[c][s],table[c][t]],
                    [(t,r) for r in neighbours[t]])

    def node(parity,name):
        return m.new_int_var_from_domain(cp_model.Domain.from_values(list(range(parity,n,2))),name)

    if scope=='trace':
        states={():m.new_constant(0)}
        for seq in rows:
            p=()
            for t,label in enumerate(seq):
                q=p+(label,)
                if q not in states:
                    states[q]=node((t+1)%2,f'trie_{len(states)}')
                    m.add_element(states[p],table[label],states[q])
                p=q
        m.add(states[(rows[0][0],)]==1)

    max_length=2 if scope=='pairs' else 3
    for size in range(2,max_length+1):
        observed=sorted({(i%2,*r[i:i+size]) for r in rows
                         for i in range(len(r)-size+1)})
        for j,(parity,*word) in enumerate(observed):
            at=node(parity,f'factor_{size}_{j}')
            for t,c in enumerate(word):
                nxt=node((parity+t+1)%2,f'factor_{size}_{j}_{t}')
                m.add_element(at,table[c],nxt)
                at=nxt
    solver=cp_model.CpSolver()
    solver.parameters.num_workers=16
    solver.parameters.max_time_in_seconds=seconds
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    logs=[]
    solver.log_callback=logs.append
    response=solver.solve(m)
    r=dict(scope=scope,status=solver.status_name(response),branches=solver.num_branches,
           conflicts=solver.num_conflicts,ran_search=any('Starting search' in q for q in logs),
           closed_presolve=any('closed by presolve' in q for q in logs),seconds=solver.wall_time)
    if response in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        r['state_map']=[[solver.value(v) for v in label] for label in table]
        arr=r['state_map']
        assert all(nxt==off or (nxt in neighbours[s] and label[nxt]==off)
                   for label in arr for s,nxt in enumerate(label))
        if scope=='trace':
            for row in rows:
                s=0
                for c in row:
                    s=arr[c][s]
                    assert s!=off
    return r


def main():
    blob=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    corpus=json.loads(blob)['full']
    assert sum(map(len,corpus.values()))==1036 and len(corpus)==9
    orig=(HERE/'result.json').read_bytes()
    previous=json.loads(orig)
    assert previous['corpus_sha256']==sha256(blob).hexdigest()
    c=solve(previous['plant']['rows'],'trace',50)
    print('plant cap free',c['status'],flush=True)
    assert c['status'] in ('OPTIMAL','FEASIBLE')
    trials=[]
    for offset in (0,1):
        rows=[row[offset:] for row in corpus.values()]
        for scope in ('pairs','triples','trace'):
            r=solve(rows,scope,50)
            print(offset,scope,r['status'],r['ran_search'],flush=True)
            trials.append(dict(offset=offset,horizon=None,**r))
        if r['status']=='INFEASIBLE':
            for horizon in (25,40,55,75):
                check=solve([row[:horizon] for row in rows],'trace',12)
                print(offset,horizon,check['status'],flush=True)
                trials.append(dict(offset=offset,horizon=horizon,**check))
    result=dict(corpus_sha256=sha256(blob).hexdigest(),
                previous_sha256=sha256(orig).hexdigest(),
                driver_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                workers=16,plant=c,trials=trials)
    (HERE/'cap_free.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
