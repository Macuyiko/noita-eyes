from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import rotation_audit
import semantic_audit as S

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def integer(maps):
    return [{int(k):v for k,v in m.items()} for m in maps]


def tiny_partitions(case):
    good = []
    maps = integer(case['maps'])
    for aux in itertools.combinations(range(8),2):
        rest = sorted(set(range(8))-set(aux))
        for pair in itertools.combinations(rest[1:],2):
            a = {rest[0],*pair}; blocks = [sorted(a),sorted(set(rest)-a),list(aux)]
            if not S.legal(case['panels'],blocks):
                continue
            quotients = []; valid = True
            for m in maps:
                if any(m[x] != x for x in aux):
                    valid = False; break
                images = [{m[x] for x in block} for block in blocks[:2]]
                if not all(image in (set(blocks[0]),set(blocks[1])) for image in images):
                    valid = False; break
                quotients.append([0 if image == set(blocks[0]) else 1 for image in images]+[2])
            if valid and rotation_audit.all_orientations(blocks,maps,quotients):
                good.append({tuple(b) for b in blocks[:-1]})
    return good


def holds(cube,classes,n):
    for c in cube:
        value = classes[c[1]] == n if c[0] == 'aux' else classes[c[1]] == classes[c[2]]
        if value != c[-1]:
            return False
    return True


def symbolic(row,record):
    cube = record['cube']
    tests = {tuple(c[:-1]):c[-1] for c in cube}
    assert len(tests) == len(cube)
    def aux(label):
        return tests['aux',label]
    def same(a,b):
        return True if a == b else tests[('eq',*sorted((a,b)))]
    anchor = record['anchor']
    assert not aux(row[anchor])
    def visit(t):
        if aux(row[t]):
            return None
        previous = next((s for s in range(t-1,anchor-1,-1) if same(row[s],row[t])),None)
        if previous is None:
            return row[t]
        q = previous+1
        while aux(row[q]):
            q += 1
        assert q < t
        result = visit(q)
        assert result is not None
        return result
    a,b = [visit(t) for t in record['positions']]
    assert [a,b] == record['terminal_labels']
    assert (a is None) != (b is None) or (a is not None and b is not None and not same(a,b))


def physical(row,blocks,anchor,pairs):
    classes = {x:b for b,block in enumerate(blocks) for x in block}
    n = len(blocks)-1; head = classes[row[anchor]]
    if head == n:
        return None
    initial = [head]+[x for x in range(n) if x != head]
    deck = initial[:]; ranks = {}
    for p in range(anchor+1,max(max(pair) for pair in pairs)+1):
        c = classes[row[p]]
        if c == n:
            ranks[p] = n
        else:
            slot = deck.index(c)
            if slot == 0:
                return None
            ranks[p] = initial[slot]
            deck[slot],deck[0] = deck[0],deck[slot]
    return {tuple(pair) for pair in pairs if ranks[pair[0]] != ranks[pair[1]]}


def audit_tiny_cubes():
    # Generate unordered matchings by a different full-permutation quotient.
    partitions = set()
    for p in itertools.permutations(range(8)):
        normal = tuple(sorted(tuple(sorted(p[j:j+2])) for j in (0,2,4)))
        partitions.add(normal+(tuple(sorted(p[6:8])),))
    assert len(partitions) == 420
    saved = json.loads((HERE/'rank_tiny.json').read_text())
    count = comparisons = affected = broad = 0
    for fixture in saved['fixtures']:
        legal = []
        for blocks in sorted(partitions):
            bad = physical(fixture['row'],blocks,1,fixture['pairs'])
            if bad is not None:
                legal.append((blocks,bad))
        assert len(legal) == fixture['legal_partitions']
        for proof in fixture['proofs']:
            symbolic(fixture['row'],proof)
            count += 1; instances = 0
            for blocks,bad in legal:
                classes = {x:b for b,block in enumerate(blocks) for x in block}
                if holds(proof['cube'],classes,3):
                    assert tuple(proof['positions']) in bad
                    instances += 1
                comparisons += 1
            assert instances
            affected += instances
            broad += instances > 1
    assert count == saved['cube_count'] and comparisons == saved['alternative_validations']
    return {'partition_universe':420,'cube_count':count,'alternative_validations':comparisons,
            'satisfying_alternative_instances':affected,'cubes_covering_multiple_partitions':broad}


