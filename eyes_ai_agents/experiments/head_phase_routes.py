"""Shortest exact card routes for the East 2 Waite placement, canonical reserve key."""
import hashlib
import json
import random
from pathlib import Path
from ortools.sat.python import cp_model
from head_phase_travel import ROOT,build,shape,returns


def check(word,ct,rows,limit,seconds,phase_bound=True,negative=True):
    m=cp_model.CpModel()
    chars=sorted(set(word))
    h={x:m.new_int_var(0,59,'head'+x) for x in chars}
    c={x:m.new_int_var(0,2,'class'+x) for x in chars}
    lane={x:m.new_int_var(0,19,'lane'+x) for x in chars}
    phase=shape(rows)
    for x in chars:
        m.add(h[x]==20*c[x]+lane[x])
    m.add_all_different(list(h.values()))
    # Global bank names may be permuted.
    m.add(c[word[0]]==0)
    paths=[(u,x,row[x]) for u,row in enumerate(rows) for x in range(83)]
    for a,b,g,i,j in returns(word,ct):
        if phase_bound and g<43:
            if a==b:
                return dict(status='INFEASIBLE',same=[i,j])
            m.add_allowed_assignments([lane[a],lane[b]],[(u,v) for u in range(20) for v in range(20)
                                        if 2<=(phase[v]-phase[u])%43<=g])
        if g>limit:
            continue
        pos=m.new_int_var(60,79,'emitted')
        m.add(pos==60+lane[a])
        for t in range(i+1,j):
            # A different ciphertext symbol was read here.
            m.add(pos!=h[word[t]])
            dest=h[b] if t==j-1 else m.new_int_var(0,82,'card')
            m.add_allowed_assignments([c[word[t]],pos,dest],paths)
            pos=dest
    # Return distance 2 iff the first lane exits the reserve into the middle
    # character's bank and lands exactly at the last head.
    for i in range(len(word)-2 if negative else 0):
        a,b,d=word[i:i+3]
        # j<3 cannot return: 20*class+j-3 may alias a different bank.
        if ct[i]==ct[i+2]:
            m.add(lane[a]>=3)
            m.add(h[d]==20*c[b]+lane[a]-3)
        else:
            readable=m.new_bool_var('readable')
            m.add(lane[a]>=3).only_enforce_if(readable)
            m.add(lane[a]<3).only_enforce_if(~readable)
            m.add(h[d]!=20*c[b]+lane[a]-3).only_enforce_if(readable)
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=8
    solver.parameters.max_time_in_seconds=seconds
    status=solver.solve(m)
    out=dict(status=solver.status_name(status),branches=solver.num_branches,seconds=solver.wall_time,limit=limit)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        heads={x:solver.value(h[x]) for x in chars}
        deck=list(range(83))
        origins=[]
        for x in word:
            u=heads[x]
            origins.append(deck[u])
            new=[0]*83
            for i,j in enumerate(rows[u//20]):
                new[j]=deck[i]
            deck=new
        assert all(origins[i]==origins[j] and origins[i] not in origins[i+1:j]
                   for _,_,g,i,j in returns(word,ct) if g<=limit)
        assert not negative or all((origins[i]==origins[i+2])==(ct[i]==ct[i+2]) for i in range(len(ct)-2))
        out.update(heads=heads,full_chart=len(set(zip(origins,ct)))==len(set(origins))==len(set(ct)))
    return out


if __name__=='__main__':
    rows,cls=build(83,[20]*3)
    cp=ROOT/'data/corpus.json'
    src=ROOT/'experiments/hermetic_charts.json'
    cribs=json.loads(src.read_text())
    w=cribs['plaintext']['E2']
    target=json.loads(cp.read_text())['full']['E2'][37:]
    rng=random.Random(1406)
    alphabet=sorted(set(w))
    key=dict(zip(alphabet,rng.sample(range(60),len(alphabet))))
    plant=[]
    deck=list(range(83))
    for x in w:
        u=key[x]
        plant.append(deck[u])
        new=[0]*83
        for i,j in enumerate(rows[u//20]):
            new[j]=deck[i]
        deck=new
    results={}
    for name,ct in [('plant',plant),('actual',target)]:
        results[name]=[]
        for limit in [8,16,32]:
            out=check(w,ct,rows,limit,30)
            results[name].append(out)
            print(name,limit,out['status'],out.get('branches'),flush=True)
            if out['status'] in ('INFEASIBLE','UNKNOWN'):
                break
    results['audit']={}
    for phase_bound,negative in [(False,False),(True,False),(False,True),(True,True)]:
        for limit in [3,4,5,7,8]:
            trial=check(w,target,rows,limit,3,phase_bound,negative)
            results['audit'][f'{phase_bound}/{negative}/{limit}']=trial
            print('audit',phase_bound,negative,limit,trial['status'],flush=True)
            if trial['status']=='INFEASIBLE':
                break
    me=Path(__file__).resolve()
    result=dict(coords='E2 raw[37:118) spaced Waite; exposed',seed=1406,results=results,
            key_sha256=hashlib.sha256(json.dumps([cls,rows]).encode()).hexdigest(),
            hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [me,cp,src,me.with_name('head_phase_travel.py'),me.with_name('class_return_capacity.py')]})
    me.with_suffix('.json').write_text(json.dumps(result))
