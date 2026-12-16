"""Independent first-boundary check; does not import the producer."""
import hashlib
import json
from collections import Counter
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent.parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
r = json.loads((here/'result.json').read_text())
c = json.loads((root/'data/corpus.json').read_text())['full']
assert sum(len(x) for x in c.values()) == 1036
assert r['input_sha256'] == sha(root/'data/corpus.json')
assert r['plan_sha256'] == sha(here/'PLAN.md')
assert r['code_sha256'] == sha(here/'run.py')
seeds = [('E2',39,'E2',74,32), ('E4',57,'E5',58,33),
         ('E4',68,'W4',71,34), ('W1',33,'W1',63,33)]
gaps = [(0,0),(1,0),(2,0),(3,0),(0,1),(0,2),(0,3)]
counts = Counter()
assert len(r['cases']) == 4
for seed, block in zip(seeds, r['cases']):
    an,i,bn,j,n = seed
    assert block['seed'] == list(seed)
    pairs = set(zip(c[an][i:i+n],c[bn][j:j+n]))
    assert sorted(map(tuple,block['mapping'])) == sorted(pairs)
    assert len({x for x,y in pairs}) == len(pairs) == len({y for x,y in pairs})
    assert len(block['cases']) == 7
    for (u,v), case in zip(gaps,block['cases']):
        x,y = i+n+u,j+n+v
        source,target = c[an][x],c[bn][y]
        possible = [b for a,b in pairs if a == source]
        assert case['gap'] == [u,v] and case['at'] == [x,y]
        assert case['raw'] == [source,target] and case['hits'] == []
        if not possible:
            assert case['stop'] == 'UNKNOWN_SOURCE'
        else:
            assert possible[0] != target
            assert case['stop'] == 'WRONG_PREDICTION' and case['predicted'] == possible[0]
        counts[case['stop']] += 1
        # Relabeling is injective: transport all observed pairs and boundary.
        g = lambda z: (17*z+9)%83
        moved = [(g(a),g(b)) for a,b in pairs if g(a) == g(source)]
        assert len(moved) == len(possible)
        if possible:
            assert moved[0][1] != g(target)
assert r['criterion_met'] is False and r['invariance'] == 'PASS'
assert len(r['recovery']) == 6
for record,(u,v) in zip(r['recovery'],gaps[1:]):
    assert record == dict(gap=[u,v],recovered=20,negative='WRONG_PREDICTION')
    a = list(range(30))+[82]*u+[(7*k+3)%30 for k in range(20)]
    b = [(k+37)%83 for k in range(30)]+[82]*v+[((7*k+3)%30+37)%83 for k in range(20)]
    for k in range(20):
        assert (a[30+u+k]+37)%83 == b[30+v+k]
    assert (a[30+u]+37)%83 != 81
out = dict(status='PASS', cases=sum(counts.values()), counts=dict(counts),
           result_sha256=sha(here/'result.json'), audit_code_sha256=sha(Path(__file__)),
           producer_sha256=sha(here/'run.py'), plan_sha256=sha(here/'PLAN.md'))
(here/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
