import hashlib
import itertools
import json
import random
import time
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];TRAIN=[0,1,2,6,7,8];RESERVE=[3,4,5]


def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def build(rows,n,u,cap):
    pairs=list(itertools.combinations(range(n),2));heads=list(itertools.combinations(range(1,n),2))
    p,h=len(pairs),len(heads);total=p+u;model=cp_model.CpModel()
    chart=[model.new_int_var(0,total-1,f'chart{c}') for c in range(total)]
    a=[model.new_int_var(0,n-1,f'a{c}') for c in range(total)]
    b=[model.new_int_var(0,n-1,f'b{c}') for c in range(total)]
    aux=[model.new_bool_var(f'aux{c}') for c in range(total)]
    model.add_all_different(chart);model.add(sum(aux)==u)
    table=[(v,x,y) for v,(x,y) in enumerate(pairs)]+[(v,0,0) for v in range(p,total)]
    for c in range(total):
        model.add_allowed_assignments([chart[c],a[c],b[c]],table)
        model.add(chart[c]>=p).only_enforce_if(aux[c]);model.add(chart[c]<p).only_enforce_if(aux[c].Not())
    for c,d in itertools.combinations(range(total),2):
        model.add(chart[c]<chart[d]).only_enforce_if([aux[c],aux[d]])
    used=[model.new_bool_var(f'used{k}') for k in range(h+u)];model.add(sum(used)<=cap)
    head_table=[(i,j,k) for k,(i,j) in enumerate(heads)]+[(0,0,k) for k in range(h,h+u)]
    for panel,row in enumerate(rows):
        positions=[model.new_constant(i) for i in range(n)]
        for t,c in enumerate(row):
            name=f'{panel}_{t}'
            pa=model.new_int_var(0,n-1,'pa'+name);pb=model.new_int_var(0,n-1,'pb'+name)
            model.add_element(a[c],positions,pa);model.add_element(b[c],positions,pb)
            rawlo=model.new_int_var(0,n-1,'rawlo'+name);rawhi=model.new_int_var(0,n-1,'rawhi'+name)
            model.add_min_equality(rawlo,[pa,pb]);model.add_max_equality(rawhi,[pa,pb])
            lo=model.new_int_var(0,n-2,'lo'+name);hi=model.new_int_var(0,n-1,'hi'+name)
            model.add(lo==0).only_enforce_if(aux[c]);model.add(hi==0).only_enforce_if(aux[c])
            model.add(lo==rawlo).only_enforce_if(aux[c].Not());model.add(hi==rawhi).only_enforce_if(aux[c].Not())
            model.add(lo>=1).only_enforce_if(aux[c].Not());model.add(lo<hi).only_enforce_if(aux[c].Not())
            code=model.new_int_var(0,h+u-1,'input'+name)
            model.add_allowed_assignments([lo,hi,code],head_table)
            model.add(code==chart[c]-p+h).only_enforce_if(aux[c]);model.add_element(code,used,1)
            after=[]
            for card,pc in enumerate(positions):
                z=model.new_bool_var(f'z{name}_{card}');l=model.new_bool_var(f'l{name}_{card}');r=model.new_bool_var(f'r{name}_{card}')
                model.add(pc==0).only_enforce_if(z);model.add(pc!=0).only_enforce_if(z.Not())
                model.add(pc==lo).only_enforce_if(l);model.add(pc!=lo).only_enforce_if(l.Not())
                model.add(pc==hi).only_enforce_if(r);model.add(pc!=hi).only_enforce_if(r.Not())
                value=model.new_int_var(0,n-1,f'position{name}_{card}')
                model.add(value==hi).only_enforce_if(z)
                model.add(value==0).only_enforce_if(l)
                model.add(value==lo).only_enforce_if(r)
                model.add(value==pc).only_enforce_if([z.Not(),l.Not(),r.Not()])
                after.append(value)
            model.add_all_different(after);positions=after
    return model,chart


def decode(rows,chart,n,u,cap):
    pairs=list(itertools.combinations(range(n),2));heads=list(itertools.combinations(range(1,n),2));p=len(pairs);h=len(heads)
    out=[];used=set()
    for row in rows:
        cards=list(range(n));ops=[]
        for eye in row:
            value=chart[eye]
            if value>=p:
                code=h+value-p
            else:
                a,b=pairs[value];i,j=sorted((cards.index(a),cards.index(b)))
                if i==0:
                    return None
                code=heads.index((i,j));cards[0],cards[i],cards[j]=cards[i],cards[j],cards[0]
            used.add(code);ops.append(code)
        out.append(ops)
    return out if len(used)<=cap else None


