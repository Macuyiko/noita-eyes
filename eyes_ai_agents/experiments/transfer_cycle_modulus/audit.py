import hashlib
import itertools
import json
import math
import random
from collections import deque
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
WORDS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34)]
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def equations(rows,start,words):
    return [dict(x=rows[a][s+j],y=rows[b][t+j],
                 delta=rows[a][start:s+j].count(rows[a][s+j])-rows[b][start:t+j].count(rows[b][t+j]),
                 word=w,left=[a,s+j],right=[b,t+j])
            for w,(a,s,b,t,l) in enumerate(words) for j in range(1,l)]

def check_components(edges,saved):
    adjacency=[[] for _ in range(83)]
    for e in edges:
        adjacency[e['x']].append((e['y'],e['delta'])); adjacency[e['y']].append((e['x'],-e['delta']))
    found=[]; potential={}
    for root in range(83):
        if root in potential: continue
        potential[root]=0; todo=deque([root]); members=[]
        while todo:
            c=todo.popleft(); members.append(c)
            for d,delta in adjacency[c]:
                if d not in potential: potential[d]=potential[c]+delta; todo.append(d)
        gcd=0
        for c in members:
            for d,delta in adjacency[c]: gcd=math.gcd(gcd,potential[d]-potential[c]-delta)
        found.append(dict(members=sorted(members),gcd=gcd))
    assert found==[dict(members=c['members'],gcd=c['gcd']) for c in saved]
    checks=0
    for component in saved:
        for cycle in component['cycles']+component['gcd_basis']:
            coeff={}; defect=0
            for j,sign in cycle['terms']:
                assert sign in (-1,1); e=edges[j]
                coeff[e['y']]=coeff.get(e['y'],0)+sign; coeff[e['x']]=coeff.get(e['x'],0)-sign
                defect+=sign*e['delta']
                assert e['x'] in component['members'] and e['y'] in component['members']
            assert not any(coeff.values()) and defect==cycle['defect']; checks+=1
        assert math.gcd(*(c['defect'] for c in component['gcd_basis']))==component['gcd']
    # Independently propagate phases modulo each k without using integer gcd.
    for k in range(2,84):
        phases={}; sat=True
        for root in range(83):
            if root in phases: continue
            phases[root]=0; todo=[root]
            while todo:
                c=todo.pop()
                for d,delta in adjacency[c]:
                    value=(phases[c]+delta)%k
                    if d in phases: sat &= phases[d]==value
                    else: phases[d]=value; todo.append(d)
        assert sat==all(c['gcd']%k==0 for c in saved)
    return checks

