import hashlib
import importlib.util
import itertools
import json
import random
import time
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
SOURCE=ROOT/'experiments/rank_routed_piles/run.py'
spec=importlib.util.spec_from_file_location('frozen_rank_source',SOURCE); S=importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
WORDS=S.WORDS; NAMES=S.NAMES
def digest(x): return S.digest(x)

def decode(rows,keys,n):
    out=[]
    for row,key in zip(rows,keys):
        piles=[rr[:] for rr in key]; ops=[]
        assert sorted(piles[0]+piles[1])==list(range(n))
        for c in row:
            b=int(c not in piles[0]); r=piles[b].index(c); ops.append(n*b+r)
            piles[b].pop(r); piles[b^(r%2)].insert(0,c)
        out.append(ops)
    return out

def check(rows,keys,codes,n,cap,words):
    assert decode(rows,keys,n)==codes and len({v for row in codes for v in row})<=cap
    partition=set(keys[0][0]); assert 0 in partition
    assert all(set(key[0])==partition for key in keys)
    for a,s,b,t,l in words: assert codes[a][s+1:s+l]==codes[b][t+1:t+l]
    for key,ops,row in zip(keys,codes,rows):
        piles=[rr[:] for rr in key]; emitted=[]
        for code in ops:
            b,r=divmod(code,n); assert r<len(piles[b]); c=piles[b].pop(r); emitted.append(c); piles[b^(r%2)].insert(0,c)
        assert emitted==row

def reconstruct(rows,initial,codes,n):
    keys=[]
    for row,ops in zip(rows,codes):
        current=initial[:]; seen=set(); first=[]
        for c,code in zip(row,ops):
            b,r=divmod(code,n); assert current[c]==b
            if c not in seen:
                resident=sum(current[d]==b for d in seen); first.append((c,b,r-resident))
            current[c]=b^(r%2); seen.add(c)
        piles=[[c for c in range(n) if c not in seen and initial[c]==b] for b in (0,1)]
        for c,b,relative in first[::-1]:
            assert 0<=relative<=len(piles[b]); piles[b].insert(relative,c)
        keys.append(piles)
    return keys

def build(rows,n,cap,words):
    model=cp_model.CpModel(); initial=[model.new_bool_var(f'initial{c}') for c in range(n)]; model.add(initial[0]==0)
    post={(p,t):model.new_bool_var(f'post{p}_{t}') for p,row in enumerate(rows) for t in range(len(row))}
    equality={}; before={}; ranks={}; codes={}; selectors={}; one=model.new_constant(1)
    palette=[model.new_int_var(0,2*n-1,f'palette{k}') for k in range(cap)]
    for a,b in zip(palette,palette[1:]): model.add(a<b)
    def same(a,b):
        if a.index==b.index: return 1
        key=tuple(sorted((a.index,b.index)))
        if key not in equality:
            e=model.new_bool_var(f'equal{key[0]}_{key[1]}'); model.add_bool_xor([a,b,e]); equality[key]=e
        return equality[key]
    for p,row in enumerate(rows):
        last={}
        for t,c in enumerate(row):
            b=post[p,last[c]] if c in last else initial[c]; before[p,t]=b
            rank=model.new_int_var(0,n-1,f'rank{p}_{t}'); ranks[p,t]=rank
            if c in last:
                recent=set(row[last[c]+1:t]); model.add(rank==sum(same(post[p,last[d]],b) for d in recent))
            else:
                resident=sum(same(post[p,last[d]],b) for d in last)
                unobserved=sum(same(initial[d],b) for d in range(n) if d not in last)
                model.add(rank>=resident); model.add(rank<=resident+unobserved-1)
            parity=model.new_bool_var(f'parity{p}_{t}'); model.add_modulo_equality(parity,rank,2)
            model.add_bool_xor([post[p,t],b,parity,one])
            code=model.new_int_var(0,2*n-1,f'code{p}_{t}'); codes[p,t]=code; model.add(code==n*b+rank)
            selector=model.new_int_var(0,cap-1,f'input{p}_{t}'); selectors[p,t]=selector; model.add_element(selector,palette,code)
            last[c]=t
    for a,s,b,t,l in words:
        for j in range(1,l):
            model.add(selectors[a,s+j]==selectors[b,t+j]); model.add(before[a,s+j]==before[b,t+j]); model.add(post[a,s+j]==post[b,t+j])
    return model,initial,codes,palette

