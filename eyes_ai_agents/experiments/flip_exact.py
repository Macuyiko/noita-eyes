from flip_physical import *
from ortools.sat.python import cp_model as cp
def replay(rows,e,events,key):
    heads={}
    for k,row in rows.items():
        deck=key['deck'][:]
        assert sorted(deck)==list(range(83))
        for t,c in enumerate(row):
            h=deck.index(c)
            heads[k,t]=h
            assert (h==0)==((k,t) in events)
            deck=deck[1:]+deck[:1] if h else [deck[(key['axis']-j)%83] for j in range(83)]
    assert all(heads[a]==heads[b] for a,b in e.values())
    return len(set(heads.values()))
def solve(rows,e,events):
    m=cp.CpModel()
    ranks=[m.new_int_var(0,82,'') for _ in range(83)]
    m.add_all_different(ranks)
    axis=m.new_int_var(0,82,'')
    heads={}
    bans=[set() for _ in ranks]
    for k,row in rows.items():
        s=1;b=0
        for t,c in enumerate(row):
            h=s*ranks[c]+b+(axis if s<0 else 0)
            heads[k,t]=h
            if (k,t) in events:
                m.add(h==83*m.new_int_var(-3,3,''))
                s=-s;b=-b
            else:
                if s>0:bans[c].add((-b)%83)
                else:
                    for q in range(-3,4):m.add(h!=83*q)
                b-=1
    for c,vs in enumerate(bans):
        for v in vs:m.add(ranks[c]!=v)
    for a,b in e.values():
        m.add(heads[a]-heads[b]==83*m.new_int_var(-7,7,''))
    solver=cp.CpSolver()
    solver.parameters.num_search_workers=6
    solver.parameters.max_time_in_seconds=3
    status=solver.solve(m)
    if status==cp.INFEASIBLE:return False
    if status==cp.UNKNOWN:return None
    assert status in (cp.FEASIBLE,cp.OPTIMAL)
    key=dict(deck=sorted(range(83),key=lambda c:solver.value(ranks[c])),axis=solver.value(axis))
    key['used']=replay(rows,e,events,key)
    return key
if __name__=='__main__':
    d=physical(data,w,run(w,2,data)['kept'])
    for events in d['survivors']:
        key=solve(data,w,events)
        if key is not False:print(events,key,flush=True)
        if key:break
