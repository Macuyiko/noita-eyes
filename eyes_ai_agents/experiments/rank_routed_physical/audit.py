import hashlib
import importlib.util
import itertools
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/rank_routed_piles/audit.py'
spec=importlib.util.spec_from_file_location('independent_rank_source_audit',HELPER); A=importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
WORDS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34)]
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def decode(row,key,n):
    assert sorted(key[0]+key[1])==list(range(n))
    bank=[int(c not in key[0]) for c in range(n)]; pos=[key[bank[c]].index(c) for c in range(n)]; ops=[]
    for c in row:
        b,r=bank[c],pos[c]; ops.append(n*b+r); dest=b^(r%2)
        for d in range(n):
            if d==c: continue
            if bank[d]==b and pos[d]>r: pos[d]-=1
            if bank[d]==dest: pos[d]+=1
        bank[c]=dest; pos[c]=0
    return ops

def physical(rows,keys,codes,n,cap,words):
    assert len(rows)==len(keys)==len(codes); partition=set(keys[0][0]); assert 0 in partition
    count=0
    for row,key,ops in zip(rows,keys,codes):
        assert set(key[0])==partition and decode(row,key,n)==ops
        bank=[int(c not in key[0]) for c in range(n)]; pos=[key[bank[c]].index(c) for c in range(n)]; original_bank=bank[:]; original_pos=pos[:]
        for expected,code in zip(row,ops):
            b,r=divmod(code,n); selected=[c for c in range(n) if bank[c]==b and pos[c]==r]
            assert selected==[expected]; c=selected[0]; dest=b^(r%2)
            for d in range(n):
                if d==c: continue
                if bank[d]==b and pos[d]>r: pos[d]-=1
                if bank[d]==dest: pos[d]+=1
            bank[c]=dest; pos[c]=0; count+=1
        for b in (0,1): assert sorted(pos[c] for c in range(n) if bank[c]==b)==list(range(bank.count(b)))
        for code in ops[::-1]:
            b,r=divmod(code,n); dest=b^(r%2); selected=[c for c in range(n) if bank[c]==dest and pos[c]==0]; assert len(selected)==1
            c=selected[0]
            for d in range(n):
                if d==c: continue
                if bank[d]==dest: pos[d]-=1
                if bank[d]==b and pos[d]>=r: pos[d]+=1
            bank[c]=b; pos[c]=r
        assert bank==original_bank and pos==original_pos
    assert len({c for rr in codes for c in rr})<=cap
    for a,s,b,t,l in words: assert codes[a][s+1:s+l]==codes[b][t+1:t+l]
    return count

def oracle(rows,n,cap,words):
    # Enumerate complete ordered-deck splits, then group by common membership.
    partitions={}
    for deck in itertools.permutations(range(n)):
        for split in range(n+1):
            key=[list(deck[:split]),list(deck[split:])]
            if 0 not in key[0]: continue
            partitions.setdefault(tuple(sorted(key[0])),[]).append(key)
    checked=0
    for choices in partitions.values():
        for keys in itertools.product(choices,repeat=len(rows)):
            checked+=1; codes=[decode(row,key,n) for row,key in zip(rows,keys)]
            if len({v for row in codes for v in row})<=cap and all(codes[a][s+1:s+l]==codes[b][t+1:t+l] for a,s,b,t,l in words):
                return True,checked
    return False,checked

def check_fit(rows,r,n,cap,words):
    assert r['input_sha256']==digest(rows) and r['cap']==cap and r['hints']==0 and r['seed']==659
    assert r['workers']==(16 if n==83 else 1)
    if r['status'] in ('OPTIMAL','FEASIBLE'):
        assert digest(r['keys'])==r['key_freeze_sha256'] and digest(r['codes'])==r['codes_sha256']
        assert r['initial_membership']==[int(c not in r['keys'][0][0]) for c in range(n)]
        assert len(r['palette'])==cap and sorted(set(r['palette']))==r['palette']
        support={v for row in r['codes'] for v in row}; assert support<=set(r['palette']) and len(support)==r['support']<=cap
        return physical(rows,r['keys'],r['codes'],n,cap,words)
    assert r['status'] in ('UNKNOWN','INFEASIBLE') and 'keys' not in r
    return 0

