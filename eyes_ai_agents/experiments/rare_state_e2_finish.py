"""Choose disjoint perfect input matchings extending the required E2 edge groups."""
import itertools, json, hashlib
from pathlib import Path
import networkx as nx
from pysat.formula import IDPool
from pysat.solvers import Solver
from pysat.card import CardEnc
from rare_state_regularize import complete,audit
from rare_state_e2_refit import here,source,rows

def fill(tab,width):
    from ortools.sat.python import cp_model
    m=cp_model.CpModel()
    emit={(s,c):m.new_bool_var("") for s in range(6) for c in range(83)}
    inc=[[] for _ in tab]
    options={}
    for s,row in enumerate(tab):
        for c in range(83):
            opts=[]
            for t,other in enumerate(tab):
                if t==s or c in other or (c in row and row[c]!=t):continue
                e=m.new_bool_var("")
                opts.append(e)
                inc[t].append(e)
                options[s,c,t]=e
                m.add(e+emit[t,c]<=1)
            m.add(sum(opts)==emit[s,c])
            if c in row:m.add(emit[s,c]==1)
        m.add(sum(emit[s,c] for c in range(83))==width)
    for v in inc:m.add(sum(v)==width)
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=20
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    with (here/f"rare_state_e2_fill_{width}.log").open("w") as log:
        solver.log_callback=log.write
        status=solver.solve(m)
        log.write(solver.response_stats())
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return None
    result=[{} for _ in tab]
    for (s,c,t),v in options.items():
        if solver.value(v):result[s][c]=t
    return result

def finish(paths,width):
    tab=[{} for _ in range(6)]
    for n,p in paths.items():
        for s,c,t in zip(p,rows[n],p[1:]):
            assert tab[s].setdefault(c,t)==t
    key=complete(dict(root=paths['E2'][0],table=tab))
    if not key:
        base=fill(tab,width)
        if base is None:return None
        key=dict(k=width,root=paths['E2'][0])
    else:
        base=[{g['output'][s]:g['advance'][s] for g in key['alphabet']} for s in range(6)]
    p=paths['E2']
    graph=nx.Graph()
    for i in range(39,71):
        graph.add_edge((p[i],rows['E2'][i]),(p[i+35],rows['E2'][i+35]))
    groups=list(nx.connected_components(graph))
    pool=IDPool()
    by_cell={}
    alphabet=[]
    with Solver(name='cadical195') as sat:
        def unique(vs):
            if len(vs)>1:
                sat.append_formula(CardEnc.atmost(vs,1,vpool=pool).clauses)
        for j,group in enumerate(groups):
            for t in range(6):
                unique([pool.id((j,s,c)) for s,row in enumerate(base) for c,d in row.items() if d==t])
            for s,row in enumerate(base):
                vs=[]
                for c in row:
                    v=pool.id((j,s,c))
                    by_cell.setdefault((s,c),[]).append(v)
                    vs.append(v)
                    if (s,c) in group:sat.add_clause([v])
                sat.add_clause(vs)
                unique(vs)
        for vs in by_cell.values():unique(vs)
        if not sat.solve():return None
        model=set(sat.get_model())
        for j in range(len(groups)):
            out=[next(c for c in row if pool.id((j,s,c)) in model) for s,row in enumerate(base)]
            alphabet.append(dict(output=out,advance=[base[s].pop(c) for s,c in enumerate(out)]))
    while base[0]:
        perm=next(p for p in itertools.permutations(range(6)) if all(t in row.values() for row,t in zip(base,p)))
        out=[next(c for c,d in row.items() if d==t) for row,t in zip(base,perm)]
        alphabet.append(dict(output=out,advance=[base[s].pop(c) for s,c in enumerate(out)]))
    key['alphabet']=alphabet
    words=audit(key,list(rows.values()))
    assert words[2][39:71]==words[2][74:106]
    for s in range(6):
        assert len({g['output'][s] for g in alphabet})==len(alphabet)
        for g in alphabet:
            assert sorted(g['advance'])==list(range(6))
            assert all(g['output'][s]!=h['output'][g['advance'][s]] for h in alphabet)
    return dict(key=key,words=words)

if __name__=='__main__':
    src=here/'rare_state_e2_domains.json'
    partial=next(r for r in json.loads(src.read_bytes())['results'] if 'paths' in r)
    found={}
    for k,r in partial['capacity_tests'].items():
        if 'paths' in r:found[k]=finish(r['paths'],int(k))
    receipt=dict(found=found,coords='full raw0 shared reset; all fitted',hashes={
        p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
        (src,source,Path(__file__),here/'rare_state_regularize.py')})
    (here/'rare_state_e2_finish.json').write_text(json.dumps(receipt))
    print([(k,v['key']['k'] if v else None) for k,v in found.items()])

