"""Two fixed rings, unit clock, panel-specific phase per ring; exact physical replay."""
import hashlib
import itertools
import json
import random
from pathlib import Path
from ortools.sat.python import cp_model
from repeat_supported_squares import closure,edge,rows,wins,src,prior

here=Path(__file__).parent
def policy():
    fixed=set()
    for i,(p,t,q,s,n) in enumerate(wins):
        w=rows[p][t:t+n];fixed.update(edge(i,k) for k,v in enumerate(w) if w.count(v)>1 or (i,k)==(1,28))
    return sorted(fixed)

def build(ds,links,length,seconds,mode='free'):
    sizes=[length,83-length];m=cp_model.CpModel()
    cards=sorted({ds[p][t] for pair in links for p,t in pair})
    sets=closure([(ds[p][t],ds[q][s]) for (p,t),(q,s) in links])
    is_second={v:m.new_bool_var("") for v in set(map(sets,cards))}
    pos={c:m.new_int_var(0,82,"") for c in cards};m.add_all_different(list(pos.values()))
    shifts={p:[m.new_int_var(0,n-1,"") for n in sizes] for p in ds}
    for ref in (("E2","E5") if mode=="free" else ("E2",)):
        for var in shifts[ref]:m.add(var==0)
    if mode!="free":
        offset=[m.new_int_var(0,n-1,"") for n in sizes]
        for p in ds:
            flag=m.new_bool_var("")
            if mode=="side":m.add(flag==int(p.startswith("W")))
            if p=="E2":m.add(flag==0)
            for i in range(2):
                m.add(shifts[p][i]==0).only_enforce_if(flag.Not())
                m.add(shifts[p][i]==offset[i]).only_enforce_if(flag)
    for c in cards:
        second=is_second[sets(c)]
        m.add(pos[c]>=length).only_enforce_if(second);m.add(pos[c]<length).only_enforce_if(second.Not())
    for (p,t),(q,s) in links:
        c,u=ds[p][t],ds[q][s]
        for j,n in enumerate(sizes):
            v=m.new_int_var(-130,130,"")
            m.add(pos[u]-pos[c]==s-t+shifts[q][j]-shifts[p][j]+n*v).only_enforce_if(is_second[sets(c)] if j else is_second[sets(c)].Not())
    # Choose the origin of whichever ring holds the first active card.
    c=cards[0];m.add(pos[c]==0).only_enforce_if(is_second[sets(c)].Not());m.add(pos[c]==length).only_enforce_if(is_second[sets(c)])
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=8;solver.parameters.max_time_in_seconds=seconds
    status=solver.solve(m);record=dict(mode=mode,sizes=sizes,status=solver.status_name(status),branches=solver.num_branches)
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return record
    chart={c:solver.value(x) for c,x in pos.items()};remaining=iter(sorted(set(range(83))-set(chart.values())))
    chart.update((c,next(remaining)) for c in range(83) if c not in chart)
    ring=sorted(chart,key=chart.get);phases={p:[solver.value(x) for x in sh] for p,sh in shifts.items()}
    heads=set();decoded={}
    for p,row in ds.items():
        moving=[]
        for i,chunk in enumerate([ring[:length],ring[length:]]):
            z=phases[p][i];moving.append(chunk[z:]+chunk[:z])
        word=[]
        for c in row[1:]:
            h=(moving[0]+moving[1]).index(c);heads.add(h);word.append(h)
            moving=[chunk[1:]+chunk[:1] for chunk in moving]
        decoded[p]=word
    assert all(decoded[p][t-1]==decoded[q][s-1] for (p,t),(q,s) in links)
    record.update(ring=ring,phases=phases,heads=sorted(heads),key_hash=hashlib.sha256(repr((ring,phases,length)).encode()).hexdigest())
    return record

if __name__=="__main__":
    links=policy();res=[]
    for n in (41,40,37,31,29,23,17,13,7):
        r=build(rows,links,n,12);res.append(r);print(n,r["status"],flush=True)
        if "ring" in r:break
    for mode in ("side","binary"):
        for n in (41,40,37,31,29,23,17,13,7):
            r=build(rows,links,n,10,mode);res.append(r);print(mode,n,r["status"],flush=True)
            if "ring" in r:break
    path=Path(__file__)
    path.with_suffix(".json").write_text(json.dumps(dict(records=res,scope="Raw body, same material deck, free initial phase per panel and ring. Weak anchors plus E4[96]=W4[99], no guard or alphabet cap.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,prior,path,here/"repeat_supported_squares.py")})))
