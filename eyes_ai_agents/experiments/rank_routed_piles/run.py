import hashlib
import itertools
import json
import random
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
WORDS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34)]
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def system(rows,n,start,phase,words):
    variables=[['initial',c] for c in range(n)]; post={}; before={}; equations=[]
    for p,row in enumerate(rows):
        for t in range(start,len(row)):
            post[p,t]=len(variables); variables.append(['post',p,t])
    def add(indices,rhs,kind,coordinates):
        parity=set()
        for v in indices:
            if v in parity: parity.remove(v)
            else: parity.add(v)
        equations.append(dict(variables=sorted(parity),rhs=rhs,kind=kind,coordinates=coordinates))
    for p,row in enumerate(rows):
        last={}
        for t in range(start,len(row)):
            c=row[t]; before[p,t]=post[p,last[c]] if c in last else c
            if c in last:
                recent=set(row[last[c]+1:t]); m=len(recent)%2
                indices=[post[p,t]]+[post[p,last[d]] for d in sorted(recent)]
                if not m: indices.append(before[p,t])
                add(indices,m^phase,'repeat',[p,t,last[c]])
            last[c]=t
    for w,(a,s,b,t,l) in enumerate(words):
        for j in range(1,l):
            add([before[a,s+j],before[b,t+j]],0,'equal_before',[w,a,s+j,b,t+j])
            add([post[a,s+j],post[b,t+j]],0,'equal_after',[w,a,s+j,b,t+j])
    return dict(variables=variables,equations=equations)

def eliminate(s):
    basis={}; count=len(s['variables'])
    for j,e in enumerate(s['equations']):
        mask=sum(1<<v for v in e['variables']); rhs=e['rhs']; terms=1<<j
        while mask:
            p=mask.bit_length()-1
            if p not in basis: basis[p]=(mask,rhs,terms); break
            a,b,c=basis[p]; mask^=a; rhs^=b; terms^=c
        if not mask and rhs:
            return dict(sat=False,rank_at_contradiction=len(basis),contradiction=[k for k in range(len(s['equations'])) if terms>>k&1])
    value=0
    for p,(mask,rhs,_) in sorted(basis.items()):
        if ((mask&value).bit_count()%2)^rhs: value|=1<<p
    assignment=[(value>>v)&1 for v in range(count)]
    assert all(sum(assignment[v] for v in e['variables'])%2==e['rhs'] for e in s['equations'])
    return dict(sat=True,rank=len(basis),dimension=count-len(basis),assignment=assignment)

def matrix_controls():
    out=[]; rng=random.Random(658999)
    for n in range(8):
        for i in range(8):
            s=dict(variables=list(range(n)),equations=[dict(variables=[v for v in range(n) if rng.randrange(2)],rhs=rng.randrange(2)) for _ in range(rng.randrange(13))])
            expected=sum(all(sum(bits[v] for v in e['variables'])%2==e['rhs'] for e in s['equations']) for bits in itertools.product(range(2),repeat=n))
            result=eliminate(s); assert result['sat']==bool(expected)
            if expected: assert 2**result['dimension']==expected
            out.append(dict(system=s,expected_solutions=expected,result=result))
    return out

