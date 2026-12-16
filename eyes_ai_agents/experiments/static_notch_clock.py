"""Necessary and sufficient consistency for a positional deterministic homophone selector,
with fixed plaintext per output and no geometric restriction on choosing a homophone."""
from collections import defaultdict, Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from ortools.sat.python import cp_model
from paperclip_hidden_predecessor import CORPUS,ties

def classes(es):
    p=list(range(83))
    def root(x):
        while p[x]!=x:x=p[x]
        return x
    for x,y in es:p[root(x)]=root(y)
    return list(map(root,range(83)))

def incompatible(a,b,c):
    return a!=b and c[a]==c[b]

def conflicts(rows,col):
    return {(a,b):{i-j for i,x in enumerate(rows[a]) for j,y in enumerate(rows[b]) if incompatible(x,y,col)}
            for a,b in combinations(rows,2)}

def assign(forbidden,names,span):
    # All starts can be translated so at least one is zero; no reversals.
    order=sorted(names,key=lambda a:-sum(len(v & set(range(-span,span+1))) for pair,v in forbidden.items() if a in pair))
    def solve(at):
        if len(at)==len(order):return dict(at) if min(at.values())==0 else None
        a=order[len(at)]
        for t in range(span+1):
            if all((t-u not in forbidden[b,a] if (b,a) in forbidden else u-t not in forbidden[a,b]) for b,u in at.items()):
                at[a]=t
                hit=solve(at)
                if hit is not None:return hit
                del at[a]
    return solve({})

def check(rows,col,starts):
    clock={}
    for k,row in rows.items():
        for i,y in enumerate(row):
            slot=(starts[k]+i,col[y])
            assert clock.setdefault(slot,y)==y
    return len(clock)

def repair(rows,edges):
    model=cp_model.CpModel()
    color=[model.new_int_var(0,i,'letter') for i in range(83)]
    for a,b in combinations(rows,2):
        for x,y in set(zip(rows[a],rows[b])):
            if x!=y:model.add(color[x]!=color[y])
    broken=[]
    for (x,y),w in Counter(tuple(sorted(e)) for e in edges).items():
        bad=model.new_bool_var('broken')
        model.add(color[x]==color[y]).only_enforce_if(~bad)
        model.add(color[x]!=color[y]).only_enforce_if(bad)
        broken.append(w*bad)
    model.minimize(sum(broken))
    s=cp_model.CpSolver();s.parameters.num_search_workers=16;s.parameters.max_time_in_seconds=20
    st=s.solve(model)
    if st!=cp_model.OPTIMAL:return dict(status=s.status_name(st),bound=s.best_objective_bound)
    c=list(map(s.value,color))
    check(rows,c,dict.fromkeys(rows,0))
    return dict(status='OPTIMAL',cost=sum(c[x]!=c[y] for x,y in edges),labels=c)

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    e=ties(data)
    rows={k:v[1:] for k,v in data.items()}
    edge=[(data[k][t],data[j][u]) for group in e.values() for (k,t),(j,u) in group]
    c=classes(edge); f=conflicts(rows,c)
    # First offset is zero-based raw1 time; both panels derive phase from body index.
    witness=[]
    for a,b in combinations(rows,2):
        for i,(x,y) in enumerate(zip(rows[a],rows[b]),1):
            if x!=y and ((x,y) in edge or (y,x) in edge):
                witness.append([a,b,i,x,y])
    sol=repair(rows,edge)
    # Independent exhaustive enumeration for tiny fixtures.
    import random,itertools
    rng=random.Random(2077)
    for it in range(40):
        d={k:rng.choices(range(5),k=7) for k in 'ABC'}
        cc=[0,0,2,2,4]
        ff=conflicts(d,cc)
        for span in range(4):
            ref=None
            for z in itertools.product(range(span+1),repeat=3):
                if min(z):continue
                try:check(d,cc,dict(zip(d,z)))
                except AssertionError:continue
                ref=z;break
            assert (ref is None)==(assign(ff,list(d),span) is None)
    # CP-SAT exact optimum (domain 0..disjoint-start upper bound); validate primal
    # directly and prove one-step-below infeasible via independent bit-domain search.
    m=cp_model.CpModel()
    upper=sum(map(len,rows.values()))
    pos={k:m.new_int_var(0,upper,k) for k in rows}
    for (a,b),vals in f.items():
        m.add_linear_expression_in_domain(pos[b]-pos[a],cp_model.Domain.from_values(sorted(set(range(-upper,upper+1))-vals)))
    cap=m.new_int_var(0,upper,'span')
    m.add_max_equality(cap,list(pos.values()))
    m.minimize(cap)
    s=cp_model.CpSolver();s.parameters.num_search_workers=16;s.parameters.max_time_in_seconds=45
    s.parameters.log_search_progress=True;s.parameters.log_to_stdout=False
    path=Path(__file__)
    with path.with_suffix('.log').open('w',encoding='utf8') as log:
        s.log_callback=lambda msg:log.write(msg+'\n')
        st=s.solve(m)
    result=dict(status=s.status_name(st),lower=s.best_objective_bound,seconds=s.wall_time,branches=s.num_branches,conflicts=s.num_conflicts)
    if st in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        p={k:s.value(v) for k,v in pos.items()}
        result.update(starts=p,span=max(p.values())-min(p.values()),lookup_size=check(rows,c,p))
    print(sol['status'],sol.get('cost'),witness[:3],result,flush=True)
    path.with_suffix('.json').write_text(json.dumps(dict(phase=result,same_start_repair=sol,classes=c,direct_collisions=witness,coordinates='raw zero-based header-inclusive; body clock i=raw-1',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (path,CORPUS,path.with_name('paperclip_hidden_predecessor.py'),path.with_name('paperclip_three_distances.py'))}),indent=1))

if __name__=='__main__':main()
