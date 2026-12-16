"""Independent replay and largest-component determinant audit; no solver imports."""
import hashlib
import json
import random
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
WINDOWS = [('E2', 39, 'E2', 74, 32), ('E4', 57, 'E5', 58, 33),
           ('E4', 68, 'W4', 71, 34)]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
SEED = 2026102703


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def extract(corpus):
    return [[(corpus[a][i + k], corpus[b][j + k]) for k in range(n)]
            for a, i, b, j, n in WINDOWS]


def verify_key(key, relations):
    if sorted(key['q']) != list(range(83)):
        raise ValueError('not a bijection')
    if len(key['slopes']) != 3 or len(key['intercepts']) != 3:
        raise ValueError('not three affine maps')
    for relation, pairs in enumerate(relations):
        slope, intercept = key['slopes'][relation], key['intercepts'][relation]
        if not 0 < slope < 83 or not 0 <= intercept < 83:
            raise ValueError('bad affine parameters')
        for left, right in pairs:
            if (key['q'][left] * slope + intercept) % 83 != key['q'][right]:
                raise ValueError('observed edge does not replay')


def largest_component_plan(relations):
    edges = list(dict.fromkeys((r, a, b) for r, pairs in enumerate(relations) for a, b in pairs))
    graph = defaultdict(list)
    for index, (r, a, b) in enumerate(edges):
        graph[a].append((b, index, 1))
        graph[b].append((a, index, -1))
    unseen = set(graph)
    components = []
    while unseen:
        stack = [min(unseen)]
        component = set()
        while stack:
            node = stack.pop()
            if node in component:
                continue
            component.add(node)
            stack.extend(other for other, _, _ in graph[node] if other not in component)
        components.append(component)
        unseen -= component
    component = max(components, key=lambda c: (len(c), -min(c)))
    first_index = next(i for i, (_, a, b) in enumerate(edges) if a != b and a in component)
    normalized, source, target = edges[first_index]
    visited = {source, target}
    used = {first_index}
    tree = [(source, target, normalized, 1)]

    def depth_first(node):
        # Reverse edge order and DFS differ from the solver's forward BFS.
        for other, index, direction in reversed(graph[node]):
            if other in visited:
                continue
            visited.add(other)
            used.add(index)
            tree.append((node, other, edges[index][0], direction))
            depth_first(other)

    depth_first(target)
    depth_first(source)
    assert visited == component
    cycles = [edge for index, edge in enumerate(edges) if index not in used and edge[1] in component]
    return normalized, source, target, tree, cycles, sorted(component)


