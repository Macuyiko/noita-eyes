"""Reconstruct literal semantics independently; externally check proof receipts."""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT/'experiments/ordered_joint_chart'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((HERE/name).read_text())


def clause_audit(name):
    meta = read(f'{name}.meta.json')
    n,labels = meta['n'],meta['labels']
    maps = [{int(k):v for k,v in m.items()} for m in meta['maps']]
    left = {x:[2*n*j+a+1 for a in range(n)] for j,x in enumerate(labels)}
    right = {x:[2*n*j+n+a+1 for a in range(n)] for j,x in enumerate(labels)}
    offset = 2*n*len(labels)
    matrices = [[[offset+j*n*n+a*n+b+1 for b in range(n)] for a in range(n)]
                for j in range(len(maps)-1)]
    stutters = meta['stutters']
    assert stutters == ([[0,1,2],[0,2,1],[1,2,0]] if n == 3 else
                        [[0,1,2,3,4,5,7,8,6],[0,1,2,3,4,6,7,8,5],
                         [0,1,2,3,5,4,7,8,6],[0,1,2,3,5,6,7,8,4]])
    kinds = [offset+len(matrices)*n*n+k+1 for k in range(len(stutters))]
    assert {int(k):v for k,v in meta['left'].items()} == left
    assert {int(k):v for k,v in meta['right'].items()} == right
    assert matrices == meta['actions'] and kinds == meta['kinds']
    for p in stutters:
        assert sorted(p) == list(range(n))
    expected = Counter()
    def add(literals):
        expected[tuple(sorted(literals))] += 1
    for block in list(left.values())+list(right.values())+[kinds]+[row for matrix in matrices for row in matrix]+[list(col) for matrix in matrices for col in zip(*matrix)]:
        add(block)
        for a,b in itertools.combinations(block,2):
            add([-a,-b])
    for x in labels:
        for a in range(n):
            add([-left[x][a],-right[x][a]])
    for a,b in itertools.permutations(range(n),2):
        for x,y in itertools.combinations(labels,2):
            add([-left[x][a],-left[y][a],-right[x][b],-right[y][b]])
    for j,m in enumerate(maps):
        for x,y in m.items():
            for coords in (left,right):
                if j == len(matrices):
                    for k,p in enumerate(stutters):
                        for a,image in enumerate(p):
                            add([-kinds[k],-coords[x][a],coords[y][image]])
                else:
                    for a,b in itertools.product(range(n),repeat=2):
                        add([-coords[x][a],-matrices[j][a][b],coords[y][b]])
    fixed = sorted(x for x,y in maps[-1].items() if x == y)
    if fixed:
        for a,b in itertools.product(range(n),repeat=2):
            if not a < b:
                add([-left[fixed[0]][a],-right[fixed[0]][b]])
    lines = (HERE/f'{name}.cnf').read_text().splitlines()
    assert lines[0] == f'p cnf {kinds[-1]} {meta["clauses"]}'
    clauses = [list(map(int,line.split()))[:-1] for line in lines[1:]]
    assert Counter(tuple(sorted(c)) for c in clauses) == expected
    return meta,maps,left,right,matrices,kinds,clauses


def satisfies(clauses,truth):
    return all(any((v in truth) if v > 0 else (-v not in truth) for v in c) for c in clauses)


def replay(maps,chart,actions):
    assert len({tuple(v) for v in chart.values()}) == len(chart)
    assert all(a != b for a,b in chart.values())
    for m,p in zip(maps,actions,strict=True):
        assert sorted(p) == list(range(len(p)))
        for x,y in m.items():
            assert chart[y] == [p[v] for v in chart[x]]


def main():
    r = read('result.json')
    for name,h in r['hashes'].items():
        assert sha(ROOT/name) == h
    sources = json.loads((OLD/'sources.json').read_text())
    native_cases = [(f'tiny_{j}',fit) for j,fit in enumerate(r['tiny'])]
    native_cases += [(f'source_{j}',fit) for j,fit in enumerate(r['controls'])]
    if r['actual'] is not None:
        native_cases.append(('actual',r['actual']))
    total_clauses,proofs = 0,0
    for name,fit in native_cases:
        meta,maps,left,right,matrices,kinds,clauses = clause_audit(name)
        total_clauses += len(clauses)
        assert sha(HERE/f'{name}.cnf') == fit['cnf_sha256']
        assert sha(HERE/f'{name}.meta.json') == fit['meta_sha256']
        if name.startswith('source'):
            s = sources[int(name.split('_')[1])]
            assert maps == [{int(k):v for k,v in m.items()} for m in s['maps']]
            chart = {x:s['chart'][x][:] for x in meta['labels']}
            fixed = min(x for x,y in maps[-1].items() if x == y)
            if chart[fixed][0] > chart[fixed][1]:
                chart = {x:pair[::-1] for x,pair in chart.items()}
            actions = s['permutations']
            truth = {left[x][a] for x,(a,b) in chart.items()} | {right[x][b] for x,(a,b) in chart.items()}
            truth |= {matrices[j][a][actions[j][a]] for j in range(3) for a in range(9)}
            truth.add(kinds[meta['stutters'].index(actions[-1])])
            assert satisfies(clauses,truth)
        if fit['status'] == 'SAT':
            truth = {v for v in fit['model'] if v > 0}
            assert satisfies(clauses,truth)
            chart = {int(k):v for k,v in fit['chart'].items()}
            replay(maps,chart,fit['permutations'])
        elif fit['status'] == 'UNSAT':
            assert sha(HERE/f'{name}.drat') == fit['proof_sha256']
            assert sha(HERE/f'{name}.check.log') == fit['checker']['log_sha256']
            assert fit['checker']['verified'] == any(line.strip() == 's VERIFIED'
                                                    for line in (HERE/f'{name}.check.log').read_text().splitlines())
            proofs += int(fit['checker']['verified'])
    assert not r['invalid_proof']['verified']
    assert sha(HERE/'invalid.check.log') == r['invalid_proof']['log_sha256']
    if r['actual']:
        old = json.loads((OLD/'result.json').read_text())
        meta = read('actual.meta.json')
        assert meta['maps'] == old['actual_maps'] and meta['labels'] == old['actual_labels']
        raw = json.loads((ROOT/'data/corpus.json').read_text())['full']
        assert sum(map(len,raw.values())) == 1036
        labels = set(meta['labels'])
        maps = []
        for a,s,e,b,t in [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
                          ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]:
            m = dict(zip(raw[a][s:e],raw[b][t:t+e-s]))
            maps.append({x:y for x,y in m.items() if x in labels})
        assert maps == [{int(k):v for k,v in m.items()} for m in meta['maps']]
    # Repeat the full-size external verification independently of producer receipt.
    actual_rechecked = False
    if r['actual'] and r['actual']['status'] == 'UNSAT' and r['actual']['checker']['verified']:
        p = subprocess.run([str(HERE/'drat-trim.exe'),str(HERE/'actual.cnf'),str(HERE/'actual.drat')],
                           capture_output=True,text=True,timeout=60)
        (HERE/'audit_actual_checker.log').write_text(p.stdout+p.stderr)
        assert any(line.strip() == 's VERIFIED' for line in p.stdout.splitlines())
        actual_rechecked = True
    out = {'status':'PASS','semantically_checked_clauses':total_clauses,
           'verified_proofs':proofs,'actual_proof_rechecked':actual_rechecked,
           'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
