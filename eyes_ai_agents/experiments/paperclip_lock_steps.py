"""Paperclip constraints from consecutive nonzero discrepancies in an equal-input run."""
import hashlib
import itertools
import json
import random
from pathlib import Path
from ortools.sat.python import cp_model
from paperclip_lock import CORPUS, WINDOWS, SHORT, windows, check

def validate(pairs,ranks,centers,strides):
    check(pairs,ranks,centers)
    counts=[0,0]
    for k,es in pairs.items():
        err=[(ranks[y]-ranks[x]-centers[k]+1)%83-1 for x,y in es]
        for i in range(1,len(es)):
            d=(ranks[es[i][0]]-ranks[es[i-1][0]])%83
            if err[i-1]!=0 and err[i]==-err[i-1]:
                assert d==err[i-1]%83
                counts[0]+=1
            if 0<i<len(es)-1 and err[i-1]!=0 and err[i-1]==err[i]==err[i+1]:
                assert strides is None or d in strides
                counts[1]+=1
    return counts

def simulate():
    rng=random.Random(2074)
    ranks=list(range(83));pairs={};centers={}
    # Three self-aligning head/shift pairs exercise persistent nonzero errors.
    shifts=[1,4,8,16,70]
    table=[rng.choice(shifts) for _ in range(82)]
    for h in (0,3,7):table[h]=h+1
    for j in range(300):
        o=rng.sample(range(83),2);centers[j]=(o[1]-o[0])%83
        hidden=[(o[0]+1)%83,(o[1]+70)%83]
        es=[]
        for i in range(12):
            h=rng.choice([0,3,7,15,20,45]) if i else 3
            hidden=[(v+h+int(h>=(c-v)%83))%83 for v,c in zip(o,hidden)]
            es.append(tuple(hidden))
            o=[(v+table[h])%83 for v in o]
        pairs[j]=es
    counts=validate(pairs,ranks,centers,shifts)
    assert min(counts)>10
    return counts,{k:pairs[k] for k in range(3)}

def fit(pairs,limited,log):
    m=cp_model.CpModel()
    cards=sorted({x for es in pairs.values() for p in es for x in p})
    pos={x:m.new_int_var(0,82,'rank') for x in cards}
    m.add_all_different(list(pos.values()));m.add(pos[cards[0]]==0)
    strides=[m.new_int_var(0,82,'shift') for _ in range(5)] if limited else []
    for a,b in zip(strides,strides[1:]):m.add(a<b)
    centers={}
    for k,es in pairs.items():
        c=m.new_int_var(0,82 if centers else 41,'center');centers[k]=c
        states={};words=[]
        for x,y in es:
            if (x,y) not in states:
                e=m.new_int_var(-1,1,'error')
                m.add(e==pos[y]-pos[x]-c+83*m.new_int_var(-1,1,'wrap'))
                signs=[m.new_bool_var('sign') for _ in range(3)]
                m.add_exactly_one(signs)
                for j,q in enumerate(signs):m.add(e==j-1).only_enforce_if(q)
                states[x,y]=signs
            words.append(states[x,y])
        for i in range(1,len(es)):
            prev,now=words[i-1:i+1]
            m.add_implication(prev[1],now[1])
            diff=pos[es[i][0]]-pos[es[i-1][0]]
            for j in (0,2):
                flips=[prev[j],now[2-j]]
                m.add_linear_expression_in_domain(diff,cp_model.Domain.from_values([z for z in (j-1-83,j-1,j-1+83) if -82<=z<=82])).only_enforce_if(flips)
            if limited and i+1<len(es):
                active=m.new_bool_var('three consecutive errors of same sign')
                for j in (0,2):m.add_bool_or([~prev[j],~now[j],~words[i+1][j],active])
                choose=[m.new_bool_var('use shift') for _ in strides]
                m.add_bool_or(choose).only_enforce_if(active)
                for shift,q in zip(strides,choose):
                    m.add(diff+83*m.new_bool_var('wrap')==shift).only_enforce_if(q)
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=6;solver.parameters.num_search_workers=16
    solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    solver.log_callback=lambda msg:log.write(msg+'\n')
    st=solver.solve(m)
    result=dict(status=solver.status_name(st),seconds=solver.wall_time,branches=solver.num_branches,conflicts=solver.num_conflicts)
    if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        r={x:solver.value(v) for x,v in pos.items()}
        free=iter(sorted(set(range(83))-set(r.values())))
        ranks=[r[x] if x in r else next(free) for x in range(83)]
        centers={k:solver.value(v) for k,v in centers.items()}
        ss=[solver.value(v) for v in strides] if limited else None
        result.update(ranks=ranks,centers=centers,strides=ss,counts=validate(pairs,ranks,centers,ss))
    return result

def main():
    counts,plant=simulate()
    ds=json.loads(CORPUS.read_bytes())['full']
    e=windows(ds,WINDOWS)
    trials={'plant':plant}
    for size in (1,2):
        for keys in itertools.combinations(e,size):trials['+'.join(keys)]={k:e[k] for k in keys}
    trials['interiors']=windows(ds,SHORT)
    out={}
    p=Path(__file__)
    with p.with_suffix('.log').open('w',encoding='utf8') as log:
        for name,pairs in trials.items():
            out[name]={}
            for limit in (False,True):
                log.write('\nTEST '+name+' five='+str(limit)+'\n')
                r=fit(pairs,limit,log)
                out[name]['five' if limit else 'free']=r
                if r['status']=='INFEASIBLE':break
            print(name,[v['status'] for v in out[name].values()],flush=True)
    p.with_suffix('.json').write_text(json.dumps(dict(results=out,plant_seed=2074,simulation_checks=counts,coordinates='raw zero-based header-inclusive',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (p,CORPUS,p.with_name('paperclip_lock.py'),p.with_name('paperclip_three_distances.py'))}),indent=1))

if __name__=='__main__':main()
