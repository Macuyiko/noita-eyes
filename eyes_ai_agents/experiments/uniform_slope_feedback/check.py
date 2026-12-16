"""Verify recurrence/gap arguments and a row-sum proof; no elimination."""
import hashlib,itertools,json,math
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_text())
for key,p in [('corpus_sha256',R/'data/corpus.json'),('code_sha256',P/'run.py'),('plan_sha256',P/'PLAN.md')]:assert r[key]==sha(p.read_bytes())
full=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036

def gate(left,right,record):
    assert len(left)==len(right)
    if left[0]==right[0]:assert record['status']=='UNKNOWN_EQUAL_ENTRIES';return
    same=[i for i in range(len(left)) if left[i]==right[i]]
    if same:assert record==dict(status='CONTRADICTION_ALIGNED_EQUALITY',positions=same);return
    pairs=[list(pair) for pair in itertools.combinations(range(len(left)),2) if left[pair[0]]==left[pair[1]] and right[pair[0]]==right[pair[1]]]
    allowed=[]
    for a in range(1,83):
        powers=[pow(a,t,83) for t in range(len(left))]
        if all(powers[i]==powers[j] for i,j in pairs):allowed.append(a)
    assert record==dict(status='SLOPE_CONSTRAINT',repeat_pairs=pairs,gap_gcd=math.gcd(*(j-i for i,j in pairs)) if pairs else 0,allowed=allowed)

def rows(traces):
    out=[]
    for which,trace in enumerate(traces):
        for i,(a,b) in enumerate(zip(trace['left'],trace['right'],strict=True)):
            row=[0]*86;row[a]-=1;row[b]+=1;row[83+which]-=1
            out.append(dict(window=which,relative_position=i,left=a,right=b,row=[c%83 for c in row]))
    return out

def collision_proof(eq,proof):
    a,b=proof['labels'];assert a!=b and 0<=a<83 and 0<=b<83
    terms=proof['terms'];assert len({i for i,c in terms})==len(terms) and all(0<=i<len(eq) and 1<=c<83 for i,c in terms)
    total=[sum(coef*eq[i]['row'][j] for i,coef in terms)%83 for j in range(86)]
    expected=[0]*86;expected[a]=1;expected[b]=82
    return total==expected

expected=[('H1','E2',39,'E2',74,32),('H2','E4',57,'E5',58,33),('H3','E4',68,'W4',71,34)]
for trace,(name,a,x,b,y,n) in zip(r['traces'],expected,strict=True):
    assert trace==dict(name=name,left_window=[a,x,x+n],right_window=[b,y,y+n],left=full[a][x:x+n],right=full[b][y:y+n])
actual=r['actual'];assert actual['status']=='FORCED_Q_COLLISION'
for trace,g in zip(r['traces'],actual['gates'],strict=True):gate(trace['left'],trace['right'],g)
assert sorted(set.intersection(*(set(g['allowed']) for g in actual['gates'])))==actual['allowed']==[1]
proof=actual['translation'];eq=rows(r['traces']);assert eq==proof['equations'] and len(eq)==99
assert proof['status']=='FORCED_Q_COLLISION' and collision_proof(eq,proof)
assert 0<proof['pairs_checked']<=3403
damaged=dict(proof);damaged['terms']=proof['terms'][1:];assert not collision_proof(eq,damaged)

assert len(r['plants'])==6
for plant in r['plants']:
    key=plant['key'];q=key['q'];a=key['a'];values=key['values'];assert sorted(q)==list(range(83)) and a==1 and len(values)==37
    assert sha(canonical(key))==plant['key_sha256'] and sha(canonical(plant['traces']))==plant['input_sha256']
    ds=[]
    for trace,g in zip(plant['traces'],plant['result']['gates'],strict=True):
        gate(trace['left'],trace['right'],g)
        for side,start in zip(['left','right'],trace['starts'],strict=True):
            state=[q[c] for c in trace[side]];assert state[0]==start
            assert all(state[i+1]==(a*state[i]+values[p])%83 for i,p in enumerate(trace['word']))
        difference=[(q[y]-q[x])%83 for x,y in zip(trace['left'],trace['right'],strict=True)];assert len(set(difference))==1 and difference[0]!=0;ds.append(difference[0])
    result=plant['result'];assert result['status'] in ['UNKNOWN_NO_FORCED_COLLISION','UNKNOWN_OTHER_SLOPES']
    if result['status']=='UNKNOWN_NO_FORCED_COLLISION':
        equations=rows(plant['traces']);assert result['translation']['equations']==equations
        witness=q+ds
        assert all(sum(c*x for c,x in zip(item['row'],witness,strict=True))%83==0 for item in equations)
        # This supplied bijection proves no forced q-collision exists. The
        # checker need not reproduce the producer's3403rowspace membership tests.
        assert result['translation']['pairs_checked']==3403

c=r['edge_controls'];gate(**c['period_two'],record=c['period_two_gate']);gate(**c['long_order'],record=c['long_order_gate'])
assert c['period_two_gate']['allowed']==[1,82] and c['long_order_gate']['allowed']==list(range(1,83))
primitive=c['primitive'];assert len({pow(primitive,t,83) for t in range(82)})==82
for trace,a,offset,starts in [(c['period_two'],82,7,[1,2]),(c['long_order'],primitive,0,[1,2])]:
    for side,start in zip(['left','right'],starts,strict=True):
        row=trace[side];assert row[0]==start and all(row[i+1]==(a*row[i]+offset)%83 for i in range(len(row)-1))
assert c['damaged']['left'][0]!=c['damaged']['right'][0] and c['damaged']['left'][5]==c['damaged']['right'][5]
edge_keys=[dict(q=list(range(83)),a=82,values=[7]),dict(q=list(range(83)),a=primitive,values=[0])]
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__).read_bytes()),result_sha256=sha((P/'result.json').read_bytes()),corpus_sha256=r['corpus_sha256'],code_sha256=r['code_sha256'],plan_sha256=r['plan_sha256'],actual_allowed_slopes=actual['allowed'],forced_collision_labels=proof['labels'],source_equations=len(eq),certificate_terms=len(proof['terms']),supplied_positive_keys=6,edge_key_sha256=[sha(canonical(k)) for k in edge_keys],scope='Conditional model+threecorrectedcommoninputtracehypotheses only; not general affine-feedback exclusion/plaintext/key/language proof. No elimination imported.')
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
