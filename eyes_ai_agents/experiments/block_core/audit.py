import hashlib
import itertools
import json
from pathlib import Path
import audit_helper as helper

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT/'experiments/block_wreath'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def integer(maps):
    return [{int(k):v for k,v in m.items()} for m in maps]


def core_of(maps):
    graph = {x:set() for x in range(83)}
    for m in maps:
        for x,y in m.items():
            graph[x].add(y); graph[y].add(x)
    todo,groups = set(range(83)),[]
    while todo:
        group = {min(todo)}
        while True:
            bigger = group | set().union(*(graph[x] for x in group))
            if bigger == group:
                break
            group = bigger
        groups.append(sorted(group)); todo -= group
    return max(groups,key=len)


def check_conversion(raw,model):
    labels = core_of(raw)
    assert labels == model['raw_labels']
    assert model['latent_vertices'] == list(range(len(labels),81))
    indices = {x:k for k,x in enumerate(labels)}
    maps = [{indices[x]:indices[y] for x,y in m.items() if x in indices} for m in raw]
    assert maps == integer(model['maps'])
    return maps


def fixed_completion_exists(raw,model,fit):
    classes = {x:int(fit['classes'][str(k)]) for k,x in enumerate(model['raw_labels'])}
    outside = sorted(set(range(83))-set(classes))
    deficits = [9-sum(v == b for v in classes.values()) for b in range(9)]
    q = fit['block_actions']
    extra = [{x:y for x,y in m.items() if x in outside} for m in raw]
    special = {x for m in extra for pair in m.items() for x in pair}
    checked = 0
    for pair in itertools.combinations(outside,2):
        aux = set(pair)
        if any((x in aux) != (y in aux) for m in extra for x,y in m.items()):
            continue
        labels = sorted(special-aux)
        for assignment in itertools.product(range(9),repeat=len(labels)):
            checked += 1
            counts = [assignment.count(b) for b in range(9)]
            if any(counts[b] > deficits[b] for b in range(9)):
                continue
            d = dict(zip(labels,assignment))
            if all(all(x in aux or q[j][d[x]] == d[y] for x,y in m.items()) for j,m in enumerate(extra)):
                return True,checked
    return False,checked


def main():
    r = json.loads((HERE/'result.json').read_text())
    old = json.loads((OLD/'result.json').read_text())
    for name,h in r['hashes'].items():
        assert sha(ROOT/name) == h
    full_lifts = 0
    for j,(c,fit) in enumerate(zip(old['tiny'],r['tiny'],strict=True)):
        maps = integer(c['maps'])
        count = 0
        for pair in itertools.combinations(range(1,6),2):
            a = {0,*pair}; b = set(range(6))-a
            count += all({m[x] for x in a} in (a,b) and {m[x] for x in b} in (a,b) for m in maps)
        assert count == c['feasible_partitions']
        assert (count > 0) == (fit['status'] in ('OPTIMAL','FEASIBLE'))
        full_lifts += helper.check_fit(f'tiny_{j}',maps,fit,[3,3],2)
    sources = json.loads((OLD/'sources.json').read_text())
    for j,(s,model,fit) in enumerate(zip(sources,r['control_models'],r['controls'],strict=True)):
        chart,actions,raw = helper.regenerate(s['seed'])
        assert (chart,actions,raw) == (s['chart'],s['actions'],integer(s['maps']))
        maps = check_conversion(raw,model)
        full_lifts += helper.check_fit(f'source_{j}',maps,fit,[9]*9,9)
        # Independent truth restriction plus latent filling makes81normal
        # model points with exact capacities9; no auxiliary corpus values added.
        labels = model['raw_labels']
        assert all(chart[x] < 81 for x in labels)
        others = sorted(x for x in range(83) if chart[x] < 81 and x not in labels)
        rows = [chart[x]//9 for x in labels+others]
        assert len(rows) == 81 and [rows.count(b) for b in range(9)] == [9]*9
        q = [[p[9*b]//9 for b in range(9)] for p in actions]
        for m,p in zip(maps,q,strict=True):
            assert all(rows[y] == p[rows[x]] for x,y in m.items())
    corpus = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,corpus.values())) == 1036
    raw = []
    for a,s,e,b,t in [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
                      ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]:
        cells = list(zip(corpus[a][s:e],corpus[b][t:t+e-s]))
        m = dict(cells)
        assert len(set(m.values())) == len(m) and all(m[x] == y for x,y in cells)
        raw.append(m)
    maps = check_conversion(raw,r['actual_model'])
    assert len(r['actual_model']['raw_labels']) == 68
    assert len(r['actual_model']['latent_vertices']) == 13
    actual = r['actual']
    if actual:
        full_lifts += helper.check_fit('actual',maps,actual,[9]*9,9)
    completion = r['completion']
    if completion:
        exists,checked = fixed_completion_exists(raw,r['actual_model'],actual)
        assert exists == (completion['status'] == 'FULL_COMPLETION')
        if exists:
            classes = {int(x):v for x,v in completion['classes'].items()}
            assert [sum(v == b for v in classes.values()) for b in range(10)] == [9]*9+[2]
            for m,p in zip(raw,completion['permutations'],strict=True):
                assert sorted(p) == list(range(83)) and all(p[x] == y for x,y in m.items())
    out = {'status':'PASS','tiny_partition_cases':80,'full_lift_permutations_replayed':full_lifts,
           'actual_status':actual['status'] if actual else 'UNRUN','core_symbols':68,'latent_model_vertices':13,
           'outside_completion_run':completion is not None,'independent_unsat_proof':False,
           'planned_seed':698,'actual_seed':697,'seed_protocol_deviation':True,
           'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__)),
           'audit_helper_sha256':sha(HERE/'audit_helper.py')}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
