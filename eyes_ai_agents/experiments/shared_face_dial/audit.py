from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def integer(maps):
    return [{int(k):v for k,v in m.items()} for m in maps]


def check(maps,fit,brute=False):
    labels = fit['labels']; root = fit['root']
    assert len(fit['decisions']) == 81 and {tuple(c['delta']) for c in fit['decisions']} == set(itertools.product(range(3),repeat=4))
    for loop in fit['loops']:
        x = root; coefficients = [0]*4
        for j,sign,a,b in loop['walk']:
            assert a == x and sign in (-1,1)
            assert (maps[j][a] == b) if sign == 1 else (maps[j][b] == a)
            x = b; coefficients[j] = (coefficients[j]+sign)%3
        assert x == root and coefficients == loop['coefficients']
    if fit['inverse'] is not None:
        a = [c['coefficients'] for c in fit['loops']]; b = fit['inverse']
        assert len(a) == len(b) == 4
        assert all(sum(a[i][k]*b[k][j] for k in range(4))%3 == int(i == j) for i in range(4) for j in range(4))
    actual_survivors = set()
    for record in fit['decisions']:
        delta = record['delta']; values = {root:0}; consistent = True
        while True:
            changed = False
            for j,m in enumerate(maps):
                for x,y in m.items():
                    if x in values and y in values:
                        consistent &= (values[y]-values[x]-delta[j])%3 == 0
                    elif x in values:
                        values[y] = (values[x]+delta[j])%3; changed = True
                    elif y in values:
                        values[x] = (values[y]-delta[j])%3; changed = True
            if not changed:
                break
        assert set(values) == set(labels)
        counts = [list(values.values()).count(j) for j in range(3)]
        expected = 'LOOP' if not consistent else 'CAPACITY' if max(counts)>fit['capacity'] else 'SURVIVES'
        assert record['reason'] == expected
        if expected == 'LOOP':
            row = fit['loops'][record['loop']]['coefficients']
            assert sum(x*y for x,y in zip(row,delta))%3 != 0
        else:
            assert record['counts'] == counts
        if expected == 'SURVIVES':
            actual_survivors.add(tuple(delta))
        if brute:
            feasible = False
            rest = [x for x in labels if x != root]
            for colors in itertools.product(range(3),repeat=len(rest)):
                c = {root:0,**dict(zip(rest,colors))}
                if all((c[y]-c[x]-delta[j])%3 == 0 for j,m in enumerate(maps) for x,y in m.items()):
                    feasible |= max(Counter(c.values()).values()) <= fit['capacity']
            assert feasible == (expected == 'SURVIVES')
    assert actual_survivors == {tuple(c['delta']) for c in fit['survivors']}
    assert bool(actual_survivors) == (fit['status'] == 'NO_PHASE_OBSTRUCTION')


def main():
    r = json.loads((HERE/'result.json').read_text())
    for name,h in r['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == h
    for case in r['controls']:
        s,fit = case['source'],case['fit']
        maps = integer(s['core_maps'])
        check(maps,fit)
        chart = s['chart']; phases = {x:chart[x]%3 for x in s['labels']}
        assert all(chart[x] < 81 for x in s['labels']) and max(Counter(phases.values()).values()) <= 27
        assert all((phases[y]-phases[x]-s['delta'][j])%3 == 0 for j,m in enumerate(maps) for x,y in m.items())
    for case in r['negatives']:
        maps = integer(case['maps']); check(maps,case['fit'])
        seen = {0}; x = maps[0][0]
        while x not in seen:
            seen.add(x); x = maps[0][x]
        assert x == 0 and len(seen) == 68
    for case in r['tiny']:
        check(integer(case['maps']),case['fit'],True)
    rows = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,rows.values())) == 1036
    labels = set(r['actual']['labels']); maps = []
    for a,s,e,b,t in [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
                      ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]:
        m = dict(zip(rows[a][s:e],rows[b][t:t+e-s]))
        maps.append({x:y for x,y in m.items() if x in labels})
    assert maps == integer(r['actual_maps'])
    check(maps,r['actual'])
    out = {'status':'PASS','positive_cases':16,'negative_cases':16,'tiny_exhaustive_cases':32,
           'actual_rank':r['actual']['rank'],'actual_status':r['actual']['status'],
           'redundant_with_N699_3x27_certificate':True,
           'result_sha256':hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
           'auditor_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__ == '__main__':
    main()
