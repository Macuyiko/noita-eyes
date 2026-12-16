"""Read-head agreement relaxation with involutive panel setup and one optional class fork."""
import hashlib,itertools,json,random
from pathlib import Path
from ortools.sat.python import cp_model
ROOT=Path(__file__).resolve().parents[1]
def fit(a,b,n,cap,allowed,limit=8,ceiling=None,blocked=(),probe=(),minimize_probe=None):
    m=cp_model.CpModel()
    p=[m.new_int_var(0,n-1,'p') for _ in range(n)]
    m.add_inverse(p,p)
    moved=[]
    for i,x in enumerate(p):
        z=m.new_bool_var('moved');m.add(x!=i).only_enforce_if(z);m.add(x==i).only_enforce_if(z.Not());moved.append(z)
    m.add(sum(moved)<=2*cap)
    # Index of divergence, or len(a) for none. Updates affect the following cell.
    fork=m.new_int_var_from_domain(cp_model.Domain.from_values(allowed),'fork')
    u=m.new_int_var(0,n-1,'u');v=m.new_int_var(0,n-1,'v');m.add(u<v)
    misses=[]
    for t,(x,y) in enumerate(zip(a,b)):
        after=m.new_bool_var('after');m.add(fork<t).only_enforce_if(after);m.add(fork>=t).only_enforce_if(after.Not())
        wanted=m.new_int_var(0,n-1,'target')
        hit_u=m.new_bool_var('u');m.add(u==y).only_enforce_if(hit_u);m.add(u!=y).only_enforce_if(hit_u.Not())
        hit_v=m.new_bool_var('v');m.add(v==y).only_enforce_if(hit_v);m.add(v!=y).only_enforce_if(hit_v.Not())
        m.add(wanted==y).only_enforce_if(after.Not())
        m.add(wanted==y).only_enforce_if([hit_u.Not(),hit_v.Not()])
        m.add(wanted==v).only_enforce_if([after,hit_u]);m.add(wanted==u).only_enforce_if([after,hit_v])
        miss=m.new_bool_var('miss');m.add(p[x]!=wanted).only_enforce_if(miss);m.add(p[x]==wanted).only_enforce_if(miss.Not())
        m.add(fork!=t).only_enforce_if(miss.Not());misses.append(miss)
    for pattern in blocked:
        # All searched patterns attain the proven minimum count.
        m.add(sum(misses[t] for t in pattern)<=len(pattern)-1)
    if ceiling is not None and minimize_probe is not None:
        expr=sum(moved[x] for x in probe)
        if minimize_probe:m.minimize(expr)
        else:m.maximize(expr)
    if ceiling is None:m.minimize(sum(misses))
    else:m.add(sum(misses)<=ceiling)
    s=cp_model.CpSolver();s.parameters.max_time_in_seconds=limit;s.parameters.num_search_workers=16 if n>7 else 1
    st=s.solve(m);res={'status':s.status_name(st),'lower':s.best_objective_bound,'branches':s.num_branches,'conflicts':s.num_conflicts}
    if st in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
        perm=[s.value(x) for x in p];u,v=s.value(u),s.value(v);t=s.value(fork)
        score=errors(a,b,perm,t,u,v)
        assert t==len(a) or t in score
        assert len(score)==sum(s.value(x) for x in misses)
        res.update(errors=score,fork=t,swap=[u,v],setup=[[i,x] for i,x in enumerate(perm) if x>i])
    return res
def errors(a,b,p,t,u,v):
    ans=[]
    for i,(x,y) in enumerate(zip(a,b)):
        pre=p[x]
        post=v if pre==u else u if pre==v else pre
        if (pre if i<=t else post)!=y:ans.append(i)
    return ans
def tiny():
    rng=random.Random(1483)
    for trial in range(12):
        n=5;k=trial%3;a=rng.choices(range(n),k=7);b=rng.choices(range(n),k=7);opt=len(a)
        for p in itertools.permutations(range(n)):
            if any(p[p[i]]!=i for i in range(n)) or sum(i!=v for i,v in enumerate(p))>2*k:continue
            for u,v in itertools.combinations(range(n),2):
                for t in range(len(a)+1):
                    es=errors(a,b,p,t,u,v)
                    if t==len(a) or t in es:opt=min(opt,len(es))
        got=fit(a,b,n,k,list(range(8)))
        assert got['status']=='OPTIMAL' and len(got['errors'])==opt
if __name__=='__main__':
    tiny()
    raw=(ROOT/'data/corpus.json').read_bytes();r=json.loads(raw)['full']
    out={'corpusSHA256':hashlib.sha256(raw).hexdigest(),'codeSHA256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'tiny':12,'rawStarts':1,'panels':{}}
    for l,h,end,caps in [('E1','W1',50,[0,1,2,4,41]),('E4','E5',43,[0])]:
        a=r[l][1:end];b=r[h][1:end];out['panels'][l]={}
        for k in caps:
            res=fit(a,b,83,k,list(range(len(a)+1)),15)
            out['panels'][l][k]=res
            print(l,k,res['status'],len(res.get('errors',[])),res['lower'],flush=True)
            (ROOT/'experiments/stutter_one_fork.json').write_text(json.dumps(out))
