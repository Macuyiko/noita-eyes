import hashlib,json
from ortools.sat.python import cp_model
from stutter_one_fork_physical import physical,ROOT
def pick(rows,case,w):
    p=list(range(83))
    for x,y in w['setup']:p[x],p[y]=y,x
    a,b=case['a'],case['b']
    ev=[[] for _ in range(4)]
    ev[case['first']].append(w['fork'])
    ev[2].append(case['early']);ev[3].append(case['early'])
    ev[case['branch']].append(case['t'])
    occ={}
    for m,row in enumerate(rows):
        for t,c in enumerate(row):occ.setdefault(p[c] if m==1 else c,[]).append((m,t))
    pins=dict(case['pins'])
    model=cp_model.CpModel();hs=[model.new_bool_var('h') for _ in range(83)]
    model.add(hs[0]==1)
    for h in range(83):model.add(hs[h]+hs[h-1]<=1)
    dest=b if a==0 else a if b==0 else 0
    model.add(hs[(dest-1)%83]==0)
    dom={}
    for c in sorted(set(occ)|set(pins)):
        opts={}
        for rank in [pins[c]] if c in pins else range(83):
            required=set()
            for m,t in occ.get(c,[]):
                x=rank
                for k in ev[m]:
                    if k>=t:break
                    j,l=(a+k)%83,(b+k)%83
                    if x==j:x=l
                    elif x==l:x=j
                h=(x-t)%83
                if (h==0)!=(t in ev[m]) or (h+1)%83 in required or (h-1)%83 in required:break
                required.add(h)
            else:
                z=model.new_bool_var('rank');opts[rank]=z
                for h in required:model.add_implication(z,hs[h])
        if not opts:return 'empty',None
        dom[c]=opts;model.add_exactly_one(opts.values())
    for i in range(83):model.add_at_most_one([opt[i] for opt in dom.values() if i in opt])
    s=cp_model.CpSolver();s.parameters.num_search_workers=16;s.parameters.max_time_in_seconds=2
    status=s.solve(model)
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return s.status_name(status),None
    deck=[None]*83
    for c,opt in dom.items():deck[next(i for i,z in opt.items() if s.value(z))]=c
    miss=iter([c for c in range(83) if c not in deck]);deck=[next(miss) if c is None else c for c in deck]
    return s.status_name(status),{'setup':p,'deck':deck,'heads':[i for i,h in enumerate(hs) if s.value(h)],'slots':[a,b]}
if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes();rs={n:r[1:] for n,r in json.loads(raw)['full'].items()}
    rows=[rs[n][:k] for n,k in [('E1',49),('W1',49),('E4',42),('E5',42)]]
    receipt=(ROOT/'experiments/stutter_fork_early.json').read_bytes();src=json.loads(receipt)
    out={'corpusSHA256':hashlib.sha256(raw).hexdigest(),'caseSHA256':hashlib.sha256(receipt).hexdigest(),'codeSHA256':hashlib.sha256(open(__file__,'rb').read()).hexdigest(),'counts':{}}
    for case in src['candidates']:
        st,key=pick(rows,case,src['prior']);out['counts'][st]=1+out['counts'].get(st,0)
        if key:
            inputs,valid=physical(rs,key)
            pairs={}
            for (x,y,k,target) in [('E1','W1',49,2),('E4','E5',42,10)]:
                assert all(valid[x][:k]+valid[y][:k]);diff=[t+1 for t in range(k) if inputs[x][t]!=inputs[y][t]]
                assert len(diff)==target
                pairs[x]={'diff':diff,'specials':[[t+1 for t in range(k) if inputs[n][t]==0] for n in [x,y]]}
            out.update(key=key,pairs=pairs,case=case,firstInvalidRaw={n:next((i+1 for i,ok in enumerate(flags) if not ok),None) for n,flags in valid.items()})
            break
    print(out['counts'],out.get('pairs'),out.get('firstInvalidRaw'))
    (ROOT/'experiments/stutter_fork_joint_key.json').write_text(json.dumps(out))
