import gzip
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import importlib.util
from itertools import permutations, product
import json
from pathlib import Path
from random import Random
import struct
from time import perf_counter

from project import Projection, boundary_prefix
from run import SHIFTS, plant, target_inputs

HERE = Path(__file__).resolve().parent
FIRST = HERE.parent / 'r1_first_separators'


def grouped(records):
    result = defaultdict(list)
    for record in records:
        result[tuple(record[4:])].append(tuple(record[:4]))
    return dict(result)


def direct_history(rows, root, steps, count):
    paths = [boundary_prefix(row, root, steps, count) for row in rows]
    if any(path is None for path in paths):
        return None
    return tuple(path[0] if path else len(row) for path, row in zip(paths, rows))


def tiny_tests():
    rng = Random(1220000)
    positive = negative = 0
    for _ in range(80):
        rows = []
        for length in (rng.randrange(4, 9), rng.randrange(4, 9)):
            row = []
            for _ in range(length):
                row.append(rng.choice([card for card in range(6) if not row or row[-1] != card]))
            rows.append(row)
        steps = rng.choice(SHIFTS), rng.choice(SHIFTS)
        first = defaultdict(set)
        exact = set()
        for deck in permutations(range(6)):
            key = direct_history(rows, deck, steps, 1)
            if key is not None:
                first[key].add(tuple(sorted(deck[:4])))
                if direct_history(rows, deck, steps, 2) is not None:
                    exact.add(key)
        solver = Projection(rows, steps, n=6, residues=False)
        for key, quartets in first.items():
            status, answer = solver.fit(key, sorted(quartets))
            assert status == ('FIT' if key in exact else 'NO')
            if answer:
                assert direct_history(rows, answer[0], steps, 2) == key
                positive += 1
            else:
                negative += 1
    assert positive and negative
    return dict(fixtures=80, positive_histories=positive, negative_histories=negative)


def control_catalog(rows):
    spec = importlib.util.spec_from_file_location('first_separators', FIRST / 'run.py')
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    np = engine.np
    arrays = engine.arrays(rows, 83)
    options = np.array([engine.phase_mask(i) for i in range(32)], np.uint8)
    capacities = np.asarray(engine.CAPS, np.int16)
    subsets = np.array([sum(capacities[i] for i in range(5) if q >> i & 1)
                        for q in range(32)], np.int16)
    records, *_ = engine.scan(*arrays, options, capacities, subsets, engine.math.comb(83, 4))
    return grouped(records.tolist())


def census(label, steps, rows, catalog):
    start = perf_counter()
    solver = Projection(rows, steps)
    statuses = []
    for history, quartets in sorted(catalog.items(), key=lambda item: (min(item[0]), item[0])):
        if not solver.within_budget():
            break
        status, answer = solver.fit(history, quartets)
        case = dict(history=history, status=status)
        if answer:
            deck, choices = answer
            assert direct_history(rows, deck, steps, 2) == history
            assert tuple(sorted(deck[:4])) in quartets
            for panel, end in choices.items():
                path = boundary_prefix(rows[panel], deck, steps, 2)
                assert (path[1] if len(path) > 1 else len(rows[panel])) == end
            case.update(deck=deck, second=choices)
        statuses.append(case)
        if status == 'CAP':
            break
    counts = {s: sum(x['status'] == s for x in statuses) for s in ('NO', 'FIT', 'CAP')}
    counts['UNRUN'] = len(catalog) - len(statuses)
    return dict(label=label, steps=steps, counts=counts, nodes=solver.nodes,
                elapsed=perf_counter()-start, histories=statuses)


def target_job(job):
    label, steps = job
    _, cases = target_inputs()
    _, rows, _, _ = next(case for case in cases if case[0] == label)
    table = gzip.decompress((FIRST / f'{label}.i16.gz').read_bytes())
    return census(label, steps, rows, grouped(struct.iter_unpack('<13h', table)))


def main():
    corpus_hash, targets = target_inputs()
    output = dict(corpus_sha256=corpus_hash, tiny=tiny_tests(), controls=[], cases=[],
                  input_tables={label: sha for label, _, _, sha in targets},
                  sources={p.name: sha256(p.read_bytes()).hexdigest() for p in
                           [Path(__file__), HERE / 'project.py',
                            HERE.parent / 'r1_separator_rotations' / 'search.py',
                            HERE.parent / 'r1_separator_rotations' / 'run.py', FIRST / 'run.py']})

    for index, steps in enumerate(((1, -1), (-2, 1))):
        rows = targets[index][1]
        fixture = plant(list(map(len, rows)), steps, 1220001 + index)
        catalog = control_catalog(fixture['rows'])
        key = tuple(path[0] if path else len(row) for path, row in
                    zip(fixture['paths'], fixture['rows']))
        root = fixture['root']
        assert tuple(sorted(root[:4])) in catalog[key]
        trial = census('plant', steps, fixture['rows'], catalog)
        found = next(x for x in trial['histories'] if x['history'] == key)
        assert found['status'] == 'FIT'
        output['controls'].append(dict(fixture=fixture, projection=trial, true_history=key))
        print('plant', steps, trial['counts'], flush=True)

    def save():
        (HERE / 'result.json').write_text(json.dumps(output, separators=(',', ':')) + '\n',
                                         encoding='utf-8')

    save()
    jobs = [(label, steps) for label, _, _, _ in targets for steps in product(SHIFTS, repeat=2)]
    with ProcessPoolExecutor(max_workers=6) as pool:
        for case in pool.map(target_job, jobs):
            print(case['label'], case['steps'], case['counts'], case['nodes'], flush=True)
            output['cases'].append(case)
            save()


if __name__ == '__main__':
    main()
