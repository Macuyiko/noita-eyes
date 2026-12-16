import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
WORDS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34)]
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def system(rows,start,phase,words):
    names=[['initial',c] for c in range(83)]+[['post',p,t] for p,row in enumerate(rows) for t in range(start,len(row))]
    post={(v[1],v[2]):j for j,v in enumerate(names) if v[0]=='post'}; out=[]
    def previous(p,t):
        locations=[j for j in range(start,t) if rows[p][j]==rows[p][t]]
        return max(locations) if locations else None
    def before(p,t):
        prev=previous(p,t); return rows[p][t] if prev is None else post[p,prev]
    def add(vs,rhs,kind,coordinates):
        coeff=Counter(vs); out.append(dict(variables=sorted(v for v,count in coeff.items() if count%2),rhs=rhs,kind=kind,coordinates=coordinates))
    for p,row in enumerate(rows):
        for t in range(start,len(row)):
            prev=previous(p,t)
            if prev is None: continue
            recent=sorted(set(row[prev+1:t])); m=len(recent)%2
            # Rank parity equals XOR of same-pile indicators. Each indicator
            # is 1 XOR the two current bank bits; include the update equation.
            vs=[post[p,t],before(p,t)]
            for d in recent:
                last=max(j for j in range(start,t) if row[j]==d)
                vs.extend([before(p,t),post[p,last]])
            add(vs,m^phase,'repeat',[p,t,prev])
    for w,(a,s,b,t,l) in enumerate(words):
        for j in range(1,l):
            add([before(a,s+j),before(b,t+j)],0,'equal_before',[w,a,s+j,b,t+j])
            add([post[a,s+j],post[b,t+j]],0,'equal_after',[w,a,s+j,b,t+j])
    return dict(variables=names,equations=out)

def verify(s,r):
    # Use lowest pivots, opposite to producer's highest-pivot elimination.
    basis={}; inconsistent=False
    for e in s['equations']:
        mask=sum(1<<v for v in e['variables']); rhs=e['rhs']
        while mask:
            pivot=mask&-mask
            if pivot not in basis: basis[pivot]=(mask,rhs); break
            a,b=basis[pivot]; mask^=a; rhs^=b
        if not mask and rhs: inconsistent=True
    assert r['sat']==(not inconsistent)
    if r['sat']:
        assert r['rank']==len(basis) and r['dimension']==len(s['variables'])-len(basis)
        bits=r['assignment']; assert len(bits)==len(s['variables']) and all(v in (0,1) for v in bits)
        assert all(sum(bits[v] for v in e['variables'])%2==e['rhs'] for e in s['equations'])
    else:
        coeff=Counter(); rhs=0
        for j in r['contradiction']:
            e=s['equations'][j]; coeff.update(e['variables']); rhs^=e['rhs']
        assert rhs==1 and all(v%2==0 for v in coeff.values())

def source_check(s,lengths):
    phase,start,i=s['phase'],s['start'],s['index']; assert s['seed']==658000+100*phase+10*start+i
    rng=random.Random(s['seed']); deck=rng.sample(range(83),83); initial=[deck[:41],deck[41:]]; assert initial==s['initial']
    assert digest(initial)==s['key_sha256'] and digest(s['inputs'])==s['input_sha256'] and digest(s['rows'])==s['source_sha256']
    cells=[(p,t) for p,length in enumerate(lengths) for t in range(start,length)]; graph={c:set() for c in cells}
    for a,u,b,v,l in WORDS:
        for j in range(1,l): graph[a,u+j].add((b,v+j)); graph[b,v+j].add((a,u+j))
    ranks={}
    for c in cells:
        if c in ranks: continue
        rng.randrange(2); r=rng.randrange(1,9); ranks[c]=r; todo=[c]
        while todo:
            v=todo.pop()
            for d in graph[v]:
                if d not in ranks: ranks[d]=r; todo.append(d)
    initial_bank=[int(c not in initial[0]) for c in range(83)]; truth=initial_bank[:]; cells_checked=0
    for p,(row,ops) in enumerate(zip(s['rows'],s['inputs'])):
        assert len(row)==lengths[p] and len(ops)==lengths[p]-start and row[:start]==[rng.randrange(83) for _ in range(start)]
        bank=initial_bank[:]; position=[initial[bank[c]].index(c) for c in range(83)]; balance=0
        for t,(b,r) in enumerate(ops,start):
            c=row[t]; assert r==ranks[p,t] and bank[c]==b and position[c]==r
            dest=b^(r%2)^phase; balance+=((r%2)^phase)*(2*b-1); assert -24<=balance<=24
            # Deletion shifts source successors; insertion shifts destination.
            for d in range(83):
                if d==c: continue
                if bank[d]==b and position[d]>r: position[d]-=1
                if bank[d]==dest: position[d]+=1
            bank[c]=dest; position[c]=0; truth.append(dest); cells_checked+=1
        for b in (0,1): assert sorted(position[c] for c in range(83) if bank[c]==b)==list(range(bank.count(b)))
        assert min(bank.count(b) for b in (0,1))>=17
        assert all(x!=y for x,y in zip(row[start:],row[start+1:]))
    assert truth==s['truth']
    for a,u,b,v,l in WORDS:
        assert s['inputs'][a][u+1-start:u+l-start]==s['inputs'][b][v+1-start:v+l-start]
        mapping={}; inverse={}
        for x,y in zip(s['rows'][a][u+1:u+l],s['rows'][b][v+1:v+l]):
            assert mapping.setdefault(x,y)==y and inverse.setdefault(y,x)==x
    model=system(s['rows'],start,phase,WORDS); assert digest(model)==s['system_sha256']
    assert all(sum(truth[v] for v in e['variables'])%2==e['rhs'] for e in model['equations']); verify(model,s['result'])
    g=s['generation']; assert g['workers']==16 and g['seed']==s['seed'] and g['balance_bound']==24 and g['status'] in ('OPTIMAL','FEASIBLE')
    return cells_checked

