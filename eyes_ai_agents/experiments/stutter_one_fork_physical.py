import hashlib,json,random
from pathlib import Path
from ortools.sat.python import cp_model
from stutter_one_fork import fit,ROOT
def physical(rows,key):
    result={};flags={}
    for m,(name,row) in enumerate(rows.items()):
        deck=[key['setup'][v] if m%2 else v for v in key['deck']]
        inputs=[];valid=[]
        for c in row:
            h=deck.index(c);inputs.append(h);valid.append(h in key['heads'])
            if h==0:
                a,b=key['slots'];deck[a],deck[b]=deck[b],deck[a]
            deck=deck[1:]+deck[:1]
        result[name]=inputs;flags[name]=valid
    return result,flags
def solve(rows,w,west,seconds=15,second=None):
    p=list(range(83));u,v=w['swap'];f=w['fork']
    for i,j in w['setup']:p[i],p[j]=j,i
    def tau(x):return v if x==u else u if x==v else x
    # Positions in a deck which only rotates, cancelling the one physical swap.
    visits={}
    for m,row in enumerate(rows):
        for t,c in enumerate(row):
            if m==int(west) and t>f:
                c=tau(c) if west else p[tau(p[c])]
            label=p[c] if m else c
            visits.setdefault(label,[]).append((t,t==f and m==int(west)))
    if second is not None:
        more,late,reverse,flip=second
        lu,lv=late['swap'];lf=late['fork']
        for panel,row in enumerate(more):
            for t,c in enumerate(row):
                if panel==int(reverse) and t>lf:c=lv if c==lu else lu if c==lv else c
                visits.setdefault(c,[]).append((t,t==lf and panel==int(reverse)))
    m=cp_model.CpModel()
    heads=[m.new_bool_var('h') for _ in range(83)]
    m.add(heads[0]==1)
    for i in range(83):m.add(heads[i]+heads[i-1]<=1)
    active=set(visits)|{p[u],p[v]} # correct for either panel's physical fork
    if second is not None:active.update([lu,lv])
    domains={}
    for c in sorted(active):
        choices={}
        for rank in range(83):
            hs={(rank-t)%83 for t,_ in visits.get(c,[])}
            if any((h+1)%83 in hs for h in hs):continue
            if any(((rank-t)%83==0)!=special for t,special in visits.get(c,[])):continue
            z=m.new_bool_var('r');choices[rank]=z
            for h in hs:m.add_implication(z,heads[h])
        if not choices:return {'status':'EMPTY'}
        m.add_exactly_one(choices.values());domains[c]=choices
    for rank in range(83):
        m.add_at_most_one([choices[rank] for choices in domains.values() if rank in choices])
    # If special head 0 is a swap endpoint, its card goes to the other endpoint
    # minus one. Forbid that exit from being readable.
    for a,b in [(p[u],p[v]),(p[v],p[u])]:
        if f in domains[a]:
            for r,z in domains[b].items():m.add_bool_or([domains[a][f].Not(),z.Not(),heads[(r-f-1)%83].Not()])
    if second is not None:
        for i,j in zip([p[u],p[v]],[lv,lu] if flip else [lu,lv]):
            for rank,z in domains[i].items():
                target=(rank+lf-f)%83
                if target not in domains[j]:m.add(z==0)
                else:m.add_implication(z,domains[j][target])
    s=cp_model.CpSolver();s.parameters.max_time_in_seconds=seconds;s.parameters.num_search_workers=16
    status=s.solve(m);out={'status':s.status_name(status),'branches':s.num_branches,'conflicts':s.num_conflicts,'seconds':s.wall_time}
    if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
        deck=[None]*83
        for c,choices in domains.items():deck[next(r for r,z in choices.items() if s.value(z))]=c
        missing=iter([x for x in range(83) if x not in deck]);deck=[next(missing) if x is None else x for x in deck]
        out['key']={'setup':p,'deck':deck,'heads':[h for h,z in enumerate(heads) if s.value(z)],'slots':[(deck.index(p[x])-f)%83 for x in [u,v]]}
    return out
if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes();allrows={n:r[1:] for n,r in json.loads(raw)['full'].items()}
    a,b=[allrows[n][:49] for n in ['E1','W1']]
    out={'corpusSHA256':hashlib.sha256(raw).hexdigest(),'codeSHA256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'runs':[]}
    for fork in [24,26,32]:
        w=fit(a,b,83,5,[fork],15,2)
        if 'errors' not in w:continue
        for west in [False,True]:
            z=solve([a,b],w,west)
            out['runs'].append({'abstract':w,'west':west,**z})
            if 'key' in z:
                key=z['key'];inputs,valid=physical(allrows,key)
                diffs=[i+1 for i,(l,r) in enumerate(zip(inputs['E1'][:49],inputs['W1'][:49])) if l!=r]
                assert diffs==[i+1 for i in w['errors']] and all(valid['E1'][:49]+valid['W1'][:49])
                assert [i for i,h in enumerate(inputs['W1' if west else 'E1'][:49]) if h==0]==[fork]
                assert 0 not in inputs['E1' if west else 'W1'][:49]
                for h in key['heads']:
                    j=h
                    if h==0 and h in key['slots']:j=key['slots'][1-key['slots'].index(h)]
                    assert (j-1)%83 not in key['heads']
                z['verification']={'diffs':diffs,'readable':len(key['heads']),'firstInvalidRaw':{n:next((i+1 for i,v in enumerate(row) if not v),None) for n,row in valid.items()},'keySHA256':hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest()}
                out['runs'][-1].update(verification=z['verification'])
            print(fork+1,west,z['status'],z.get('verification'),flush=True)
            if 'key' in z:break
        if 'key' in z:break
    (ROOT/'experiments/stutter_one_fork_physical.json').write_text(json.dumps(out))