def check_phase(name,maps,panels,phase,n,truth=None,valid_tiny=None):
    assert phase['seed'] == 708 and phase['workers'] == (1 if n == 2 else 16)
    assert phase['budget'] == (10 if n == 2 else 180)
    assert phase['calls'] == len(phase['trace']) <= 64
    cuts = []; rank_cuts = []; before_search = 0
    truth_classes = None
    if truth is not None:
        # Reconstruct the supplied normal triples; their names do not matter.
        ordered = sorted(truth)
        truth_classes = {x:b for b,block in enumerate(ordered) for x in block}
        truth_classes.update({x:n for x in range(3*n+2) if x not in truth_classes})
    for iteration,record in enumerate(phase['trace']):
        fit = record['fit']
        S.fit_check(f'{name}_{iteration:03}',panels,maps,fit,n)
        assert fit['parity_cuts'] == record['prior_cuts'] == len(cuts)
        assert fit['rank_cuts'] == record['prior_rank_cuts'] == len(rank_cuts)
        assert fit['budget'] <= phase['budget']
        before_search += fit['search_start_seconds'] or 0
        if fit['status'] not in ('OPTIMAL','FEASIBLE'):
            continue
        present = {tuple(b) for b in fit['blocks'][:-1]}
        assert all(not all(tuple(b) in present for b in pattern) for pattern in cuts)
        classes = {x:b for b,block in enumerate(fit['blocks']) for x in block}
        assert all(not holds(r['cube'],classes,n) for r in rank_cuts)
        diagnostic = record['rotation']
        rotation_audit.check(fit['blocks'],maps,fit['block_actions'],diagnostic)
        if diagnostic['status'] == 'ROTATION_COMPATIBLE':
            if n == 27:
                rank = record['rank']
                bad = physical(panels['E2'],fit['blocks'],phase['anchor'],[(40+k,75+k) for k in range(31)])
                assert bad is not None
                assert {tuple(r['positions']) for r in rank['conflicts']} == bad
                assert rank['status'] == ('RANK_CONFLICT' if bad else 'RANK_COMPATIBLE')
                for r in rank['conflicts']:
                    symbolic(panels['E2'],r)
                    assert holds(r['cube'],classes,n)
                    if truth_classes is not None:
                        assert not holds(r['cube'],truth_classes,n)
                if bad:
                    selected = rank['selected']
                    assert selected and all(r in rank['conflicts'] for r in selected)
                    for a,b in itertools.permutations(selected,2):
                        assert not set(map(tuple,a['cube'])) <= set(map(tuple,b['cube']))
                    if 'added_rank_cuts' in record:
                        assert record['added_rank_cuts'] == len(selected)
                        rank_cuts.extend(selected)
                    else:
                        assert phase['status'] == 'UNKNOWN_CUBE_CAP'
                    continue
            assert iteration == len(phase['trace'])-1 and phase['status'] == 'COMPATIBLE'
            continue
        cut = record['cut']
        indices = sorted(j for j,k in Counter(diagnostic['odd_xor_cycle']).items() if k%2)
        assert indices == cut['equation_indices']
        degrees = Counter(); parity = 0
        for j in indices:
            e = diagnostic['constraints'][j]
            source,target = fit['blocks'][e['source']],fit['blocks'][e['target']]
            known = {x:maps[e['operator']][x] for x in source if x in maps[e['operator']]}
            assert len(known) >= 2 and set(known.values()) <= set(target)
            # These raw two-face observations force the same equation for
            # ANY partition retaining these complete source/target triples.
            degrees[e['source']] += 1; degrees[e['target']] += 1
            parity ^= e['parity']
        assert parity == 1 and all(k%2 == 0 for k in degrees.values())
        pattern = sorted([sorted(fit['blocks'][b]) for b in degrees])
        assert cut['pattern'] == pattern and all(len(b) == 3 for b in pattern)
        assert pattern not in cuts
        if truth is not None:
            assert not all(tuple(b) in truth for b in pattern)
        if valid_tiny is not None:
            assert all(not all(tuple(b) in partition for b in pattern) for partition in valid_tiny)
        cuts.append(pattern)
    assert cuts == phase['cuts']
    assert rank_cuts == phase['rank_cuts']
    if phase['status'] == 'COMPATIBLE':
        last = phase['trace'][-1]; f,d = last['fit'],last['rotation']
        key = {'blocks':f['blocks'],'block_actions':f['block_actions'],'successor':d['successor'],
               'rotations':d['rotations'],'permutations':d['permutations']}
        digest = hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    else:
        digest = None
    return {'name':name,'status':phase['status'],'calls':phase['calls'],'cuts':len(cuts),
            'rank_cuts':len(rank_cuts),'before_search_seconds':before_search,'C3_witness_sha256':digest}


