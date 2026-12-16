"""Proof replay independent of closure and finite-field implementation."""
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
out = json.loads((HERE/'result.json').read_bytes())
for name,value in out['hashes'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == value
rows = json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert len(rows) == 9 and sum(map(len,rows.values())) == 1036
ops = []
for a,s,b,t,n in out['windows']:
    edges = [(rows[a][i], rows[b][j]) for i,j in zip(range(s+1,s+n),range(t+1,t+n))]
    op = dict(edges)
    assert len(set(op.values())) == len(op) and all(op[x] == y for x,y in edges)
    ops.append(op)
ops += [{y:x for x,y in p.items()} for p in ops[:]]
assert ops == [{int(x):y for x,y in p.items()} for p in out['ops']]
seen = {13}
pending = [13]
while pending:
    x = pending.pop()
    for p in ops:
        if x in p and p[x] not in seen:
            seen.add(p[x]);pending.append(p[x])
assert sorted(seen) == out['component'] and len(seen) == 68
seed = {x for x,y in ops[3].items() if x == y and x in seen}
assert sorted(seed) == out['seed'] and len(seed) == 8
assert ops[3][51] == 26 and ops[3][26] == 20


def replay(result, ops, seed):
    lines = []
    for i, step in enumerate(result['proof']):
        current = set(step['result'])
        assert len(current) == len(step['result'])
        if step['kind'] == 'seed':
            assert i == 0 and current == seed
        elif step['kind'] == 'image':
            assert step['parent'] < i
            op = ops[step['op']]
            source = lines[step['parent']]
            assert current == {op[x] for x in source & op.keys()}
            assert len(current) >= 2
        else:
            a,b = step['parents']
            assert a < i and b < i and len(lines[a] & lines[b]) >= 2
            assert current == lines[a] | lines[b]
        lines.append(current)
    assert max(map(len,lines)) == result['max_line']
    if result['status'] == 'CAPACITY_CONTRADICTION':
        assert any(len(x) > 9 for x in lines)
    else:
        assert result['status'] == 'FIXED_POINT' and all(len(x) <= 9 for x in lines)
        final = [lines[i] for i in result['active']]
        assert all(any(x <= y for y in final) for x in lines)
        assert all(len(x & y) < 2 for x,y in itertools.combinations(final,2))
        for line in final:
            for op in ops:
                image = {op[x] for x in line & op.keys()}
                assert len(image) < 2 or any(image <= x for x in final)
    return len(lines)


steps = replay(out['actual'],ops,seed)
replay(out['negative'],[{0:0,1:1,2:8,3:9}],set(range(8)))
assert len(out['controls']) == 16
assert all(x['status'] == 'FIXED_POINT' and x['max_line'] <= 9 for x in out['controls'])
assert len(out['global_renaming_invariances']) == 16
print(f'PASS: full raw maps, fixed seed, {steps} target proof steps and terminal condition')
