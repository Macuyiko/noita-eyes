"""Independent source-coordinate and binary-membership implication audit."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=(P/'result.json').read_bytes();r=json.loads(raw)
corpus=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(corpus)['full']
assert sha(corpus)==r['corpus_sha256']
assert sha((P/'run.py').read_bytes())==r['code_sha256']
assert sha((P/'PLAN.md').read_bytes())==r['plan_sha256']
assert r['windows']==[['E2',39,'E2',74,32],['E4',57,'E5',58,33],['E4',68,'W4',71,34]]
expected=[]
for k,(na,a,nb,b,length) in enumerate(r['windows']):
    x=rows[na][a:a+length];y=rows[nb][b:b+length]
    assert len(x)==len(y)==length
    assert all((x[i]==x[j])==(y[i]==y[j]) for i in range(length) for j in range(length))
    expected.extend([u,v,k,j] for j,(u,v) in enumerate(zip(x,y)))
assert r['edges']==expected
for rec in r['records']:
    # Propagate the 83 Boolean equalities by repeated whole-window passes.
    marked=[i in rec['seeds'] for i in range(83)]
    for _ in range(83):
        prior=marked[:]
        for na,a,nb,b,length in r['windows']:
            for j in range(length):
                u,v=rows[na][a+j],rows[nb][b+j]
                marked[u]=marked[v]=marked[u] or marked[v]
        if prior==marked:break
    else:raise AssertionError('Nonconvergence')
    assert [i for i,v in enumerate(marked) if v]==rec['minimum_class']
    assert sorted(map(int,rec['paths']))==rec['minimum_class']
    for target,path in rec['paths'].items():
        possibilities=set(rec['seeds'])
        for idx in path:
            u,v,*_=expected[idx]
            assert u in possibilities or v in possibilities
            possibilities={v if u in possibilities else u}
        assert int(target) in possibilities
    positions={n:[t for t,v in enumerate(row) if marked[v]] for n,row in rows.items()}
    assert positions==rec['positions']
    assert sum(map(len,positions.values()))==rec['forced_marked_cells']
    assert rec['seed_set_crossing_edges']==[i for i,(u,v,*_) in enumerate(expected) if (u in rec['seeds'])!=(v in rec['seeds'])]
assert [e for e in expected if 0 in e[:2]]==[[40,0,0,4]]
assert not any(27 in e[:2] for e in expected)
receipt=dict(result_sha256=sha(raw),checker_sha256=sha(Path(__file__).read_bytes()),
             verified='All window source cells and equality patterns; Boolean closure versus traversal; all paths and full-corpus marked positions; hashes. Hypothesis not established.')
(P/'check_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
