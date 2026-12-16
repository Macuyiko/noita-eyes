import hashlib
import itertools
import json
from pathlib import Path
import random
import audit_helper as helper

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def integer(maps):
    return [{int(k):v for k,v in m.items()} for m in maps]


def saturated(maps,labels,a,b):
    groups = [{a,b}]+[{x} for x in labels if x not in (a,b)]
    ops = maps+[{y:x for x,y in m.items()} for m in maps]
    while True:
        before = {frozenset(g) for g in groups}
        for op in ops:
            for block in groups[:]:
                images = {op[x] for x in block if x in op}
                if len(images) < 2:
                    continue
                touched = [g for g in groups if g & images]
                if len(touched) > 1:
                    union = set().union(*touched)
                    groups = [g for g in groups if not g & images]+[union]
        if before == {frozenset(g) for g in groups}:
            return sorted(sorted(g) for g in groups)


def regen(seed,k,b):
    rng = random.Random(seed)
    chart = rng.sample(range(83),83)
    inverse = {x:j for j,x in enumerate(chart)}
    actions = []
    for j in range(4):
        rows = rng.sample(range(k),k) if j < 3 else list(range(k))
        columns = [rng.sample(range(b),b) for _ in range(k)] if j < 3 else [list(range(b)) for _ in range(k)]
        if j == 3:
            columns[0][:3] = [1,2,0]; columns[1][:3] = [1,2,0]
        aux = rng.sample(range(2),2) if j < 3 else [0,1]
        p = [b*rows[x//b]+columns[x//b][x%b] if x < 81 else 81+aux[x-81] for x in range(83)]
        actions.append(p)
    full = [{x:inverse[p[chart[x]]] for x in range(83)} for p in actions]
    maps = []
    for m,size in zip(full[:3],(26,29,27)):
        maps.append({x:m[x] for x in rng.sample(range(83),size)})
    m = full[-1]
    fixed = rng.sample([x for x in range(83) if chart[x] < 81 and m[x] == x],8)+[inverse[81],inverse[82]]
    head = next(x for x in rng.sample(range(83),83) if len({x,m[x],m[m[x]]}) == 3)
    chain = {head,m[head],m[m[head]]}
    other = next(x for x in rng.sample(range(83),83) if m[x] != x and x not in chain and m[x] not in chain)
    maps.append({**{x:x for x in fixed},head:m[head],m[head]:m[m[head]],other:m[other]})
    return chart,actions,maps


def proof_check(maps,labels,record):
    cells = {x:{x} for x in labels}
    ops = maps+[{y:x for x,y in m.items()} for m in maps]
    for t,step in enumerate(record['trace']):
        if t == 0:
            assert step[0] == -1 and step[1:] == record['initial']
            a,b = step[1:]
        else:
            j,u,x,v,y = step
            assert ops[j][u] == v and ops[j][x] == y
            assert cells[u] == cells[x]
            a,b = v,y
        assert cells[a] != cells[b]
        merged = cells[a] | cells[b]
        for v in merged:
            cells[v] = merged
    groups = sorted({tuple(sorted(c)) for c in cells.values()})
    assert groups == list(map(tuple,record['groups']))
    for op in ops:
        for group in groups:
            images = {op[x] for x in group if x in op}
            assert not images or len({tuple(sorted(cells[x])) for x in images}) == 1
    return max(map(len,groups))


def main():
    r = json.loads((HERE/'result.json').read_text())
    for name,h in r['hashes'].items():
        assert sha(ROOT/name) == h
    old = json.loads((ROOT/'experiments/block_wreath/result.json').read_text())
    lifted = 0
    for j,(c,fit) in enumerate(zip(old['tiny'],r['tiny'],strict=True)):
        maps = integer(c['maps']); count = 0
        for pair in itertools.combinations(range(1,6),2):
            a = {0,*pair}; b = set(range(6))-a
            count += all({m[x] for x in a} in (a,b) and {m[x] for x in b} in (a,b) for m in maps)
        assert count == c['feasible_partitions']
        assert bool(count) == (fit['status'] in ('OPTIMAL','FEASIBLE'))
        lifted += helper.check_fit(f'tiny_{j}',maps,fit,[3,3],2)
    rows = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,rows.values())) == 1036
    raw = []
    for a,s,e,b,t in [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
                      ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]:
        edges = list(zip(rows[a][s:e],rows[b][t:t+e-s]))
        m = dict(edges)
        assert len(set(m.values())) == len(m) and all(m[x] == y for x,y in edges)
        raw.append(m)
    assert raw == integer(r['raw_maps'])
    labels = r['core_labels']
    maps = [{x:y for x,y in m.items() if x in labels} for m in raw]
    bound_checks = 0
    for a,b,size in r['bounds']:
        assert max(map(len,saturated(maps,labels,a,b))) == size
        bound_checks += 1
    sources = json.loads((HERE/'sources.json').read_text())
    for name,outcome in r['outcomes'].items():
        k,b = outcome['block_count'],outcome['block_size']
        for source,control in zip(sources[name],outcome['controls'],strict=True):
            chart,actions,smaps = regen(source['seed'],k,b)
            assert (chart,actions,smaps) == (source['chart'],source['actions'],integer(source['maps']))
            core = sorted({x for row in control['bounds'] for x in row[:2]})
            restricted = [{x:y for x,y in m.items() if x in core} for m in smaps]
            for x,y,size in control['bounds']:
                assert max(map(len,saturated(restricted,core,x,y))) == size
                assert size <= b or chart[x]//b != chart[y]//b
                bound_checks += 1
            inv = {slot:x for x,slot in enumerate(chart)}
            for m,p in zip(smaps,actions,strict=True):
                assert sorted(p) == list(range(83))
                assert all(inv[p[chart[x]]] == y for x,y in m.items())
        if outcome['clique']['clique']:
            clique = outcome['clique']['clique']
            assert len(clique) == k+1 and len(set(clique)) == k+1
            expected = {frozenset(pair) for pair in itertools.combinations(clique,2)}
            assert {frozenset(c['initial']) for c in outcome['certificates']} == expected
            for certificate in outcome['certificates']:
                assert proof_check(maps,labels,certificate) > b
        for j,fit in enumerate(outcome['fits']):
            lifted += helper.check_fit(f'{name}_source_{j}',integer(sources[name][j]['maps']),fit,[b]*k+[2],k)
        if outcome['actual_fit']:
            lifted += helper.check_fit(f'{name}_actual',raw,outcome['actual_fit'],[b]*k+[2],k)
    out = {'status':'PASS','tiny_partition_cases':80,'closure_pairs_recomputed':bound_checks,
           'full_permutations_replayed':lifted,'certified_case':'3x27','compatible_case':'27x3',
           'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__)),
           'audit_helper_sha256':sha(HERE/'audit_helper.py')}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
