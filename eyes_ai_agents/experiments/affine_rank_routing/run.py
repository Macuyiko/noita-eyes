import hashlib
import importlib.util
import itertools
import json
import random
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
ENGINE=ROOT/'experiments/rank_routed_certificate/run.py'
spec=importlib.util.spec_from_file_location('frozen_proof_engine',ENGINE); E=importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
WORDS=E.P.WORDS; NAMES=E.P.NAMES; IDS=[0,2,4,5,6,7]
def bits(code): return code>>2,(code>>1)&1,code&1
def digest(x): return E.P.digest(x)
def destination(code,b,r):
    a,s,c=bits(code); return (a*b)^(s*(r%2))^c

def system(rows,code):
    a,s,c=bits(code); variables=[['initial',v] for v in range(83)]; post={}; before={}; equations=[]
    for p,row in enumerate(rows):
        for t in range(len(row)): post[p,t]=len(variables); variables.append(['post',p,t])
    def add(vs,rhs,kind,coordinates):
        parity=set()
        for v in vs:
            if v in parity: parity.remove(v)
            else: parity.add(v)
        equations.append(dict(variables=sorted(parity),rhs=rhs,kind=kind,coordinates=coordinates))
    for p,row in enumerate(rows):
        last={}
        for t,v in enumerate(row):
            bank=post[p,last[v]] if v in last else v; before[p,t]=bank
            if not s: add([post[p,t]]+([bank] if a else []),c,'update',[p,t])
            elif v in last:
                recent=set(row[last[v]+1:t]); m=len(recent)%2
                add([post[p,t]]+([bank] if a^m else [])+[post[p,last[d]] for d in recent],m^c,'repeat',[p,t,last[v]])
            last[v]=t
    for w,(p,u,q,v,l) in enumerate(WORDS):
        for j in range(1,l):
            add([before[p,u+j],before[q,v+j]],0,'equal_before',[w,p,u+j,q,v+j])
            add([post[p,u+j],post[q,v+j]],0,'equal_after',[w,p,u+j,q,v+j])
    model=dict(variables=variables,equations=equations); ints=E.integers(rows,WORDS,model)
    for j,eq in enumerate(ints): add([v for v,c in eq['coefficients'] if c%2],eq['rhs']%2,'integer_mod2',[j])
    return model,ints

def source(code,lengths):
    seed=662000+code; rng=random.Random(seed); deck=rng.sample(range(83),83); initial=[deck[:41],deck[41:]]
    cells=[(p,t) for p,length in enumerate(lengths) for t in range(length)]; parent={v:v for v in cells}
    def root(v):
        while parent[v]!=v: parent[v]=parent[parent[v]]; v=parent[v]
        return v
    for p,u,q,v,l in WORDS:
        for j in range(1,l):
            x,y=root((p,u+j)),root((q,v+j)); parent[max(x,y)]=min(x,y)
    draws={}
    for v in cells:
        r=root(v)
        if r not in draws: draws[r]=(rng.randrange(2),rng.randrange(1,9))
    generation=cp_model.CpModel(); banks={v:generation.new_bool_var(f'b{v}') for v in draws}
    for v,(b,_) in draws.items(): generation.add_hint(banks[v],b)
    a,s,c=bits(code)
    for p,length in enumerate(lengths):
        delta=0
        for t in range(length):
            v=root((p,t)); fixed=(s*(draws[v][1]%2))^c
            delta+=fixed*(2*banks[v]-1) if a else banks[v]-fixed
            generation.add(delta>=-24); generation.add(delta<=24)
    solver=cp_model.CpSolver(); solver.parameters.num_workers=16; solver.parameters.random_seed=seed
    solver.parameters.max_time_in_seconds=10; solver.parameters.stop_after_first_solution=True
    status=solver.solve(generation); assert status in (cp_model.OPTIMAL,cp_model.FEASIBLE),'source generation failure; target unrun'
    assigned={v:(solver.value(banks[v]),r) for v,(_,r) in draws.items()}; rows=[]; inputs=[]; truth=[int(v not in initial[0]) for v in range(83)]
    for p,length in enumerate(lengths):
        piles=[rr[:] for rr in initial]; row=[]; ops=[]
        for t in range(length):
            b,r=assigned[root((p,t))]; assert r<len(piles[b]); v=piles[b].pop(r); dest=destination(code,b,r)
            piles[dest].insert(0,v); row.append(v); ops.append([b,r]); truth.append(dest); assert min(map(len,piles))>=17
        rows.append(row); inputs.append(ops)
    model,ints=system(rows,code); proof=E.prove(model,ints)
    assert proof['status']!='UNSAT' and all(sum(truth[v] for v in eq['variables'])%2==eq['rhs'] for eq in model['equations'])
    assert all(sum(c*truth[v] for v,c in eq['coefficients'])==eq['rhs'] for eq in ints)
    assert all(truth[st['variables'][0]]^truth[st['variables'][1]]==st['rhs'] for st in proof['steps'])
    return dict(id=code,seed=seed,initial=initial,rows=rows,inputs=inputs,truth=truth,proof=proof,
                source_sha256=digest(rows),input_sha256=digest(inputs),key_sha256=digest(initial),
                generation=dict(status=solver.status_name(status),seconds=solver.wall_time,workers=16,seed=seed))

def tiny():
    out=[]
    for n in (3,4):
        for code in range(8):
            count=0; a,s,c=bits(code)
            for order in itertools.permutations(range(n)):
                for split in range(n+1):
                    initial=[list(order[:split]),list(order[split:])]
                    for word in itertools.product(range(n),repeat=3):
                        piles=[rr[:] for rr in initial]; eyes=[]; posts=[]; ops=[]
                        for v in word:
                            b=int(v not in piles[0]); r=piles[b].index(v); dest=destination(code,b,r)
                            assert destination(code^(a^1),b^1,r)==dest^1
                            if s and v in eyes:
                                previous=len(eyes)-1-eyes[::-1].index(v); recent=set(eyes[previous+1:]); m=len(recent)%2
                                other=sum(posts[len(eyes)-1-eyes[::-1].index(d)] for d in recent)%2
                                assert dest^((a^m)*b)^other==m^c
                            if v in eyes:
                                previous=len(eyes)-1-eyes[::-1].index(v); assert r==sum(d in piles[b] for d in set(eyes[previous+1:]))
                            piles[b].pop(r); piles[dest].insert(0,v); eyes.append(v); posts.append(dest); ops.append((b,r))
                        for b,r in ops[::-1]: piles[b].insert(r,piles[destination(code,b,r)].pop(0))
                        assert piles==initial; count+=1
            out.append(dict(n=n,id=code,traces=count))
    return out

def main():
    small=tiny(); print('66624 tiny traces PASS',flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in NAMES]; assert sum(map(len,rows))==1036
    controls=[]
    for code in IDS:
        controls.append(source(code,list(map(len,rows)))); print('control',code,'PASS',flush=True)
    cases=[]
    for code in IDS:
        model,ints=system(rows,code); proof=E.prove(model,ints); cases.append(dict(id=code,model=model,integers=ints,proof=proof))
        print('target',code,proof['status'],'steps',len(proof['steps']),flush=True)
    paths=[ROOT/'data/corpus.json',ENGINE,Path(E.P.__file__),HERE/'PLAN.md',Path(__file__)]
    out=dict(tiny=small,controls=controls,cases=cases,canonical_ids=IDS,
             gauge_pairs=[[0,1],[2,3]],hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__': main()
