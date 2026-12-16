import gzip
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from random import Random
import struct
from time import perf_counter

from depth import DepthSearch, boundary_prefix, slot_phase_compatible
from run_projection import FIRST, grouped, target_inputs

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / 'r1_second_rotations'


def type_oracle():
    rng = Random(1221004)
    hits = 0
    for _ in range(500):
        n = 8
        fixed = list(range(n))
        rng.shuffle(fixed)
        domains = [(1 << p) if rng.random() < 0.7 else 255 for p in fixed]
        observations = {}
        for shift in rng.sample(range(n), rng.randrange(1, 5)):
            observations[shift] = {}
            for label in rng.sample(range(n), rng.randrange(0, n + 1)):
                widths = [rng.randrange(6) for _ in range(rng.randrange(1, 3))]
                parity = sum(1 << p for p in {w % 2 for w in widths})
                thirds = sum(4 << p for p in {w % 3 for w in widths})
                observations[shift][label] = parity | thirds
        ok = True
        for slot in range(n):
            relevant = [mask for shift, obs in observations.items() for label, mask in obs.items()
                        if domains[label] == 1 << ((slot+shift) % n)]
            ok &= any(all(mask & (3 if phase < 2 else 28) == 1 << phase for mask in relevant)
                      for phase in range(5))
        assert slot_phase_compatible(domains, observations, n) == ok
        hits += ok
    return dict(trials=500, compatible=hits)


def small_oracle():
    rng = Random(1221003)
    all_decks = list(permutations(range(6)))
    comparisons = 0
    for _ in range(80):
        rows = []
        for size in (rng.randrange(5, 12), rng.randrange(5, 12)):
            row = []
            for _ in range(size):
                row.append(rng.choice([c for c in range(6) if not row or row[-1] != c]))
            rows.append(row)
        steps = tuple(rng.choice((-2, -1, 1, 2)) for _ in range(2))
        first = defaultdict(set)
        expected = {3: set(), 4: set()}
        for deck in all_decks:
            paths = [boundary_prefix(row, deck, steps, 1) for row in rows]
            if any(p is None for p in paths):
                continue
            history = tuple(p[0] if p else len(row) for p, row in zip(paths, rows))
            first[history].add(tuple(sorted(deck[:4])))
            for limit in (3, 4):
                if all(boundary_prefix(row, deck, steps, limit) is not None for row in rows):
                    expected[limit].add(history)
        for limit in (3, 4):
            solver = DepthSearch(rows, steps, limit=limit, n=6, residues=False)
            for history, quartets in first.items():
                status, _ = solver.fit(history, sorted(quartets))
                assert status == ('FIT' if history in expected[limit] else 'NO')
                comparisons += 1
    return dict(fixtures=80, comparisons=comparisons)


def batch(rows, steps, catalog, keys, limit):
    start = perf_counter()
    engine = DepthSearch(rows, steps, limit)
    outcomes = []
    for key in sorted(keys, key=lambda h: (min(h), h)):
        if not engine.within_budget():
            break
        status, answer = engine.fit(key, catalog[key])
        result = dict(history=key, status=status)
        outcomes.append(result)
        if answer:
            deck, paths = answer
            assert [boundary_prefix(row, deck, steps, limit) for row in rows] == list(paths)
            assert tuple(sorted(deck[:4])) in catalog[key]
            result.update(deck=deck, paths=paths)
        if status == 'CAP':
            break
    counts = {s: sum(r['status'] == s for r in outcomes) for s in ('FIT', 'NO', 'CAP')}
    counts['UNRUN'] = len(keys)-len(outcomes)
    return dict(depth=limit, nodes=engine.nodes, counts=counts, seconds=perf_counter()-start,
                outcomes=outcomes)


def target_job(job):
    label, steps, keys = job
    _, inputs = target_inputs()
    _, rows, _, _ = next(case for case in inputs if case[0] == label)
    table = gzip.decompress((FIRST / f'{label}.i16.gz').read_bytes())
    catalog = grouped(struct.iter_unpack('<13h', table))
    third = batch(rows, steps, catalog, keys, 3)
    res = dict(label=label, steps=steps, depths=[third])
    if not (third['counts']['CAP'] or third['counts']['UNRUN']) and third['counts']['FIT']:
        survivors = [r['history'] for r in third['outcomes'] if r['status'] == 'FIT']
        res['depths'].append(batch(rows, steps, catalog, survivors, 4))
    return res


def main():
    from run_projection import control_catalog
    corpus, _ = target_inputs()
    blob = (PRIOR / 'result.json').read_bytes()
    full = (PRIOR / 'full_recheck.json').read_bytes()
    frozen, replay = json.loads(blob), json.loads(full)
    assert sha256(blob).hexdigest() == replay['projection_sha256']
    assert corpus == frozen['corpus_sha256'] == replay['corpus_sha256']
    caps = {(r['label'], tuple(r['steps'])) for r in replay['targets'] if r['status'] == 'UNKNOWN'}
    assert len(caps) == 24
    result = dict(corpus_sha256=corpus, projection_sha256=sha256(blob).hexdigest(),
                  full_recheck_sha256=sha256(full).hexdigest(),
                  sources={p.name: sha256(p.read_bytes()).hexdigest()
                           for p in [Path(__file__), HERE/'depth.py', PRIOR/'project.py']},
                  ordinary_type_oracle=type_oracle(), tiny_oracle=small_oracle(),
                  controls=[], cases=[])
    for control in frozen['controls']:
        fixture = control['fixture']
        history = tuple(control['true_history'])
        catalog = control_catalog(fixture['rows'])
        keys = [tuple(r['history']) for r in control['projection']['histories']
                if r['status'] == 'FIT']
        assert history in keys
        third = batch(fixture['rows'], fixture['steps'], catalog, keys, 3)
        keys = [r['history'] for r in third['outcomes'] if r['status'] == 'FIT']
        fourth = batch(fixture['rows'], fixture['steps'], catalog, keys, 4)
        assert history in [r['history'] for r in fourth['outcomes'] if r['status'] == 'FIT']
        result['controls'].append(dict(seed=fixture['seed'], history=history, depths=[third, fourth]))
        print('plant', fixture['seed'], third['counts'], fourth['counts'], flush=True)

    def save():
        (HERE/'result.json').write_text(json.dumps(result, separators=(',', ':'))+'\n',
                                       encoding='utf-8')

    jobs = [(case['label'], tuple(case['steps']),
             [tuple(r['history']) for r in case['histories'] if r['status'] == 'FIT'])
            for case in frozen['cases'] if (case['label'], tuple(case['steps'])) in caps]
    save()
    with ProcessPoolExecutor(max_workers=6) as pool:
        for pending in as_completed([pool.submit(target_job, job) for job in jobs]):
            rec = pending.result()
            result['cases'].append(rec)
            print(rec['label'], rec['steps'], [d['counts'] for d in rec['depths']], flush=True)
            save()


if __name__ == '__main__':
    main()
