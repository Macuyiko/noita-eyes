import gzip
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from random import Random
import struct

from run_depth import FIRST, PRIOR, batch, grouped, target_inputs
from depth import DepthSearch, boundary_prefix

HERE = Path(__file__).resolve().parent


def tiny_controls():
    rng = Random(1221008)
    decks = list(permutations(range(6)))
    comparisons = fits = 0
    for _ in range(60):
        rows = []
        for size in (rng.randrange(10, 18), rng.randrange(8, 16)):
            row = [rng.randrange(6)]
            for _ in range(size-1):
                row.append((row[-1]+rng.randrange(1, 6)) % 6)
            rows.append(row)
        steps = tuple(rng.choice((-2, -1, 1, 2)) for _ in range(2))
        records = defaultdict(set)
        for deck in decks:
            paths = [boundary_prefix(r, deck, steps, 1) for r in rows]
            if all(p is not None for p in paths):
                key = tuple(p[0] if p else len(r) for p, r in zip(paths, rows))
                records[key].add(deck)
        for limit in (6, 8):
            engine = DepthSearch(rows, steps, limit, n=6, residues=False)
            for history, compatible in records.items():
                first_quartets = {tuple(sorted(d[:4])) for d in compatible}
                exact = any(all(boundary_prefix(r, d, steps, limit) is not None for r in rows)
                            for d in compatible)
                status, _ = engine.fit(history, sorted(first_quartets))
                assert status == ('FIT' if exact else 'NO')
                comparisons += 1
                fits += int(exact)
    return dict(fixtures=60, comparisons=comparisons, fits=fits)


def survivors(results):
    if results['counts']['CAP'] or results['counts']['UNRUN']:
        return None
    return [r['history'] for r in results['outcomes'] if r['status'] == 'FIT']


def extend(rows, steps, catalog, keys):
    stage = batch(rows, steps, catalog, keys, 6)
    stages = [stage]
    remaining = survivors(stage)
    if remaining:
        stages.append(batch(rows, steps, catalog, remaining, 8))
    return stages


def job(parameters):
    label, steps, keys = parameters
    _, inputs = target_inputs()
    _, rows, _, _ = next(rec for rec in inputs if rec[0] == label)
    table = gzip.decompress((FIRST/f'{label}.i16.gz').read_bytes())
    catalog = grouped(struct.iter_unpack('<13h', table))
    return dict(label=label, steps=steps, depths=extend(rows, steps, catalog, keys))


def main():
    from run_projection import control_catalog
    raw = (HERE/'result.json').read_bytes()
    earlier = json.loads(raw)
    frozen = json.loads((PRIOR/'result.json').read_bytes())
    assert len(earlier['cases']) == 24
    result = dict(earlier_sha256=sha256(raw).hexdigest(),
                  source_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                  tiny=tiny_controls(), controls=[], cases=[], deferred=[])
    for fixture_record, previous in zip(frozen['controls'], earlier['controls']):
        fixture = fixture_record['fixture']
        assert fixture['seed'] == previous['seed']
        history = tuple(previous['history'])
        keys = [tuple(h) for h in survivors(previous['depths'][-1])]
        stages = extend(fixture['rows'], fixture['steps'], control_catalog(fixture['rows']), keys)
        assert len(stages) == 2 and history in survivors(stages[-1])
        result['controls'].append(dict(seed=fixture['seed'], depths=stages))
        print('plant', fixture['seed'], [s['counts'] for s in stages], flush=True)

    jobs = []
    for case in earlier['cases']:
        last = case['depths'][-1]
        keys = survivors(last)
        if last['depth'] == 4 and keys:
            jobs.append((case['label'], case['steps'], [tuple(h) for h in keys]))
        else:
            result['deferred'].append(dict(label=case['label'], steps=case['steps'],
                                           depth=last['depth'], counts=last['counts']))

    def save():
        (HERE/'deeper.json').write_text(json.dumps(result, separators=(',', ':'))+'\n',
                                       encoding='utf-8')

    save()
    with ProcessPoolExecutor(max_workers=6) as pool:
        for pending in as_completed([pool.submit(job, parameters) for parameters in jobs]):
            rec = pending.result()
            result['cases'].append(rec)
            print(rec['label'], rec['steps'], [d['counts'] for d in rec['depths']], flush=True)
            save()


if __name__ == '__main__':
    main()
