import hashlib,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_bytes());rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];kb=(ROOT/'evidence/full_fit.json').read_bytes();key=json.loads(kb)
for name,p in [('corpus_sha256',ROOT/'data/corpus.json'),('witness_sha256',ROOT/'evidence/full_fit.json'),('code_sha256',P/'run.py'),('plan_sha256',P/'PLAN.md'),('baseline_decoder_sha256',ROOT/'audit.py')]:assert r[name]==sha(p.read_bytes())
ops=key['operations'];deck=key['initial_deck'];assert sorted(deck)==list(range(83)) and len(ops)==26 and len({x[0] for x in ops})==26 and all(sorted(x)==list(range(83)) for x in ops)
def inverse_decode(row,operations):
    positions={v:i for i,v in enumerate(deck)};heads={x[0]:i for i,x in enumerate(operations)};invs=[]
    for op in operations:invs.append([op.index(i) for i in range(83)])
    out=[]
    for card in row:
        selector=heads[positions[card]];out.append(selector);inv=invs[selector]
        positions={v:inv[i] for v,i in positions.items()}
    return out
def periods(row):
    n=len(row);result=[]
    for p in range(1,9):
        lcp=[0]*(n+1)
        for t in range(n-1,p-1,-1):
            if row[t]==row[t-p]:lcp[t]=1+lcp[t+1]
        candidates=[]
        for a in range(n):
            b=min(n,a+p)+(lcp[a+p] if a+p<n else 0)
            if b-a<3*p:continue
            smaller=any(all(row[t]==row[t-q] for t in range(a+q,b)) for q in range(1,p))
            if not smaller:candidates.append(dict(period=p,start=a,end=b,root=row[a:a+p],length=b-a))
        result.append(min(candidates,key=lambda c:(-c['length'],c['start'])) if candidates else None)
    return result
assert periods([0,1,2,3]*4)[3]['length']==16
damaged=[0,1,2,3]*4;damaged[7]=-1;assert periods(damaged)[3] is None
assert sum(map(len,rows.values()))==1036 and set(rows)==set(r['decoded'])
for name,row in rows.items():
    decoded=inverse_decode(row,ops);assert decoded==r['decoded'][name]==key['plaintexts'][name]
    assert periods(decoded)==r['periodic_runs'][name] and row==key['ciphertexts'][name]
assert r['decoded_sha256']==sha(dump(r['decoded']))
rng=random.Random(307001);assert len(r['controls'])==16
for i,c in enumerate(r['controls']):
    q=list(range(26));rng.shuffle(q);assert c['index']==i and c['permutation']==q
    renamed=[None]*26
    for old,new in enumerate(q):renamed[new]=ops[old]
    assert c['key_sha256']==sha(dump([deck,renamed]))
    for name,row in rows.items():
        decoded=inverse_decode(row,renamed);assert decoded==[q[x] for x in r['decoded'][name]]
        expected=[dict(x,root=[q[v] for v in x['root']]) if x is not None else None for x in r['periodic_runs'][name]]
        assert periods(decoded)==expected
out=dict(result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),decoded_cells=1036,reordered_key_cells=16*1036,periodic_runs={name:[x for x in rr if x] for name,rr in r['periodic_runs'].items()},scope='Fixedcompletecompatibilitykey/uniqueselectorstream; notplaintextorsolverfamilyexclusion')
(P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