def determinant_audit(relations):
    """Exact necessary-subset audit via rank-2 Cramer equations, never RREF."""
    started = time.monotonic()
    norm, source, target, tree, cycles, labels = largest_component_plan(relations)
    offsets = {}
    others = [r for r in range(3) if r != norm]
    for relation in range(3):
        row = np.zeros(3, dtype=np.int64)
        row[2 if relation == norm else others.index(relation)] = 1
        offsets[relation] = row
    inverses = np.array([0] + [pow(i, -1, 83) for i in range(1, 83)], dtype=np.int64)
    counts = defaultdict(int)
    total = 82 ** 3
    if not cycles:
        return {'status': 'PENDING', 'reason': 'no cycle equations in the largest component'}
    for start in range(0, total, 3072):
        ids = np.arange(start, min(start + 3072, total), dtype=np.int64)
        slopes = np.stack((ids // (82 * 82) + 1, ids // 82 % 82 + 1, ids % 82 + 1), axis=1)
        size = len(ids)
        values = {source: np.zeros((size, 3), dtype=np.int64)}
        for parent, child, relation, sign in tree:
            if sign == 1:
                values[child] = (values[parent] * slopes[:, relation, None] + offsets[relation]) % 83
            else:
                values[child] = ((values[parent] - offsets[relation])
                                 * inverses[slopes[:, relation], None]) % 83
        assert not np.any(values[source])
        assert np.all(values[target] == np.array([0, 0, 1]))
        rows = np.stack([(values[b] - values[a] * slopes[:, r, None] - offsets[r]) % 83
                         for r, a, b in cycles], axis=1)
        linear_nonzero = np.any(rows[:, :, :2] != 0, axis=2)
        has_linear = np.any(linear_nonzero, axis=1)
        first = np.argmax(linear_nonzero, axis=1)
        pivot = rows[np.arange(size), first]
        determinants = (pivot[:, None, 0] * rows[:, :, 1]
                        - pivot[:, None, 1] * rows[:, :, 0]) % 83
        rank_two = np.any(determinants != 0, axis=1)
        second = np.argmax(determinants != 0, axis=1)
        active = np.flatnonzero(rank_two)
        if len(active):
            p = pivot[active]
            s = rows[active, second[active]]
            det = determinants[active, second[active]]
            x = (p[:, 1] * s[:, 2] - p[:, 2] * s[:, 1]) * inverses[det] % 83
            y = (p[:, 2] * s[:, 0] - p[:, 0] * s[:, 2]) * inverses[det] % 83
            inconsistent = np.any((rows[active, :, 0] * x[:, None]
                                   + rows[active, :, 1] * y[:, None]
                                   + rows[active, :, 2]) % 83 != 0, axis=1)
            counts['rank_two_inconsistent'] += int(np.sum(inconsistent))
            valid = active[~inconsistent]
            if len(valid):
                xx, yy = x[~inconsistent], y[~inconsistent]
                q = np.stack([(values[label][valid, 0] * xx + values[label][valid, 1] * yy
                               + values[label][valid, 2]) % 83 for label in labels], axis=1)
                collision = np.any(np.diff(np.sort(q, axis=1), axis=1) == 0, axis=1)
                counts['rank_two_collision'] += int(np.sum(collision))
                counts['main_component_unsettled'] += int(np.sum(~collision))
        rank_one = np.flatnonzero(has_linear & ~rank_two)
        for case in rank_one:
            p = pivot[case]
            coordinate = 0 if p[0] else 1
            if np.any((p[coordinate] * rows[case, :, 2]
                       - p[2] * rows[case, :, coordinate]) % 83):
                counts['rank_one_inconsistent'] += 1
                continue
            free = np.arange(83, dtype=np.int64)
            if coordinate == 0:
                y = free
                x = -(p[1] * y + p[2]) * inverses[p[0]] % 83
            else:
                x = free
                y = -(p[0] * x + p[2]) * inverses[p[1]] % 83
            q = np.stack([(values[label][case, 0] * x + values[label][case, 1] * y
                           + values[label][case, 2]) % 83 for label in labels], axis=1)
            collision = np.any(np.diff(np.sort(q, axis=1), axis=1) == 0, axis=1)
            counts['rank_one_all_collision' if np.all(collision) else 'main_component_unsettled'] += 1
        for case in np.flatnonzero(~has_linear):
            if np.any(rows[case, :, 2]):
                counts['rank_zero_inconsistent'] += 1
            else:
                signatures = [tuple(values[label][case]) for label in labels]
                counts['rank_zero_forced_collision' if len(set(signatures)) != len(signatures)
                       else 'main_component_unsettled'] += 1
    assert sum(counts.values()) == total
    return {'status': 'EXCLUSION_VERIFIED' if not counts['main_component_unsettled'] else 'PENDING',
            'slope_triples_examined': total, 'component_size': len(labels),
            'cycle_equations': len(cycles), 'rejection_counts': dict(counts),
            'seconds': round(time.monotonic() - started, 6)}


def make_key(rng):
    return {'q': rng.sample(range(83), 83), 'slopes': [rng.randrange(1, 83) for _ in WINDOWS],
            'intercepts': [rng.randrange(83) for _ in WINDOWS]}


def plant(lengths, seed):
    rng = random.Random(seed)
    key = make_key(rng)
    inverse = {v: i for i, v in enumerate(key['q'])}
    while True:
        corpus = {}
        for name in NAMES:
            seq = []
            for _ in range(lengths[name]):
                value = rng.randrange(83)
                while seq and value == seq[-1]:
                    value = rng.randrange(83)
                seq.append(value)
            corpus[name] = seq
        for r, (left, start, right, other, length) in enumerate(WINDOWS):
            corpus[right][other:other + length] = [
                inverse[(key['slopes'][r] * key['q'][x] + key['intercepts'][r]) % 83]
                for x in corpus[left][start:start + length]]
        if any(a == b for seq in corpus.values() for a, b in zip(seq, seq[1:])):
            continue
        if len({v for seq in corpus.values() for v in seq}) == 83:
            return corpus, key


def permute(corpus, seed, per_panel=False):
    rng = random.Random(seed)
    common = rng.sample(range(83), 83)
    fixed = set(corpus['E1'][1:25]) | {66, 5}
    movable = [v for v in range(83) if v not in fixed]
    output = {}
    for name in NAMES:
        mapping = dict(enumerate(common))
        if per_panel:
            mapping = dict(zip(movable, rng.sample(movable, len(movable))))
        output[name] = [mapping.get(value, value) for value in corpus[name]]
    return output


def main():
    report_path = ROOT / 'results/exact_affine.json'
    report = json.loads(report_path.read_text())
    assert report['run_status'] in ('finished; independent audit still required', 'capability gate failed')
    assert report['windows'] == [list(w) for w in WINDOWS]
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    raw = json.loads((ROOT / 'data/corpus.json').read_text())
    assert raw['schema'] == 'eyes-full-ciphertext-v1'
    corpus = raw['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS
    assert sum(map(len, corpus.values())) == 1036
    lengths = dict(zip(NAMES, LENGTHS))
    audit = {'schema': 'eyes-exact-common-affine-independent-audit-v1',
             'result_sha256': file_hash(report_path), 'checker_sha256': file_hash(Path(__file__)),
             'gate_passed': report['gate_passed'], 'dense_replayed': 0, 'sparse_replayed': 0,
             'known_planted_unknown': 0, 'dataset_audits': {}}
    for seed, fitted in enumerate(report['dense_predictive_recovery']):
        rng = random.Random(SEED + 100 + seed)
        key = make_key(rng)
        assert digest(key) == fitted['planted_key_sha256']
        inverse = {v: i for i, v in enumerate(key['q'])}
        sources = [rng.sample(range(83), 83) for _ in WINDOWS]
        relations = [[(x, inverse[(key['slopes'][r] * key['q'][x] + key['intercepts'][r]) % 83])
                      for x in source] for r, source in enumerate(sources)]
        verify_key(fitted['key'], relations)
        assert digest(fitted['key']) == fitted['key_sha256']
        audit['dense_replayed'] += 1
    for seed, fitted in enumerate(report['sparse_overlap_recovery']):
        synthetic, planted_key = plant(lengths, SEED + 200 + seed)
        assert digest(synthetic) == fitted['synthetic_corpus_sha256']
        assert digest(planted_key) == fitted['planted_key_sha256']
        verify_key(planted_key, extract(synthetic))
        if fitted['status'] == 'COMPATIBLE':
            verify_key(fitted['key'], extract(synthetic))
            assert digest(fitted['key']) == fitted['key_sha256']
            audit['sparse_replayed'] += 1
        else:
            assert fitted['status'] == 'UNKNOWN'
            audit['known_planted_unknown'] += 1
    print('PASS: recovered dense/sparse keys independently replayed; UNKNOWN plants verified compatible', flush=True)
    if not report['gate_passed']:
        assert 'real' not in report and 'specificity_controls' not in report
        audit['result'] = 'CAPABILITY_FAILURE_VERIFIED; no real-data fitting performed'
        (ROOT / 'results/exact_affine_audit.json').write_text(json.dumps(audit, indent=2) + '\n')
        print(audit['result'], flush=True)
        return
    datasets = [('real', corpus, report['real']),
                ('global_relabeling', permute(corpus, SEED + 300), report['global_relabeling_check'])]
    datasets += [('control_' + str(seed), permute(corpus, SEED + 400 + seed, True), fitted)
                 for seed, fitted in enumerate(report['specificity_controls'])]
    for label, data, fitted in datasets:
        if fitted['status'] == 'COMPATIBLE':
            verify_key(fitted['key'], extract(data))
            assert digest(fitted['key']) == fitted['key_sha256']
            bad = dict(fitted['key'], q=fitted['key']['q'][:])
            bad['q'][0] = bad['q'][1]
            try:
                verify_key(bad, extract(data))
            except ValueError:
                pass
            else:
                raise AssertionError('nonbijective tamper accepted')
            result = {'status': 'COMPATIBILITY_REPLAYED', 'key_sha256': fitted['key_sha256']}
        elif fitted['status'] == 'EXCLUDED':
            assert fitted['slope_triples_batched'] == 82 ** 3
            assert sum(fitted['rejection_counts'].values()) == 82 ** 3
            result = determinant_audit(extract(data))
        else:
            result = {'status': 'UNKNOWN_RETAINED', 'reason': fitted.get('stop_reason')}
        audit['dataset_audits'][label] = result
        print(label, result, flush=True)
        (ROOT / 'results/exact_affine_audit.json').write_text(json.dumps(audit, indent=2) + '\n')
    print('Independent audit saved; PENDING, if any, must not be described as verified exclusion.', flush=True)


if __name__ == '__main__':
    main()
