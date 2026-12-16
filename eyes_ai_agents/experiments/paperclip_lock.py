"""Free passage phases and the necessary absorbing lock of an input-driven paperclip."""
import hashlib
import itertools
import json
import random
from pathlib import Path
from ortools.sat.python import cp_model
from paperclip_three_distances import CORPUS, WINDOWS

HERE=Path(__file__).parent
SHORT={'early':('W1',32,'E2',37,25),'late':('W1',62,'E2',72,25),
       'Wrepeat':('W1',32,'W1',62,25),'Erepeat':('E2',37,'E2',72,25)}

def windows(data, specs):
    return {k:list(zip(data[a][s:s+n],data[b][t:t+n],strict=True)) for k,(a,s,b,t,n) in specs.items()}

def check(pairs,ranks,centers):
    assert sorted(ranks)==list(range(83))
    starts={}
    for k,es in pairs.items():
        errors=[(ranks[y]-ranks[x]-centers[k])%83 for x,y in es]
        assert set(errors)<={0,1,82}
        first=next((i for i,v in enumerate(errors) if v==0),len(es))
        assert not any(errors[first:])
        starts[k]=first
    return starts

def fit(pairs,log):
    m=cp_model.CpModel()
    cards=sorted({x for es in pairs.values() for e in es for x in e})
    r={x:m.new_int_var(0,82,f'r{x}') for x in cards}
    m.add_all_different(list(r.values()))
    m.add(r[cards[0]]==0)
    centers={}
    for k,es in pairs.items():
        center=m.new_int_var(0,82 if centers else 41,k)
        centers[k]=center
        locked={}
        prev=None
        for x,y in es:
            if (x,y) not in locked:
                winding=m.new_int_var(-1,1,'wrap')
                err=m.new_int_var(-1,1,'offset')
                m.add(err==r[y]-r[x]-center+83*winding)
                eq=m.new_bool_var('exact')
                m.add(err==0).only_enforce_if(eq)
                m.add(err!=0).only_enforce_if(~eq)
                locked[x,y]=eq
            eq=locked[x,y]
            if prev is not None:m.add_implication(prev,eq)
            prev=eq
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=15
    solver.parameters.num_search_workers=16
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    solver.log_callback=lambda msg:log.write(msg+'\n')
    st=solver.solve(m)
    result=dict(status=solver.status_name(st),seconds=solver.wall_time,branches=solver.num_branches,conflicts=solver.num_conflicts)
    if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        missing=iter(sorted(set(range(83))-{solver.value(v) for v in r.values()}))
        ranks=[solver.value(r[x]) if x in r else next(missing) for x in range(83)]
        centers={k:solver.value(v) for k,v in centers.items()}
        result.update(ranks=ranks,centers=centers,first_exact=check(pairs,ranks,centers))
    return result

def plant():
    rng=random.Random(2068)
    ring=rng.sample(range(83),83)
    ranks=[ring.index(x) for x in range(83)]
    updates=rng.sample(range(83),5)
    shifts=[rng.choice(updates) for _ in range(82)]
    centers={}
    pairs={}
    for k,(_,_,_,_,n) in WINDOWS.items():
        origins=rng.sample(range(83),2)
        centers[k]=(origins[1]-origins[0])%83
        hidden=rng.sample(ring,2)
        pairs[k]=[]
        for _ in range(n):
            h=rng.randrange(82)
            for i in range(2):
                o=origins[i]
                visible=ring[o:]+ring[:o]
                visible.remove(hidden[i])
                hidden[i]=visible[h]
                origins[i]=(o+shifts[h])%83
            pairs[k].append(tuple(hidden))
    check(pairs,ranks,centers)
    return pairs

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    target=windows(data,WINDOWS)
    trials={'plant':plant()}
    for n in (1,2):
        for ks in itertools.combinations(target,n):
            trials['+'.join(ks)]={k:target[k] for k in ks}
    trials['interiors']=windows(data,SHORT)
    out={}
    files=[CORPUS,Path(__file__),HERE/'paperclip_three_distances.py']
    with Path(__file__).with_suffix('.log').open('w',encoding='utf8') as log:
        for name,pairs in trials.items():
            log.write('\nTEST '+name+'\n')
            out[name]=fit(pairs,log)
            print(name,out[name]['status'],out[name].get('first_exact'),flush=True)
            Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,seed=2068,windows=WINDOWS,interiors=SHORT,coordinates='raw zero-based header-inclusive',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))

if __name__=='__main__':main()
