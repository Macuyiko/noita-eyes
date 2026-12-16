import gzip
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
DEPTH = HERE.parent/'r1_boundary_depth'
sys.path.insert(0, str(DEPTH))
from audit_depth import replay as verify_witness
from run_depth import DepthSearch, FIRST, PRIOR, boundary_prefix, grouped, target_inputs

TABLES = {}
NODES, SECONDS, WORKERS = 70_000, 4, 10


def digest(blob):
    return sha256(blob).hexdigest()


def load(path, hashes):
    blob = path.read_bytes()
    hashes[str(path.relative_to(HERE.parent))] = digest(blob)
    return json.loads(blob)


def unresolved(hashes):
    earlier = load(PRIOR/'result.json', hashes)
    prior_full = load(PRIOR/'full_recheck.json', hashes)
    depth = load(DEPTH/'result.json', hashes)
    deeper = load(DEPTH/'deeper.json', hashes)
    whole = load(DEPTH/'full.json', hashes)
    assert whole['deeper_sha256'] == hashes['r1_boundary_depth\\deeper.json']
    assert deeper['earlier_sha256'] == hashes['r1_boundary_depth\\result.json']
    assert depth['projection_sha256'] == hashes['r1_second_rotations\\result.json']
    assert depth['full_recheck_sha256'] == hashes['r1_second_rotations\\full_recheck.json']
    case_key = lambda r: (r['label'], tuple(r['steps']))
    open_cases = {case_key(c) for c in prior_full['targets'] if c['status'] == 'UNKNOWN'}
    cases = {case_key(c): {tuple(r['history']): 2 for r in c['histories'] if r['status'] == 'FIT'}
             for c in earlier['cases'] if case_key(c) in open_cases}
    for receipt in (depth, deeper, whole):
        for trial in receipt['cases']:
            key = case_key(trial)
            for stage in trial.get('depths', [trial.get('trial')]):
                for rec in stage['outcomes']:
                    history = tuple(rec['history'])
                    assert history in cases[key]
                    if rec['status'] == 'NO':
                        del cases[key][history]
                    elif rec['status'] == 'FIT':
                        cases[key][history] = stage['depth']
                    else:
                        assert rec['status'] == 'CAP'
    remaining = {key: h for key, h in cases.items() if h}
    assert len(remaining) == 13
    return remaining, earlier['controls']


def setup():
    for label, rows, _, expected in target_inputs()[1]:
        binary = gzip.decompress((FIRST/f'{label}.i16.gz').read_bytes())
        assert digest(binary) == expected
        TABLES[label] = rows, grouped(struct.iter_unpack('<13h', binary))
    sys.setrecursionlimit(4000)


def one_stage(rows, steps, depth, history, quartets, nodes=NODES, seconds=SECONDS):
    solver = DepthSearch(rows, steps, depth, nodes=nodes, seconds=seconds)
    status, witness = solver.fit(history, quartets)
    report = dict(depth=depth, status=status, nodes=solver.nodes)
    if witness:
        deck, paths = witness
        assert [boundary_prefix(row, deck, steps, depth) for row in rows] == list(paths)
        assert tuple(sorted(deck[:4])) in quartets
        report.update(history=history, deck=deck, paths=paths)
    return report


def job(args):
    label, steps, history, floor = args
    rows, catalog = TABLES[label]
    stages = []
    for depth in (6, 8, max(map(len, rows))+1):
        if depth <= floor:
            continue
        stage = one_stage(rows, steps, depth, history, catalog[history])
        stages.append(stage)
        if stage['status'] != 'FIT':
            break
    assert stages
    return dict(label=label, steps=steps, history=history, floor=floor,
                stages=stages, status=stages[-1]['status'])


def main():
    from run_projection import control_catalog
    setup()
    hashes = {}
    eligible, controls = unresolved(hashes)
    hashes['data/corpus.json'] = target_inputs()[0]
    output = dict(input_hashes=hashes, code_sha256=digest(Path(__file__).read_bytes()),
                  config=dict(nodes=NODES, seconds=SECONDS, workers=WORKERS),
                  knobs=dict(cases=len(eligible), histories=sum(map(len, eligible.values()))),
                  controls=[], trials=[])
    for record in controls:
        fixture = record['fixture']
        rows, steps = fixture['rows'], fixture['steps']
        catalog = control_catalog(rows)
        history = tuple(record['true_history'])
        result = one_stage(rows, steps, max(map(len, rows))+1, history, catalog[history])
        assert result['status'] == 'FIT' and list(result['paths']) == [tuple(p) for p in fixture['paths']]
        output['controls'].append(dict(seed=fixture['seed'], result=result))
        print('plant', fixture['seed'], result['nodes'], flush=True)

    def save():
        (HERE/'fair.json').write_text(json.dumps(output, separators=(',', ':'))+'\n',
                                    encoding='utf-8')

    save()
    jobs = [(label, steps, history, floor)
            for (label, steps), histories in eligible.items() for history, floor in histories.items()]
    jobs.sort(key=lambda j: (len(eligible[j[:2]]), -j[3], j))
    remaining = {case: len(histories) for case, histories in eligible.items()}
    counts = {case: Counter() for case in eligible}
    with ProcessPoolExecutor(max_workers=WORKERS, initializer=setup) as pool:
        for pending in as_completed([pool.submit(job, task) for task in jobs]):
            result = pending.result()
            output['trials'].append(result)
            case = result['label'], result['steps']
            counts[case][result['status']] += 1
            remaining[case] -= 1
            if not remaining[case]:
                print(case, dict(counts[case]), flush=True)
            save()


if __name__ == '__main__':
    main()