def source(phase,start,i,lengths):
    seed=658000+100*phase+10*start+i; rng=random.Random(seed); deck=rng.sample(range(83),83); initial=[deck[:41],deck[41:]]
    cells=[(p,t) for p,length in enumerate(lengths) for t in range(start,length)]; parent={c:c for c in cells}
    def root(c):
        while parent[c]!=c: parent[c]=parent[parent[c]]; c=parent[c]
        return c
    for a,s,b,t,l in WORDS:
        for j in range(1,l):
            x,y=root((a,s+j)),root((b,t+j)); parent[max(x,y)]=min(x,y)
    draws={}
    for c in cells:
        r=root(c)
        if r not in draws: draws[r]=(rng.randrange(2),rng.randrange(1,9))
    model=cp_model.CpModel(); bank={c:model.new_bool_var(f'b{c}') for c in draws}
    for c,(b,_) in draws.items(): model.add_hint(bank[c],b)
    for p,length in enumerate(lengths):
        balance=0
        for t in range(start,length):
            c=root((p,t)); flip=(draws[c][1]%2)^phase
            balance+=flip*(2*bank[c]-1); model.add(balance>=-24); model.add(balance<=24)
    solver=cp_model.CpSolver(); solver.parameters.num_workers=16; solver.parameters.random_seed=seed
    solver.parameters.max_time_in_seconds=10; solver.parameters.stop_after_first_solution=True
    status=solver.solve(model); assert status in (cp_model.OPTIMAL,cp_model.FEASIBLE),'generation failed; target unrun'
    assigned={c:(solver.value(bank[c]),r) for c,(_,r) in draws.items()}; rows=[]; inputs=[]; truth=[int(c not in initial[0]) for c in range(83)]; posttruth=[]
    for p,length in enumerate(lengths):
        piles=[rr[:] for rr in initial]; row=[rng.randrange(83) for _ in range(start)]; ops=[]; pp=[]
        for t in range(start,length):
            b,r=assigned[root((p,t))]; dest=b^(r%2)^phase; assert r<len(piles[b]); c=piles[b].pop(r)
            piles[dest].insert(0,c); row.append(c); ops.append([b,r]); pp.append(dest)
            assert min(map(len,piles))>=17
        rows.append(row); inputs.append(ops); posttruth.extend(pp)
    truth+=posttruth; s=system(rows,83,start,phase,WORDS)
    assert len(truth)==len(s['variables']) and all(sum(truth[v] for v in e['variables'])%2==e['rhs'] for e in s['equations'])
    assert all(x!=y for row in rows for x,y in zip(row[start:],row[start+1:]))
    return dict(seed=seed,phase=phase,start=start,index=i,initial=initial,rows=rows,inputs=inputs,truth=truth,
                key_sha256=digest(initial),input_sha256=digest(inputs),source_sha256=digest(rows),system_sha256=digest(s),
                generation=dict(status=solver.status_name(status),seconds=solver.wall_time,workers=16,seed=seed,balance_bound=24),result=eliminate(s))

def tiny():
    out=[]
    for n in (3,4):
        for phase in (0,1):
            count=0
            for order in itertools.permutations(range(n)):
                for split in range(n+1):
                    initial=[list(order[:split]),list(order[split:])]; initial_bank=[int(c not in initial[0]) for c in range(n)]
                    for word in itertools.product(range(n),repeat=3):
                        piles=[rr[:] for rr in initial]; eyes=[]; posts=[]; ops=[]
                        for c in word:
                            b=int(c not in piles[0]); r=piles[b].index(c); dest=b^(r%2)^phase
                            if c in eyes:
                                previous=len(eyes)-1-eyes[::-1].index(c); recent=set(eyes[previous+1:]); m=len(recent)%2
                                lastbank=[posts[len(eyes)-1-eyes[::-1].index(d)] for d in recent]
                                assert r==sum(d in piles[b] for d in recent)
                                assert (dest^((1^m)*b)^(sum(lastbank)%2))==m^phase
                            piles[b].pop(r); piles[dest].insert(0,c); eyes.append(c); posts.append(dest); ops.append((b,r))
                        for b,r in ops[::-1]: piles[b].insert(r,piles[b^(r%2)^phase].pop(0))
                        assert piles==initial; count+=1
            out.append(dict(n=n,phase=phase,traces=count))
    return out

def main():
    small=tiny(); matrices=matrix_controls(); print('tiny and64 matrix controls PASS',flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in NAMES]; assert sum(map(len,rows))==1036
    controls=[source(phase,start,i,list(map(len,rows))) for phase in (0,1) for start in range(3) for i in range(4)]
    assert all(c['result']['sat'] for c in controls); print('24 physical controls PASS',flush=True)
    cases=[]
    for phase in (0,1):
        for start in range(3):
            for mask in (0,7,3,5,6,1,2,4):
                words=[WORDS[w] for w in range(3) if mask&(1<<w)]; s=system(rows,83,start,phase,words); r=eliminate(s)
                cases.append(dict(phase=phase,start=start,mask=mask,system=s,system_sha256=digest(s),result=r))
    out=dict(tiny=small,matrix_controls=matrices,controls=controls,cases=cases,
             hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__)]})
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps([dict(phase=c['phase'],start=c['start'],mask=c['mask'],sat=c['result']['sat'],rank=c['result'].get('rank'),dimension=c['result'].get('dimension'),contradiction_rows=len(c['result'].get('contradiction',[]))) for c in cases]))

if __name__=='__main__': main()
