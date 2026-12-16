"""Independent set-partition saturation and complete chart replay."""
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def integer(maps):
    return [{int(k):v for k,v in m.items()} for m in maps]


def saturated(maps,labels,pair):
    selected = set(pair)
    groups = [selected]+[{x} for x in labels if x not in selected]
    operations = maps+[{y:x for x,y in m.items()} for m in maps]
    while True:
        before = {frozenset(g) for g in groups}
        for operation in operations:
            for block in groups[:]:
                if len(block) < 2:
                    continue
                images = {operation[x] for x in block if x in operation}
                if len(images) < 2:
                    continue
                touched = [g for g in groups if g & images]
                if len(touched) > 1:
                    merged = set().union(*touched)
                    groups = [g for g in groups if not g & images]+[merged]
        if {frozenset(g) for g in groups} == before:
            return sorted(sorted(g) for g in groups)


def check_bounds(maps,labels,records):
    assert {tuple(row[:2]) for row in records} == set(itertools.combinations(labels,2))
    for a,b,minimum in records:
        groups = saturated(maps,labels,(a,b))
        assert max(map(len,groups)) == minimum
    return len(records)


def replay(maps,chart,actions,n):
    assert len({tuple(p) for p in chart.values()}) == len(chart)
    assert all(0 <= a < n and 0 <= b < n for a,b in chart.values())
    for m,(r,c) in zip(maps,actions,strict=True):
        assert sorted(r) == sorted(c) == list(range(n))
        for x,y in m.items():
            assert chart[y] == [r[chart[x][0]],c[chart[x][1]]]


def fit_check(name,maps,labels,fit,n):
    assert fit['seed'] == 696 and fit['hints'] == 0
    assert fit['workers'] == (1 if n == 3 else 16)
    assert sha(HERE/f'{name}.log') == fit['log_sha256']
    if fit['status'] not in ('FEASIBLE','OPTIMAL'):
        return False
    chart = {int(k):p for k,p in fit['chart'].items()}
    replay(maps,chart,fit['permutations'],n)
    for axis in (0,1):
        seen = []
        for x in labels:
            value = chart[x][axis]
            if value not in seen:
                assert value == len(seen)
                seen.append(value)
    key = {'chart':chart,'permutations':fit['permutations']}
    assert hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest() == fit['witness_sha256']
    return True


def main():
    screen = json.loads((HERE/'screen.json').read_text())
    result = json.loads((HERE/'result.json').read_text())
    for receipt in (screen,result):
        for name,h in receipt['hashes'].items():
            assert sha(ROOT/name) == h
    count = 0
    for case in screen['tiny']:
        maps = integer(case['maps'])
        labels = list(range(9))
        # Independent generated group action on complete label permutations.
        group,queue = {tuple(labels)},[tuple(labels)]
        while queue:
            p = queue.pop()
            for m in maps:
                q = tuple(m[x] for x in p)
                if q not in group:
                    group.add(q); queue.append(q)
        assert len(group) == case['group_size']
        for a,b in itertools.combinations(labels,2):
            links = [(g[a],g[b]) for g in group]
            partition = saturated(maps,labels,(a,b))
            # Every orbital link lies in one closure block and all blocks are
            # connected through those links (singleton vertices allowed).
            for block in partition:
                found = {min(block)}
                while True:
                    new = found | {y for x,y in links if x in found} | {x for x,y in links if y in found}
                    if new == found:
                        break
                    found = new
                assert found == set(block)
            count += 1
    sources = json.loads((HERE/'sources.json').read_text())
    for source,control in zip(sources,screen['controls'],strict=True):
        maps = integer(source['maps'])
        chart = {x:p for x,p in enumerate(source['chart'][:68])}
        replay(maps,chart,source['actions'],9)
        count += check_bounds(maps,list(range(68)),control['bounds'])
        assert control['search']['clique'] is None
        assert all(size <= 9 or (chart[a][0] != chart[b][0] and chart[a][1] != chart[b][1])
                   for a,b,size in control['bounds'])
    negative = screen['negative']
    count += check_bounds(integer(negative['maps']),list(range(10)),negative['bounds'])
    assert len(negative['search']['clique']) == 10
    assert all(size == 10 for _,_,size in negative['bounds'])
    actual = screen['actual']
    maps,labels = integer(actual['maps']),actual['labels']
    count += check_bounds(maps,labels,actual['bounds'])
    rows = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,rows.values())) == 1036
    recomputed = []
    for a,s,e,b,t in [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
                      ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]:
        m = dict(zip(rows[a][s:e],rows[b][t:t+e-s]))
        recomputed.append({x:y for x,y in m.items() if x in labels})
    assert maps == recomputed
    # A separate greedy proper coloring with <=9 colors certifies no10clique
    # in this particular forbidden graph, without relying on search receipt.
    edges = [(a,b) for a,b,size in actual['bounds'] if size > 9]
    neighbors = {x:set() for x in labels}
    for a,b in edges:
        neighbors[a].add(b); neighbors[b].add(a)
    colors = {}
    for x in sorted(labels,key=lambda x:(-len(neighbors[x]),x)):
        forbidden = {colors[y] for y in neighbors[x] if y in colors}
        colors[x] = next(k for k in range(68) if k not in forbidden)
    assert max(colors.values()) < 9 and actual['search']['clique'] is None
    positives = 0
    for j,fit in enumerate(result['tiny']):
        positives += fit_check(f'tiny_fit_{j}',integer(screen['tiny'][j]['maps']),list(range(9)),fit,3)
    for j,fit in enumerate(result['controls']):
        positives += fit_check(f'source_fit_{j}',integer(sources[j]['maps']),list(range(68)),fit,9)
    if result['actual']:
        positives += fit_check('actual_fit',maps,labels,result['actual'],9)
    out = {'status':'PASS','closure_pairs_checked':count,'positive_fits_replayed':positives,
           'actual_forbidden_pairs':len(edges),'forbidden_graph_colors':max(colors.values())+1,
           'actual_status':result['actual']['status'] if result['actual'] else 'UNRUN',
           'independent_unsat_proof':False,'result_sha256':sha(HERE/'result.json'),
           'screen_sha256':sha(HERE/'screen.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
