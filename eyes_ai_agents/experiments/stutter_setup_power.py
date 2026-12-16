"""Two matched-class stutters under a common panel setup permutation and its square."""
import hashlib,itertools,json,random
from pathlib import Path
from ortools.sat.python import cp_model
from scipy.optimize import linear_sum_assignment
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def distances(p):
    seen=set();cycles=[]
    for i in range(len(p)):
        if i not in seen:
            seq=[];j=i
            while j not in seen:
                seen.add(j);seq.append(j);j=p[j]
            if len(seq)>1:cycles.append(seq)
    return sum(len(x)-1 for x in cycles),cycles
def mistakes(p,observations):
    return [t for e,t,a,b in observations if (p[a] if e==1 else p[p[a]])!=b]
def independent(n,fix,obs):
    cost=np.zeros((n,n),dtype=int)
    for _,_,x,y in obs:cost[x,y]+=1
    free=sorted(set(range(n))-fix)
    u,v=linear_sum_assignment(-cost[np.ix_(free,free)])
    return len(obs)-int(sum(cost[i,i] for i in fix)+cost[np.array(free)[u],np.array(free)[v]].sum())
def solve(n,fix,obs,k,cap=8):
    # Only endpoints of non-diagonal unfixed arrows can gain score.
    # Other mentioned vertices stay explicit to preserve penalties for moving them.
    named=sorted({x for _,_,a,b in obs for x in (a,b) if x not in fix})
    spare=sorted(set(range(n))-fix-set(named))[:2*k]
    labels=named+spare
    ix={v:i for i,v in enumerate(labels)};L=len(labels)
    m=cp_model.CpModel()
    p=[m.new_int_var(0,L-1,f'p{i}') for i in range(L)]
    m.add_all_different(p)
    # A cycle can claim at most one fixed representative: its smallest index.
    leaders=[m.new_int_var(0,i,f'l{i}') for i in range(L)]
    credit=[]
    for i in range(L):
        m.add_element(p[i],leaders,leaders[i])
        b=m.new_bool_var(f'credit{i}');m.add(leaders[i]==i).only_enforce_if(b)
        credit.append(b)
    m.add(sum(credit)>=L-k)
    square={};gains=[];mandatory=0
    for e,t,a,b in obs:
        if a in fix or b in fix:
            mandatory+=a!=b;continue
        i,j=ix[a],ix[b]
        if e==2 and i not in square:
            square[i]=m.new_int_var(0,L-1,f'q{i}');m.add_element(p[i],p,square[i])
        value=p[i] if e==1 else square[i]
        miss=m.new_bool_var('miss');m.add(value!=j).only_enforce_if(miss);m.add(value==j).only_enforce_if(miss.Not());gains.append(miss)
    m.minimize(sum(gains)+mandatory)
    s=cp_model.CpSolver();s.parameters.max_time_in_seconds=cap;s.parameters.num_search_workers=16 if n>8 else 1
    status=s.solve(m);res={'status':s.status_name(status),'lower':s.best_objective_bound,'branches':s.num_branches,'conflicts':s.num_conflicts,'seconds':s.wall_time}
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        perm=list(range(n))
        for i,v in enumerate(labels):perm[v]=labels[s.value(p[i])]
        d,cycles=distances(perm);assert d<=k and sorted(perm)==list(range(n))
        errors=mistakes(perm,obs);assert len(errors)==round(s.objective_value)
        res.update(upper=len(errors),cycles=cycles,errors=errors)
    return res
if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes();r=json.loads(raw)['full']
    fix=set(r['E1'][1:25]+r['E4'][1:21])
    assert r['E1'][1:25]==r['W1'][1:25]==r['E2'][1:25]
    assert r['E4'][1:21]==r['W4'][1:21]==r['E5'][1:21]
    obs=[(e,(a,i),r[a][i],r[b][i]) for e,a,b,s,t in [(1,'E1','W1',25,50),(2,'E4','E5',21,43)] for i in range(s,t)]
    rng=random.Random(1482)
    for trial in range(10):
        sample=[(rng.choice([1,2]),i,rng.randrange(5),rng.randrange(5)) for i in range(10)]
        f={trial%5};k=trial%4
        exact=min(len(mistakes(p,sample)) for p in itertools.permutations(range(5)) if all(p[x]==x for x in f) and distances(p)[0]<=k)
        assert solve(5,f,sample,k)['upper']==exact
    out={'corpusSHA256':hashlib.sha256(raw).hexdigest(),'codeSHA256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'fixed':sorted(fix),'independent':[independent(83,fix,[o for o in obs if o[0]==e]) for e in [1,2]],'separateOpeningMaps':[independent(83,set(r['E1'][1:25] if e==1 else r['E4'][1:21]),[o for o in obs if o[0]==e]) for e in [1,2]],'runs':{}}
    for k in range(13):
        res=solve(83,fix,obs,k);out['runs'][k]=res
        print(k,res['status'],res.get('upper'),res['lower'],flush=True)
        (ROOT/'experiments/stutter_setup_power.json').write_text(json.dumps(out))
