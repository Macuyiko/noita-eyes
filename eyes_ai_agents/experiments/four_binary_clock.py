from four_binary_edits import *
from flip_cuts import setup
from ortools.sat.python import cp_model as cp
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__)
def layout(rows,edits,bits):
    edges=setup(rows)[0]
    f={(k,a+t) for j,(k,a) in enumerate(anchors) for t in edits if bits[t][j]}
    if any((u in f)!=(v in f) for u,v in edges.values()):return
    nodes={(k,a+t) for k,a in anchors for t in range(-18,16)}|{('E2',71)}
    ids={x:i for i,x in enumerate(sorted(nodes))}
    ties=[((k,a+t),(l,b+t)) for k,a in anchors for l,b in anchors for t in range(-18,16) if t not in edits]
    for u,v in ties+list(edges.values()):
        if u not in ids or v not in ids:continue
        x,y=ids[u],ids[v]
        ids={k:x if z==y else z for k,z in ids.items()}
    return f,ids
def test(case):
    edits,bits,guard=case
    f,ids=layout(data,edits,bits)
    assert len(f)==2
    m=cp.CpModel()
    def table():
        z=[m.new_int_var(0,82,'') for _ in range(83)]
        m.add_all_different(z)
        return z
    p=table();decks={k:table() for k,u in sorted(f)}
    enabled=[m.new_bool_var('') for _ in range(83)]
    m.add(enabled[0]==1)
    if guard:
        for i in range(1,83):m.add(enabled[i]+enabled[i-1]<=1)
        for i in range(83):m.add(p[i]!=0).only_enforce_if(enabled[i])
        m.add(sum(enabled)<=37)
    heads={i:m.new_int_var(0,82,'') for i in set(ids.values())}
    def addmod(x,b):
        z=m.new_int_var(0,82,'')
        m.add(x+b==z+83*m.new_bool_var(''))
        return z
    for (k,t),g in ids.items():
        h=heads[g]
        u=dict(f)[k]
        m.add(h==0 if t==u else h!=0)
        if guard:m.add_element(h,enabled,1)
        if t<=u:root=addmod(h,t%83)
        else:
            slot=addmod(h,(t-u-1)%83)
            y=m.new_int_var(0,82,'')
            m.add_element(slot,p,y)
            root=addmod(y,u%83)
        m.add(decks[k][data[k][t]]==root)
    solver=cp.CpSolver()
    solver.parameters.num_search_workers=4
    solver.parameters.max_time_in_seconds=12
    st=solver.solve(m)
    result=dict(events=sorted(f),edits=edits,guard=guard,status=solver.status_name(st),branches=solver.num_branches)
    if st in [cp.FEASIBLE,cp.OPTIMAL]:
        perm=[solver.value(v) for v in p]
        roots={k:sorted(range(83),key=lambda c:solver.value(r[c])) for k,r in decks.items()}
        used=set();paths={}
        for k,r in roots.items():
            first,last=(32,96) if k=='W1' else (37,106)
            z=r[first:]+r[:first]
            for t in range(first,last):
                h=z.index(data[k][t]);used.add(h)
                assert paths.setdefault(ids[k,t],h)==h
                assert (h==0)==((k,t) in f)
                z=z[1:]+z[:1] if h else [z[i] for i in perm]
        if guard:assert len(used)<=37 and all((perm.index(h) if not h else h-1) not in used for h in used)
        result.update(used=sorted(used),roots=roots,perm=perm)
    print({k:v for k,v in result.items() if k not in ('used','perm','roots')},flush=True)
    return result
if __name__=='__main__':
    cases=[(e,b,g) for e,b in enumerate_cases(data) if sum(map(sum,b.values()))==2 and layout(data,e,b) for g in [True,False]]
    with ProcessPoolExecutor(4) as pool:r=list(pool.map(test,cases))
    P.with_suffix('.json').write_text(json.dumps(r))
