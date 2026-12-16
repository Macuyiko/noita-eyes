from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import rotation_audit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
           ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def integer(maps):
    return [{int(k):v for k,v in m.items()} for m in maps]


def flat(state):
    return [3*c+(o+k)%3 for c,o in state for k in range(3)]+[81,82]


def encode(word,initial,chart):
    a = flat(initial); out = []
    for selector in word:
        head = selector+3
        out.append(chart[a[head]])
        if head < 81:
            start = head-head%3
            packet,pivot = a[start:start+3],a[:3]
            a[:3],a[start:start+3] = packet[1:]+packet[:1],pivot
    return out,a


def legal(panels,blocks):
    classes = {x:j for j,b in enumerate(blocks) for x in b}
    for row in panels.values():
        normal = [classes[x] for x in row[1:] if classes[x] != len(blocks)-1]
        if any(x == y for x,y in zip(normal,normal[1:])):
            return False
    return True


def fit_check(name,panels,maps,fit,k):
    assert fit['seed'] == 703 and fit['hints'] == 0 and fit['workers'] == (1 if k == 2 else 16)
    assert sha(HERE/f'{name}.log') == fit['log_sha256']
    # Enumerate all intervals, rather than producer's early-stopping loop.
    guards = set()
    for row in panels.values():
        for p in range(1,len(row)-1):
            for q in range(p+1,len(row)):
                interior = set(row[p+1:q])
                if len(interior) <= 2:
                    a,b = sorted((row[p],row[q]))
                    guards.add((a,b,tuple(sorted(interior))))
    guards = sorted(guards)
    assert len(guards) == fit['temporal_guards']
    assert hashlib.sha256(json.dumps(guards,separators=(',',':')).encode()).hexdigest() == fit['guards_sha256']
    if fit['status'] not in ('OPTIMAL','FEASIBLE'):
        return False
    blocks = fit['blocks']
    assert list(map(len,blocks)) == [3]*k+[2]
    classes = {int(x):v for x,v in fit['classes'].items()}
    assert sorted(x for block in blocks for x in block) == list(range(3*k+2))
    assert all(classes[x] == b for b,block in enumerate(blocks) for x in block)
    assert legal(panels,blocks)
    assert all(classes[a] != classes[b] or classes[a] == k or any(classes[x] != k for x in interior) for a,b,interior in guards)
    for m,q,p in zip(maps,fit['block_actions'],fit['permutations'],strict=True):
        assert sorted(q[:-1]) == list(range(k)) and q[-1] == k
        assert sorted(p) == list(range(3*k+2))
        assert all(p[x] == y and classes[y] == q[classes[x]] for x,y in m.items())
        assert all(p[x] == x for x in blocks[-1])
        for b,block in enumerate(blocks):
            assert {p[x] for x in block} == set(blocks[q[b]])
    key = {key:fit[key] for key in ('blocks','block_actions','permutations')}
    assert hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest() == fit['witness_sha256']
    return True


def main():
    r = json.loads((HERE/'result.json').read_text())
    for name,h in r['hashes'].items():
        assert sha(ROOT/name) == h
    tiny_cases = 0
    for j,c in enumerate(r['tiny']):
        maps = integer(c['maps']); count = 0
        for aux in itertools.combinations(range(8),2):
            rest = sorted(set(range(8))-set(aux))
            for pair in itertools.combinations(rest[1:],2):
                first = {rest[0],*pair}; blocks = [sorted(first),sorted(set(rest)-first),list(aux)]
                valid = legal(c['panels'],blocks)
                for m in maps:
                    if not all({m[x] for x in block} in [set(b) for b in blocks[:2]] for block in blocks[:2]):
                        valid = False
                    if any(m[x] != x for x in aux):
                        valid = False
                count += valid; tiny_cases += 1
        assert count == c['partitions'] and bool(count) == fit_check(f'tiny_{j}',c['panels'],maps,c['fit'],2)
    sources = json.loads((HERE/'sources.json').read_text())
    for j,(s,fit,diagnostic) in enumerate(zip(sources,r['controls'],r['control_rotation_diagnostics'],strict=True)):
        chart = s['chart']; maps = integer(s['maps'])
        assert sorted(chart) == list(range(83))
        for name,word in s['inputs'].items():
            output,_ = encode(word,s['initials'][name],chart)
            assert output == s['panels'][name]
        for a,start,end,b,other in WINDOWS:
            assert s['inputs'][a][start:end] == s['inputs'][b][other:other+end-start]
        first = encode(s['inputs']['E1'][:34],s['initials']['E1'],chart)[1]
        second = encode(s['inputs']['W1'][:34],s['initials']['W1'],chart)[1]
        permutation = list(range(21))+[22,23,21,25,26,24]
        expected = [3*permutation[first[p]//3]+(first[p]%3+int(first[p]//3 == 0))%3 for p in range(81)]+[81,82]
        assert second == expected
        successor = list(range(83))
        for c in range(27):
            for f in range(3):
                successor[chart[3*c+f]] = chart[3*c+(f+1)%3]
        assert legal(s['panels'],s['blocks'])
        for m,p in zip(maps,s['relative_actions'],strict=True):
            assert sorted(p) == list(range(83)) and all(p[x] == y for x,y in m.items())
            assert all(successor[p[x]] == p[successor[x]] for x in range(83))
        fit_check(f'source_{j}',s['panels'],maps,fit,27)
        if diagnostic:
            rotation_audit.check(fit['blocks'],maps,fit['block_actions'],diagnostic)
    panels = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,panels.values())) == 1036
    maps = []
    for a,s,e,b,t in WINDOWS:
        edges = list(zip(panels[a][s:e],panels[b][t:t+e-s]))
        m = dict(edges); assert len(set(m.values())) == len(m) and all(m[x] == y for x,y in edges)
        maps.append(m)
    assert maps == integer(r['actual_maps'])
    if r['actual']:
        fit_check('actual',panels,maps,r['actual'],27)
    diag = r['actual_rotation_diagnostic']; cut_blocks = []
    if diag:
        rotation_audit.check(r['actual']['blocks'],maps,r['actual']['block_actions'],diag)
        if diag['status'] == 'ORIENTATION_CONTRADICTION':
            remaining = sorted(j for j,n in Counter(diag['odd_xor_cycle']).items() if n%2)
            used = sorted({diag['constraints'][j][key] for j in remaining for key in ('source','target')})
            cut_blocks = [r['actual']['blocks'][b] for b in used]
    out = {'status':'PASS','tiny_partitions_checked':tiny_cases,'full_recipe_sources_replayed':len(sources),
           'actual_S3_status':r['actual']['status'] if r['actual'] else 'UNRUN',
           'actual_C3_status':diag['status'] if diag else 'UNRUN','odd_cycle_triplet_pattern':cut_blocks,
           'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__)),
           'rotation_auditor_sha256':sha(HERE/'rotation_audit.py')}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__ == '__main__':
    main()
