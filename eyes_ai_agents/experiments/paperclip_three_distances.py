"""Common circular label order with a width-three displacement band per passage."""
from collections import Counter
import hashlib,json,random
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).parent
CORPUS=HERE.parent/'data/corpus.json'
WINDOWS={'H1':('E2',39,'E2',74,32),'H3':('E4',68,'W4',71,34),'H5':('W1',29,'E2',34,28),'W1S':('W1',33,'W1',63,33),'H6':('W1',60,'E2',70,27)}
def get(data,policy,windows=WINDOWS):
    out={}
    for k,(a,s,b,t,l) in windows.items():
        pairs=Counter(zip(data[a][s:s+l],data[b][t:t+l]))
        assert len({x for x,y in pairs})==len({y for x,y in pairs})==len(pairs)
        out[k]=[p for p,n in pairs.items() if policy=='full' or n>=2]
    return out

def solve(edges,cap):
    m=cp_model.CpModel()
    freq=Counter(x for es in edges.values() for p in es for x in p)
    pos={x:m.new_int_var(0,82,f'p{x}') for x in freq}
    m.add_all_different(list(pos.values()))
    m.add(pos[freq.most_common(1)[0][0]]==0)
    ds={}
    for i,(k,es) in enumerate(edges.items()):
        d=m.new_int_var(0,82 if i else 41,k)
        ds[k]=d
        for a,b in es:
            w=m.new_int_var(-1,1,'w')
            expr=pos[b]-pos[a]-d+83*w
            m.add_linear_constraint(expr,-1,1)
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=cap
    solver.parameters.num_search_workers=8
    st=solver.solve(m)
    result=dict(status=solver.status_name(st),seconds=solver.wall_time,branches=solver.num_branches)
    if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        partial={x:solver.value(v) for x,v in pos.items()}
        free=iter(sorted(set(range(83))-set(partial.values())))
        ranks=[partial[x] if x in partial else next(free) for x in range(83)]
        centers={k:solver.value(d)%83 for k,d in ds.items()}
        assert sorted(ranks)==list(range(83))
        for k,es in edges.items():
            assert all((ranks[b]-ranks[a]-centers[k])%83 in (82,0,1) for a,b in es)
        result.update(ranks=ranks,centers=centers)
    return result
def main():
    data=json.loads(CORPUS.read_bytes())['full']
    output={}
    pr=random.Random(2064)
    for policy in ('repeat','full'):
        edges=get(data,policy)
        print(policy,{k:len(es) for k,es in edges.items()},flush=True)
        for tag,names in [('primary',list(WINDOWS)[:3]),('five',list(WINDOWS))]:
            out=solve({k:edges[k] for k in names},20)
            output[tag+'_'+policy]=out
            print(tag,policy,out['status'],out['seconds'],out.get('centers'),flush=True)
    from itertools import combinations
    full=get(data,'full')
    for names in combinations(WINDOWS,2):
        output['pair_'+'+'.join(names)]=solve({k:full[k] for k in names},15)
    short={'early':('W1',32,'E2',37,25),'late':('W1',62,'E2',72,25),
           'Wrepeat':('W1',32,'W1',62,25),'Erepeat':('E2',37,'E2',72,25)}
    for policy in ('repeat','full'):
        e=get(data,policy,short)
        for tag,names in [('two',['early','late']),('four',list(short))]:
            r=solve({k:e[k] for k in names},25)
            output['short_'+tag+'_'+policy]=r
            print('short',tag,policy,r['status'],flush=True)
    # Positive control at the same sample sizes and a random hidden circle.
    ranks=pr.sample(range(83),83)
    by_rank=sorted(range(83),key=ranks.__getitem__)
    plant={}
    for k,es in full.items():
        d=pr.randrange(83)
        pert=list(range(83))
        for j in range(0,82,2):
            if pr.randrange(2):pert[j],pert[j+1]=pert[j+1],pert[j]
        plant[k]=[(x,by_rank[(pert[ranks[x]]+d)%83]) for x in pr.sample(range(83),len(es))]
    # A planted common order is itself a certificate even if blind recovery caps.
    output['plant']=solve(plant,30)
    print('plant',output['plant']['status'],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=output,windows=WINDOWS,short_windows=short,counts={p:{k:len(es) for k,es in get(data,p).items()} for p in ("repeat","full")},hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (CORPUS,Path(__file__))}),indent=1))
if __name__=='__main__':main()


