import hashlib
import itertools
import json
import random
import time
from collections import Counter
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']; TRAIN=[0,1,2,6,7,8]; RESERVE=[3,4,5]
RAW_WORDS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34)]
WORDS=[(a,s-1,b,t-1,l) for a,s,b,t,l in RAW_WORDS]
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def tree(rows):
    children=[{}]; depth=[0]; edge=[None]; paths=[]
    for row in rows:
        v=0; path=[]
        for c in row:
            if c not in children[v]:
                children[v][c]=len(children); children.append({}); depth.append(depth[v]+1); edge.append((v,c))
            v=children[v][c]; path.append(v)
        paths.append(path)
    live=[set() for _ in children]
    for v in range(len(children)-1,-1,-1):
        for c,w in children[v].items(): live[v].add(c); live[v].update(live[w])
    return dict(children=children,depth=depth,edge=edge,paths=paths,live=live)

def domains(tr,p,d,s,k):
    allslots=set(range(p)); dom={(v,c):set(allslots) for v,ls in enumerate(tr['live']) for c in ls}; passes=0
    active=[{(h-t*s)%p for h in range(k)} for t in range(max(tr['depth'])+1)]; partner=[{(x+d)%p for x in a} for a in active]
    def intersect(key,allowed):
        old=len(dom[key]); dom[key].intersection_update(allowed); return len(dom[key])!=old
    while True:
        passes+=1; changed=False
        for v in range(len(tr['children'])-1,-1,-1):
            t=tr['depth'][v]
            for c in tr['live'][v]:
                for eye,w in tr['children'][v].items():
                    if c==eye:
                        allowed=active[t] if c not in tr['live'][w] else active[t]&{(x-d)%p for x in dom[w,c]}
                    elif c in tr['live'][w]: allowed=dom[w,c]|({(x+d)%p for x in dom[w,c]}&partner[t])
                    else: continue
                    changed |= intersect((v,c),allowed)
        for w in range(1,len(tr['children'])):
            v,eye=tr['edge'][w]; t=tr['depth'][v]
            for c in tr['live'][w]:
                now=dom[v,c]
                allowed={(x+d)%p for x in now&active[t]} if c==eye else now|{(x-d)%p for x in now&partner[t]}
                changed |= intersect((w,c),allowed)
        if any(not a for a in dom.values()) or not changed: break
    return dom,dict(passes=passes,card_states=len(dom),slots_remaining=sum(map(len,dom.values())),
                    initial_sizes=dict(Counter(len(dom[0,c]) for c in tr['live'][0])))

def build(rows,param,words):
    p,d,s,k=param; tr=tree(rows); dom,profile=domains(tr,*param)
    model=cp_model.CpModel()
    if any(not v for v in dom.values()): return None,None,None,tr,dom,profile
    def variable(name,values): return model.new_int_var_from_domain(cp_model.Domain.from_values(sorted(values)),name)
    initial=[variable(f'initial{c}',dom.get((0,c),set(range(p)))) for c in range(p)]; model.add_all_different(initial)
    positions={}
    for v,ls in enumerate(tr['live']):
        for c in sorted(ls): positions[v,c]=initial[c] if v==0 else variable(f'pos{v}_{c}',dom[v,c])
        if v and len(ls)>1: model.add_all_different([positions[v,c] for c in sorted(ls)])
    heads={}
    for w in range(1,len(tr['children'])):
        v,c=tr['edge'][w]; t=tr['depth'][v]; a=positions[v,c]
        choices=dom[v,c]&{(h-t*s)%p for h in range(k)}; destinations={(x+d)%p for x in choices}
        b=variable(f'partner{w}',destinations); h=model.new_int_var(0,k-1,f'head{w}')
        model.add_allowed_assignments([a,b,h],[(x,(x+d)%p,(x+t*s)%p) for x in sorted(choices)]); heads[w]=h
        for other in sorted(tr['live'][w]):
            before,after=positions[v,other],positions[w,other]
            if other==c: model.add(after==b)
            elif not(dom[v,other]&destinations): model.add(after==before)
            else:
                touch=model.new_bool_var(f'touch{w}_{other}'); model.add(before==b).only_enforce_if(touch); model.add(before!=b).only_enforce_if(touch.Not())
                model.add(after==a).only_enforce_if(touch); model.add(after==before).only_enforce_if(touch.Not())
    for a,u,b,v,l in words:
        for j in range(1,l): model.add(heads[tr['paths'][a][u+j]]==heads[tr['paths'][b][v+j]])
    return model,initial,heads,tr,dom,profile

