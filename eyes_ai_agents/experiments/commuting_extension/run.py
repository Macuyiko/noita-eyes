"""N76 finite-carrier-independent structural test; no language fitting."""
import gzip
import hashlib
import itertools
import json
import random
import time
import traceback
from collections import Counter, defaultdict, deque
from pathlib import Path
import engine
import check

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
WINDOWS = (('E2', 39, 'E2', 74, 32), ('E4', 57, 'E5', 58, 33), ('E4', 68, 'W4', 71, 34))
MODULI = ((5,), (7,), (25,), (83,), (5, 5, 5), (4, 6), (2, 2, 2, 2))


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N76|2026103076|{role}|{i}'.encode()).digest()[:8], 'big')


def edges_from(raw, full):
    edges = []
    for j, (a, start, b, other, length) in enumerate(WINDOWS):
        for t in range(length if full else 2 * length // 3):
            edges.append({'u': raw[a][start + t], 'v': raw[b][other + t], 'generator': j,
                          'source': [a, start + t, b, other + t]})
    return edges


def group_fixture(i):
    rng = random.Random(seed('group', i))
    moduli = MODULI[i % len(MODULI)]
    coords = list(itertools.product(*(range(m) for m in moduli)))
    lookup = {v: j for j, v in enumerate(coords)}
    shifts = [[rng.randrange(m) for m in moduli] for _ in range(3)]
    labels = list(range(len(coords)))
    rng.shuffle(labels)
    observed = sorted(rng.sample(range(len(coords)), len(coords) if i % 2 == 0 else max(2, len(coords) // 2)))
    edges = []
    for j, shift in enumerate(shifts):
        for x in observed:
            y = lookup[tuple((a + b) % m for a, b, m in zip(coords[x], shift, moduli))]
            if y in observed:
                edges.append({'u': labels[x], 'v': labels[y], 'generator': j})
    return {'index': i, 'moduli': list(moduli), 'shifts': shifts, 'coordinate_labels': labels,
            'key_sha256': check.digest([list(moduli), shifts, labels]),
            'observed_coordinates': observed, 'nodes': sorted(labels[x] for x in observed), 'edges': edges}


def overlap_fixture(i, corpus):
    rng = random.Random(seed('overlap', i))
    shifts = [rng.randrange(83) for _ in range(3)]
    labels = list(range(83))
    rng.shuffle(labels)
    adjacency = {(name, t): [] for name, row in corpus.items() for t in range(len(row))}
    for j, (a, start, b, other, length) in enumerate(WINDOWS):
        for t in range(length):
            x, y = (a, start + t), (b, other + t)
            adjacency[x].append((y, shifts[j]))
            adjacency[y].append((x, -shifts[j]))
    values = {}
    for root in adjacency:
        if root in values:
            continue
        values[root] = rng.randrange(83)
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v, shift in adjacency[u]:
                proposed = (values[u] + shift) % 83
                if v in values:
                    assert values[v] == proposed
                else:
                    values[v] = proposed
                    queue.append(v)
    raw = {name: [labels[values[name, t]] for t in range(len(row))] for name, row in corpus.items()}
    return {'index': i, 'shifts': shifts, 'coordinate_labels': labels, 'raw': raw,
            'raw_sha256': check.digest(raw), 'key_sha256': check.digest([shifts, labels])}


def commuting_triples(n):
    maps = list(itertools.permutations(range(n)))
    return [list(triple) for triple in itertools.product(maps, repeat=3)
            if all(all(a[b[x]] == b[a[x]] for x in range(n)) for a, b in itertools.combinations(triple, 2))]


def bounded_fixture(i, triples):
    rng = random.Random(seed('bounded', i))
    n = 3 if i < 32 else 4
    maps = rng.choice(triples[n]) if i % 2 == 0 else [rng.sample(range(n), n) for _ in range(3)]
    edges = []
    for j in range(3):
        for x in rng.sample(range(n), n // 2):
            edges.append({'u': x, 'v': maps[j][x], 'generator': j})
    return {'index': i, 'nodes': list(range(n)), 'edges': edges, 'supplied_maps': [list(p) for p in maps],
            'maps_sha256': check.digest([list(p) for p in maps])}


def controls(raw):
    pinned = json.loads((ROOT / 'results/conditional_gap.json').read_text())['mask_fixed_indices']
    expected = json.loads((ROOT / 'results/joint_reserve_language.json').read_text())['raw_control_metadata']
    result = []
    for i in range(16):
        k = int.from_bytes(hashlib.sha256(f'N44|2026102844|raw-control|{i}|None'.encode()).digest()[:4], 'big') & 0x7fffffff
        rng, changed = random.Random(k), {}
        for name, row in raw.items():
            cut = 2 * len(row) // 3
            first, last, fixed = Counter(row[:cut]), Counter(row[cut:]), {row[t] for t in pinned[name]}
            groups = defaultdict(list)
            for x in range(83):
                if x not in fixed:
                    groups[first[x], last[x]].append(x)
            f = list(range(83))
            for _, members in sorted(groups.items()):
                for x, image in zip(members, rng.sample(members, len(members))):
                    f[x] = image
            changed[name] = [f[x] for x in row]
        assert check.digest(changed) == expected[i]['raw_sha256']
        result.append(changed)
    return result


def bindings():
    paths = [HERE / name for name in ('PROTOCOL.md', 'THEOREM.md', 'engine.py', 'run.py', 'check.py')]
    paths += [ROOT / name for name in ('data/corpus.json', 'data/relations.json', 'results/conditional_gap.json', 'results/joint_reserve_language.json')]
    return {p.relative_to(ROOT).as_posix(): check.sha(p) for p in paths}


def main():
    destination = ROOT / 'results/commuting_extension.json'
    details_path = ROOT / 'results/commuting_extension_details.json.gz'
    preflight_path = ROOT / 'results/commuting_extension_preflight.json'
    assert not any(p.exists() for p in (destination, details_path, preflight_path))
    started = time.monotonic()
    hashes = bindings()
    assert hashes['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert hashes['results/conditional_gap.json'] == '45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b'
    assert hashes['results/joint_reserve_language.json'] == '17d152eb9e0fbd85aec1bd332c23eb8690794eee4de29f0434f822061ff8a069'
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    check.corpus_guard(corpus)
    detailed = {name: [] for name in ('lattice_fixtures', 'group_positives', 'overlap_positives', 'bounded_cases', 'actual_and_controls', 'invariances')}
    for i in range(256):
        rng = random.Random(seed('lattice', i))
        vectors = [[rng.randint(-5, 5) for _ in range(3)] for _ in range(i % 9)]
        rows, transforms = engine.basis(vectors)
        tests = []
        for _ in range(16):
            vector = [rng.randint(-8, 8) for _ in range(3)]
            coefficients = engine.membership(vector, rows, transforms)
            assert (coefficients is not None) == check.contains(vectors, vector)
            if coefficients is not None:
                assert vector == [sum(c * v[k] for c, v in zip(coefficients, vectors)) for k in range(3)]
            tests.append([vector, coefficients])
        detailed['lattice_fixtures'].append({'index': i, 'vectors': vectors, 'basis': rows, 'basis_combinations': transforms, 'tests': tests})
    for i in range(128):
        case = group_fixture(i)
        case['analysis'] = engine.analyze(case['nodes'], case['edges'])
        check.validate(case['nodes'], case['edges'], case['analysis'])
        check.group_guard(case)
        detailed['group_positives'].append(case)
    for i in range(16):
        fixture = overlap_fixture(i, corpus)
        case = fixture | {'nodes': list(range(83)), 'edges': edges_from(fixture['raw'], True)}
        assert case['edges'] == check.extract(fixture['raw'], True)
        case['analysis'] = engine.analyze(case['nodes'], case['edges'])
        check.validate(case['nodes'], case['edges'], case['analysis'])
        check.overlap_guard(case)
        detailed['overlap_positives'].append(case)
    triples = {n: commuting_triples(n) for n in (3, 4)}
    for i in range(64):
        case = bounded_fixture(i, triples)
        case['analysis'] = engine.analyze(case['nodes'], case['edges'])
        check.validate(case['nodes'], case['edges'], case['analysis'])
        case['bounded_completion_count'] = check.bounded_oracle(len(case['nodes']), case['edges'])
        assert not case['bounded_completion_count'] or not case['analysis']['forced_pairs']
        detailed['bounded_cases'].append(case)
    detailed['negatives'] = check.negatives()
    preflight = {'status': 'PASS_EXACT_LATTICE_GROUP_OVERLAP_BOUNDED_AND_MUTATION_PREFLIGHT', 'hashes': hashes,
                 'lattice_fixtures': 256, 'membership_queries': 4096, 'group_positives': 128, 'overlap_positives': 16,
                 'bounded_cases': 64, 'negative_fixtures': detailed['negatives'], 'actual_or_control_cases_at_checkpoint': 0,
                 'fixtures_sha256': check.digest(detailed), 'seconds': time.monotonic() - started}
    preflight_path.write_text(json.dumps(preflight, indent=2) + '\n')
    print('PASS N76 preflight', check.sha(preflight_path), flush=True)
    detailed['controls'] = controls(corpus)
    for i, raw in enumerate([corpus] + detailed['controls']):
        case = {'index': i, 'raw_sha256': check.digest(raw)}
        for split in ('prefix', 'full'):
            edges = edges_from(raw, split == 'full')
            analysis = engine.analyze(list(range(83)), edges)
            check.validate(list(range(83)), edges, analysis)
            case[split] = {'edges': edges, 'analysis': analysis}
        detailed['actual_and_controls'].append(case)
        print('N76 actual/control', i, [(split, len(case[split]['analysis']['forced_pairs'])) for split in ('prefix', 'full')], flush=True)
    for i in range(16):
        mapping = list(range(83))
        random.Random(seed('global', i)).shuffle(mapping)
        raw = {name: [mapping[x] for x in row] for name, row in corpus.items()}
        case = {'index': i, 'mapping': mapping}
        for split in ('prefix', 'full'):
            edges = edges_from(raw, split == 'full')
            case[split] = engine.analyze(list(range(83)), edges)
            check.validate(list(range(83)), edges, case[split])
            actual = detailed['actual_and_controls'][0][split]['analysis']['forced_pairs']
            assert case[split]['forced_pairs'] == sorted(sorted([mapping[u], mapping[v]]) for u, v in actual)
        detailed['invariances'].append(case)
    details_path.write_bytes(gzip.compress(json.dumps(detailed, separators=(',', ':')).encode(), mtime=0))
    summary = {split: {'status': detailed['actual_and_controls'][0][split]['analysis']['status'],
                       'actual_forced_pairs': len(detailed['actual_and_controls'][0][split]['analysis']['forced_pairs']),
                       'control_forced_pairs': [len(c[split]['analysis']['forced_pairs']) for c in detailed['actual_and_controls'][1:]]}
               for split in ('prefix', 'full')}
    result = {'status': 'FINISHED_EXACT_COMMUTING_EXTENSION_TEST_PENDING_INDEPENDENT_AUDIT_NOT_SOLUTION',
              'hashes': hashes | {preflight_path.relative_to(ROOT).as_posix(): check.sha(preflight_path),
                                  details_path.relative_to(ROOT).as_posix(): check.sha(details_path)},
              'details': details_path.relative_to(ROOT).as_posix(), 'summary': summary, 'canonical_cells': 1036,
              'actual_control_analyses': 34, 'invariance_analyses': 32, 'plaintext_key_fits': 0,
              'seconds_with_inline_checks': time.monotonic() - started, 'HTTP_requests': 0}
    destination.write_text(json.dumps(result, indent=2) + '\n')
    print('N76 finished', json.dumps(summary), check.sha(destination), flush=True)


if __name__ == '__main__':
    try:
        main()
    except Exception:
        path = ROOT / 'results/commuting_extension_failure.json'
        if not path.exists():
            path.write_text(json.dumps({'status': 'FAILED_PRESERVED_NOT_CIPHER_EXCLUSION', 'traceback': traceback.format_exc(), 'hashes': bindings()}, indent=2) + '\n')
        raise
