import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']; WORDS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34)]
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def destination(gate,b,r): return [int((u,v)==tuple(gate)) for u,v in itertools.product(range(2),repeat=2)][2*b+r%2]

def decode(row,key,n,gate):
    assert sorted(key[0]+key[1])==list(range(n))
    bank=[int(c not in key[0]) for c in range(n)]; pos=[key[bank[c]].index(c) for c in range(n)]; codes=[]
    for c in row:
        b,r=bank[c],pos[c]; codes.append(n*b+r); dest=destination(gate,b,r)
        for d in range(n):
            if d==c: continue
            if bank[d]==b and pos[d]>r: pos[d]-=1
            if bank[d]==dest: pos[d]+=1
        bank[c]=dest; pos[c]=0
    return codes

def physical(rows,keys,codes,n,gate,words):
    assert len(keys)==len(rows)==len(codes) and all(set(k[0])==set(keys[0][0]) for k in keys)
    cells=0
    for row,key,ops in zip(rows,keys,codes):
        assert decode(row,key,n,gate)==ops and len(row)==len(ops)
        bank=[int(c not in key[0]) for c in range(n)]; pos=[key[bank[c]].index(c) for c in range(n)]; initial_bank=bank[:]; initial_pos=pos[:]
        for expected,code in zip(row,ops):
            b,r=divmod(code,n); selected=[c for c in range(n) if bank[c]==b and pos[c]==r]; assert selected==[expected]
            c=expected; dest=destination(gate,b,r)
            for d in range(n):
                if d==c: continue
                if bank[d]==b and pos[d]>r: pos[d]-=1
                if bank[d]==dest: pos[d]+=1
            bank[c]=dest; pos[c]=0; cells+=1
        for code in ops[::-1]:
            b,r=divmod(code,n); dest=destination(gate,b,r); c=next(c for c in range(n) if bank[c]==dest and pos[c]==0)
            for d in range(n):
                if d==c: continue
                if bank[d]==dest: pos[d]-=1
                if bank[d]==b and pos[d]>=r: pos[d]+=1
            bank[c]=b; pos[c]=r
        assert bank==initial_bank and pos==initial_pos
    for a,s,b,t,l in words: assert codes[a][s+1:s+l]==codes[b][t+1:t+l]
    return cells

def oracle(rows,n,words):
    partitions={}
    for order in itertools.permutations(range(n)):
        for split in range(n+1):
            key=[list(order[:split]),list(order[split:])]; partitions.setdefault(tuple(sorted(key[0])),[]).append(key)
    tried=0
    for gate in itertools.product(range(2),repeat=2):
        for choices in partitions.values():
            for keys in itertools.product(choices,repeat=len(rows)):
                tried+=1; codes=[decode(row,key,n,gate) for row,key in zip(rows,keys)]
                if all(codes[a][s+1:s+l]==codes[b][t+1:t+l] for a,s,b,t,l in words): return True,tried
    return False,tried

def check_fit(rows,r,n,words):
    assert r['input_sha256']==digest(rows) and r['hints']==0 and r['seed']==663 and r['workers']==(16 if n==83 else 1)
    if r['status'] in ('OPTIMAL','FEASIBLE'):
        assert len(r['gate'])==2 and all(v in (0,1) for v in r['gate'])
        assert r['key_freeze_sha256']==digest(dict(gate=r['gate'],keys=r['keys'])) and r['codes_sha256']==digest(r['codes'])
        assert r['initial_membership']==[int(c not in r['keys'][0][0]) for c in range(n)]
        assert r['support']==len({v for row in r['codes'] for v in row})
        return physical(rows,r['keys'],r['codes'],n,r['gate'],words)
    assert r['status'] in ('UNKNOWN','INFEASIBLE') and 'keys' not in r
    return 0

def source_check(s,lengths):
    assert s['seed']==663003 and s['gate']==[1,1]; rng=random.Random(663003); deck=rng.sample(range(83),83); initial=[deck[:41],deck[41:]]; assert initial==s['initial']
    assert digest(dict(gate=s['gate'],initial=initial))==s['key_sha256'] and digest(s['rows'])==s['source_sha256'] and digest(s['inputs'])==s['input_sha256']
    cells=[(p,t) for p,l in enumerate(lengths) for t in range(l)]; graph={c:set() for c in cells}
    for a,u,b,v,l in WORDS:
        for j in range(1,l): graph[a,u+j].add((b,v+j)); graph[b,v+j].add((a,u+j))
    ranks={}
    for c in cells:
        if c in ranks: continue
        rng.randrange(2); r=rng.randrange(1,9); ranks[c]=r; todo=[c]
        while todo:
            c=todo.pop()
            for d in graph[c]:
                if d not in ranks: ranks[d]=r; todo.append(d)
    codes=[]
    for p,ops in enumerate(s['inputs']):
        assert len(ops)==lengths[p]; delta=0
        for t,(b,r) in enumerate(ops):
            assert r==ranks[p,t]; delta+=b-destination(s['gate'],b,r); assert -24<=delta<=24
        codes.append([83*b+r for b,r in ops])
    count=physical(s['rows'],[initial for _ in lengths],codes,83,s['gate'],WORDS)
    for row in s['rows']: assert all(a!=b for a,b in zip(row,row[1:]))
    for a,u,b,v,l in WORDS:
        forward={}; inverse={}
        for x,y in zip(s['rows'][a][u+1:u+l],s['rows'][b][v+1:v+l]): assert forward.setdefault(x,y)==y and inverse.setdefault(y,x)==x
    g=s['generation']; assert g['workers']==16 and g['seed']==663003 and g['status'] in ('OPTIMAL','FEASIBLE')
    return count,len({c for row in codes for c in row})