def decode(rows,key,param):
    p,d,s,k=param; words=[]
    for row in rows:
        deck=key[:]; ops=[]
        for c in row:
            h=deck.index(c)
            if h>=k: return None
            ops.append(h); j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]; deck=deck[-s:]+deck[:-s] if s else deck
        words.append(ops)
    return words

def fit(rows,param,words,seconds=600):
    start=time.monotonic(); model,initial,heads,tr,dom,profile=build(rows,param,words)
    common=dict(input_sha256=digest(rows),parameter=param,words=words,profile=profile,tree_edges=len(tr['children'])-1,retained_cells=sum(map(len,rows)))
    if model is None: return dict(**common,status='DOMAIN_EMPTY',seconds=time.monotonic()-start)
    assert not model.validate(),model.validate(); assert not len(model.proto.solution_hint.vars)
    mh=hashlib.sha256(str(model.proto).encode()).hexdigest(); size=dict(variables=len(model.proto.variables),constraints=len(model.proto.constraints))
    if param[0]==83: print('model ready',size,'tree_edges',common['tree_edges'],'profile',profile,'build',round(time.monotonic()-start,3),flush=True)
    solver=cp_model.CpSolver(); solver.parameters.num_workers=16 if param[0]==83 else 1; solver.parameters.random_seed=665
    solver.parameters.max_time_in_seconds=max(.001,seconds-(time.monotonic()-start)); solver.parameters.stop_after_first_solution=True; status=solver.solve(model)
    r=dict(**common,status=solver.status_name(status),seconds=time.monotonic()-start,native_seconds=solver.wall_time,
           branches=solver.num_branches,conflicts=solver.num_conflicts,workers=solver.parameters.num_workers,seed=665,budget=seconds,hints=0,model=size,model_sha256=mh)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        key=[None]*param[0]
        for c,v in enumerate(initial): key[solver.value(v)]=c
        decoded=decode(rows,key,param); assert decoded is not None
        assert decoded==[[solver.value(heads[w]) for w in path] for path in tr['paths']]
        for a,u,b,v,l in words: assert decoded[a][u+1:u+l]==decoded[b][v+1:v+l]
        r.update(key=key,key_freeze_sha256=digest(key),decoded=decoded)
    return r

def source(rows):
    rng=random.Random(665000); key=rng.sample(range(83),83); tr=tree(rows); n=len(tr['children']); parent=list(range(n))
    def root(v):
        while parent[v]!=v: parent[v]=parent[parent[v]]; v=parent[v]
        return v
    for a,u,b,v,l in WORDS:
        for j in range(1,l):
            x,y=root(tr['paths'][a][u+j]),root(tr['paths'][b][v+j]); parent[max(x,y)]=min(x,y)
    model=cp_model.CpModel(); variables={root(v):model.new_int_var(0,40,f'h{root(v)}') for v in range(1,n) if root(v)==v}
    for v in variables: model.add_hint(variables[v],rng.randrange(41))
    for children in tr['children']:
        classes=[root(w) for w in children.values()]; assert len(set(classes))==len(classes),'inconsistent prefix/word hypotheses'
        if len(classes)>1: model.add_all_different([variables[c] for c in classes])
    solver=cp_model.CpSolver(); solver.parameters.num_workers=16; solver.parameters.random_seed=665000; solver.parameters.max_time_in_seconds=10; solver.parameters.stop_after_first_solution=True
    status=solver.solve(model); assert status in (cp_model.OPTIMAL,cp_model.FEASIBLE),'source generation failure; no retry'
    heads={v:solver.value(variables[root(v)]) for v in range(1,n)}; inputs=[[heads[w] for w in path] for path in tr['paths']]; generated=[]
    for ops in inputs:
        deck=key[:]; row=[]
        for h in ops:
            row.append(deck[h]); j=(h+33)%83; deck[h],deck[j]=deck[j],deck[h]; deck=deck[-8:]+deck[:-8]
        generated.append(row)
    assert decode(generated,key,(83,33,8,41))==inputs
    assert tree(generated)['paths']==tr['paths']
    for a,u,b,v,l in WORDS: assert inputs[a][u+1:u+l]==inputs[b][v+1:v+l]
    return dict(seed=665000,rows=generated,inputs=inputs,key=key,source_sha256=digest(generated),input_sha256=digest(inputs),key_sha256=digest(key),
                generation=dict(status=solver.status_name(status),seconds=solver.wall_time,workers=16),full_topology_exposed=True)