def tiny():
    out=[]
    for n in (3,4):
        for phase in (0,1):
            count=0
            for bits in itertools.product(range(2),repeat=n):
                buckets=[[c for c in range(n) if bits[c]==b] for b in (0,1)]
                for left,right in itertools.product(itertools.permutations(buckets[0]),itertools.permutations(buckets[1])):
                    initial=[list(left),list(right)]
                    def walk(piles,ops,eyes,posts):
                        nonlocal count
                        if len(ops)==3:
                            reverse=[rr[:] for rr in piles]
                            for b,r in reversed(ops):
                                dest=b^(r%2)^phase; c=reverse[dest][0]; reverse[dest]=reverse[dest][1:]; reverse[b].insert(r,c)
                            assert reverse==initial; count+=1; return
                        for b in (0,1):
                            for r,c in enumerate(piles[b]):
                                dest=b^(r%2)^phase
                                if c in eyes:
                                    prev=max(j for j,v in enumerate(eyes) if v==c); recent=set(eyes[prev+1:]); m=len(recent)%2
                                    parity=0
                                    for d in recent:
                                        last=max(j for j,v in enumerate(eyes) if v==d); parity^=int(posts[last]==b)
                                    assert parity==r%2 and r==len(recent&set(piles[b]))
                                    lhs=dest^((1^m)*b)
                                    for d in recent: lhs^=posts[max(j for j,v in enumerate(eyes) if v==d)]
                                    assert lhs==m^phase
                                new=[rr[:] for rr in piles]; new[b]=new[b][:r]+new[b][r+1:]; new[dest]=[c]+new[dest]
                                walk(new,ops+[(b,r)],eyes+[c],posts+[dest])
                    walk(initial,[],[],[])
            out.append(dict(n=n,phase=phase,traces=count))
    return out

def main():
    result=json.loads((HERE/'result.json').read_bytes())
    for path,h in result['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    assert tiny()==result['tiny']; matrix_count=0
    for c in result['matrix_controls']:
        s=c['system']; verify(s,c['result'])
        found=sum(all(sum(bits[v] for v in e['variables'])%2==e['rhs'] for e in s['equations']) for bits in itertools.product(range(2),repeat=len(s['variables'])))
        assert found==c['expected_solutions']; matrix_count+=1
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in NAMES]; assert sum(map(len,rows))==1036
    assert [(s['phase'],s['start'],s['index']) for s in result['controls']]==list(itertools.product(range(2),range(3),range(4)))
    source_cells=sum(source_check(s,list(map(len,rows))) for s in result['controls']); summaries=[]
    for c in result['cases']:
        words=[WORDS[w] for w in range(3) if c['mask']&(1<<w)]; model=system(rows,c['start'],c['phase'],words)
        assert model==c['system'] and digest(model)==c['system_sha256']; verify(model,c['result'])
        summaries.append(dict(phase=c['phase'],start=c['start'],mask=c['mask'],sat=c['result']['sat'],rank=c['result'].get('rank'),dimension=c['result'].get('dimension')))
    assert len(summaries)==48 and all(s['sat'] for s in summaries)
    reductions=[]
    for phase,start in itertools.product(range(2),range(3)):
        base=next(s for s in summaries if (s['phase'],s['start'],s['mask'])==(phase,start,0)); fullcase=next(s for s in summaries if (s['phase'],s['start'],s['mask'])==(phase,start,7))
        assert base['dimension']-fullcase['dimension']==fullcase['rank']-base['rank']==161
        reductions.append(dict(phase=phase,start=start,baseline_dimension=base['dimension'],all_ties_dimension=fullcase['dimension'],independent_added_constraints=161))
    report=dict(status='PASS',tiny_traces=sum(c['traces'] for c in result['tiny']),matrix_oracles=matrix_count,
                controls=24,source_cells=source_cells,target_systems=48,all_parity_relaxations_sat=True,
                reductions=reductions,no_physical_target_key_or_plaintext=True,
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report))

if __name__=='__main__': main()
