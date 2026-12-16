import hashlib
import itertools
import json
import random
import time
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']; WORDS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34)]
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def dest(gate,b,r): return int((b,r%2)==tuple(gate))

def decode(rows,keys,n,gate):
    out=[]
    for row,key in zip(rows,keys):
        piles=[rr[:] for rr in key]; ops=[]; assert sorted(piles[0]+piles[1])==list(range(n))
        for c in row:
            b=int(c not in piles[0]); r=piles[b].index(c); ops.append(n*b+r); piles[b].pop(r); piles[dest(gate,b,r)].insert(0,c)
        out.append(ops)
    return out

def check(rows,keys,codes,n,gate,words):
    assert decode(rows,keys,n,gate)==codes and all(set(k[0])==set(keys[0][0]) for k in keys)
    for a,s,b,t,l in words: assert codes[a][s+1:s+l]==codes[b][t+1:t+l]
    for row,key,ops in zip(rows,keys,codes):
        piles=[rr[:] for rr in key]; emitted=[]
        for code in ops:
            b,r=divmod(code,n); assert r<len(piles[b]); c=piles[b].pop(r); emitted.append(c); piles[dest(gate,b,r)].insert(0,c)
        assert emitted==row
        for code in ops[::-1]:
            b,r=divmod(code,n); piles[b].insert(r,piles[dest(gate,b,r)].pop(0))
        assert piles==key

def reconstruct(rows,initial,codes,n,gate):
    keys=[]
    for row,ops in zip(rows,codes):
        current=initial[:]; seen=set(); first=[]
        for c,code in zip(row,ops):
            b,r=divmod(code,n); assert current[c]==b
            if c not in seen: first.append((c,b,r-sum(current[d]==b for d in seen)))
            current[c]=dest(gate,b,r); seen.add(c)
        piles=[[c for c in range(n) if c not in seen and initial[c]==b] for b in (0,1)]
        for c,b,r in first[::-1]: assert 0<=r<=len(piles[b]); piles[b].insert(r,c)
        keys.append(piles)
    return keys

def build(rows,n,words):
    model=cp_model.CpModel(); initial=[model.new_bool_var(f'initial{c}') for c in range(n)]
    rare=[model.new_bool_var('rare_bank'),model.new_bool_var('rare_parity')]
    post={(p,t):model.new_bool_var(f'post{p}_{t}') for p,row in enumerate(rows) for t in range(len(row))}
    equality={}; before={}; ranks={}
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
            r=model.new_int_var(0,n-1,f'rank{p}_{t}'); ranks[p,t]=r
            if c in last: model.add(r==sum(same(post[p,last[d]],b) for d in set(row[last[c]+1:t])))
            else:
                resident=sum(same(post[p,last[d]],b) for d in last); unseen=sum(same(initial[d],b) for d in range(n) if d not in last)
                model.add(r>=resident); model.add(r<=resident+unseen-1)
            parity=model.new_bool_var(f'parity{p}_{t}'); model.add_modulo_equality(parity,r,2)
            mb=same(b,rare[0]); mq=same(parity,rare[1]); z=post[p,t]
            model.add_implication(z,mb); model.add_implication(z,mq); model.add_bool_or([mb.Not(),mq.Not(),z])
            last[c]=t
    for a,s,b,t,l in words:
        for j in range(1,l):
            model.add(before[a,s+j]==before[b,t+j]); model.add(ranks[a,s+j]==ranks[b,t+j]); model.add(post[a,s+j]==post[b,t+j])
    return model,initial,rare,before,ranks

def fit(rows,n,words,seconds=600):
    start=time.monotonic(); model,initial,rare,before,ranks=build(rows,n,words); assert not model.validate(),model.validate(); assert not len(model.proto.solution_hint.vars)
    mh=hashlib.sha256(str(model.proto).encode()).hexdigest(); size=dict(variables=len(model.proto.variables),constraints=len(model.proto.constraints))
    if n==83: print('model ready',size,'workers16',flush=True)
    solver=cp_model.CpSolver(); solver.parameters.num_workers=16 if n==83 else 1; solver.parameters.random_seed=663
    solver.parameters.max_time_in_seconds=max(.001,seconds-(time.monotonic()-start)); solver.parameters.stop_after_first_solution=True
    status=solver.solve(model); r=dict(status=solver.status_name(status),seconds=time.monotonic()-start,native_seconds=solver.wall_time,
        branches=solver.num_branches,conflicts=solver.num_conflicts,workers=solver.parameters.num_workers,seed=663,time_cap=seconds,hints=0,
        model=size,model_sha256=mh,input_sha256=digest(rows))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        gate=[solver.value(v) for v in rare]; bits=[solver.value(v) for v in initial]
        codes=[[n*solver.value(before[p,t])+solver.value(ranks[p,t]) for t in range(len(row))] for p,row in enumerate(rows)]
        keys=reconstruct(rows,bits,codes,n,gate); check(rows,keys,codes,n,gate,words)
        r.update(gate=gate,initial_membership=bits,keys=keys,codes=codes,support=len({v for rr in codes for v in rr}),
                 key_freeze_sha256=digest(dict(gate=gate,keys=keys)),codes_sha256=digest(codes))
    return r

