import hashlib
import itertools
import json
import math
import random
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
WORDS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34)]
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def equations(rows,start,words=WORDS):
    traces=[]
    for row in rows:
        counts={}; trace={}
        for t in range(start,len(row)):
            c=row[t]; trace[t]=counts.get(c,0); counts[c]=counts.get(c,0)+1
        traces.append(trace)
    return [dict(x=rows[a][s+j],y=rows[b][t+j],delta=traces[a][s+j]-traces[b][t+j],
                 word=w,left=[a,s+j],right=[b,t+j])
            for w,(a,s,b,t,l) in enumerate(words) for j in range(1,l)]

def analyze(edges,n=83):
    graph=[[] for _ in range(n)]; cycles=[]
    for i,e in enumerate(edges):
        x,y=e['x'],e['y']; todo=[(x,0,[])]; seen={x}; found=None
        while todo:
            c,value,path=todo.pop()
            if c==y: found=(value,path); break
            for d,delta,j,sign in graph[c]:
                if d not in seen: seen.add(d); todo.append((d,value+delta,path+[[j,sign]]))
        if found is None:
            graph[x].append((y,e['delta'],i,1)); graph[y].append((x,-e['delta'],i,-1))
        else:
            cycles.append(dict(vertex=x,defect=found[0]-e['delta'],terms=found[1]+[[i,-1]]))
    components=[]; seen=set()
    for root in range(n):
        if root in seen: continue
        members=[]; todo=[root]; seen.add(root)
        while todo:
            c=todo.pop(); members.append(c)
            for d,_,_,_ in graph[c]:
                if d not in seen: seen.add(d); todo.append(d)
        members.sort(); selected=[c for c in cycles if c['vertex'] in members]; gcd=0; basis=[]
        for c in selected:
            new=math.gcd(gcd,c['defect'])
            if new!=gcd: basis.append(c); gcd=new
        components.append(dict(members=members,gcd=gcd,cycles=selected,gcd_basis=basis))
    return components

