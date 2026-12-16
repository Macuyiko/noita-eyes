import hashlib
import importlib.util
import itertools
import json
import random
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
VERIFIER=ROOT/'experiments/rank_routed_certificate/audit.py'
spec=importlib.util.spec_from_file_location('independent_integer_proof',VERIFIER); V=importlib.util.module_from_spec(spec); spec.loader.exec_module(V)
WORDS=V.A.WORDS; NAMES=V.A.NAMES
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def destination(code,bank,rank):
    table=[((code//4)*b)^(((code//2)%2)*p)^(code%2) for b,p in itertools.product(range(2),repeat=2)]
    return table[2*bank+rank%2]

def system(rows,code):
    a,s,c=code//4,(code//2)%2,code%2
    names=[['initial',v] for v in range(83)]+[['post',p,t] for p,row in enumerate(rows) for t in range(len(row))]
    post={tuple(v[1:]):j for j,v in enumerate(names) if v[0]=='post'}; equations=[]; before={}
    def add(vs,rhs,kind,coordinates):
        counter=Counter(vs); equations.append(dict(variables=sorted(v for v,n in counter.items() if n%2),rhs=rhs,kind=kind,coordinates=coordinates))
    for p,row in enumerate(rows):
        for t,v in enumerate(row):
            prior=[j for j in range(t) if row[j]==v]; bank=post[p,prior[-1]] if prior else v; before[p,t]=bank
            if not s: add([post[p,t]]+([bank] if a else []),c,'update',[p,t])
            elif prior:
                prev=prior[-1]; recent=set(row[prev+1:t]); vs=[post[p,t]]+([bank] if a else [])
                for d in recent:
                    last=max(j for j in range(t) if row[j]==d); vs.extend([bank,post[p,last]])
                add(vs,len(recent)%2^c,'repeat',[p,t,prev])
    for w,(p,u,q,v,l) in enumerate(WORDS):
        for j in range(1,l):
            add([before[p,u+j],before[q,v+j]],0,'equal_before',[w,p,u+j,q,v+j])
            add([post[p,u+j],post[q,v+j]],0,'equal_after',[w,p,u+j,q,v+j])
    model=dict(variables=names,equations=equations); ints=V.integers(rows,WORDS,model)
    for j,e in enumerate(ints): add([v for v,c in e['coefficients'] if c%2],e['rhs']%2,'integer_mod2',[j])
    return model,ints

def physical(s,lengths):
    code=s['id']; assert s['seed']==662000+code
    rng=random.Random(s['seed']); deck=rng.sample(range(83),83); initial=[deck[:41],deck[41:]]; assert initial==s['initial']
    assert digest(initial)==s['key_sha256'] and digest(s['rows'])==s['source_sha256'] and digest(s['inputs'])==s['input_sha256']
    cells=[(p,t) for p,l in enumerate(lengths) for t in range(l)]; graph={v:set() for v in cells}
    for p,u,q,v,l in WORDS:
        for j in range(1,l): graph[p,u+j].add((q,v+j)); graph[q,v+j].add((p,u+j))
    ranks={}
    for v in cells:
        if v in ranks: continue
        rng.randrange(2); r=rng.randrange(1,9); ranks[v]=r; todo=[v]
        while todo:
            c=todo.pop()
            for d in graph[c]:
                if d not in ranks: ranks[d]=r; todo.append(d)
    membership=[int(v not in initial[0]) for v in range(83)]; truth=membership[:]; count=0
    for p,(row,ops) in enumerate(zip(s['rows'],s['inputs'])):
        assert len(row)==lengths[p] and len(ops)==lengths[p]
        bank=membership[:]; pos=[initial[bank[v]].index(v) for v in range(83)]
        for t,(b,r) in enumerate(ops):
            v=row[t]; assert r==ranks[p,t] and bank[v]==b and pos[v]==r; dest=destination(code,b,r)
            for d in range(83):
                if d==v: continue
                if bank[d]==b and pos[d]>r: pos[d]-=1
                if bank[d]==dest: pos[d]+=1
            bank[v]=dest; pos[v]=0; truth.append(dest); count+=1
            assert min(bank.count(b) for b in range(2))>=17
        for b in range(2): assert sorted(pos[v] for v in range(83) if bank[v]==b)==list(range(bank.count(b)))
        assert all(a!=b for a,b in zip(row,row[1:]))
    assert truth==s['truth']
    for p,u,q,v,l in WORDS:
        assert s['inputs'][p][u+1:u+l]==s['inputs'][q][v+1:v+l]
        forward={}; backward={}
        for x,y in zip(s['rows'][p][u+1:u+l],s['rows'][q][v+1:v+l]):
            assert forward.setdefault(x,y)==y and backward.setdefault(y,x)==x
    model,ints=system(s['rows'],code); V.verify(model,ints,s['proof'],truth)
    g=s['generation']; assert g['workers']==16 and g['seed']==s['seed'] and g['status'] in ('OPTIMAL','FEASIBLE')
    return count

def tiny():
    out=[]
    for n in (3,4):
        for code in range(8):
            count=0
            for membership in itertools.product(range(2),repeat=n):
                buckets=[[v for v in range(n) if membership[v]==b] for b in range(2)]
                for left,right in itertools.product(itertools.permutations(buckets[0]),itertools.permutations(buckets[1])):
                    initial=[list(left),list(right)]
                    def walk(piles,ops,eyes,posts):
                        nonlocal count
                        if len(ops)==3:
                            restored=[r[:] for r in piles]
                            for b,r in reversed(ops):
                                d=destination(code,b,r); v=restored[d][0]; restored[d]=restored[d][1:]; restored[b].insert(r,v)
                            assert restored==initial; count+=1; return
                        for b in range(2):
                            for r,v in enumerate(piles[b]):
                                dest=destination(code,b,r); a,s,c=code//4,code//2%2,code%2
                                assert destination(code^(a^1),b^1,r)==dest^1
                                if v in eyes:
                                    prev=max(j for j,x in enumerate(eyes) if x==v); recent=set(eyes[prev+1:])
                                    assert r==len(recent&set(piles[b]))
                                    if s:
                                        rank_parity=0
                                        for d in recent: rank_parity^=int(posts[max(j for j,x in enumerate(eyes) if x==d)]==b)
                                        assert dest==(a*b)^rank_parity^c
                                copied=[r[:] for r in piles]; copied[b]=copied[b][:r]+copied[b][r+1:]; copied[dest]=[v]+copied[dest]
                                walk(copied,ops+[(b,r)],eyes+[v],posts+[dest])
                    walk(initial,[],[],[])
            out.append(dict(n=n,id=code,traces=count))
    return out

def main():
    result=json.loads((HERE/'result.json').read_bytes())
    for path,h in result['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    assert tiny()==result['tiny']; assert result['canonical_ids']==[0,2,4,5,6,7] and result['gauge_pairs']==[[0,1],[2,3]]
    for a in range(2):
        for s in range(2):
            for c in range(2):
                for b,p in itertools.product(range(2),repeat=2):
                    assert destination(4*a+2*s+(c^a^1),b^1,p)==destination(4*a+2*s+c,b,p)^1
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in NAMES]; assert sum(map(len,rows))==1036
    assert [s['id'] for s in result['controls']]==result['canonical_ids']; cells=sum(physical(s,list(map(len,rows))) for s in result['controls'])
    summaries=[]
    for case in result['cases']:
        model,ints=system(rows,case['id']); assert model==case['model'] and json.loads(json.dumps(ints))==case['integers']
        final=V.verify(model,ints,case['proof']); assert case['proof']['status']=='UNSAT'
        summaries.append(dict(id=case['id'],kind=case['proof']['kind'],rounds=case['proof']['rounds'],aliases=len(case['proof']['steps']),final=final))
    assert [c['id'] for c in summaries]==result['canonical_ids']
    report=dict(status='PASS',all_eight_affine_maps_conditionally_excluded=True,canonical_cases=6,
                scope='raw0 shared membership threeprimary trimmed words no alphabet/initialorder bound',
                tiny_physical_traces=sum(c['traces'] for c in result['tiny']),fresh_controls=6,source_cells=cells,
                proofs=summaries,native_target_solver_invoked=False,no_key_or_plaintext=True,
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                independent_verifier_sha256=hashlib.sha256(VERIFIER.read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report))

if __name__=='__main__': main()
