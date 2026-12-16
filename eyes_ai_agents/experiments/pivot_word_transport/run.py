import hashlib
import importlib.util
import itertools
import json
import random
import re
import time
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
P=load(ROOT/'experiments/pivot_unknown_chart/run.py','base_encoder')
Q=load(ROOT/'experiments/pivot_head_canonical/symmetry.py','symmetry')
WORDS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34)]
TINY_WORDS=[(0,1,1,2,4),(1,3,2,1,4)]

def tied(decoded,words):
    return decoded is not None and all(decoded[p][s+1:s+l]==decoded[q][t+1:t+l] for p,s,q,t,l in words)

def source(seed,n,u,cap,lengths,words):
    rng=random.Random(seed); pairs=list(itertools.combinations(range(n),2)); heads=list(itertools.combinations(range(1,n),2))
    p,h=len(pairs),len(heads); labels=rng.sample(range(p+u),p+u); deck=rng.sample(range(n),n)
    palette=sorted(rng.sample(range(h),cap-u)+list(range(h,h+u)))
    cells=[(a,b) for a,length in enumerate(lengths) for b in range(length)]; parent={c:c for c in cells}
    def root(c):
        while parent[c]!=c:
            parent[c]=parent[parent[c]]; c=parent[c]
        return c
    for a,s,b,t,l in words:
        for k in range(1,l):
            x,y=root((a,s+k)),root((b,t+k)); parent[max(x,y)]=min(x,y)
    groups={}
    for c in cells: groups.setdefault(root(c),[]).append(c)
    neighbors={c:set() for c in groups}
    for a,length in enumerate(lengths):
        for b in range(1,length):
            x,y=root((a,b-1)),root((a,b)); neighbors[x].add(y); neighbors[y].add(x)
    assigned={}
    for c in sorted(groups):
        forbidden={assigned[x] for x in neighbors[c] if x in assigned and assigned[x]>=h}
        allowed=[v for v in palette if v not in forbidden and (c not in neighbors[c] or v<h)]
        assigned[c]=rng.choice(allowed)
    inputs=[[assigned[root((a,b))] for b in range(length)] for a,length in enumerate(lengths)]
    rows=[]
    for ops in inputs:
        cards=deck[:]; row=[]
        for code in ops:
            if code>=h: row.append(labels[p+code-h])
            else:
                i,j=heads[code]; row.append(labels[pairs.index(tuple(sorted((cards[i],cards[j]))))])
                cards[0],cards[i],cards[j]=cards[i],cards[j],cards[0]
        rows.append(row)
    chart=[None]*(p+u); auxeyes=sorted(labels[p:])
    for value,eye in enumerate(labels):
        chart[eye]=p+auxeyes.index(eye) if value>=p else pairs.index(tuple(sorted(deck.index(c) for c in pairs[value])))
    canonical=[[v if v<h else h+auxeyes.index(labels[p+v-h]) for v in rr] for rr in inputs]
    assert P.decode(rows,chart,n,u,cap)==canonical and tied(canonical,words)
    assert all(x!=y for row in rows for x,y in zip(row,row[1:]))
    return dict(seed=seed,n=n,u=u,cap=cap,lengths=lengths,words=words,labels=labels,physical_deck=deck,palette=palette,
                inputs=inputs,canonical_inputs=canonical,canonical_chart=chart,rows=rows,
                source_sha256=P.digest(rows),input_sha256=P.digest(canonical),key_sha256=P.digest(chart))