def source_check(s,lengths):
    k,start=s['k'],s['start']; assert s['seed']==657000+10*k+start
    rng=random.Random(s['seed']); deck=rng.sample(range(83),83); cuts=[83*b//k for b in range(k+1)]
    initial=[deck[cuts[b]:cuts[b+1]] for b in range(k)]; assert initial==s['initial']
    assert digest(initial)==s['key_sha256'] and digest(s['rows'])==s['source_sha256'] and digest(s['inputs'])==s['input_sha256']
    cells=[(p,t) for p,length in enumerate(lengths) for t in range(start,length)]; graph={c:set() for c in cells}
    for a,u,b,v,l in WORDS:
        for j in range(1,l): graph[a,u+j].add((b,v+j)); graph[b,v+j].add((a,u+j))
    rank={}
    for c in cells:
        if c in rank: continue
        rng.randrange(k); r=rng.randrange(1,4); todo=[c]; rank[c]=r
        while todo:
            v=todo.pop()
            for d in graph[v]:
                if d not in rank: rank[d]=r; todo.append(d)
    initial_bank=[next(b for b in range(k) if c in initial[b]) for c in range(83)]; checked=0
    for p,(row,ops) in enumerate(zip(s['rows'],s['inputs'])):
        assert row[:start]==[rng.randrange(83) for _ in range(start)]
        assert len(row)==lengths[p] and len(ops)==lengths[p]-start
        bank=initial_bank[:]; pos=[initial[bank[c]].index(c) for c in range(83)]
        for t,(b,r) in enumerate(ops,start):
            c=row[t]; assert r==rank[p,t] and bank[c]==b and pos[c]==r
            assert b==(initial_bank[c]+row[start:t].count(c))%k
            dest=(b+1)%k
            for d in range(83):
                if d==c: continue
                if bank[d]==b and pos[d]>r: pos[d]-=1
                elif bank[d]==dest: pos[d]+=1
            bank[c]=dest; pos[c]=0; assert min(bank.count(j) for j in range(k))>=4; checked+=1
        for b in range(k): assert sorted(pos[c] for c in range(83) if bank[c]==b)==list(range(bank.count(b)))
        assert all(x!=y for x,y in zip(row[start:],row[start+1:]))
    for a,u,b,v,l in WORDS:
        assert s['inputs'][a][u+1-start:u+l-start]==s['inputs'][b][v+1-start:v+l-start]
        mapping={}; inverse={}
        for x,y in zip(s['rows'][a][u+1:u+l],s['rows'][b][v+1:v+l]):
            assert mapping.setdefault(x,y)==y and inverse.setdefault(y,x)==x
    edges=equations(s['rows'],start,WORDS)
    assert all((initial_bank[e['y']]-initial_bank[e['x']]-e['delta'])%k==0 for e in edges)
    checks=check_components(edges,s['analysis']); assert all(c['gcd']%k==0 for c in s['analysis'])
    g=s['generation']; assert g['workers']==16 and g['seed']==s['seed'] and g['min_size']==4 and g['status'] in ('OPTIMAL','FEASIBLE')
    return checked,checks

def tiny():
    out=[]
    for n in (3,4):
        for k in (2,3):
            count=0
            for assignment in itertools.product(range(k),repeat=n):
                buckets=[[c for c in range(n) if assignment[c]==b] for b in range(k)]
                for orders in itertools.product(*(itertools.permutations(rr) for rr in buckets)):
                    initial=[list(rr) for rr in orders]
                    for f in itertools.permutations(range(k)):
                        def walk(piles,ops,eyes):
                            nonlocal count
                            if len(ops)==3:
                                restored=[rr[:] for rr in piles]
                                for b,r in ops[::-1]:
                                    c=restored[f[b]][0]; restored[f[b]]=restored[f[b]][1:]; restored[b].insert(r,c)
                                assert restored==initial; count+=1; return
                            for b in range(k):
                                for r,c in enumerate(piles[b]):
                                    expected=assignment[c]
                                    for _ in range(eyes.count(c)): expected=f[expected]
                                    assert expected==b
                                    if f[b]==b and c in eyes:
                                        previous=max(j for j,v in enumerate(eyes) if v==c)
                                        assert r==sum(d in piles[b] for d in set(eyes[previous+1:]))
                                    new=[rr[:] for rr in piles]; new[b]=new[b][:r]+new[b][r+1:]; new[f[b]]=[c]+new[f[b]]
                                    walk(new,ops+[(b,r)],eyes+[c])
                        walk(initial,[],[])
            out.append(dict(n=n,k=k,traces=count))
    return out

def main():
    result=json.loads((HERE/'result.json').read_bytes())
    for path,h in result['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    assert tiny()==result['tiny']; full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in NAMES]
    assert sum(map(len,rows))==1036; cells=cycles=0
    assert [(s['k'],s['start']) for s in result['controls']]==list(itertools.product((3,4,5),range(3)))
    for s in result['controls']:
        a,b=source_check(s,list(map(len,rows))); cells+=a; cycles+=b
    certificates=[]
    for case in result['cases']:
        start,mask=case['start'],case['mask']; words=[WORDS[w] for w in range(3) if mask&(1<<w)]
        edges=equations(rows,start,words); assert edges==case['equations']; cycles+=check_components(edges,case['components'])
        if mask!=7:
            assert all(c['gcd']==0 for c in case['components']); continue
        comp=next(c for c in case['components'] if 64 in c['members']); assert comp['gcd']==1 and len(comp['members'])==68 and 57 in comp['members']
        rank=case['rank_check']; records=[]
        for t in (47,82):
            c=rows[2][t]; prev=max(j for j in range(start,t) if rows[2][j]==c); between=sorted(set(rows[2][prev+1:t]))
            records.append(dict(position=t,eye=c,previous=prev,between=between,all_in_component=set(between)<=set(comp['members']),rank=len(between)))
        assert records==rank['records'] and rank['forced_same_fixed_pile'] and rank['contradiction']
        assert all(r['all_in_component'] for r in records) and [r['rank'] for r in records]==[12,38]
        # Verify these sites actually are tied inputs, rather than a supplied crib.
        assert any(e['left']==[2,47] and e['right']==[2,82] for e in edges)
        certificates.append(dict(start=start,component=comp['members'],gcd_basis=comp['gcd_basis'],rank_pair=[12,38]))
    assert len(result['cases'])==21 and len(certificates)==3
    report=dict(status='PASS',tiny_traces=sum(c['traces'] for c in result['tiny']),controls=9,source_cells=cells,
                signed_cycle_certificates_checked=cycles,target_cases=21,moduli_per_case=82,
                fixed_pile_certificates=certificates,no_key_or_plaintext=True,
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report))

if __name__=='__main__': main()
