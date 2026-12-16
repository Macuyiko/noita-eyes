"""Independent finite block-system oracle and83-point permutation checks."""
import hashlib
import itertools
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def integer(maps):
    return [{int(k):v for k,v in m.items()} for m in maps]


def regenerate(seed):
    rng = random.Random(seed)
    slots = rng.sample(range(83),83)
    inverse = {v:k for k,v in enumerate(slots)}
    permutations = []
    for j in range(4):
        blocks = rng.sample(range(9),9) if j < 3 else [0,1,2,3,4,5,7,8,6]
        internal = [rng.sample(range(9),9) for _ in range(9)] if j < 3 else [list(range(9)) for _ in range(9)]
        if j == 3:
            internal[0][:3] = [1,2,0]
        aux = rng.sample(range(2),2) if j < 3 else [0,1]
        p = []
        for x in range(83):
            if x < 81:
                block,position = divmod(x,9)
                p.append(9*blocks[block]+internal[block][position])
            else:
                p.append(81+aux[x-81])
        permutations.append(p)
    full = [{x:inverse[p[slots[x]]] for x in range(83)} for p in permutations]
    maps = []
    for p,size in zip(full[:3],(26,29,27)):
        maps.append({x:p[x] for x in rng.sample(range(83),size)})
    p = full[-1]
    fixed = rng.sample([x for x in range(83) if slots[x] < 81 and p[x] == x],8)+[inverse[81],inverse[82]]
    head = next(x for x in rng.sample(range(83),83) if len({x,p[x],p[p[x]]}) == 3)
    chain = {head,p[head],p[p[head]]}
    other = next(x for x in rng.sample(range(83),83) if p[x] != x and x not in chain and p[x] not in chain)
    maps.append({**{x:x for x in fixed},head:p[head],p[head]:p[p[head]],other:p[other]})
    return slots,permutations,maps


def check_fit(name,maps,fit,capacities,normal):
    assert fit['workers'] == (1 if len(capacities) == 2 else 16)
    assert fit['seed'] == 697 and fit['hints'] == 0
    text = (HERE/f'{name}.log').read_text()
    assert sha(HERE/f'{name}.log') == fit['log_sha256']
    assert f'num_search_workers: {fit["workers"]}' in text
    assert f'status: {fit["status"]}' in text
    if fit['status'] not in ('OPTIMAL','FEASIBLE'):
        return 0
    classes = {int(x):v for x,v in fit['classes'].items()}
    total = sum(capacities)
    assert sorted(classes) == list(range(total))
    blocks = [[x for x in range(total) if classes[x] == b] for b in range(len(capacities))]
    assert blocks == fit['blocks'] and list(map(len,blocks)) == capacities
    seen = []
    for x in fit['components'][0]:
        b = classes[x]
        if b not in seen:
            assert b == len(seen)
            seen.append(b)
    for mapping,q,p in zip(maps,fit['block_actions'],fit['permutations'],strict=True):
        assert sorted(q[:normal]) == list(range(normal))
        if normal < len(capacities):
            assert q[-1] == normal
        assert sorted(p) == list(range(total))
        assert all(p[x] == y and classes[y] == q[classes[x]] for x,y in mapping.items())
        for b,block in enumerate(blocks):
            assert {p[x] for x in block} == set(blocks[q[b]])
            free_source = [x for x in block if x not in mapping]
            used_target = {mapping[x] for x in block if x in mapping}
            free_target = [y for y in blocks[q[b]] if y not in used_target]
            assert [p[x] for x in free_source] == free_target
    key = {k:fit[k] for k in ('blocks','block_actions','permutations')}
    assert hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest() == fit['witness_sha256']
    return len(fit['permutations'])


def main():
    r = json.loads((HERE/'result.json').read_text())
    for name,h in r['hashes'].items():
        assert sha(ROOT/name) == h
    full_perms = 0
    for j,case in enumerate(r['tiny']):
        maps = integer(case['maps'])
        valid = []
        for first in itertools.combinations(range(1,6),2):
            blocks = [{0,*first},set(range(6))-{0,*first}]
            if all(all({mapping[x] for x in block} in blocks for block in blocks) for mapping in maps):
                valid.append(blocks)
        assert len(valid) == case['feasible_partitions']
        assert bool(valid) == (case['fit']['status'] in ('OPTIMAL','FEASIBLE'))
        full_perms += check_fit(f'tiny_{j}',maps,case['fit'],[3,3],2)
    sources = json.loads((HERE/'sources.json').read_text())
    for j,(source,fit) in enumerate(zip(sources,r['controls'],strict=True)):
        chart,actions,maps = regenerate(source['seed'])
        assert (chart,actions,maps) == (source['chart'],source['actions'],integer(source['maps']))
        assert sorted(chart) == list(range(83))
        inverse = {v:k for k,v in enumerate(chart)}
        classes = {x:(chart[x]//9 if chart[x] < 81 else 9) for x in range(83)}
        assert [sum(v == b for v in classes.values()) for b in range(10)] == [9]*9+[2]
        for p,mapping in zip(actions,maps,strict=True):
            assert sorted(p) == list(range(83))
            assert all(inverse[p[chart[x]]] == y for x,y in mapping.items())
        full_perms += check_fit(f'source_{j}',maps,fit,[9]*9+[2],9)
    raw = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,raw.values())) == 1036
    maps = []
    for a,s,e,b,t in [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
                      ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]:
        pairs = list(zip(raw[a][s:e],raw[b][t:t+e-s]))
        m = dict(pairs)
        assert len(set(m.values())) == len(m) and all(m[x] == y for x,y in pairs)
        maps.append(m)
    assert maps == integer(r['actual_maps'])
    if r['actual']:
        full_perms += check_fit('actual',maps,r['actual'],[9]*9+[2],9)
    core = set(r['actual']['components'][0]) if r['actual'] else set()
    outside = [{x:y for x,y in m.items() if x not in core} for m in maps]
    out = {'status':'PASS','tiny_partitions_checked':80,'full_permutations_replayed':full_perms,
           'actual_status':r['actual']['status'] if r['actual'] else 'UNRUN',
           'outside_core_edges':outside,'independent_unsat_proof':False,
           'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
