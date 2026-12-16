import hashlib
import importlib.util
import itertools
import json
import random
import time
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
BASE=ROOT/'experiments/naugam_trie_recovery/run.py'; CHECK=ROOT/'experiments/naugam_trie_recovery/audit.py'
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
P=load(BASE,'frozen_folded_model'); A=load(CHECK,'literal_source_positions')

def relations(rows,tr,dom,words):
    out=set()
    for a,u,b,v,l in words:
        mapping={}; inverse={}
        for x,y in zip(rows[a][u+1:u+l],rows[b][v+1:v+l]):
            if x in mapping and mapping[x]!=y or y in inverse and inverse[y]!=x: return None
            mapping[x]=y; inverse[y]=x
        for j in range(1,l+1):
            left=tr['paths'][a][u+j-1] if u+j else 0; right=tr['paths'][b][v+j-1] if v+j else 0
            for x,y in mapping.items():
                if (left,x) in dom and (right,y) in dom and (left,x)!=(right,y): out.add(tuple(sorted(((left,x),(right,y)))))
    return sorted(out)

def propagate(tr,dom,param,links):
    p,d,s,k=param; parent={q:q for q in dom}; spanning=[]
    def root(q):
        while parent[q]!=q: parent[q]=parent[parent[q]]; q=parent[q]
        return q
    for a,b in links:
        x,y=root(a),root(b)
        if x!=y: parent[max(x,y)]=min(x,y); spanning.append((a,b))
    groups={}
    for q in dom: groups.setdefault(root(q),[]).append(q)
    for members in groups.values():
        nodes=[q[0] for q in members]
        if len(set(nodes))<len(nodes): return None,spanning,dict(status='OCCUPANCY_COLLISION',members=members)
    active=[{(h-t*s)%p for h in range(k)} for t in range(max(tr['depth'])+1)]; partner=[{(a+d)%p for a in ls} for ls in active]
    dom={q:set(a) for q,a in dom.items()}; rounds=0
    def cut(q,allowed):
        old=len(dom[q]); dom[q]&=allowed; return old!=len(dom[q])
    while True:
        rounds+=1; changed=False
        for members in groups.values():
            if len(members)==1: continue
            allowed=set(range(p))
            for v,c in members: allowed&={(a+tr['depth'][v]*s)%p for a in dom[v,c]}
            for v,c in members: changed |= cut((v,c),{(a-tr['depth'][v]*s)%p for a in allowed})
        for v in range(len(tr['children'])-1,-1,-1):
            t=tr['depth'][v]
            for c in tr['live'][v]:
                for eye,w in tr['children'][v].items():
                    if c==eye: allowed=active[t] if (w,c) not in dom else active[t]&{(a-d)%p for a in dom[w,c]}
                    elif (w,c) in dom: allowed=dom[w,c]|({(a+d)%p for a in dom[w,c]}&partner[t])
                    else: continue
                    changed |= cut((v,c),allowed)
        for w in range(1,len(tr['children'])):
            v,eye=tr['edge'][w]; t=tr['depth'][v]
            for c in tr['live'][w]:
                old=dom[v,c]; allowed={(a+d)%p for a in old&active[t]} if c==eye else old|{(a-d)%p for a in old&partner[t]}
                changed |= cut((w,c),allowed)
        if any(not a for a in dom.values()): return None,spanning,dict(status='TRANSPORT_DOMAIN_EMPTY',rounds=rounds)
        if not changed: break
    profile=dict(status='CONSISTENT',rounds=rounds,relations=len(links),spanning_relations=len(spanning),classes=len(groups),
                 slots_remaining=sum(map(len,dom.values())),initial_total=sum(len(dom[0,c]) for c in tr['live'][0]),
                 initial_singletons=sum(len(dom[0,c])==1 for c in tr['live'][0]),domain_sha256=P.digest([[v,c,sorted(a)] for (v,c),a in sorted(dom.items())]))
    return dom,spanning,profile

def build(rows,param,words):
    model,initial,heads,tr,dom,profile=P.build(rows,param,words)
    if model is None: return None,initial,heads,tr,dom,[],dict(base=profile,status='DOMAIN_EMPTY')
    links=relations(rows,tr,dom,words)
    if links is None: return None,initial,heads,tr,dom,[],dict(base=profile,status='WORD_MAP_CONFLICT')
    refined,spanning,summary=propagate(tr,dom,param,links); summary['base']=profile
    if refined is None: return None,initial,heads,tr,dom,spanning,summary
    p,d,s,k=param; index={v.name:j for j,v in enumerate(model.proto.variables)}
    def variable(q):
        v,c=q; name=f'pos{v}_{c}' if v else f'initial{c}'
        return model.get_int_var_from_proto_index(index[name])
    cuts=0
    for q,values in refined.items():
        if values!=dom[q]: model.add_linear_expression_in_domain(variable(q),cp_model.Domain.from_values(sorted(values))); cuts+=1
    for j,(a,b) in enumerate(spanning):
        delta=((tr['depth'][a[0]]-tr['depth'][b[0]])*s)%p
        if delta:
            wrap=model.new_bool_var(f'transport{j}'); model.add(variable(b)==variable(a)+delta-p*wrap)
        else: model.add(variable(b)==variable(a))
    summary['unary_cuts']=cuts
    return model,initial,heads,tr,refined,spanning,summary

