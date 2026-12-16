import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
WORDS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34)]
def digest(value): return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def equations(rows,start,words):
    out=[]
    for w,(a,s,b,t,l) in enumerate(words):
        for k in range(1,l):
            left,right=s+k,t+k; x,y=rows[a][left],rows[b][right]
            bit=(rows[a][start:left].count(x)+rows[b][start:right].count(y))%2
            out.append(dict(x=x,y=y,bit=bit,word=w,left=[a,left],right=[b,right]))
    return out

def gaussian(edges,n=83,panel_specific=False):
    basis={}
    for e in edges:
        x,y=e['x'],e['y']
        if panel_specific: x+=n*e['left'][0]; y+=n*e['right'][0]
        lhs=(1<<x)^(1<<y); rhs=e['bit']
        while lhs:
            k=lhs.bit_length()-1
            if k not in basis: basis[k]=(lhs,rhs); break
            a,b=basis[k]; lhs^=a; rhs^=b
        if not lhs and rhs: return False
    return True

def check_result(edges,result):
    assert gaussian(edges)==result['sat']
    if result['sat']:
        bits=result['initial_membership']; assert len(bits)==83 and all(v in (0,1) for v in bits)
        assert all(bits[e['x']]^bits[e['y']]==e['bit'] for e in edges)
    else:
        lhs=rhs=0
        assert len(set(result['cycle']))==len(result['cycle'])
        for j in result['cycle']:
            e=edges[j]; lhs^=(1<<e['x'])^(1<<e['y']); rhs^=e['bit']
        assert lhs==0 and rhs==1

def source_check(source,lengths):
    start=source['start']; initial=source['initial']; rows=source['rows']; inputs=source['inputs']
    assert sorted(initial[0]+initial[1])==list(range(83)) and list(map(len,initial))==[41,42]
    assert source['key_sha256']==digest(initial) and source['input_sha256']==digest(inputs) and source['source_sha256']==digest(rows)
    assert source['generation']['status'] in ('OPTIMAL','FEASIBLE') and source['generation']['workers']==16 and source['generation']['seed']==source['seed']
    assert source['generation']['seconds']<11 and source['generation']['balance_bound']==24
    bits=[0 if c in initial[0] else 1 for c in range(83)]; cells=0
    for p,(row,ops) in enumerate(zip(rows,inputs)):
        assert len(row)==lengths[p] and len(ops)==lengths[p]-start
        bank=bits[:]; position=[initial[bank[c]].index(c) for c in range(83)]; balance=0
        for t,(b,r) in enumerate(ops,start):
            c=row[t]; assert b in (0,1) and 1<=r<=8 and bank[c]==b and position[c]==r
            assert b==bits[c]^(row[start:t].count(c)%2)
            balance+=2*b-1; assert -24<=balance<=24
            for d in range(83):
                if d==c: continue
                if bank[d]==b and position[d]>r: position[d]-=1
                elif bank[d]!=b: position[d]+=1
            bank[c]=1-b; position[c]=0; cells+=1
        for b in (0,1): assert sorted(position[c] for c in range(83) if bank[c]==b)==list(range(bank.count(b)))
        assert all(x!=y for x,y in zip(row[start:],row[start+1:]))
    for a,s,b,t,l in WORDS:
        assert inputs[a][s+1-start:s+l-start]==inputs[b][t+1-start:t+l-start]
        forward={}; reverse={}
        for x,y in zip(rows[a][s+1:s+l],rows[b][t+1:t+l]):
            assert forward.setdefault(x,y)==y and reverse.setdefault(y,x)==x
    edges=equations(rows,start,WORDS)
    assert all(bits[e['x']]^bits[e['y']]==e['bit'] for e in edges); check_result(edges,source['check'])
    return cells

def tiny():
    counts={}; transitions=0
    for n in (3,4):
        total=0
        for order in itertools.permutations(range(n)):
            for split in range(n+1):
                original=[list(order[:split]),list(order[split:])]
                # Enumerate card-identity words instead of input-rank branches.
                for word in itertools.product(range(n),repeat=3):
                    piles=[rr[:] for rr in original]; ops=[]; seen=[]
                    for c in word:
                        b=0 if c in piles[0] else 1; r=piles[b].index(c)
                        assert b==(0 if c in original[0] else 1)^(seen.count(c)%2)
                        if c in seen:
                            s=max(j for j,v in enumerate(seen) if v==c)
                            assert r==len(set(seen[s+1:])&set(piles[b]))
                        piles[b]=[v for v in piles[b] if v!=c]; piles[1-b]=[c]+piles[1-b]
                        ops.append((b,r)); seen.append(c)
                    for b,r in ops[::-1]:
                        c=piles[1-b][0]; piles[1-b]=piles[1-b][1:]; piles[b]=piles[b][:r]+[c]+piles[b][r:]
                    assert piles==original; total+=1
        counts[str(n)]=total
        # Producer counts shared prefix nodes only, not each depth-three path.
        transitions+=sum(n**d for d in (1,2,3))*(n+1)*len(list(itertools.permutations(range(n))))
    return dict(traces=counts,steps=transitions)

def main():
    result=json.loads((HERE/'result.json').read_bytes())
    for path,h in result['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    assert tiny()==result['tiny']; full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in NAMES]
    assert sum(map(len,rows))==1036; lengths=list(map(len,rows)); cells=0
    assert [(c['start'],c['seed']) for c in result['controls']]==[(s,k) for s in range(3) for k in range(656000,656008)]
    for source in result['controls']: cells+=source_check(source,lengths)
    certificates=[]; panel_specific=[]
    for case in result['cases']:
        start,mask=case['start'],case['word_mask']; words=[WORDS[w] for w in range(3) if mask&(1<<w)]
        edges=equations(rows,start,words); assert edges==case['equations']; check_result(edges,case['result'])
        if not case['result']['sat']:
            cycle=[edges[j] for j in case['result']['cycle']]; panel_mask=time_parity=0
            for e in cycle:
                panel_mask^=(1<<e['left'][0])^(1<<e['right'][0])
                time_parity^=(e['left'][1]^e['right'][1])&1
            assert panel_mask==time_parity==0
            certificates.append(dict(start=start,word_mask=mask,equations=cycle,
                                     panel_complement_coefficients=panel_mask,alternating_clock_coefficient=time_parity))
        if mask==7: panel_specific.append(dict(start=start,sat=gaussian(edges,panel_specific=True)))
    assert len(result['cases'])==21 and len(certificates)==3
    assert all(c['word_mask']==7 for c in certificates) and all(c['sat'] for c in panel_specific)
    report=dict(status='PASS',tiny=result['tiny'],source_cases=len(result['controls']),source_cells=cells,
                target_equation_cases=21,contradiction_certificates=certificates,
                separate_panel_membership_relaxation=panel_specific,
                original_generator_aborted_before_target=True,no_target_key_or_plaintext=True,
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report))

if __name__=='__main__': main()