def source(k,start,lengths):
    seed=657000+10*k+start; rng=random.Random(seed); deck=rng.sample(range(83),83)
    cuts=[83*b//k for b in range(k+1)]; initial=[deck[cuts[b]:cuts[b+1]] for b in range(k)]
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
        if r not in draws: draws[r]=(rng.randrange(k),rng.randrange(1,4))
    model=cp_model.CpModel(); bank={c:[model.new_bool_var(f'b{c}_{j}') for j in range(k)] for c in draws}
    for c,(b,_) in draws.items():
        model.add_exactly_one(bank[c])
        for j in range(k): model.add_hint(bank[c][j],int(j==b))
    for p,length in enumerate(lengths):
        totals=[0]*k
        for t in range(start,length):
            c=root((p,t)); totals=[totals[b]+bank[c][b] for b in range(k)]
            for b in range(k): model.add(len(initial[b])+totals[(b-1)%k]-totals[b]>=4)
    solver=cp_model.CpSolver(); solver.parameters.num_workers=16; solver.parameters.random_seed=seed
    solver.parameters.max_time_in_seconds=10; solver.parameters.stop_after_first_solution=True
    status=solver.solve(model); assert status in (cp_model.OPTIMAL,cp_model.FEASIBLE),'generation failed; target unrun'
    assigned={c:(next(b for b in range(k) if solver.value(bank[c][b])),r) for c,(_,r) in draws.items()}
    rows=[]; inputs=[]
    for p,length in enumerate(lengths):
        piles=[rr[:] for rr in initial]; row=[rng.randrange(83) for _ in range(start)]; ops=[]
        for t in range(start,length):
            b,r=assigned[root((p,t))]; assert r<len(piles[b]); c=piles[b].pop(r)
            piles[(b+1)%k].insert(0,c); row.append(c); ops.append([b,r])
            assert min(map(len,piles))>=4
        rows.append(row); inputs.append(ops)
    phases=[next(b for b in range(k) if c in initial[b]) for c in range(83)]; edges=equations(rows,start)
    assert all((phases[e['y']]-phases[e['x']]-e['delta'])%k==0 for e in edges)
    analysis=analyze(edges); assert all(c['gcd']%k==0 for c in analysis)
    assert all(x!=y for row in rows for x,y in zip(row[start:],row[start+1:]))
    return dict(k=k,start=start,seed=seed,initial=initial,rows=rows,inputs=inputs,analysis=analysis,
                generation=dict(status=solver.status_name(status),seconds=solver.wall_time,workers=16,seed=seed,min_size=4),
                source_sha256=digest(rows),input_sha256=digest(inputs),key_sha256=digest(initial))

def compositions(n,k):
    if k==1: yield (n,); return
    for i in range(n+1):
        for rest in compositions(n-i,k-1): yield (i,)+rest

def tiny():
    cases=[]
    for n in (3,4):
        for k in (2,3):
            traces=0
            for order in itertools.permutations(range(n)):
                for sizes in compositions(n,k):
                    cuts=[0]
                    for s in sizes: cuts.append(cuts[-1]+s)
                    initial=[list(order[cuts[b]:cuts[b+1]]) for b in range(k)]
                    initial_bank=[next(b for b in range(k) if c in initial[b]) for c in range(n)]
                    for f in itertools.permutations(range(k)):
                        for word in itertools.product(range(n),repeat=3):
                            piles=[rr[:] for rr in initial]; seen=[]; ops=[]
                            for c in word:
                                b=next(b for b in range(k) if c in piles[b]); r=piles[b].index(c); expected=initial_bank[c]
                                for _ in range(seen.count(c)): expected=f[expected]
                                assert expected==b
                                if f[b]==b and c in seen:
                                    prev=len(seen)-1-seen[::-1].index(c)
                                    assert r==len(set(seen[prev+1:])&set(piles[b]))
                                piles[b].pop(r); piles[f[b]].insert(0,c); ops.append((b,r)); seen.append(c)
                            for b,r in reversed(ops): piles[b].insert(r,piles[f[b]].pop(0))
                            assert piles==initial; traces+=1
            cases.append(dict(n=n,k=k,traces=traces))
    return cases

def rank_check(rows,components,start):
    component=next(c for c in components if 64 in c['members']); members=set(component['members'])
    result=dict(component_size=len(members),gcd=component['gcd'],forced_same_fixed_pile=57 in members and component['gcd']==1)
    if not result['forced_same_fixed_pile']: return result
    row=rows[2]; sites=[47,82]; records=[]
    for t in sites:
        previous=max(j for j in range(start,t) if row[j]==row[t]); between=sorted(set(row[previous+1:t]))
        records.append(dict(position=t,eye=row[t],previous=previous,between=between,all_in_component=set(between)<=members,rank=len(between)))
    result.update(records=records,contradiction=all(r['all_in_component'] for r in records) and records[0]['rank']!=records[1]['rank'])
    return result

def main():
    small=tiny(); print('tiny',small,flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in NAMES]; assert sum(map(len,rows))==1036
    controls=[source(k,start,list(map(len,rows))) for k in (3,4,5) for start in range(3)]; print('9 controls PASS',flush=True)
    cases=[]
    for start in range(3):
        for mask in (7,3,5,6,1,2,4):
            words=[WORDS[w] for w in range(3) if mask&(1<<w)]; edges=equations(rows,start,words); components=analyze(edges)
            c=dict(start=start,mask=mask,equations=edges,components=components)
            if mask==7: c['rank_check']=rank_check(rows,components,start)
            cases.append(c)
    out=dict(tiny=small,controls=controls,cases=cases,
             hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__)]})
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps([dict(start=c['start'],mask=c['mask'],components=[dict(size=len(x['members']),gcd=x['gcd']) for x in c['components'] if len(x['members'])>1],rank_check=c.get('rank_check')) for c in cases]))

if __name__=='__main__': main()
