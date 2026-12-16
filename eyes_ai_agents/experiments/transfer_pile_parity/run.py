import hashlib
import itertools
import json
import random
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
WORDS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34)]
def digest(value): return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def equations(rows,start,words=WORDS):
    parities=[]
    for row in rows:
        seen={}; trace={}
        for t in range(start,len(row)):
            c=row[t]; trace[t]=seen.get(c,0); seen[c]=1-seen.get(c,0)
        parities.append(trace)
    out=[]
    for w,(a,s,b,t,l) in enumerate(words):
        for k in range(1,l):
            x,y=rows[a][s+k],rows[b][t+k]
            out.append(dict(x=x,y=y,bit=parities[a][s+k]^parities[b][t+k],
                            word=w,left=[a,s+k],right=[b,t+k]))
    return out

def solve(edges,n):
    graph={c:[] for c in range(n)}
    for i,e in enumerate(edges):
        x,y,bit=e['x'],e['y'],e['bit']; todo=[(x,0,[])]; seen={x}
        found=None
        while todo:
            c,v,path=todo.pop()
            if c==y: found=(v,path); break
            for d,w,j in graph[c]:
                if d not in seen: seen.add(d); todo.append((d,v^w,path+[j]))
        if found is not None:
            if found[0]!=bit: return dict(sat=False,cycle=found[1]+[i])
        else:
            graph[x].append((y,bit,i)); graph[y].append((x,bit,i))
    assignment=[None]*n; components=0
    for x in range(n):
        if assignment[x] is not None: continue
        components+=1; assignment[x]=0; todo=[x]
        while todo:
            c=todo.pop()
            for d,bit,_ in graph[c]:
                if assignment[d] is None: assignment[d]=assignment[c]^bit; todo.append(d)
    assert all(assignment[e['x']]^assignment[e['y']]==e['bit'] for e in edges)
    return dict(sat=True,initial_membership=assignment,components=components)

def source(seed,start,lengths):
    rng=random.Random(seed); deck=rng.sample(range(83),83); initial=[deck[:41],deck[41:]]
    cells=[(p,t) for p,length in enumerate(lengths) for t in range(start,length)]; parent={c:c for c in cells}
    def root(c):
        while parent[c]!=c: parent[c]=parent[parent[c]]; c=parent[c]
        return c
    for a,s,b,t,l in WORDS:
        for k in range(1,l):
            x,y=root((a,s+k)),root((b,t+k)); parent[max(x,y)]=min(x,y)
    palette=list(itertools.product(range(2),range(1,9))); assigned={}
    for c in cells:
        r=root(c)
        if r not in assigned: assigned[r]=rng.choice(palette)
    generation=cp_model.CpModel(); bank={c:generation.new_bool_var(f'bank{c}') for c in sorted(assigned)}
    for c,(b,r) in assigned.items(): generation.add_hint(bank[c],b)
    for p,length in enumerate(lengths):
        for t in range(start,length):
            balance=sum(2*bank[root((p,j))]-1 for j in range(start,t+1))
            generation.add(balance>=-24); generation.add(balance<=24)
    solver=cp_model.CpSolver(); solver.parameters.num_workers=16; solver.parameters.random_seed=seed
    solver.parameters.max_time_in_seconds=10; solver.parameters.stop_after_first_solution=True
    status=solver.solve(generation); assert status in (cp_model.FEASIBLE,cp_model.OPTIMAL),'source generation failed; no target admission'
    assigned={c:(solver.value(bank[c]),r) for c,(_,r) in assigned.items()}
    inputs=[]; rows=[]
    for p,length in enumerate(lengths):
        piles=[rr[:] for rr in initial]; row=[rng.randrange(83) for _ in range(start)]; ops=[]
        for t in range(start,length):
            b,r=assigned[root((p,t))]; assert r<len(piles[b]),('invalid source; no resampling',seed,start,p,t)
            c=piles[b].pop(r); row.append(c); piles[1-b].insert(0,c); ops.append([b,r])
        inputs.append(ops); rows.append(row)
    bits=[0 if c in initial[0] else 1 for c in range(83)]; edges=equations(rows,start)
    assert all(bits[e['x']]^bits[e['y']]==e['bit'] for e in edges)
    assert all(x!=y for row in rows for x,y in zip(row[start:],row[start+1:]))
    return dict(seed=seed,start=start,initial=initial,rows=rows,inputs=inputs,
                key_sha256=digest(initial),input_sha256=digest(inputs),source_sha256=digest(rows),
                generation=dict(status=solver.status_name(status),workers=16,seed=seed,seconds=solver.wall_time,balance_bound=24),check=solve(edges,83))

def tiny():
    counts={}; steps=0
    for n in (3,4):
        count=0
        for order in itertools.permutations(range(n)):
            for split in range(n+1):
                initial=[list(order[:split]),list(order[split:])]; bits=[0 if c in initial[0] else 1 for c in range(n)]
                def walk(piles,ops,eyes):
                    nonlocal count,steps
                    if len(ops)==3:
                        reverse=[rr[:] for rr in piles]
                        for b,r in reversed(ops): reverse[b].insert(r,reverse[1-b].pop(0))
                        assert reverse==initial; count+=1; return
                    for b in range(2):
                        for r,c in enumerate(piles[b]):
                            assert b==bits[c]^(eyes.count(c)%2)
                            if c in eyes:
                                last=len(eyes)-1-eyes[::-1].index(c); recent=set(eyes[last+1:]); expected=0
                                for d in recent:
                                    current=bits[d]^(eyes.count(d)%2)
                                    expected+=current==b
                                assert r==expected
                            new=[rr[:] for rr in piles]; new[b].pop(r); new[1-b].insert(0,c); steps+=1
                            walk(new,ops+[(b,r)],eyes+[c])
                walk(initial,[],[])
        counts[str(n)]=count
    return dict(traces=counts,steps=steps)

def main():
    small=tiny(); print('tiny',small,flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in NAMES]; assert sum(map(len,rows))==1036
    controls=[source(seed,start,list(map(len,rows))) for start in range(3) for seed in range(656000,656008)]
    assert all(c['check']['sat'] for c in controls); print('24 controls PASS',flush=True)
    cases=[]
    for start in range(3):
        for mask in (7,3,5,6,1,2,4):
            selected=[WORDS[w] for w in range(3) if mask&(1<<w)]
            edges=equations(rows,start,selected); result=solve(edges,83)
            cases.append(dict(start=start,word_mask=mask,equations=edges,result=result))
    out=dict(tiny=small,controls=controls,cases=cases,coordinates='zero-based header-inclusive half-open',
             hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'GENERATION_CORRECTION.md',HERE/'original_run.py',HERE/'abort.json',Path(__file__)]})
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps([dict(start=c['start'],mask=c['word_mask'],sat=c['result']['sat'],cycle=c['result'].get('cycle')) for c in cases]))

if __name__=='__main__': main()