def reconstruction():
    counts={}; lehmer=0
    for n in (3,4):
        count=0
        for bits in itertools.product(range(2),repeat=n):
            buckets=[[c for c in range(n) if bits[c]==b] for b in (0,1)]
            for left,right in itertools.product(itertools.permutations(buckets[0]),itertools.permutations(buckets[1])):
                original=[list(left),list(right)]
                for word in itertools.product(range(n),repeat=3):
                    row=list(word); ops=decode(row,original,n); piles=[rr[:] for rr in original]; seen=set(); records=[]
                    for c,code in zip(row,ops):
                        b,r=divmod(code,n)
                        if c not in seen:
                            unobserved=[d for d in piles[b] if d not in seen]
                            resident=sum(d in seen for d in piles[b]); relative=r-resident
                            assert relative==unobserved.index(c); records.append((c,b,relative))
                        piles[b].remove(c); piles[b^(r%2)].insert(0,c); seen.add(c)
                    rebuilt=[[d for d in range(n) if d not in seen and bits[d]==b] for b in (0,1)]
                    for c,b,r in records[::-1]:
                        assert 0<=r<=len(rebuilt[b]); rebuilt[b]=rebuilt[b][:r]+[c]+rebuilt[b][r:]
                    assert decode(row,rebuilt,n)==ops; count+=1
                # Exhaust every partial first-appearance ordering, including no
                # appearances and all appearances, independently of routing.
                for length in range(n+1):
                    for first in itertools.permutations(range(n),length):
                        remaining=[rr[:] for rr in original]; records=[]
                        for c in first:
                            b=bits[c]; r=remaining[b].index(c); remaining[b].remove(c); records.append((c,b,r))
                        rebuilt=[sorted(rr) for rr in remaining]
                        for c,b,r in records[::-1]: rebuilt[b].insert(r,c)
                        for c,b,r in records:
                            assert rebuilt[b].index(c)==r; rebuilt[b].remove(c)
                        lehmer+=1
        counts[str(n)]=count
    return counts,lehmer

def preflight():
    saved=json.loads((HERE/'preflight.json').read_bytes()); counts,lehmer=reconstruction(); assert counts==saved['reconstruction']
    charts=cells=0
    for c in saved['cases']:
        sat,tried=oracle(c['rows'],c['n'],c['cap'],c['words']); charts+=tried
        assert sat==c['expected']; cells+=check_fit(c['rows'],c['result'],c['n'],c['cap'],c['words'])
        assert ('keys' in c['result'])==sat
    return dict(reconstruction_traces=sum(counts.values()),partial_first_order_cases=lehmer,tiny_cases=8,independent_tiny_keys=charts,tiny_physical_cells=cells)

def main():
    counts=preflight()
    if '--preflight-only' in sys.argv:
        print(json.dumps(dict(status='PASS',**counts))); return
    receipt=json.loads((HERE/'result.json').read_bytes())
    for path,h in receipt['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in NAMES]; assert sum(map(len,rows))==1036
    src=json.loads((HERE/'source.json').read_bytes()); assert (src['phase'],src['start'],src['index'],src['seed'])==(0,0,4,658004)
    source_cells=A.source_check(src,list(map(len,rows)))
    control=json.loads((HERE/'control.json').read_bytes()); r=control['result']; fitted=check_fit(src['rows'],r,83,37,WORDS)
    diagnostic=json.loads((HERE/'assignment_check.json').read_bytes())
    assert diagnostic['status']=='PASS' and diagnostic['matches_blind_model'] and diagnostic['model_sha256']==r['model_sha256']
    assert diagnostic['variables']==r['model']['variables'] and diagnostic['constraints']==r['model']['constraints']
    assert diagnostic['code_sha256']==hashlib.sha256((HERE/'assignment_check.py').read_bytes()).hexdigest()
    planted_support=len({83*b+rank for ops in src['inputs'] for b,rank in ops}); assert planted_support==diagnostic['planted_support']
    assert not control['original_key_recovery_claimed']; gate='keys' in r
    assert gate==control['gate_pass']==receipt['gate_pass']==receipt['target_admitted']
    assert r['status']!='INFEASIBLE','known source with <=16 inputs exists under bank-name gauge'
    target=None
    if gate:
        target=json.loads((HERE/'target.json').read_bytes()); fitted+=check_fit(rows,target,83,37,WORDS)
    report=dict(status='PASS',**counts,source_cells=source_cells,returned_large_physical_cells=fitted,
                control_status=r['status'],gate_pass=gate,target_status=target['status'] if target else None,
                source_planted_support=planted_support,source_fitted_support=r.get('support'),
                known_assignment_diagnostic_model_hash_matches=True,
                original_key_recovery_claimed=False,no_plaintext_or_predictive_claim=True,
                native_large_infeasibility_independently_proved=False,
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                independent_helper_sha256=hashlib.sha256(HELPER.read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report))

if __name__=='__main__': main()
