"""Necessary per-card return conditions for two involutive shuffle classes."""
from collections import defaultdict
from pathlib import Path
import hashlib, itertools, json, random
from ortools.sat.python import cp_model

ROOT=Path(__file__).resolve().parents[1]
def solve(row, objective, budget=10):
    model=cp_model.CpModel()
    n=len(row)
    b=[model.new_bool_var(f'b{i}') for i in range(n)]
    height=[model.new_int_var(-n,n,f'q{i}') for i in range(n)]
    model.add(height[0]==0)
    for i in range(n-1):
        model.add(height[i+1]==height[i]+(-1)**i*b[i])
    if objective=='switches':
        model.add(b[0]==0)
        costs=[]
        for i in range(1,n):
            x=model.new_bool_var(f's{i}')
            model.add(b[i]!=b[i-1]).only_enforce_if(x)
            model.add(b[i]==b[i-1]).only_enforce_if(x.Not())
            costs.append(x)
    else:
        costs=b
    prev=defaultdict(list)
    for j,c in enumerate(row):
        for i in prev[c]:
            delta=height[j]-height[i]
            if (j-i)%2:
                for k in (i,j):
                    model.add(delta!=(-1)**i*b[k])
            else:
                neq=model.new_bool_var(f'd{i}_{j}')
                model.add(b[i]!=b[j]).only_enforce_if(neq)
                model.add(b[i]==b[j]).only_enforce_if(neq.Not())
                model.add(delta!=0).only_enforce_if(neq)
        prev[c].append(j)
    model.minimize(sum(costs))
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=budget
    solver.parameters.num_search_workers=16 if n>15 else 1
    status=solver.solve(model)
    result={'status':solver.status_name(status),'lower':round(solver.best_objective_bound),'branches':solver.num_branches,'conflicts':solver.num_conflicts,'seconds':solver.wall_time}
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        b=[solver.value(x) for x in b]
        assert allowed(row,b)
        result.update(upper=round(solver.objective_value),word=''.join(map(str,b)))
    return result

def allowed(row,b):
    # Independent free-product reduction: erase adjacent equal generators.
    for i in range(len(row)):
        stack=[]
        for j in range(i+1,len(row)):
            x=b[j-1]
            if stack and stack[-1]==x:stack.pop()
            else:stack.append(x)
            if row[i]==row[j] and (stack==[b[i]] or stack==[b[j]] or (not stack and b[i]!=b[j])):return False
    return True

def plant(rng,n):
    moves=[]; classes=[]
    for group in range(2):
        order=list(range(83));rng.shuffle(order)
        perm=list(range(83))
        for a,b in zip(order[::2],order[1::2]):perm[a],perm[b]=b,a
        moves.append(perm)
    heads=set(rng.sample(range(83),37))
    for h in sorted(heads):
        ok=[g for g in range(2) if moves[g][h] not in heads]
        if ok:classes.append((h,rng.choice(ok)))
    deck=list(range(83));rng.shuffle(deck)
    row=[];word=[]
    for _ in range(n):
        h,g=rng.choice(classes)
        row.append(deck[h]);word.append(g)
        deck=[deck[x] for x in moves[g]]
    assert allowed(row,word) and all(a!=b for a,b in zip(row,row[1:]))
    return row,word

if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes()
    rows=json.loads(raw)['full']
    rng=random.Random(1473)
    for trial in range(24):
        row=rng.choices(range(5),k=8)
        words=[b for b in itertools.product((0,1),repeat=8) if allowed(row,b)]
        for obj in ['switches','minority']:
            value=solve(row,obj)
            if words:
                assert value['lower']==value['upper']==min(sum(x!=y for x,y in zip(w,w[1:])) if obj=='switches' else sum(w) for w in words)
            else:assert value['status']=='INFEASIBLE'
    plants=[plant(rng,len(r)) for r in rows.values()]
    out={'corpus_sha256':hashlib.sha256(raw).hexdigest(),'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'plant_sha256':hashlib.sha256(repr(plants).encode()).hexdigest(),'raw':'[0,n) per panel','tiny_oracles':24,'plants':len(plants),'panels':{}}
    dest=ROOT/'experiments/involution_schedule_bounds.json'
    for name,row in rows.items():
        out['panels'][name]={}
        for obj in ['switches','minority']:
            v=solve(row,obj)
            out['panels'][name][obj]=v
            print(name,obj,v['status'],v['lower'],v.get('upper'),flush=True)
        intervals=sorted((j,i) for j in range(len(row)) for i in range(j) if (j-i)%2 and row[i]==row[j])
        certificate=[]
        for j,i in intervals:
            if not certificate or i>=certificate[-1][1]:
                certificate.append([i,j])
        out['panels'][name]['odd_gap_packing']=certificate
        assert 2*len(certificate)==out['panels'][name]['switches']['upper']
        dest.write_text(json.dumps(out,indent=2))
