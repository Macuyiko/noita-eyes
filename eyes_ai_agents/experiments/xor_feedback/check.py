"""Independent forward-preimage validation; no producer imports."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent; R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text())
for field,path in [('input_sha256',R/'data/corpus.json'),('code_sha256',P/'run.py'),('plan_sha256',P/'PLAN.md'),('control_input_sha256',P.parent/'omission_actual/inputs.json')]:
    assert r[field]==sha(path)
c=json.loads((R/'data/corpus.json').read_text())['full']
assert sum(map(len,c.values()))==1036
control=dict(zip(c,json.loads((P.parent/'omission_actual/inputs.json').read_text())['control']['rows']))
def evaluate(rows,K):
    # Forward table, rather than the producer's modular inverse formula.
    lookup={}
    for previous in range(83):
        table=[[] for _ in range(83)]
        for plain in range(128):table[((plain^previous)+K)%83].append(plain)
        lookup[previous]=table
    forced={}; count=0
    for name,raw in rows.items():
        for i in range(2,2*len(raw)//3):
            candidates=lookup[raw[i-1]][raw[i]];count+=1
            if len(candidates)==1:forced.setdefault(candidates[0],[name,i,raw[i-1],raw[i]])
    assert count==670
    return sorted([[p,w] for p,w in forced.items()])
counts=[]
for K in range(83):
    witnesses=evaluate(c,K);record=r['actual'][K]
    assert record==dict(K=K,forced_count=len(witnesses),witnesses=witnesses)
    assert len(evaluate(control,K))==r['control_counts'][K]==len(witnesses)
    counts.append(len(witnesses))
assert r['minimum_forced']==min(counts)
assert r['cap_survivors']=={str(cap):[k for k,n in enumerate(counts) if n<=cap] for cap in [26,37,41]}
for plant in r['plants']:
    K=plant['K'];S=set(plant['S'])
    assert len(S)==26 and set(plant['full'])==set(c)
    for name,raw in plant['full'].items():
        assert len(raw)==len(c[name])
        for i in range(1,len(raw)):
            possible=[p for p in S if ((p^raw[i-1])+K)%83==raw[i]]
            assert possible==[plant['truth'][name][i-1]]
            assert raw[i]!=raw[i-1]
    w=evaluate(plant['full'],K)
    assert len(w)==plant['true_forced_bound'] and {p for p,_ in w}<=S
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__)),result_sha256=sha(P/'result.json'),dependencies={str(p.relative_to(R)):sha(p) for p in [P/'run.py',P/'PLAN.md',R/'data/corpus.json',P.parent/'omission_actual/inputs.json']},minimum=min(counts),maximum=max(counts),offsets=83)
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
