"""Independently verify hypothesis removals and every compatibility witness."""
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT/'experiments/ordered_unsat_proof'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def parse(p):
    lines = p.read_text().splitlines()
    return int(lines[0].split()[2]),[tuple(map(int,line.split()))[:-1] for line in lines[1:]]


def audit_case(fit):
    original,name,drop = fit['original'],fit['name'],fit['drop']
    meta = json.loads((OLD/f'{original}.meta.json').read_text())
    maps = [{int(k):v for k,v in m.items()} for m in meta['maps']]
    variables,cnf = parse(OLD/f'{original}.cnf')
    n,removed = meta['n'],set()
    if drop is not None:
        expected = set()
        for x,y in maps[drop].items():
            for coord in (meta['left'],meta['right']):
                if drop == len(maps)-1:
                    for k,p in enumerate(meta['stutters']):
                        for a in range(n):
                            expected.add((-meta['kinds'][k],-coord[str(x)][a],coord[str(y)][p[a]]))
                else:
                    for a,b in itertools.product(range(n),repeat=2):
                        expected.add((-coord[str(x)][a],-meta['actions'][drop][a][b],coord[str(y)][b]))
        removed = {j for j,c in enumerate(cnf) if c in expected}
        assert {cnf[j] for j in removed} == expected
        assert removed == set(fit['removed_clause_indices'])
    else:
        assert not fit['removed_clause_indices']
    nv,retained = parse(HERE/f'{name}.cnf')
    assert nv == variables and retained == [c for j,c in enumerate(cnf) if j not in removed]
    assert sha(OLD/f'{original}.cnf') == fit['original_cnf_sha256']
    assert sha(OLD/f'{original}.meta.json') == fit['metadata_sha256']
    assert sha(HERE/f'{name}.cnf') == fit['cnf_sha256']
    assert fit['threads'] == 16 and fit['budget'] == 90
    if fit['status'] != 'SAT':
        return {'name':name,'status':fit['status'],'removed':len(removed),'positive':False}
    truth = {v for v in fit['model'] if v > 0}
    assert len(fit['model']) == variables
    assert all(any(v in truth if v > 0 else -v not in truth for v in c) for c in retained)
    chart = {int(k):v for k,v in fit['chart'].items()}
    assert len(chart) == len(meta['labels']) and len({tuple(v) for v in chart.values()}) == len(chart)
    assert all(0 <= a < n and 0 <= b < n and a != b for a,b in chart.values())
    bad_by_map = []
    for j,(m,p) in enumerate(zip(maps,fit['permutations'],strict=True)):
        assert sorted(p) == list(range(n))
        bad = [[x,y] for x,y in m.items() if [p[a] for a in chart[x]] != chart[y]]
        assert j == drop or not bad
        bad_by_map.append(bad)
    assert bad_by_map == fit['failed_edges_by_map']
    key = {'chart':fit['chart'],'permutations':fit['permutations']}
    key_hash = hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    chart_pairs = {tuple(v) for v in chart.values()}
    outside = sum((b,a) not in chart_pairs for a,b in chart_pairs)
    assert outside <= n*(n-1)-len(chart)
    return {'name':name,'status':'SAT','removed':len(removed),'positive':True,
            'failed_dropped_edges':len(bad_by_map[drop]) if drop is not None else 0,
            'external_reversal_partners':outside,'witness_sha256':key_hash}


def main():
    r = json.loads((HERE/'result.json').read_text())
    for name,h in r['hashes'].items():
        assert sha(ROOT/name) == h
    cases = r['tiny']+r['controls']+([r['full']] if r['full'] else [])+r['subsets']
    checked = [audit_case(c) for c in cases]
    raw = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,raw.values())) == 1036
    meta = json.loads((OLD/'actual.meta.json').read_text())
    labels = set(meta['labels'])
    maps = []
    for a,s,e,b,t in [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
                      ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]:
        m = dict(zip(raw[a][s:e],raw[b][t:t+e-s]))
        maps.append({str(x):y for x,y in m.items() if x in labels})
    assert maps == meta['maps']
    # Known full-size source truths still satisfy identical frozen CNF clauses.
    sources = json.loads((ROOT/'experiments/ordered_joint_chart/sources.json').read_text())
    for j,s in enumerate(sources):
        sm = json.loads((OLD/f'source_{j}.meta.json').read_text())
        _,cnf = parse(OLD/f'source_{j}.cnf')
        chart = s['chart'][:68]
        fixed = min(int(x) for x,y in sm['maps'][-1].items() if int(x) == y)
        if chart[fixed][0] > chart[fixed][1]:
            chart = [pair[::-1] for pair in chart]
        true = {sm['left'][str(x)][a] for x,(a,b) in enumerate(chart)}
        true |= {sm['right'][str(x)][b] for x,(a,b) in enumerate(chart)}
        for k,p in enumerate(s['permutations'][:3]):
            true |= {sm['actions'][k][a][b] for a,b in enumerate(p)}
        true.add(sm['kinds'][sm['stutters'].index(s['permutations'][-1])])
        assert all(any(v in true if v > 0 else -v not in true for v in c) for c in cnf)
    out = {'status':'PASS','cases':checked,'independent_unsat_certificate':False,
           'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
