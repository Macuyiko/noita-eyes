"""Joint lower bound, N2142. Run with ortools."""
from clip_stutter import *
from ortools.sat.python import cp_model as cp

def core(a,b,k,limit=15):
    # Local index 0 is raw 29, initial hidden. Translation fixes first origin.
    m=cp.CpModel()
    def var(hi=82):return m.new_int_var(0,hi,"")
    def bit():return m.new_bool_var("")
    def rel(x,o):
        v=var();m.add(v==rank[x]-o+83*bit());return v
    rank={x:var() for x in sorted(set(a+b))}
    m.add_all_different(list(rank.values()))
    seen=[]
    def read(o,prev,x):
        p,v=rel(prev,o),rel(x,o)
        skip=bit()
        m.add(p<v).only_enforce_if(skip)
        m.add(p>v).only_enforce_if(~skip)
        h=var(81);m.add(h==v-skip)
        s=m.new_int_var_from_domain(cp.Domain.from_values(S),"")
        for hh,ss in seen:
            t=bit();m.add(h!=hh).only_enforce_if(t);m.add(s==ss).only_enforce_if(~t)
        seen.append((h,s))
        nxt=var();m.add(nxt==o+s-83*bit())
        return h,nxt
    l,r=0,1
    early=bit()
    for i in range(1,len(a)):
        u,l=read(l,a[i-1],a[i])
        v,r=read(r,b[i-1],b[i])
        raw=i+29
        if raw in (34,35):
            t=early if raw==34 else ~early
            m.add(u!=v).only_enforce_if(t);m.add(u==v).only_enforce_if(~t)
        elif raw==k:m.add(u!=v)
        else:m.add(u==v)
        if raw<k:m.add(r==l+1-83*bit())
    sol=cp.CpSolver();p=sol.parameters;p.num_search_workers=12;p.max_time_in_seconds=limit
    p.cp_model_probing_level=0;p.symmetry_level=0
    status=sol.solve(m)
    result=dict(k=k,status=sol.status_name(status),branches=sol.num_branches,seconds=sol.wall_time)
    print(result,flush=True)
    return result

def plant(j,k):
    rng=random.Random(214200+j*100+k)
    c=rng.sample(range(83),83)
    table=rng.choices(S,k=82)
    for h in [0,15,66,81]:table[h]=h+1
    u=rng.choices([0,15,66,81,3,7,9,23],k=13)
    v=u.copy()
    for i in [j-30,k-30]:
        v[i]=rng.choice([x for x in range(82) if x!=u[i] and (i==k-30 or table[x]==table[u[i]])])
    return emit(c,table,c[1],u,0),emit(c,table,c[1],v,1)

if __name__=="__main__":
    positives=[core(*plant(j,k),k,4) for j in (34,35) for k in (40,41,42)]
    assert all(r["status"] in ("OPTIMAL","FEASIBLE") for r in positives)
    runs=[core(D["E4"][29:43],D["E5"][29:43],k) for k in (40,41,42)]
    assert all(r["status"]=="INFEASIBLE" for r in runs)
    p=Path(__file__)
    raw=p.with_name("clip_stutter.keys.json").read_bytes()
    key=json.loads(raw)[2];edits={}
    for x,y,n in cases:
        a,b=[replay(key,D[k][:n]) for k in (x,y)]
        edits[x]=[i for i,(l,r) in enumerate(zip(a,b),1) if l!=r]
    assert sum(map(len,edits.values()))==7
    report=dict(corpus=sha(C.read_bytes()),script=sha(p.read_bytes()),keys=sha(raw),
                dependency=sha(p.with_name("clip_stutter.py").read_bytes()),
                coordinates="raw 0-based incl header, half-open. E4/E5 [30,43), raw 29 hidden.",
                plants=positives,exclusions=runs,seven=edits)
    p.with_suffix(".json").write_text(json.dumps(report,indent=2))