def build(rows,n,u,cap,words):
    model,chart=P.build(rows,n,u,cap); used=Q.find_used(model,(n-1)*(n-2)//2+u); Q.add_cuts(model,chart,used,n,u)
    index={v.name:i for i,v in enumerate(model.proto.variables)}
    def var(name): return model.get_int_var_from_proto_index(index[name])
    def pos(panel,t): return [var(f'position{panel}_{t}_{c}') for c in range(n)]
    transports=[]
    for w,(a,s,b,t,l) in enumerate(words):
        g=[model.new_int_var(0,n-1,f'transport{w}_{c}') for c in range(n)]; model.add_all_different(g); transports.append(g)
        for k in range(l):
            left,right=pos(a,s+k),pos(b,t+k)
            for c in range(n): model.add_element(g[c],right,left[c])
        for k in range(1,l): model.add(var(f'input{a}_{s+k}')==var(f'input{b}_{t+k}'))
        for x,y in sorted(set(zip(rows[a][s+1:s+l],rows[b][t+1:t+l]))):
            if x!=y:
                model.add(chart[x]<n*(n-1)//2); model.add(chart[y]<n*(n-1)//2)
            ga=model.new_int_var(0,n-1,f'ga{w}_{x}_{y}'); gb=model.new_int_var(0,n-1,f'gb{w}_{x}_{y}')
            model.add_element(var(f'a{x}'),g,ga); model.add_element(var(f'b{x}'),g,gb)
            lo=model.new_int_var(0,n-1,f'glo{w}_{x}_{y}'); hi=model.new_int_var(0,n-1,f'ghi{w}_{x}_{y}')
            model.add_min_equality(lo,[ga,gb]); model.add_max_equality(hi,[ga,gb])
            aux=model.get_bool_var_from_proto_index(index[f'aux{x}'])
            model.add(lo==var(f'a{y}')).only_enforce_if(aux.Not()); model.add(hi==var(f'b{y}')).only_enforce_if(aux.Not())
    return model,chart,transports

def fit(rows,n,u,cap,words,seconds=600):
    start=time.monotonic(); model,chart,gs=build(rows,n,u,cap,words)
    assert not model.validate(),model.validate(); assert not len(model.proto.solution_hint.vars)
    size=dict(variables=len(model.proto.variables),constraints=len(model.proto.constraints))
    if n==13: print('model ready',size,'workers16',flush=True)
    solver=cp_model.CpSolver(); solver.parameters.num_workers=16 if n==13 else 1; solver.parameters.random_seed=655
    solver.parameters.max_time_in_seconds=max(.001,seconds-(time.monotonic()-start)); solver.parameters.stop_after_first_solution=True
    mh=hashlib.sha256(str(model.proto).encode()).hexdigest(); status=solver.solve(model)
    r=dict(status=solver.status_name(status),seconds=time.monotonic()-start,native_seconds=solver.wall_time,
           branches=solver.num_branches,conflicts=solver.num_conflicts,model=size,model_sha256=mh,
           workers=solver.parameters.num_workers,seed=655,time_cap=seconds,train_sha256=P.digest(rows),words=words,hint_count=0)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        key=[solver.value(x) for x in chart]; decoded=P.decode(rows,key,n,u,cap); assert tied(decoded,words)
        r.update(chart=key,chart_freeze_sha256=P.digest(key),train_decoded=decoded,transports=[[solver.value(x) for x in g] for g in gs])
    return r

def oracle(rows,n,u,cap,words):
    p=n*(n-1)//2; checked=0
    for key in itertools.permutations(range(p+u)):
        if [v for v in key if v>=p]!=list(range(p,p+u)): continue
        checked+=1
        if tied(P.decode(rows,key,n,u,cap),words): return dict(sat=True,charts_checked=checked,witness=key)
    return dict(sat=False,charts_checked=checked)

def preflight():
    out=[]
    for n in (3,4):
        u=2; cap=3 if n==3 else 4
        for k in range(6):
            if k<4: rows=source(655100+10*n+k,n,u,cap,[8,8,8],TINY_WORDS)['rows']
            else:
                total=n*(n-1)//2+u; shift=k-4
                rows=[[(v+shift)%total for v in [0,0,1,1,2,2,0,1]] for _ in range(3)]
            expected=oracle(rows,n,u,cap,TINY_WORDS); result=fit(rows,n,u,cap,TINY_WORDS,10)
            assert result['status'] not in ('UNKNOWN','MODEL_INVALID') and ('chart' in result)==expected['sat']
            out.append(dict(n=n,u=u,cap=cap,rows=rows,words=TINY_WORDS,oracle=expected,result=result))
    return out

def full_check(rows,result,n,u,cap,words):
    if 'chart' not in result: return None
    key=result['chart']; assert P.digest(key)==result['chart_freeze_sha256']; decoded=P.decode(rows,key,n,u,cap)
    if not tied(decoded,words): return None
    needed=Q.required_alphabet(key,{v for rr in decoded for v in rr},n,u)
    return decoded if len(needed)<=cap else None

def main():
    tiny=preflight(); (HERE/'preflight.json').write_text(json.dumps(tiny,indent=2)+'\n'); print('preflight12 PASS',flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[name] for name in P.NAMES]; assert sum(map(len,raw))==1036
    src=source(655000,13,5,37,list(map(len,raw)),WORDS); known=Q.normalize(src['canonical_chart'],src['palette'],13,5)
    assert tied(P.decode(src['rows'],known['chart'],13,5,37),WORDS)
    (HERE/'source.json').write_text(json.dumps(dict(source=src,known_normal_form=known),indent=2)+'\n')
    local={p:i for i,p in enumerate(P.TRAIN)}; words=[(local[a],s,local[b],t,l) for a,s,b,t,l in WORDS]
    result=fit([src['rows'][p] for p in P.TRAIN],13,5,37,words)
    mapping=Q.training_alignment(result['train_decoded'],[src['canonical_inputs'][p] for p in P.TRAIN]) if 'chart' in result else None
    alignment=sorted(mapping.items()) if mapping is not None else None; ah=P.digest(alignment)
    decoded=full_check(src['rows'],result,13,5,37,WORDS)
    aligned=Q.apply_alignment([decoded[p] for p in P.RESERVE],mapping) if decoded is not None else None
    assert P.digest(alignment)==ah; gate=aligned==[src['canonical_inputs'][p] for p in P.RESERVE]
    control=dict(result=result,alignment_pairs=alignment,alignment_freeze_sha256=ah,full_decoded=decoded,aligned_reserve=aligned,gate_pass=gate)
    (HERE/'control.json').write_text(json.dumps(control,indent=2)+'\n'); print('control',result['status'],round(result['seconds'],3),'gate',gate,flush=True)
    actual=None
    if gate:
        r=fit([raw[p] for p in P.TRAIN],13,5,37,words); actual=dict(result=r,full_decoded=full_check(raw,r,13,5,37,WORDS),retrospective=True)
        (HERE/'target.json').write_text(json.dumps(actual,indent=2)+'\n'); print('target',r['status'],flush=True)
    paths=[ROOT/'data/corpus.json',Path(P.__file__),Path(Q.__file__),HERE/'PLAN.md',Path(__file__),HERE/'preflight.json',HERE/'source.json',HERE/'control.json']
    if actual is not None: paths.append(HERE/'target.json')
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/'result.json').write_text(json.dumps(dict(hashes=hashes,gate_pass=gate,actual_admitted=actual is not None),indent=2)+'\n')

if __name__=='__main__': main()
