"""Direct certificate sums and supplied-key replay, no elimination/imported runner."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
raw=(P/'result.json').read_bytes();r=json.loads(raw)
corpus=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(corpus)['full'];names=list(rows)
assert sha(corpus)==r['corpus_sha256']
assert sha((P/'run.py').read_bytes())==r['code_sha256']
assert sha((P/'PLAN.md').read_bytes())==r['plan_sha256']
assert r['windows']==[['E2',39,'E2',74,32],['E4',57,'E5',58,33],['E4',68,'W4',71,34]]
assert sum(map(len,rows.values()))==1036
assert [a['d'] for a in r['actual']]==list(range(1,17))
for a in r['actual']:
    assert a['status']=='FORCED_Q_COLLISION'
    d=a['d'];source=[]
    for na,start,nb,other,length in r['windows']:
        for j in range(length):
            source.append((na,start+j,nb,other+j))
    total={}
    for i,weight in a['terms']:
        na,t,nb,u=source[i]
        # q(right)-q(left)-key(right)+key(left)-offset(right)+offset(left)=0
        for variable,sign in [(('q',rows[nb][u]),1),(('q',rows[na][t]),-1),
                              (('k',u%d),-1),(('k',t%d),1),(('b',nb),-1),(('b',na),1)]:
            total[variable]=(total.get(variable,0)+weight*sign)%83
    nonzero={v:c for v,c in total.items() if c}
    assert nonzero=={('q',a['labels'][0]):1,('q',a['labels'][1]):82}
    assert a['labels'][0]!=a['labels'][1]

assert [(c['d'],c['input_support_size']) for c in r['controls']]==[(d,s) for d in (2,7,14,16) for s in (37,63)]
for c in r['controls']:
    key=c['key'];q=key['q'];schedule=key['key'];offsets=key['offsets'];d=c['d']
    assert sorted(q)==list(range(83)) and len(schedule)==d
    assert sha(dump(key))==c['key_sha256']
    assert sha(dump(c['plaintext']))==c['input_sha256']
    assert len({v for row in c['plaintext'].values() for v in row})<=c['input_support_size']
    for n,row in c['rows'].items():
        assert len(row)==len(rows[n])==len(c['plaintext'][n])
        for t,out in enumerate(row):
            decoded=(q[out]-schedule[t%d]-offsets[n])%83
            assert decoded==c['plaintext'][n][t]
    for na,start,nb,other,length in r['windows']:
        assert c['plaintext'][na][start:start+length]==c['plaintext'][nb][other:other+length]
    assert len(c['checks'])==16
    assert c['checks'][d-1]['status']=='UNKNOWN_NO_FORCED_COLLISION'
receipt=dict(result_sha256=sha(raw),checker_sha256=sha(Path(__file__).read_bytes()),
             verified='All16 actual source-grounded modular row-sum contradictions, no elimination; full eight supplied-key plant transcript/equality-premise replay and hashes. Control other-period solver statuses and diagnostic ranks not independently certified.')
(P/'check_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