def fit(rows,param,words,seconds=600):
    start=time.monotonic(); model,initial,heads,tr,dom,links,profile=build(rows,param,words)
    common=dict(input_sha256=P.digest(rows),parameter=param,words=words,profile=profile,tree_edges=len(tr['children'])-1,retained_cells=sum(map(len,rows)))
    if model is None: return dict(**common,status=profile['status'],seconds=time.monotonic()-start)
    assert not model.validate(),model.validate(); assert not len(model.proto.solution_hint.vars)
    mh=hashlib.sha256(str(model.proto).encode()).hexdigest(); size=dict(variables=len(model.proto.variables),constraints=len(model.proto.constraints))
    if param[0]==83: print('model ready',size,'profile',profile,'build',round(time.monotonic()-start,3),flush=True)
    solver=cp_model.CpSolver(); solver.parameters.num_workers=16 if param[0]==83 else 1; solver.parameters.random_seed=667
    solver.parameters.max_time_in_seconds=max(.001,seconds-(time.monotonic()-start)); solver.parameters.stop_after_first_solution=True
    status=solver.solve(model); r=dict(**common,status=solver.status_name(status),seconds=time.monotonic()-start,native_seconds=solver.wall_time,
        workers=solver.parameters.num_workers,seed=667,budget=seconds,hints=0,branches=solver.num_branches,conflicts=solver.num_conflicts,model=size,model_sha256=mh)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        key=[None]*param[0]
        for c,v in enumerate(initial): key[solver.value(v)]=c
        decoded=P.decode(rows,key,param); assert decoded==[[solver.value(heads[w]) for w in path] for path in tr['paths']]
        r.update(key=key,key_freeze_sha256=P.digest(key),decoded=decoded)
    return r

def source(rows):
    rng=random.Random(667000); key=rng.sample(range(83),83); tr=P.tree(rows); parent=list(range(len(tr['children'])))
    def root(v):
        while parent[v]!=v: parent[v]=parent[parent[v]]; v=parent[v]
        return v
    for a,u,b,v,l in P.WORDS:
        for j in range(1,l):
            x,y=root(tr['paths'][a][u+j]),root(tr['paths'][b][v+j]); parent[max(x,y)]=min(x,y)
    classes=sorted({root(v) for v in range(1,len(parent))}); neighbors={v:set() for v in classes}
    for children in tr['children']:
        siblings=[root(v) for v in children.values()]; assert len(siblings)==len(set(siblings))
        for v in siblings: neighbors[v]|=set(siblings)-{v}
    assert max(map(len,neighbors.values()))<41; draws={}; chosen={}
    for v in classes:
        draws[v]=rng.randrange(41); forbidden={chosen[w] for w in neighbors[v] if w in chosen}
        chosen[v]=next((draws[v]+j)%41 for j in range(41) if (draws[v]+j)%41 not in forbidden)
    inputs=[[chosen[root(v)] for v in path] for path in tr['paths']]; generated=[]
    for ops in inputs:
        deck=key[:]; row=[]
        for h in ops:
            row.append(deck[h]); j=(h+33)%83; deck[h],deck[j]=deck[j],deck[h]; deck=deck[-8:]+deck[:-8]
        generated.append(row)
    assert P.decode(generated,key,(83,33,8,41))==inputs and P.tree(generated)['paths']==tr['paths']
    coverage=dict(full_eyes=len({v for row in generated for v in row}),train_eyes=len({v for p in P.TRAIN for v in generated[p]}),train_heads=len({v for p in P.TRAIN for v in inputs[p]}))
    return dict(seed=667000,rows=generated,inputs=inputs,key=key,draws=sorted(draws.items()),chosen=sorted(chosen.items()),coverage=coverage,
                source_sha256=P.digest(generated),input_sha256=P.digest(inputs),key_sha256=P.digest(key),full_topology_exposed=True)

