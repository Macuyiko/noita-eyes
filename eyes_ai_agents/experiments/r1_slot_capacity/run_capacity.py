import json
from functools import lru_cache
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent/'r1_fair_histories'
sys.path.insert(0, str(PREVIOUS))
import native
from resume import TABLES, digest, setup, unresolved

SECONDS, NODES = 75, 12_000_000


def generated_source(base):
    source = base.decode()
    source = '#include "slot_inventory.h"\n'+source
    start = source.index('    bool types_match(')
    end = source.index('    std::vector<Move> choices(', start)
    source = source[:start] + (HERE/'filter.inc').read_text() + source[end:]
    source = source.replace('types_match(trial)', 'propagate_types(trial)')
    assert source.count('        if (!types_match(domains)) return no;') == 1
    source = source.replace('const std::vector<Cursor>& front, const Domain& domains',
                            'const std::vector<Cursor>& front, const Domain& parent')
    source = source.replace('        if (!types_match(domains)) return no;',
                            '        Domain domains = parent;\n'
                            '        if (!propagate_types(domains)) return no;')
    assert 'types_match' not in source
    return source.encode()


def check_inventory(directory):
    rng = Random(1223000)
    fixtures, answers = [], []
    for i in range(640):
        capacity = tuple(rng.randrange(4) for _ in range(5))
        masks = tuple(rng.randrange(1, 32) for _ in range(rng.randrange(1, 11)))

        @lru_cache(None)
        def assignment(idx, available):
            if idx == len(masks):
                return True
            for phase, count in enumerate(available):
                if count and masks[idx] & (1 << phase):
                    rest = available[:phase]+(count-1,)+available[phase+1:]
                    if assignment(idx+1, rest):
                        return True
            return False

        fixtures.append((len(masks), *capacity, *masks))
        answers.append(int(assignment(0, capacity)))
    content = '\n'.join([str(len(fixtures)), *(' '.join(map(str, q)) for q in fixtures)])+'\n'
    (directory/'oracle_in').write_text(content, encoding='ascii')
    native.in_docker(directory, 'g++', ('-O3', '-Wall', 'oracle.cpp', '-o', 'oracle'), 30)
    native.in_docker(directory, 'sh', ('-c', './oracle < oracle_in > oracle_out'), 10)
    assert [int(x) for x in (directory/'oracle_out').read_text().split()] == answers
    return dict(fixtures=len(answers), fits=sum(answers), input_sha256=digest(content.encode()))


def target_task(rec, depths):
    rows, catalog = TABLES[rec['label']]
    history = tuple(rec['history'])
    return rows, rec['steps'], history, catalog[history], depths


def main():
    from run_projection import control_catalog
    setup()
    base = (PREVIOUS/'search.cpp').read_bytes()
    prior_receipt = json.loads((PREVIOUS/'native.json').read_bytes())
    assert digest(base) == prior_receipt['source_sha256']
    long_blob = (PREVIOUS/'long.json').read_bytes()
    previous = json.loads(long_blob)
    target = [r for r in previous['trials'] if r['status'] == 'CAP']
    assert len(target) == 5
    jobs = [target_task(r, [8, max(map(len, TABLES[r['label']][0]))+1]) for r in target]

    calibration, known_paths = [], []
    for record in unresolved({})[1]:
        fixture = record['fixture']
        rows = fixture['rows']
        history = tuple(record['true_history'])
        calibration.append((rows, fixture['steps'], history, control_catalog(rows)[history],
                            [max(map(len, rows))+1]))
        known_paths.append(fixture['paths'])
    ref = [r for r in prior_receipt['trials'] if r['status']=='NO']
    for label in TABLES:
        small = sorted((r for r in ref if r['label']==label), key=lambda r: r['stages'][-1]['nodes'])
        calibration.extend(target_task(r, [r['stages'][-1]['depth']]) for r in small[:2])

    source = generated_source(base)
    native.NODES, native.SECONDS, native.WORKERS = NODES, SECONDS, 5
    with TemporaryDirectory(prefix='eyes-r1-pool-') as tmp:
        directory = Path(tmp)
        (directory/'search.cpp').write_bytes(source)
        for name in ('slot_inventory.h','oracle.cpp'):
            (directory/name).write_bytes((HERE/name).read_bytes())
        oracle = check_inventory(directory)
        native.in_docker(directory, 'g++', ('-std=c++17','-O3','-fopenmp','-Wall',
                                           'search.cpp','-o','search'), 60)
        controls, control_hash = native.run_native(directory, calibration)
        for control, expected in zip(controls[:2], known_paths, strict=True):
            assert control[0]['status'] == 'FIT' and control[0]['paths'] == expected
        assert all(r[0]['status']=='NO' for r in controls[2:])
        print('inventory oracle', oracle, 'calibration', [r[0]['nodes'] for r in controls], flush=True)
        results, input_hash = native.run_native(directory, jobs)

    output = dict(prior_sha256=digest(long_blob), baseline_sha256=digest(base),
                  generated_sha256=digest(source), input_sha256=input_hash,
                  control_input_sha256=control_hash,
                  source_sha256={p.name:digest(p.read_bytes()) for p in
                    [Path(__file__), HERE/'slot_inventory.h', HERE/'filter.inc', HERE/'oracle.cpp']},
                  config=dict(nodes=NODES, seconds=SECONDS, workers=5), oracle=oracle, controls=controls,
                  trials=[dict(label=r['label'], steps=r['steps'], history=r['history'],
                               stages=s, status=s[-1]['status'])
                          for r,s in zip(target, results, strict=True)])
    (HERE/'result.json').write_text(json.dumps(output, indent=2)+'\n', encoding='utf-8')
    for r in output['trials']:
        print(r['label'], r['steps'], r['history'],
              [(s['depth'],s['status'],s['nodes']) for s in r['stages']], flush=True)


if __name__ == '__main__':
    main()