def preflight():
    out=[]
    for param in [(5,1,1,2),(7,2,1,3)]:
        p,d,s,k=param
        for i in range(6):
            if i<4:
                rng=random.Random(665100+p*10+i); key=rng.sample(range(p),p); base=[rng.randrange(k) for _ in range(7)]; words=[base,base[:2]+[(base[2]+1)%k]+[rng.randrange(k) for _ in range(4)]]; rows=[]
                for ops in words:
                    deck=key[:]; row=[]
                    for h in ops:
                        row.append(deck[h]); j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]; deck=deck[-s:]+deck[:-s]
                    rows.append(row)
            else: rows=[[(i-4)%p]*3]
            expected=any(decode(rows,list(key),param) is not None for key in itertools.permutations(range(p)))
            r=fit(rows,param,[],10); assert r['status']!='UNKNOWN' and ('key' in r)==expected
            out.append(dict(rows=rows,parameter=param,expected=expected,result=r))
    return out

def main():
    small=preflight(); (HERE/'preflight.json').write_text(json.dumps(small,indent=2)+'\n'); print('12 tiny oracles PASS',flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[n] for n in NAMES]; assert sum(map(len,raw))==1036; rows=[rr[1:] for rr in raw]
    src=source(rows); (HERE/'source.json').write_text(json.dumps(src,indent=2)+'\n')
    local={p:i for i,p in enumerate(TRAIN)}; words=[(local[a],u,local[b],v,l) for a,u,b,v,l in WORDS]
    control=fit([src['rows'][p] for p in TRAIN],(83,33,8,41),words); mapping=None
    if 'key' in control:
        forward={}; inverse={}; valid=True
        for p,rr in zip(TRAIN,control['decoded']):
            for a,b in zip(rr,src['inputs'][p]):
                if a in forward and forward[a]!=b or b in inverse and inverse[b]!=a: valid=False
                forward[a]=b; inverse[b]=a
        if valid: mapping=forward
    pairs=sorted(mapping.items()) if mapping is not None else None; frozen=digest(pairs)
    decoded=decode(src['rows'],control['key'],(83,33,8,41)) if 'key' in control else None
    aligned=[[mapping.get(v) for v in decoded[p]] for p in RESERVE] if decoded is not None and mapping is not None else None
    assert digest(pairs)==frozen; gate=aligned==[src['inputs'][p] for p in RESERVE]
    (HERE/'control.json').write_text(json.dumps(dict(result=control,alignment=pairs,alignment_freeze_sha256=frozen,full_decoded=decoded,aligned_reserve=aligned,gate_pass=gate),indent=2)+'\n')
    print('control',control['status'],round(control['seconds'],3),'gate',gate,flush=True); target=None
    if gate:
        r=fit([rows[p] for p in TRAIN],(83,33,8,41),words); target=dict(result=r,full_decoded=decode(rows,r['key'],(83,33,8,41)) if 'key' in r else None,retrospective=True)
        (HERE/'target.json').write_text(json.dumps(target,indent=2)+'\n')
    paths=[ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__),HERE/'preflight.json',HERE/'source.json',HERE/'control.json']
    if target is not None: paths.append(HERE/'target.json')
    (HERE/'result.json').write_text(json.dumps(dict(gate_pass=gate,target_admitted=target is not None,
        source_train_eye_coverage=len({v for p in TRAIN for v in src['rows'][p]}),source_train_input_coverage=len({v for p in TRAIN for v in src['inputs'][p]}),
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')

if __name__=='__main__': main()
