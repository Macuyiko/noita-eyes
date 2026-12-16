"""Independent source inventory and physical rotation audit; no runner import."""
import hashlib,itertools,json,math
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda v:json.dumps(v,sort_keys=True,separators=(',',':')).encode()
raw=(P/'result.json').read_bytes();r=json.loads(raw)
corpus=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(corpus)['full']
assert sha(corpus)==r['corpus_sha256']
assert sha((P/'run.py').read_bytes())==r['code_sha256']
assert sha((P/'PLAN.md').read_bytes())==r['plan_sha256']
assert sum(map(len,rows.values()))==1036

def adjacent(rows,a,b):
    return [[n,t,t+2] for n,row in rows.items() for t in range(len(row)-1) if row[t:t+2]==[a,b]]

def directgraph(rows):
    directed={(row[t],row[t+1]) for row in rows.values() for t in range(len(row)-1)}
    return {v:{w for w in range(83) if v!=w and (v,w) in directed and (w,v) in directed} for v in range(83)}

def audit_bound(adj,b):
    assert b['neighbors']==sorted(adj[b['vertex']])
    assert b['degree']==max(map(len,adj.values()))==len(b['neighbors'])
    assert b['degree_bound']==math.ceil((b['degree']+82)/2)
    clique=b['clique'];assert len(clique)==len(set(clique))
    assert all(v in adj[u] for u,v in itertools.combinations(clique,2))
    assert b['clique_bound']==math.ceil(83*(len(clique)-1)/len(clique))
    # Direct small subset graph test proves maximum-three without branch search.
    if b['clique_status']=='OPTIMUM' and len(clique)<=3:
        assert not any(v in adj[u] for a in adj for bb in adj[a] if a<bb
                       for u,v in itertools.combinations(adj[a]&adj[bb],2))
        if len(clique)<3:
            assert not any(adj[a]&adj[bb] for a in adj for bb in adj[a])
        if len(clique)<2:assert all(not s for s in adj.values())
    else:raise AssertionError('Uncovered maximum proof')

for c in r['controls']:
    assert sorted(c['order'])==list(range(83))
    assert sha(dump(c['order']))==c['key_sha256']
    assert sha(dump(c['steps']))==c['input_sha256']
    order=c['order'];L=c['L']
    for n,row in c['walks'].items():
        assert len(row)==len(rows[n]);assert len(c['steps'][n])==len(row)-1
        start=order.index(row[0]);wheel=order[start:]+order[:start]
        for move,output in zip(c['steps'][n],row[1:]):
            assert 1<=move<=L
            for _ in range(move):wheel=wheel[1:]+wheel[:1]
            assert wheel[0]==output
    adj=directgraph(c['walks']);audit_bound(adj,c['bounds'])
    for u in adj:
        for v in adj[u]:
            wheel=order[order.index(u):]+order[:order.index(u)]
            assert 83-L<=wheel.index(v)<=L
    assert max(c['bounds']['degree_bound'],c['bounds']['clique_bound'])<=L

adj=directgraph(rows);audit_bound(adj,r['actual'])
assert [(e['a'],e['b']) for e in r['edges']]==[(a,b) for a in range(83) for b in sorted(adj[a]) if a<b]
for e in r['edges']:
    assert e['forward']==adjacent(rows,e['a'],e['b'])
    assert e['reverse']==adjacent(rows,e['b'],e['a'])
assert r['actual']['clique']==[19,43,47]
# Source-grounded six-direction certificate can use only prefix cells and no raw0.
for a,b in itertools.permutations(r['actual']['clique'],2):
    assert any(start>=1 and end<=2*len(rows[n])//3 for n,start,end in adjacent(rows,a,b))
receipt=dict(result_sha256=sha(raw),checker_sha256=sha(Path(__file__).read_bytes()),
             verified='All actual reciprocal occurrences; degree and clique certificates and maximum-three proof; six-direction prefix certificate; full physical supplied-key controls and input hashes. Runner tiny exhaustive checks not independently replayed here.')
(P/'check_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