def source(lengths):
    rng=random.Random(663003); deck=rng.sample(range(83),83); initial=[deck[:41],deck[41:]]; gate=[1,1]
    cells=[(p,t) for p,l in enumerate(lengths) for t in range(l)]; parent={c:c for c in cells}
    def root(c):
        while parent[c]!=c: parent[c]=parent[parent[c]]; c=parent[c]
        return c
    for a,s,b,t,l in WORDS:
        for j in range(1,l):
            x,y=root((a,s+j)),root((b,t+j)); parent[max(x,y)]=min(x,y)
    draws={}
    for c in cells:
        v=root(c)
        if v not in draws: draws[v]=(rng.randrange(2),rng.randrange(1,9))
    model=cp_model.CpModel(); banks={c:model.new_bool_var(f'b{c}') for c in draws}
    for c,(b,_) in draws.items(): model.add_hint(banks[c],b)
    for p,l in enumerate(lengths):
        delta=0
        for t in range(l):
            c=root((p,t)); q=draws[c][1]%2; delta+=banks[c]*(1-q); model.add(delta>=-24); model.add(delta<=24)
    solver=cp_model.CpSolver(); solver.parameters.num_workers=16; solver.parameters.random_seed=663003; solver.parameters.max_time_in_seconds=10; solver.parameters.stop_after_first_solution=True
    status=solver.solve(model); assert status in (cp_model.OPTIMAL,cp_model.FEASIBLE),'generation failure; target unrun'
    assigned={c:(solver.value(banks[c]),r) for c,(_,r) in draws.items()}; rows=[]; inputs=[]
    for p,l in enumerate(lengths):
        piles=[rr[:] for rr in initial]; row=[]; ops=[]
        for t in range(l):
            b,r=assigned[root((p,t))]; assert r<len(piles[b]); c=piles[b].pop(r); piles[dest(gate,b,r)].insert(0,c); row.append(c); ops.append([b,r]); assert min(map(len,piles))>=17
        rows.append(row); inputs.append(ops)
    return dict(seed=663003,initial=initial,gate=gate,rows=rows,inputs=inputs,
                key_sha256=digest(dict(gate=gate,initial=initial)),source_sha256=digest(rows),input_sha256=digest(inputs),
                generation=dict(status=solver.status_name(status),seconds=solver.wall_time,workers=16,seed=663003))

def oracle(rows,n,words):
    for gate in itertools.product(range(2),repeat=2):
        for bits in itertools.product(range(2),repeat=n):
            buckets=[[c for c in range(n) if bits[c]==b] for b in (0,1)]
            choices=[[list(a),list(b)] for a,b in itertools.product(itertools.permutations(buckets[0]),itertools.permutations(buckets[1]))]
            for keys in itertools.product(choices,repeat=len(rows)):
                codes=decode(rows,keys,n,gate)
                if all(codes[a][s+1:s+l]==codes[b][t+1:t+l] for a,s,b,t,l in words): return True
    return False

def tiny():
    counts=[]; cases=[]
    for n in (3,4):
        for gate in itertools.product(range(2),repeat=2):
            count=0
            for order in itertools.permutations(range(n)):
                for split in range(n+1):
                    key=[list(order[:split]),list(order[split:])]; bits=[int(c not in key[0]) for c in range(n)]
                    for word in itertools.product(range(n),repeat=3):
                        rows=[list(word)]; codes=decode(rows,[key],n,gate); keys=reconstruct(rows,bits,codes,n,gate); check(rows,keys,codes,n,gate,[]); count+=1
            counts.append(dict(n=n,gate=gate,traces=count))
        for seed in (663100,663101):
            rng=random.Random(seed+n); deck=rng.sample(range(n),n); key=[deck[:n//2],deck[n//2:]]; states=[[rr[:] for rr in key],[key[0][::-1],key[1][::-1]]]; rows=[[],[]]; gate=[1,1]
            for _ in range(5):
                possible=[(b,r) for b in (0,1) for r in range(len(states[0][b]))]; b,r=rng.choice(possible)
                for p in range(2): c=states[p][b].pop(r); states[p][dest(gate,b,r)].insert(0,c); rows[p].append(c)
            cases.append(dict(n=n,rows=rows,words=[(0,0,1,0,5)]))
        cases.append(dict(n=n,rows=[[0,0,0,0],[0,0,1,0]],words=[(0,0,1,0,4)]))
    out=[]
    for c in cases:
        expected=oracle(c['rows'],c['n'],c['words']); r=fit(c['rows'],c['n'],c['words'],10); assert r['status'] not in ('UNKNOWN','MODEL_INVALID') and ('keys' in r)==expected
        out.append(dict(**c,expected=expected,result=r))
    assert sum(c['expected'] for c in out)==4
    return dict(reconstruction=counts,cases=out)

def main():
    small=tiny(); (HERE/'preflight.json').write_text(json.dumps(small,indent=2)+'\n'); print('33312 reconstruction traces and6 oracles PASS',flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in NAMES]; assert sum(map(len,rows))==1036
    src=source(list(map(len,rows))); (HERE/'source.json').write_text(json.dumps(src,indent=2)+'\n')
    control=fit(src['rows'],83,WORDS); gate='keys' in control
    (HERE/'control.json').write_text(json.dumps(dict(result=control,gate_pass=gate,original_key_recovery_claimed=False),indent=2)+'\n'); print('control',control['status'],round(control['seconds'],3),flush=True)
    target=None
    if gate:
        target=fit(rows,83,WORDS); (HERE/'target.json').write_text(json.dumps(target,indent=2)+'\n'); print('target',target['status'],round(target['seconds'],3),flush=True)
    paths=[ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__),HERE/'preflight.json',HERE/'source.json',HERE/'control.json']
    if target is not None: paths.append(HERE/'target.json')
    (HERE/'result.json').write_text(json.dumps(dict(gate_pass=gate,target_admitted=gate,
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')

if __name__=='__main__': main()
