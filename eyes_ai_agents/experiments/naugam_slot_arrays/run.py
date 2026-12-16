import hashlib
import importlib.util
import itertools
import json
import random
import time
from pathlib import Path
import z3

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
CHECK=ROOT/'experiments/naugam_trie_recovery/audit.py'
spec=importlib.util.spec_from_file_location('independent_physics',CHECK)
A=importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
NAMES=A.NAMES; TRAIN=A.TRAIN; RESERVE=A.RESERVE; WORDS=A.WORDS
digest=A.digest

def head_classes(tr,words):
    parent=list(range(len(tr['children'])))
    def root(v):
        while parent[v]!=v: parent[v]=parent[parent[v]]; v=parent[v]
        return v
    for a,u,b,v,l in words:
        for j in range(1,l):
            x,y=root(tr['paths'][a][u+j]),root(tr['paths'][b][v+j]); parent[max(x,y)]=min(x,y)
    return [root(v) for v in range(len(parent))]

def build(rows,param,words):
    p,d,s,k=param; width=p.bit_length(); bv=lambda x:z3.BitVecVal(x,width)
    tr=A.trie(rows); classes=head_classes(tr,words)
    solver=z3.SolverFor('QF_ABV'); solver.set(threads=16 if p==83 else 1,random_seed=668)
    keys=[z3.BitVec(f'key{i}',width) for i in range(p)]
    solver.add(z3.Distinct(keys)); solver.add(*[z3.ULT(v,bv(p)) for v in keys])
    states=[z3.Array(f'deck{v}',z3.BitVecSort(width),z3.BitVecSort(width)) for v in range(len(classes))]
    solver.add(*[z3.Select(states[0],bv(i))==v for i,v in enumerate(keys)])
    heads={c:z3.BitVec(f'head{c}',width) for c in sorted(set(classes[1:]))}
    solver.add(*[z3.ULT(h,bv(k)) for h in heads.values()])
    for children in tr['children']:
        hs=[heads[classes[w]] for w in children.values()]
        if len(hs)>1: solver.add(z3.Distinct(hs))
    for w in range(1,len(classes)):
        v,c=tr['parent'][w]; h=heads[classes[w]]; clock=(tr['depth'][v]*s)%p
        wide=z3.ZeroExt(1,h)
        slot=z3.Extract(width-1,0,z3.If(z3.UGE(wide,clock),wide-clock,wide+p-clock))
        partner_wide=z3.ZeroExt(1,slot)+d
        partner=z3.Extract(width-1,0,z3.If(z3.UGE(partner_wide,p),partner_wide-p,partner_wide))
        solver.add(z3.Select(states[v],slot)==bv(c))
        solver.add(states[w]==z3.Store(z3.Store(states[v],slot,z3.Select(states[v],partner)),partner,bv(c)))
    return solver,keys,heads,tr,classes

def fit(rows,param,words,seconds=600):
    start=time.monotonic(); solver,keys,heads,tr,classes=build(rows,param,words)
    model_hash=hashlib.sha256(solver.sexpr().encode()).hexdigest()
    result=dict(input_sha256=digest(rows),parameter=param,words=words,budget=seconds,
        threads=16 if param[0]==83 else 1,seed=668,z3_version=z3.get_version_string(),hints=0,
        tree_edges=len(classes)-1,head_variables=len(heads),assertions=len(solver.assertions()),model_sha256=model_hash)
    if param[0]==83: print('model ready',result,'build_seconds',time.monotonic()-start,flush=True)
    solver.set(timeout=max(1,int(1000*(seconds-(time.monotonic()-start)))))
    before=time.monotonic(); status=solver.check()
    result.update(status=str(status),seconds=time.monotonic()-start,native_seconds=time.monotonic()-before,
                  statistics=str(solver.statistics()),reason_unknown=solver.reason_unknown() if status==z3.unknown else None)
    if status==z3.sat:
        model=solver.model(); key=[model.eval(v).as_long() for v in keys]
        decoded,_=A.decode(rows,key,param)
        assert decoded is not None
        assert decoded==[[model.eval(heads[classes[w]]).as_long() for w in path] for path in tr['paths']]
        for a,u,b,v,l in words: assert decoded[a][u+1:u+l]==decoded[b][v+1:v+l]
        result.update(key=key,key_freeze_sha256=digest(key),decoded=decoded)
    return result

def encode(inputs,key,param):
    p,d,s,k=param; rows=[]
    for ops in inputs:
        deck=key[:]; row=[]
        for h in ops:
            assert 0<=h<k
            row.append(deck[h]); j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]
            if s: deck=deck[-s:]+deck[:-s]
        rows.append(row)
    return rows