def fit(rows,n,cap,words,seconds=600):
    start=time.monotonic(); model,initial,variables,palette=build(rows,n,cap,words); assert not model.validate(),model.validate()
    assert not len(model.proto.solution_hint.vars); mh=hashlib.sha256(str(model.proto).encode()).hexdigest()
    size=dict(variables=len(model.proto.variables),constraints=len(model.proto.constraints))
    if n==83: print('model ready',size,'build',round(time.monotonic()-start,3),'workers16',flush=True)
    solver=cp_model.CpSolver(); solver.parameters.num_workers=16 if n==83 else 1; solver.parameters.random_seed=659
    solver.parameters.max_time_in_seconds=max(.001,seconds-(time.monotonic()-start)); solver.parameters.stop_after_first_solution=True
    status=solver.solve(model)
    r=dict(status=solver.status_name(status),seconds=time.monotonic()-start,native_seconds=solver.wall_time,
           branches=solver.num_branches,conflicts=solver.num_conflicts,model=size,model_sha256=mh,
           workers=solver.parameters.num_workers,seed=659,time_cap=seconds,hints=0,input_sha256=digest(rows),cap=cap)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        bits=[solver.value(x) for x in initial]; codes=[[solver.value(variables[p,t]) for t in range(len(row))] for p,row in enumerate(rows)]
        keys=reconstruct(rows,bits,codes,n); check(rows,keys,codes,n,cap,words)
        r.update(initial_membership=bits,codes=codes,keys=keys,palette=[solver.value(v) for v in palette],
                 support=len({v for row in codes for v in row}),key_freeze_sha256=digest(keys),codes_sha256=digest(codes))
    return r

def oracle(rows,n,cap,words):
    for rest in itertools.product(range(2),repeat=n-1):
        bits=(0,)+rest; buckets=[[c for c in range(n) if bits[c]==b] for b in (0,1)]
        choices=[[list(a),list(b)] for a,b in itertools.product(itertools.permutations(buckets[0]),itertools.permutations(buckets[1]))]
        for keys in itertools.product(choices,repeat=len(rows)):
            codes=decode(rows,keys,n)
            if len({v for rr in codes for v in rr})>cap: continue
            if all(codes[a][s+1:s+l]==codes[b][t+1:t+l] for a,s,b,t,l in words): return True
    return False

def tiny():
    out=[]
    for n in (3,4):
        for seed in (659100,659101):
            rng=random.Random(seed+n); order=rng.sample(range(n),n); split=n//2; key=[order[:split],order[split:]]
            keys=[key,[key[0][::-1],key[1][::-1]]]; states=[[rr[:] for rr in k] for k in keys]; rows=[[],[]]
            for _ in range(5):
                available=[(b,r) for b in (0,1) for r in range(min(2,len(states[0][b])))]
                b,r=rng.choice(available)
                for p in range(2):
                    c=states[p][b].pop(r); rows[p].append(c); states[p][b^(r%2)].insert(0,c)
            words=[(0,0,1,0,5)]; cap=4; expected=oracle(rows,n,cap,words); result=fit(rows,n,cap,words,10)
            assert expected and ('keys' in result)==expected; out.append(dict(n=n,cap=cap,rows=rows,words=words,expected=expected,result=result))
        for row,expected in [([0,1,0],False),([0,1,2,0,1,2],True)]:
            rows=[row]; result=fit(rows,n,1,[],10); assert oracle(rows,n,1,[])==expected and ('keys' in result)==expected
            out.append(dict(n=n,cap=1,rows=rows,words=[],expected=expected,result=result))
    return out

def reconstruction_controls():
    counts={}
    for n in (3,4):
        count=0
        for order in itertools.permutations(range(n)):
            for split in range(n+1):
                key=[list(order[:split]),list(order[split:])]; bits=[int(c not in key[0]) for c in range(n)]
                for word in itertools.product(range(n),repeat=3):
                    row=list(word); codes=decode([row],[key],n); rebuilt=reconstruct([row],bits,codes,n)
                    assert decode([row],rebuilt,n)==codes; count+=1
        counts[str(n)]=count
    return counts

def main():
    reconstruction=reconstruction_controls(); small=tiny(); print('reconstruction',reconstruction,'8 tiny oracles PASS',flush=True)
    (HERE/'preflight.json').write_text(json.dumps(dict(reconstruction=reconstruction,cases=small),indent=2)+'\n')
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in NAMES]; assert sum(map(len,rows))==1036
    src=S.source(0,0,4,list(map(len,rows))); (HERE/'source.json').write_text(json.dumps(src,indent=2)+'\n')
    result=fit(src['rows'],83,37,WORDS); gate='keys' in result
    (HERE/'control.json').write_text(json.dumps(dict(result=result,gate_pass=gate,original_key_recovery_claimed=False),indent=2)+'\n')
    print('control',result['status'],round(result['seconds'],3),'gate',gate,flush=True)
    target=None
    if gate:
        target=fit(rows,83,37,WORDS); (HERE/'target.json').write_text(json.dumps(target,indent=2)+'\n')
        print('target',target['status'],round(target['seconds'],3),flush=True)
    paths=[ROOT/'data/corpus.json',SOURCE,HERE/'PLAN.md',Path(__file__),HERE/'preflight.json',HERE/'source.json',HERE/'control.json']
    if target is not None: paths.append(HERE/'target.json')
    (HERE/'result.json').write_text(json.dumps(dict(gate_pass=gate,target_admitted=gate,
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')

if __name__=='__main__': main()