def main():
    r = json.loads((HERE/'result.json').read_text())
    for name,h in r['hashes'].items():
        assert sha(ROOT/name) == h
    cases = []; partitions = 0
    for j,c in enumerate(r['tiny']):
        valid = tiny_partitions(c); partitions += 280
        assert len(valid) == c['oracle_partitions']
        assert bool(valid) == (c['phase']['status'] == 'COMPATIBLE')
        cases.append(check_phase(f'tiny_{j}',integer(c['maps']),c['panels'],c['phase'],2,valid_tiny=valid))
    sources = json.loads((HERE/'sources.json').read_text())
    for j,(s,phase) in enumerate(zip(sources[:len(r['controls'])],r['controls'],strict=True)):
        for name,word in s['inputs'].items():
            assert S.encode(word,s['initials'][name],s['chart'])[0] == s['panels'][name]
        for a,start,end,b,t in S.WINDOWS:
            assert s['inputs'][a][start:end] == s['inputs'][b][t:t+end-start]
        assert S.legal(s['panels'],s['blocks'])
        maps = integer(s['maps']); successor = list(range(83))
        for card in range(27):
            for face in range(3):
                successor[s['chart'][3*card+face]] = s['chart'][3*card+(face+1)%3]
        for m,p in zip(maps,s['relative_actions'],strict=True):
            assert sorted(p) == list(range(83)) and all(p[x] == y for x,y in m.items())
            assert all(successor[p[x]] == p[successor[x]] for x in range(83))
        classes = {x:j for j,block in enumerate(s['blocks']) for x in block}
        truth_actions = [[classes[p[block[0]]] for block in s['blocks']] for p in s['relative_actions']]
        S.entry_check(s['panels'],s['blocks'],truth_actions,S.WINDOWS)
        for rec in phase['trace']:
            for op,p,q,a,b,gap in rec['fit']['entry_guards']:
                if classes[a] != 27 and classes[b] != 27 and all(classes[x] == 27 for x in gap):
                    assert truth_actions[op][classes[a]] == classes[b]
        cases.append(check_phase(f'source_{j}',maps,s['panels'],phase,27,{tuple(b) for b in s['blocks'][:-1]}))
    panels = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,panels.values())) == 1036
    maps = []
    for a,s,e,b,t in S.WINDOWS:
        edges = list(zip(panels[a][s:e],panels[b][t:t+e-s]))
        m = dict(edges); assert all(m[x] == y for x,y in edges) and len(set(m.values())) == len(m)
        maps.append(m)
    assert maps == integer(r['actual_maps'])
    if r['actual']:
        cases.append(check_phase('actual',maps,panels,r['actual'],27))
    assert r['target_admitted'] == (len(r['controls']) == 2 and all(p['status'] == 'COMPATIBLE' for p in r['controls']))
    assert bool(r['actual']) == r['target_admitted']
    assert r['guard_oracle_cases'] == 114688
    # Independent direct slice enumeration verifies guard selection and stopping.
    tested = 0
    for a,b in itertools.product(itertools.product(range(4),repeat=3),repeat=2):
        candidates = [(p,q,set(a[p+1:])|set(b[q+1:])) for p in range(3) for q in range(3)]
        for aux in itertools.combinations(range(8),2):
            aset = set(aux)
            selected = [(p,q) for p,q,gap in candidates if len(gap)<=2 and gap<=aset and a[p] not in aset and b[q] not in aset]
            left = [p for p in range(3) if a[p] not in aset]
            right = [q for q in range(3) if b[q] not in aset]
            assert selected == ([(max(left),max(right))] if left and right else [])
            tested += 1
    tiny_cubes = audit_tiny_cubes()
    assert {k:v for k,v in tiny_cubes.items() if k in r['rank_tiny_counts']} == r['rank_tiny_counts']
    out = {'status':'PASS','rank_cube_checks':tiny_cubes,'entry_guard_oracles':tested,'tiny_partition_cases':partitions,'phase_checks':cases,
           'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__)),
           'semantic_helper_sha256':sha(HERE/'semantic_audit.py'),'rotation_auditor_sha256':sha(HERE/'rotation_audit.py')}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__ == '__main__':
    main()
