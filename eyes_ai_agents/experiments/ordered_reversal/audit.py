"""Standard-library independent relation-graph and matching replay."""
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def integer(maps):
    return [{int(x):y for x,y in m.items()} for m in maps]


def check(maps, labels, fit, truth=None):
    pairs = set(itertools.combinations(sorted(labels),2))
    adjacency = {p:set() for p in pairs}
    for m in maps:
        for x,u in itertools.combinations(m,2):
            a,b = tuple(sorted((x,u))),tuple(sorted((m[x],m[u])))
            adjacency[a].add(b)
            adjacency[b].add(a)
    expected = set()
    while pairs:
        root = min(pairs)
        component,queue = {root},[root]
        while queue:
            for p in adjacency[queue.pop()] - component:
                component.add(p)
                queue.append(p)
        expected.add(frozenset(component))
        pairs -= component
    good = [frozenset(map(tuple,g)) for g in fit['good']]
    bad = [frozenset(map(tuple,g)) for g in fit['bad']]
    assert len(good+bad) == len(expected) and set(good+bad) == expected
    for valid,groups in ((True,good),(False,bad)):
        for group in groups:
            vertices = [v for pair in group for v in pair]
            assert (len(vertices) == len(set(vertices))) == valid
    available = {v for group in good for pair in group for v in pair}
    assert sorted(set(labels)-available) == fit['forced_unmatched']
    if truth is not None:
        for group in good+bad:
            states = {truth[x] == y for x,y in group}
            assert len(states) == 1
            if group in bad:
                assert states == {False}
        assert sum(truth[x] in labels for x in labels) >= len(labels)-4
    if fit['status'] == 'EXCLUDED_FORCED_UNMATCHED':
        assert len(fit['forced_unmatched']) > 4
        return 0
    assert fit['status'] in ('OPTIMAL','FEASIBLE') and fit['workers'] == 16
    chosen = {p for j in fit['selected'] for p in good[j]}
    endpoints = [v for pair in chosen for v in pair]
    assert len(endpoints) == len(set(endpoints)) >= len(labels)-4
    reverse = dict(list(chosen)+[(y,x) for x,y in chosen])
    for m in maps:
        for x,y in m.items():
            for u,v in m.items():
                assert (reverse.get(x) == u) == (reverse.get(y) == v)
    return len(chosen)


def main():
    r = json.loads((HERE/'result.json').read_text())
    for name,h in r['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == h
    sources = json.loads((HERE/'sources.json').read_text())
    assert len(sources) == len(r['controls']) == 16 and r['target_admitted']
    control_pairs = []
    for source,fit in zip(sources,r['controls'],strict=True):
        truth = source['truth']
        assert sorted(truth) == list(range(72))
        assert all(truth[x] != x and truth[truth[x]] == x for x in range(72))
        control_pairs.append(check(integer(source['maps']),set(range(68)),fit,truth))
    rows = json.loads((ROOT/'data/corpus.json').read_text())['full']
    raw = []
    for a,start,end,b,offset in [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
                                ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]:
        m = dict(zip(rows[a][start:end],rows[b][offset:offset+end-start]))
        assert len(set(m.values())) == len(m)
        raw.append(m)
    labels = set(r['actual_labels'])
    assert len(labels) == 68
    assert integer(r['actual_maps']) == [{x:y for x,y in m.items() if x in labels} for m in raw]
    negative = {x:(x+1)%5 if x < 5 else x for x in range(68)}
    check([negative],set(range(68)),r['negative'])
    actual_pairs = check(integer(r['actual_maps']),labels,r['actual'])
    for j,fit in enumerate(r['controls']+[r['actual']]):
        name = f'control_{j:02}' if j < 16 else 'actual'
        path = HERE/f'{name}.log'
        assert hashlib.sha256(path.read_bytes()).hexdigest() == fit['log_sha256']
        assert 'num_search_workers: 16' in path.read_text()
    out = {'status':'PASS','actual_matched_pairs':actual_pairs,'control_matched_pairs':control_pairs,
           'negative_forced_unmatched':r['negative']['forced_unmatched'],
           'result_sha256':hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
           'auditor_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
