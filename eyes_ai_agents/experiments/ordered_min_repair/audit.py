"""Independent exhaustive tiny minimization and all incumbent replay."""
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT/'experiments/ordered_joint_chart'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def integer(maps):
    return [{int(k):v for k,v in m.items()} for m in maps]


def replay(maps,record,n):
    chart = {int(k):v for k,v in record['chart'].items()}
    assert len({tuple(pair) for pair in chart.values()}) == len(chart)
    assert all(0 <= a < n and 0 <= b < n and a != b for a,b in chart.values())
    actions = record['permutations']
    failed = []
    for j,(mapping,p) in enumerate(zip(maps,actions,strict=True)):
        assert sorted(p) == list(range(n))
        for x,y in mapping.items():
            image = (p[chart[x][0]],p[chart[x][1]])
            if image != tuple(chart[y]):
                assert j == 1
                failed.append([x,y])
    assert failed == record['failed_entries'] and len(failed) == record['objective']
    return len(failed)


def brute(maps):
    pairs = [(x,y) for x in range(3) for y in range(3) if x != y]
    actions = list(itertools.permutations(range(3)))
    optimum = 6
    for chart in itertools.permutations(pairs):
        for j in (0,2,3):
            if not any(all(chart[y] == (p[chart[x][0]],p[chart[x][1]]) for x,y in maps[j].items()) for p in actions):
                break
        else:
            cost = min(sum(chart[y] != (p[chart[x][0]],p[chart[x][1]]) for x,y in maps[1].items()) for p in actions)
            optimum = min(optimum,cost)
    return optimum


def fit_check(name,maps,fit,n):
    assert fit['seed'] == 695 and fit['hints'] == 0
    assert fit['workers'] == (1 if n == 3 else 16)
    log = (HERE/f'{name}.log').read_bytes()
    assert sha(HERE/f'{name}.log') == fit['log_sha256']
    assert f'num_search_workers: {fit["workers"]}' in log.decode()
    assert f'status: {fit["status"]}' in log.decode()
    for record in fit['incumbents']:
        replay(maps,record,n)
    if 'objective' in fit:
        replay(maps,fit,n)
        key = {'chart':{int(k):v for k,v in fit['chart'].items()},'permutations':fit['permutations']}
        digest = hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        assert digest == fit['witness_sha256']
    return len(fit['incumbents'])


def main():
    r = json.loads((HERE/'result.json').read_text())
    for name,h in r['hashes'].items():
        assert sha(ROOT/name) == h
    incumbents = 0
    for j,c in enumerate(r['tiny']):
        maps = integer(c['maps'])
        expected = brute(maps)
        assert expected == c['minimum'] == c['fit']['objective']
        assert c['fit']['status'] == 'OPTIMAL' and c['fit']['native_bound'] == expected
        incumbents += fit_check(f'tiny_{j}',maps,c['fit'],3)
    sources = json.loads((OLD/'sources.json').read_text())
    for j,(s,fit) in enumerate(zip(sources,r['controls'],strict=True)):
        maps = integer(s['maps'])
        assert fit['status'] == 'OPTIMAL' and fit['objective'] == fit['native_bound'] == 0
        incumbents += fit_check(f'source_{j}',maps,fit,9)
        # Known nonnegative optimum zero verified without using solver bounds.
        chart = {x:pair for x,pair in enumerate(s['chart'][:68])}
        for mapping,p in zip(maps,s['permutations'],strict=True):
            assert all(chart[y] == [p[a] for a in chart[x]] for x,y in mapping.items())
    rows = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,rows.values())) == 1036
    old = json.loads((OLD/'result.json').read_text())
    labels = set(old['actual_labels'])
    maps = []
    for a,s,e,b,t in [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
                      ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]:
        edges = list(zip(rows[a][s:e],rows[b][t:t+e-s]))
        m = dict(edges)
        assert all(m[x] == y for x,y in edges) and len(set(m.values())) == len(m)
        maps.append({x:y for x,y in m.items() if x in labels})
    assert maps == integer(old['actual_maps'])
    actual = r['actual']
    positions = []
    if actual:
        incumbents += fit_check('actual',maps,actual,9)
        if 'objective' in actual:
            failures = {tuple(pair) for pair in actual['failed_entries']}
            positions = [[p,p+1] for p in range(58,90) if (rows['E4'][p],rows['E5'][p+1]) in failures]
            assert actual['failed_aligned_positions'] == positions
    out = {'status':'PASS','tiny_chart_assignments':5760,'incumbents_replayed':incumbents,
           'actual_witness_upper_bound':actual.get('objective') if actual else None,
           'native_lower_bound':actual.get('native_bound') if actual else None,
           'independently_verified_fullsize_lower_bound':False,'failed_aligned_positions':positions,
           'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
