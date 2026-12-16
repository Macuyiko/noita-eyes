"""Independent source, finite oracle and returned-chart audit; no UNSAT proof."""
import hashlib
import itertools
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def integer(maps):
    return [{int(k):v for k,v in m.items()} for m in maps]


def replay(maps,chart,actions):
    n = len(actions[0])
    assert len({tuple(v) for v in chart.values()}) == len(chart)
    assert all(0 <= a < n and 0 <= b < n and a != b for a,b in chart.values())
    for m,p in zip(maps,actions,strict=True):
        assert sorted(p) == list(range(n))
        for x,y in m.items():
            assert chart[y] == [p[chart[x][0]],p[chart[x][1]]]


def canonical(part):
    p = []
    for size in part:
        block = list(range(len(p),len(p)+size))
        p.extend(block[1:]+block[:1])
    return p


def source(seed):
    rng = random.Random(seed)
    pairs = [(a,b) for a in range(9) for b in range(9) if a != b]
    chart = rng.sample(pairs,72)
    index = {p:k for k,p in enumerate(chart)}
    tau = canonical([(1,1,1,1,1,1,3),(1,1,1,1,1,4)][seed-692000])
    actions = [rng.sample(range(9),9) for _ in range(3)]+[tau]
    full = []
    for p in actions:
        full.append({k:index[p[a],p[b]] for k,(a,b) in enumerate(chart)})
    maps = []
    for m,size in zip(full[:3],(26,28,27)):
        domain = rng.sample([k for k in range(68) if m[k] < 68],size)
        maps.append({k:m[k] for k in domain})
    t = full[-1]
    fixed = rng.sample([k for k in range(68) if t[k] == k],8)
    head = next(k for k in rng.sample(range(68),68)
                if t[k] < 68 and t[t[k]] < 68 and len({k,t[k],t[t[k]]}) == 3)
    chain = {head,t[head],t[t[head]]}
    other = next(k for k in rng.sample(range(68),68)
                 if t[k] < 68 and t[k] != k and k not in chain and t[k] not in chain)
    maps.append({**{k:k for k in fixed},head:t[head],t[head]:t[t[head]],other:t[other]})
    return [list(p) for p in chart],actions,maps


def main():
    r = json.loads((HERE/'result.json').read_text())
    for name,h in r['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == h
    canonical_small = [canonical(p) for p in [(1,1,1),(1,2),(3,)]]
    perms = list(itertools.permutations(range(3)))
    # Every tiny stutter has a globally renamed canonical representative.
    for p in perms:
        assert any(all(tuple(q[p[k]] for k in range(3))[q.index(v)] == t[v]
                       for v in range(3)) for q in perms for t in canonical_small)
    oracle_count = 0
    for case in r['tiny']:
        maps = integer(case['maps'])
        count = 0
        for chart in itertools.permutations(list(itertools.permutations(range(3),2))):
            actions = []
            for m in maps:
                possible = []
                for p in perms:
                    if all(chart[y] == (p[chart[x][0]],p[chart[x][1]]) for x,y in m.items()):
                        possible.append(p)
                if not possible:
                    break
                actions.append(possible[0])
            else:
                count += 1
        assert count == case['compatible_charts']
        assert (count > 0) == (case['fit']['status'] in ('OPTIMAL','FEASIBLE'))
        oracle_count += 720
    sources = json.loads((HERE/'sources.json').read_text())
    assert len(r['controls']) == 2 and r['target_admitted']
    for s,fit in zip(sources,r['controls'],strict=True):
        chart,actions,maps = source(s['seed'])
        assert chart == s['chart'] and actions == s['permutations'] and maps == integer(s['maps'])
        replay(maps,dict(enumerate(chart[:68])),actions)
        first_fixed = min(k for k,v in maps[-1].items() if k == v)
        normalized = [pair[:] for pair in chart[:68]]
        if normalized[first_fixed][0] > normalized[first_fixed][1]:
            normalized = [pair[::-1] for pair in normalized]
        replay(maps,dict(enumerate(normalized)),actions)
        assert normalized[first_fixed][0] < normalized[first_fixed][1]
        assert fit['status'] in ('OPTIMAL','FEASIBLE')
        replay(maps,{int(k):v for k,v in fit['chart'].items()},fit['permutations'])
    rows = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,rows.values())) == 1036
    raw = []
    for a,start,end,b,offset in [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
                                ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]:
        cells = [(rows[a][k],rows[b][offset+k-start]) for k in range(start,end)]
        m = dict(cells)
        assert len(set(m.values())) == len(m) and all(m[x] == y for x,y in cells)
        raw.append(m)
    labels = set(r['actual_labels'])
    assert len(labels) == 68
    reached = {min(labels)}
    while True:
        bigger = reached | {y for m in raw for x,y in m.items() if x in reached}
        bigger |= {x for m in raw for x,y in m.items() if y in reached}
        if bigger == reached:
            break
        reached = bigger
    assert reached == labels
    assert integer(r['actual_maps']) == [{x:y for x,y in m.items() if x in labels} for m in raw]
    for name,fit in [(f'tiny_{j}',c['fit']) for j,c in enumerate(r['tiny'])]+[(f'source_{j}',c) for j,c in enumerate(r['controls'])]+[('actual',r['actual'])]:
        log = (HERE/f'{name}.log').read_bytes()
        assert hashlib.sha256(log).hexdigest() == fit['log_sha256']
        assert f'num_search_workers: {fit["workers"]}' in log.decode()
        assert f'status: {fit["status"]}' in log.decode()
    target = r['actual']
    assert target['status'] == 'INFEASIBLE' and target['branches'] > 0 and target['search_start_seconds'] is not None
    out = {'status':'PASS','tiny_chart_oracles':oracle_count,'recovered_sources':2,
           'actual_native_status':target['status'],'independent_unsat_proof':False,
           'result_sha256':hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
           'auditor_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