def source(rows):
    rng=random.Random(668000); key=rng.sample(range(83),83); tr=A.trie(rows); classes=head_classes(tr,WORDS)
    neighbors={c:set() for c in classes[1:]}
    for children in tr['children']:
        cs=[classes[w] for w in children.values()]; assert len(cs)==len(set(cs))
        for c in cs: neighbors[c].update(set(cs)-{c})
    draws={}; chosen={}; assert max(map(len,neighbors.values()))<41
    for c in sorted(neighbors):
        draws[c]=rng.randrange(41); forbidden={chosen[q] for q in neighbors[c] if q in chosen}
        chosen[c]=next((draws[c]+j)%41 for j in range(41) if (draws[c]+j)%41 not in forbidden)
    inputs=[[chosen[classes[v]] for v in path] for path in tr['paths']]
    generated=encode(inputs,key,(83,33,8,41)); assert A.trie(generated)['paths']==tr['paths']
    assert A.decode(generated,key,(83,33,8,41))[0]==inputs
    coverage=dict(full_eyes=len({c for row in generated for c in row}),train_eyes=len({c for p in TRAIN for c in generated[p]}),train_heads=len({h for p in TRAIN for h in inputs[p]}))
    return dict(seed=668000,rows=generated,key=key,inputs=inputs,draws=sorted(draws.items()),chosen=sorted(chosen.items()),coverage=coverage,
        source_sha256=digest(generated),input_sha256=digest(inputs),key_sha256=digest(key),full_topology_exposed=True)

def preflight():
    out=[]
    for param in [(5,1,1,2),(7,2,1,3)]:
        p,d,s,k=param
        for i in range(6):
            if i<4:
                rng=random.Random(668100+p*10+i); key=rng.sample(range(p),p); common=[rng.randrange(k) for _ in range(4)]
                rows=encode([[i%k]+common+[0],[(i+1)%k]+common+[k-1]],key,param); ties=[(0,0,1,0,5)]
            else: rows=[[i-4]*3]; ties=[]
            valid=0
            for key in itertools.permutations(range(p)):
                ops,_=A.decode(rows,list(key),param)
                valid+=ops is not None and all(ops[a][u+1:u+l]==ops[b][v+1:v+l] for a,u,b,v,l in ties)
            r=fit(rows,param,ties,10); assert r['status']!='unknown' and ('key' in r)==bool(valid)
            out.append(dict(rows=rows,parameter=param,words=ties,valid_key_count=valid,result=r))
    return out

def save(name,value): (HERE/name).write_text(json.dumps(value,indent=2)+'\n')

def main():
    assert z3.get_version_string()=='5.4.1'
    small=preflight(); save('preflight.json',small); print('12 exhaustive tiny oracles PASS',flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[n] for n in NAMES]; assert sum(map(len,raw))==1036
    rows=[r[1:] for r in raw]; src=source(rows); save('source.json',src); print('coverage',src['coverage'],flush=True)
    admitted=src['coverage']['full_eyes']==83 and src['coverage']['train_eyes']>=82 and src['coverage']['train_heads']==41
    control=target=None; gate=False
    if admitted:
        local={p:i for i,p in enumerate(TRAIN)}; words=[(local[a],u,local[b],v,l) for a,u,b,v,l in WORDS]
        r=fit([src['rows'][p] for p in TRAIN],(83,33,8,41),words); mapping=None
        if 'key' in r:
            forward={}; back={}; valid=True
            for p,rr in zip(TRAIN,r['decoded']):
                for a,b in zip(rr,src['inputs'][p]):
                    if a in forward and forward[a]!=b or b in back and back[b]!=a: valid=False
                    forward[a]=b; back[b]=a
            if valid: mapping=forward
        pairs=sorted(mapping.items()) if mapping is not None else None; frozen=digest(pairs)
        decoded=A.decode(src['rows'],r['key'],(83,33,8,41))[0] if 'key' in r else None
        aligned=[[mapping.get(v) for v in decoded[p]] for p in RESERVE] if decoded is not None and mapping is not None else None
        assert digest(pairs)==frozen; gate=aligned==[src['inputs'][p] for p in RESERVE]
        control=dict(result=r,alignment=pairs,alignment_freeze_sha256=frozen,full_decoded=decoded,aligned_reserve=aligned,gate_pass=gate)
        save('control.json',control); print('control',r['status'],r['seconds'],'gate',gate,flush=True)
        if gate:
            r=fit([rows[p] for p in TRAIN],(83,33,8,41),words)
            target=dict(result=r,full_decoded=A.decode(rows,r['key'],(83,33,8,41))[0] if 'key' in r else None,retrospective=True)
            save('target.json',target); print('target',r['status'],r['seconds'],flush=True)
    paths=[ROOT/'data/corpus.json',CHECK,HERE/'PLAN.md',Path(__file__),HERE/'preflight.json',HERE/'source.json']
    if control is not None: paths.append(HERE/'control.json')
    if target is not None: paths.append(HERE/'target.json')
    save('result.json',dict(coverage_admitted=admitted,gate_pass=gate,target_admitted=target is not None,
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}))

if __name__=='__main__': main()