def source(seed,n,u,cap,lengths):
    rng=random.Random(seed);pairs=list(itertools.combinations(range(n),2));heads=list(itertools.combinations(range(1,n),2))
    p,h=len(pairs),len(heads);labels=rng.sample(range(p+u),p+u);deck=rng.sample(range(n),n)
    palette=sorted(rng.sample(range(h),cap-u)+list(range(h,h+u)));inputs=[]
    for length in lengths:
        ops=[]
        while len(ops)<length:
            code=rng.choice(palette)
            if ops and code>=h and code==ops[-1]:
                continue
            ops.append(code)
        inputs.append(ops)
    rows=[]
    for ops in inputs:
        cards=deck[:];row=[]
        for code in ops:
            if code>=h:
                row.append(labels[p+code-h])
            else:
                i,j=heads[code];row.append(labels[pairs.index(tuple(sorted((cards[i],cards[j]))))])
                cards[0],cards[i],cards[j]=cards[i],cards[j],cards[0]
        rows.append(row)
    canonical=[None]*(p+u);auxeyes=sorted(labels[p:])
    for value,eye in enumerate(labels):
        if value>=p:
            canonical[eye]=p+auxeyes.index(eye)
        else:
            x,y=pairs[value];canonical[eye]=pairs.index(tuple(sorted((deck.index(x),deck.index(y)))))
    normalized=[[code if code<h else h+auxeyes.index(labels[p+code-h]) for code in ops] for ops in inputs]
    assert decode(rows,canonical,n,u,cap)==normalized
    assert all(x!=y for row in rows for x,y in zip(row,row[1:]))
    return dict(seed=seed,n=n,u=u,cap=cap,labels=labels,physical_deck=deck,palette=palette,rows=rows,
                inputs=inputs,canonical_inputs=normalized,canonical_chart=canonical,
                source_sha256=digest(rows),input_sha256=digest(normalized),key_sha256=digest(canonical))


def oracle(rows,n,u,cap):
    p=n*(n-1)//2;count=0
    for chart in itertools.permutations(range(p+u)):
        if [v for v in chart if v>=p]!=list(range(p,p+u)):
            continue
        count+=1
        if decode(rows,chart,n,u,cap) is not None:
            return dict(sat=True,charts_checked=count,witness=chart)
    return dict(sat=False,charts_checked=count)


def fit(rows,n,u,cap,seconds=600,key_cap=128):
    started=time.monotonic();model,variables=build(rows,n,u,cap)
    validation=model.validate();assert not validation,validation
    size=dict(variables=len(model.proto.variables),constraints=len(model.proto.constraints),validation=validation)
    if n==13:
        print('model',size,'build_seconds',round(time.monotonic()-started,3),flush=True)
    keys=[];solves=[];complete=False
    while len(keys)<key_cap:
        remaining=seconds-(time.monotonic()-started)
        if remaining<=0:
            break
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
        solver.parameters.random_seed=650;solver.parameters.max_time_in_seconds=remaining
        solver.parameters.stop_after_first_solution=True
        status=solver.solve(model)
        solves.append(dict(status=solver.status_name(status),seconds=solver.wall_time,
                           branches=solver.num_branches,conflicts=solver.num_conflicts))
        if status==cp_model.INFEASIBLE:
            complete=True;break
        if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):
            break
        chart=[solver.value(v) for v in variables];assert chart not in keys
        assert decode(rows,chart,n,u,cap) is not None
        keys.append(chart);model.add_forbidden_assignments(variables,[chart])
        if n==13:
            print('key',len(keys),'elapsed',round(time.monotonic()-started,3),flush=True)
    return dict(keys=keys,complete=complete,solves=solves,model=size,
                seconds=time.monotonic()-started,key_cap=key_cap,time_cap=seconds,
                freeze_sha256=digest(keys))


def preflight():
    cases=[]
    for n in (3,4):
        u=2;cap=3 if n==3 else 4
        for k in range(4):
            src=source(650100+10*n+k,n,u,cap,[6,6,6])
            cases.append(dict(n=n,u=u,cap=cap,rows=src['rows'],kind='physical_positive'))
        for shift in (0,1):
            total=n*(n-1)//2+u
            rows=[[(shift+x)%total for x in [0,0,1,1,2,2]],
                  [(shift+x)%total for x in [2,2,1,1,0,0]]]
            cases.append(dict(n=n,u=u,cap=cap,rows=rows,kind='too_many_doubled_eyes'))
    for i,c in enumerate(cases):
        truth=oracle(c['rows'],c['n'],c['u'],c['cap'])
        result=fit(c['rows'],c['n'],c['u'],c['cap'],seconds=3,key_cap=1)
        assert bool(result['keys'])==truth['sat']
        assert result['keys'] or result['complete']
        c.update(oracle=truth,result=result)
        print('preflight',i,truth['sat'],flush=True)
    return cases


def main():
    small=preflight()
    (HERE/'preflight.json').write_text(json.dumps(small,indent=2)+'\n',encoding='utf-8')
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];lengths=[len(full[n]) for n in NAMES]
    assert sum(lengths)==1036
    src=source(650000,13,5,37,lengths)
    (HERE/'source.json').write_text(json.dumps(src,indent=2)+'\n',encoding='utf-8')
    r=fit([src['rows'][p] for p in TRAIN],13,5,37)
    frozen=r['freeze_sha256'];decodes=[]
    for chart in r['keys']:
        decoded=decode(src['rows'],chart,13,5,37)
        decodes.append(dict(key_sha256=digest(chart),all_decoded=decoded))
    assert digest(r['keys'])==frozen
    valid=[d['all_decoded'] for d in decodes if d['all_decoded'] is not None]
    exact=bool(valid) and all(x==src['canonical_inputs'] for x in valid)
    gate=r['complete'] and exact
    files=[ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__),HERE/'preflight.json',HERE/'source.json']
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    out=dict(hashes=hashes,result=r,frozen_decodes=decodes,gate_pass=bool(gate),actual_fits=0,
             source_train_output_coverage=len({x for p in TRAIN for x in src['rows'][p]}),
             source_full_output_coverage=len({x for row in src['rows'] for x in row}))
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print('done',r['complete'],len(r['keys']),r['solves'][-1] if r['solves'] else None,'gate',gate,flush=True)


if __name__=='__main__':
    main()