def verify_known(rows,param,words,key):
    tr=P.tree(rows); base,_=P.domains(tr,*param); links=relations(rows,tr,base,words); assert links is not None
    refined,spanning,profile=propagate(tr,base,param,links); assert refined is not None
    ops,known=A.decode(rows,key,param,True); assert ops is not None
    p,d,s,k=param
    for (v,c),(w,e) in links: assert (known[v][c]+tr['depth'][v]*s)%p==(known[w][e]+tr['depth'][w]*s)%p
    assert all(known[v][c] in values for (v,c),values in refined.items())
    return len(links),profile

def preflight():
    out=[]; keys_checked=0
    for param in [(5,1,1,2),(7,2,1,3)]:
        p,d,s,k=param
        for i in range(6):
            if i<4:
                rng=random.Random(667100+p*10+i); key=rng.sample(range(p),p); common=[rng.randrange(k) for _ in range(4)]
                input_words=[[i%k]+common+[0],[(i+1)%k]+common+[k-1]]; rows=[]; ties=[(0,0,1,0,5)]
                for ops in input_words:
                    deck=key[:]; row=[]
                    for h in ops:
                        row.append(deck[h]); j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]; deck=deck[-s:]+deck[:-s]
                    rows.append(row)
            else: rows=[[i-4]*3]; ties=[]
            valid=[]
            for key in itertools.permutations(range(p)):
                ops=P.decode(rows,list(key),param)
                if ops is not None and all(ops[a][u+1:u+l]==ops[b][v+1:v+l] for a,u,b,v,l in ties):
                    verify_known(rows,param,ties,list(key)); valid.append(list(key))
                keys_checked+=1
            r=fit(rows,param,ties,10); assert r['status']!='UNKNOWN' and ('key' in r)==bool(valid)
            out.append(dict(rows=rows,parameter=param,words=ties,valid_key_count=len(valid),result=r))
    return dict(cases=out,enumerated_keys=keys_checked)

def main():
    small=preflight(); (HERE/'preflight.json').write_text(json.dumps(small,indent=2)+'\n'); print('12 solution-preserving tiny oracles PASS',flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[n] for n in P.NAMES]; assert sum(map(len,raw))==1036; rows=[r[1:] for r in raw]
    src=source(rows); (HERE/'source.json').write_text(json.dumps(src,indent=2)+'\n'); print('coverage',src['coverage'],flush=True)
    admitted=src['coverage']['full_eyes']==83 and src['coverage']['train_eyes']>=82 and src['coverage']['train_heads']==41; control=target=None; gate=False
    if admitted:
        local={p:i for i,p in enumerate(P.TRAIN)}; words=[(local[a],u,local[b],v,l) for a,u,b,v,l in P.WORDS]; train=[src['rows'][p] for p in P.TRAIN]
        known=verify_known(train,(83,33,8,41),words,src['key']); print('known transport PASS',known,flush=True)
        r=fit(train,(83,33,8,41),words); mapping=None
        if 'key' in r:
            forward={}; back={}; valid=True
            for p,rr in zip(P.TRAIN,r['decoded']):
                for a,b in zip(rr,src['inputs'][p]):
                    if a in forward and forward[a]!=b or b in back and back[b]!=a: valid=False
                    forward[a]=b; back[b]=a
            if valid: mapping=forward
        pairs=sorted(mapping.items()) if mapping is not None else None; freeze=P.digest(pairs)
        decoded=P.decode(src['rows'],r['key'],(83,33,8,41)) if 'key' in r else None
        aligned=[[mapping.get(v) for v in decoded[p]] for p in P.RESERVE] if decoded is not None and mapping is not None else None
        assert P.digest(pairs)==freeze; gate=aligned==[src['inputs'][p] for p in P.RESERVE]
        control=dict(result=r,alignment=pairs,alignment_freeze_sha256=freeze,full_decoded=decoded,aligned_reserve=aligned,gate_pass=gate)
        (HERE/'control.json').write_text(json.dumps(control,indent=2)+'\n'); print('control',r['status'],round(r['seconds'],3),'gate',gate,flush=True)
        if gate:
            r=fit([rows[p] for p in P.TRAIN],(83,33,8,41),words); target=dict(result=r,full_decoded=P.decode(rows,r['key'],(83,33,8,41)) if 'key' in r else None,retrospective=True)
            (HERE/'target.json').write_text(json.dumps(target,indent=2)+'\n'); print('target',r['status'],round(r['seconds'],3),flush=True)
    paths=[ROOT/'data/corpus.json',BASE,CHECK,HERE/'PLAN.md',Path(__file__),HERE/'preflight.json',HERE/'source.json']
    if control: paths.append(HERE/'control.json')
    if target: paths.append(HERE/'target.json')
    (HERE/'result.json').write_text(json.dumps(dict(coverage_admitted=admitted,gate_pass=gate,target_admitted=target is not None,
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')

if __name__=='__main__': main()