def reconstruction():
    counts=[]
    for n in (3,4):
        for gate in itertools.product(range(2),repeat=2):
            count=0
            for bits in itertools.product(range(2),repeat=n):
                buckets=[[c for c in range(n) if bits[c]==b] for b in (0,1)]
                for left,right in itertools.product(itertools.permutations(buckets[0]),itertools.permutations(buckets[1])):
                    initial=[list(left),list(right)]
                    def walk(piles,ops,eyes,first):
                        nonlocal count
                        if len(ops)==3:
                            seen=set(eyes); rebuilt=[[c for c in range(n) if bits[c]==b and c not in seen] for b in (0,1)]
                            for c,b,r in first[::-1]: assert 0<=r<=len(rebuilt[b]); rebuilt[b].insert(r,c)
                            codes=[n*b+r for b,r in ops]; assert decode(eyes,rebuilt,n,gate)==codes
                            restored=[rr[:] for rr in piles]
                            for b,r in ops[::-1]: d=destination(gate,b,r); c=restored[d].pop(0); restored[b].insert(r,c)
                            assert restored==initial; count+=1; return
                        for b in (0,1):
                            for r,c in enumerate(piles[b]):
                                record=first[:]
                                if c not in eyes:
                                    relative=r-sum(d in set(eyes) for d in piles[b]); assert relative>=0; record.append((c,b,relative))
                                copied=[rr[:] for rr in piles]; copied[b]=copied[b][:r]+copied[b][r+1:]; d=destination(gate,b,r); copied[d]=[c]+copied[d]
                                walk(copied,ops+[(b,r)],eyes+[c],record)
                    walk(initial,[],[],[])
            counts.append(dict(n=n,gate=list(gate),traces=count))
    return counts

def gauge():
    covered=set()
    for u,v in itertools.product(range(2),repeat=2):
        mask=1<<(2*u+v); covered.add(mask)
        transformed=sum((1-((mask>>(2*(1-b)+q))&1))<<(2*b+q) for b,q in itertools.product(range(2),repeat=2))
        assert transformed.bit_count()==3; covered.add(transformed)
        for b,q in itertools.product(range(2),repeat=2): assert (transformed>>(2*(1-b)+q)&1)==(destination((u,v),b,q)^1)
    assert covered=={m for m in range(16) if m.bit_count()%2}
    return sorted(covered)

def main():
    receipt=json.loads((HERE/'result.json').read_bytes())
    for path,h in receipt['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    covered=gauge(); small=json.loads((HERE/'preflight.json').read_bytes()); counts=reconstruction(); assert counts==small['reconstruction']; tuples=cells=0
    for c in small['cases']:
        sat,tried=oracle(c['rows'],c['n'],c['words']); tuples+=tried; assert sat==c['expected']; cells+=check_fit(c['rows'],c['result'],c['n'],c['words']); assert ('keys' in c['result'])==sat
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in NAMES]; assert sum(map(len,rows))==1036
    src=json.loads((HERE/'source.json').read_bytes()); source_cells,planted_support=source_check(src,list(map(len,rows)))
    c=json.loads((HERE/'control.json').read_bytes()); r=c['result']; fitted=check_fit(src['rows'],r,83,WORDS); gate='keys' in r
    assert gate==c['gate_pass']==receipt['gate_pass']==receipt['target_admitted'] and not c['original_key_recovery_claimed']; assert r['status']!='INFEASIBLE'
    target=None
    if gate: target=json.loads((HERE/'target.json').read_bytes()); fitted+=check_fit(rows,target,83,WORDS)
    report=dict(status='PASS',canonical_nonlinear_gates=4,covered_truth_tables=covered,tiny_reconstruction_traces=sum(c['traces'] for c in counts),
                tiny_oracles=6,independent_key_gate_tuples=tuples,tiny_physical_cells=cells,source_cells=source_cells,returned_physical_cells=fitted,
                control_status=r['status'],control_gate=r.get('gate'),planted_gate=src['gate'],control_support=r.get('support'),planted_support=planted_support,
                target_status=target['status'] if target else None,native_target_infeasibility_independently_proved=False,
                original_key_or_gate_recovery_claimed=False,no_plaintext_claim=True,
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report))

if __name__=='__main__': main()
