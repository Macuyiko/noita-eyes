import json, random, hashlib
from pathlib import Path
C=Path("data/corpus.json")
D=json.loads(C.read_bytes())["full"]
S=[0,1,16,67,82]
cases=[("E1","W1",50),("E4","E5",43)]
def ok(a,b):
    same=[x==y for x,y in zip(a,b)]
    if not any(same):return True
    # Delta=0 can lock once, never unlock.
    if same==sorted(same):return True
    # Delta=1 or -1. Through final match, errors nonzero. Reflect to +1.
    end=len(same)-same[::-1].index(True)
    for i in range(1,end-1):
        if same[i-1]==same[i+1]!=same[i] and a[i-1]!=a[i+1]:return False
    for i in range(end-4):
        if len(set(same[i:i+5]))==1 and a[i]==a[i+3]:return False
    return True
def fit(tasks,secs,flex=False,quiet=True,phases=None):
    from ortools.sat.python import cp_model as cp
    m=cp.CpModel()
    def var(hi=82):return m.new_int_var(0,hi,"")
    def bit():return m.new_bool_var("")
    ranks=[var() for _ in range(83)]
    m.add_all_different(ranks)
    seen=[]
    def rel(x,o):
        v=var();m.add(v==ranks[x]-o+83*bit());return v
    def read(prev,x,o):
        p=rel(prev,o);v=rel(x,o);skip=bit()
        m.add(p<v).only_enforce_if(skip);m.add(p>v).only_enforce_if(~skip)
        h=var(81);m.add(h==v-skip)
        s=m.new_int_var_from_domain(cp.Domain.from_values(S),"")
        if flex:
            for a,b in seen:
                t=bit();m.add(h!=a).only_enforce_if(~t);m.add(s==b).only_enforce_if(t)
        else:
            flags=[]
            for z in S[1:]:
                t=bit();flags.append(t)
                m.add(h==z-1).only_enforce_if(t);m.add(h!=z-1).only_enforce_if(~t)
            m.add(s==sum(z*t for z,t in zip(S[1:],flags)))
        if quiet and (i<opts[0][0]-quiet+1 or i>max(e[-1] for e in opts)+4):m.add(s==0)
        seen.append((h,s))
        nxt=var();m.add(nxt==o+s-83*bit())
        return h,nxt
    for (x,y,n),opts in tasks:
        a,b=D[x],D[y]
        l=r=0
        choices=[bit() for _ in opts];m.add_exactly_one(choices)
        for i in range(1,n):
            u,l=read(a[i-1],a[i],l)
            if i>=opts[0][0] or i==1:
                v,r=read(b[i-1],b[i],r)
                yes=[q for e,q in zip(opts,choices) if i in e]
                if not yes:m.add(u==v)
                elif len(yes)==len(opts):m.add(u!=v)
                else:
                    t=bit();m.add(t==sum(yes));m.add(u!=v).only_enforce_if(t);m.add(u==v).only_enforce_if(~t)
            else:r=l
            if phases is not None:m.add(r-l+83*bit()==phases.get((x,i),0))
    solver=cp.CpSolver();solver.parameters.cp_model_probing_level=0;solver.parameters.symmetry_level=0;solver.parameters.num_search_workers=12;solver.parameters.max_time_in_seconds=secs
    st=solver.solve(m)
    res=dict(status=solver.status_name(st),branches=solver.num_branches,elapsed=solver.wall_time)
    if st in [cp.FEASIBLE,cp.OPTIMAL]:
        table=[0]*82
        for h,s in seen:table[solver.value(h)]=solver.value(s)
        res.update(circle=sorted(range(83),key=lambda j:solver.value(ranks[j])),table=table)
    return res

def emit(circle,table,header,inputs,o=0):
    out=[header]
    for h in inputs:
        active=circle[o:]+circle[:o]
        active.remove(out[-1])
        out.append(active[h])
        o=(o+table[h])%83
    return out

def replay(key,a):
    c,t=key["circle"],key["table"]
    assert sorted(c)==list(range(83)) and len(t)==82 and set(t)<=set(S)
    o=0;hs=[]
    for prev,x in zip(a,a[1:]):
        v=(c.index(x)-o)%83
        h=v-int((c.index(prev)-o)%83<v)
        hs.append(h);o=(o+t[h])%83
    assert emit(c,t,a[0],hs)==a
    return hs

def controls():
    rng=random.Random(2141)
    for i in range(2000):
        c=rng.sample(range(83),83)
        t=rng.choices(S,k=82)
        pool=list(range(82))
        if i%2:
            pool=[0,15,66,81]
            for h in pool:t[h]=h+1
        word=rng.choices(pool,k=24)
        o=rng.randrange(83)
        a,b=[emit(c,t,rng.choice(c),word,u)[1:] for u in (o,(o+rng.choice([0,1,82,rng.randrange(83)]))%83)]
        assert ok(a,b)

def sha(b):return hashlib.sha256(b).hexdigest()
if __name__=="__main__":
    controls()
    p=Path(__file__)
    raw=p.with_suffix(".keys.json").read_bytes()
    report=dict(corpus=sha(C.read_bytes()),script=sha(p.read_bytes()),keys=sha(raw),
                coordinates="zero based raw incl header, half open. Input edit named by output cell.",
                equal_word_controls=2000,witnesses=[])
    for (x,y,n),cuts in zip(cases,[[(32,47)],[(27,30),(34,39),(40,43)]]):
        a,b=D[x],D[y]
        # With common origin, equal inputs and a literal match at 1
        # would keep the two states identical through the first mismatch.
        assert a[1]==b[1] and a[1:cuts[0][0]]!=b[1:cuts[0][0]]
        for i,j in cuts:assert not ok(a[i:j],b[i:j])
        report[x]=dict(first_edit_by=next(i for i in range(1,n) if a[i]!=b[i]),additional_disjoint_cuts=cuts)
    for j,key in enumerate(json.loads(raw)):
        edits={}
        for x,y,n in ([cases[j]] if j<2 else cases):
            a,b=[replay(key,D[k][:n]) for k in (x,y)]
            edits[x]=[i for i,(l,r) in enumerate(zip(a,b),1) if l!=r]
        assert sum(map(len,edits.values()))==[2,4,7][j]
        report["witnesses"].append(edits)
    print(report)
    p.with_suffix(".json").write_text(json.dumps(report,indent=2))
