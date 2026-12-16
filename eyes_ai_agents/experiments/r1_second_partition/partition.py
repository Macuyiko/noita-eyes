import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

HERE = Path(__file__).resolve().parent
CAPACITY = HERE.parent/'r1_slot_capacity'
sys.path.insert(0, str(CAPACITY))
from run_capacity import PREVIOUS, TABLES, digest, generated_source, native, setup, target_task, unresolved
from project import Projection, boundary_prefix

NODES, SECONDS, WORKERS = 60_000_000, 105, 12


def replace_once(source, before, after):
    assert source.count(before) == 1, before
    return source.replace(before, after)


def source_bytes():
    base = (PREVIOUS/'search.cpp').read_bytes()
    source = generated_source(base).decode()
    source = replace_once(source, '        auto seen = phases[shift];',
        '        auto seen = phases[shift];\n'
        '        int skipped = (domains[row[begin-1]] & ordinary_slots) ? skip[cursor.panel][begin] : 0;')
    source = replace_once(source, '            if (phase >= skip[cursor.panel][begin]',
                          '            if (phase >= skipped')
    previous = json.loads((CAPACITY/'tight.json').read_bytes())
    assert previous['generated_sha256'] == digest(source.encode())
    source = replace_once(source, '    int id;', '    int id, panel, endpoint;')
    source = replace_once(source, '        std::vector<Move> moves;',
        '        bool forced = cursor.panel == job.panel && begin == job.history[cursor.panel] + 1;\n'
        '        std::vector<Move> moves;')
    source = replace_once(source, '            if (allowed[label] & alias[phase % 4]) {',
                           '            if ((!forced || t == job.endpoint) && (allowed[label] & alias[phase % 4])) {')
    source = replace_once(source, '            if (!phase && (allowed[label] & alias[1])',
                           '            if ((!forced || t == job.endpoint) && !phase && (allowed[label] & alias[1])')
    source = replace_once(source, '            if (!narrow(allowed, label, ordinary_slots)) return moves;',
        '            if (forced && t >= job.endpoint) return moves;\n'
        '            if (!narrow(allowed, label, ordinary_slots)) return moves;')
    source = replace_once(source, '        moves.push_back({int(row.size()), allowed, seen});',
        '        if (!forced || job.endpoint == int(row.size()))\n'
        '            moves.push_back({int(row.size()), allowed, seen});')
    return replace_once(source, 'input >> job.id >> job.steps[0]',
                        'input >> job.id >> job.panel >> job.endpoint >> job.steps[0]').encode()


def choose_panel(rows, steps, history, n=83, residues=True):
    solver = Projection(rows, steps, n=n, residues=residues)
    found = solver.first_state(history)
    if found is None:
        return None, []
    domains, fronts = found
    options = [(panel, sorted({end for end, *_ in solver.choices(panel, begin, shift, domains, {})}))
               for panel, (begin, shift) in fronts.items()]
    return min(options, key=lambda v:(len(v[1]), v[0]), default=(None, []))


def serialize(jobs):
    base = native.format_jobs([job[0] for job in jobs]).decode().splitlines()
    offset = 1
    for core, panel, end in jobs:
        ident, rest = base[offset].split(' ', 1)
        base[offset] = f'{ident} {panel} {end} {rest}'
        offset += 2+len(core[0])+len(core[3])
    assert offset == len(base)
    return ('\n'.join(base)+'\n').encode()


def run(directory, jobs):
    payload = serialize(jobs)
    (directory/'jobs').write_bytes(payload)
    native.in_docker(directory, '/w/search', ('jobs', 'out', NODES, SECONDS),
                     45+2*SECONDS*((len(jobs)+WORKERS-1)//WORKERS))
    stages = [[] for _ in jobs]
    for line in (directory/'out').read_text().splitlines():
        i, depth, status, nodes, *deck = map(int, line.split())
        (rows, steps, history, quartets, depths), panel, end = jobs[i]
        assert depth == depths[len(stages[i])]
        rec = dict(depth=depth, status=native.STATUSES[status], nodes=nodes)
        if deck:
            assert rec['status'] == 'FIT'
            paths = [list(boundary_prefix(row, deck, steps, depth)) for row in rows]
            if panel >= 0:
                actual = paths[panel][1] if len(paths[panel]) >= 2 else len(rows[panel])
                assert actual == end
            rec.update(deck=deck, paths=paths, history=history)
            native.verify_witness(rows, steps, depth, rec, quartets)
        else:
            assert rec['status'] != 'FIT'
        stages[i].append(rec)
    assert all(stages)
    return stages, digest(payload)


def tiny_partition_oracle():
    from itertools import permutations
    from random import Random
    from collections import defaultdict
    rng = Random(1224002)
    decks = list(permutations(range(6)))
    analysed = 0
    for _ in range(75):
        rows = []
        for length in (rng.randrange(4, 8), rng.randrange(5, 9)):
            row = [rng.randrange(6)]
            for _ in range(length-1):
                row.append((row[-1]+rng.randrange(1, 6)) % 6)
            rows.append(row)
        steps = tuple(rng.choice((-2, -1, 1, 2)) for _ in range(2))
        feasible = defaultdict(list)
        for deck in decks:
            paths = [boundary_prefix(row, deck, steps, 2) for row in rows]
            if all(path is not None for path in paths):
                first = tuple(path[0] if path else len(row) for row, path in zip(rows, paths))
                feasible[first].append(paths)
        for history, options in feasible.items():
            panel, end_set = choose_panel(rows, steps, history, n=6, residues=False)
            if panel is None:
                continue
            for paths in options:
                end = paths[panel][1] if len(paths[panel]) == 2 else len(rows[panel])
                assert end in end_set
                analysed += 1
    return analysed


def main():
    from run_projection import control_catalog
    setup()
    audit_raw = (CAPACITY/'audit.json').read_bytes()
    receipt = json.loads(audit_raw)
    source = source_bytes()
    oracle = tiny_partition_oracle()
    trial_metadata, jobs = [], []
    for trial in receipt['remaining']:
        rows, steps, history, quartets, depths = target_task(trial, [8])
        depths.append(max(map(len, rows))+1)
        core = rows, steps, history, quartets, depths
        panel, positions = choose_panel(rows, steps, history)
        assert panel is not None and positions
        for end in positions:
            trial_metadata.append(trial | {'panel':panel, 'end':end})
            jobs.append((core,panel,end))
    print('partition', len(jobs), 'shards; tiny traces', oracle, flush=True)

    checks, control_groups, true_paths = [], [], []
    for record in unresolved({})[1]:
        fixture = record['fixture']
        rows, steps = fixture['rows'], fixture['steps']
        first = tuple(record['true_history'])
        catalogue = control_catalog(rows)
        panel, ends = choose_panel(rows, steps, first)
        true_end = fixture['paths'][panel][1] if len(fixture['paths'][panel])>1 else len(rows[panel])
        assert true_end in ends
        full = rows, steps, first, catalogue[first], [max(map(len, rows))+1]
        checks.extend([(full, -1, -1), (full, panel, true_end)])
        true_paths.append(fixture['paths'])
        short = rows, steps, first, catalogue[first], [8]
        control_groups.append((len(checks), len(ends), 'FIT'))
        checks.extend([(short,-1,-1), *((short,panel,end) for end in ends)])

    negatives = json.loads((PREVIOUS/'native.json').read_bytes())['trials']
    for label in TABLES:
        reference = min((r for r in negatives if r['label']==label and r['status']=='NO'),
                        key=lambda r:r['stages'][-1]['nodes'])
        core = target_task(reference, [reference['stages'][-1]['depth']])
        panel, ends = choose_panel(*core[:3])
        assert panel is not None
        control_groups.append((len(checks),len(ends),'NO'))
        checks.extend([(core,-1,-1), *((core,panel,end) for end in ends)])

    native.WORKERS = WORKERS
    with TemporaryDirectory(prefix='eyes-partition-') as tmp:
        directory = Path(tmp)
        (directory/'search.cpp').write_bytes(source)
        (directory/'slot_inventory.h').write_bytes((CAPACITY/'slot_inventory.h').read_bytes())
        native.in_docker(directory,'g++',('-std=c++17','-O3','-fopenmp','-Wall',
                                         'search.cpp','-o','search'),60)
        calibration, calibration_hash = run(directory, checks)
        offset = 0
        for idx, (base, count, expected) in enumerate(control_groups):
            if idx < len(true_paths):
                assert all(r[-1]['paths']==true_paths[idx] for r in calibration[offset:offset+2])
            assert calibration[base][-1]['status'] == expected
            split = [r[-1]['status'] for r in calibration[base+1:base+1+count]]
            assert 'CAP' not in split and ('FIT' in split) == (expected=='FIT')
            offset = base+count+1
        print('calibration', len(calibration), 'branches verified', flush=True)
        results, input_hash = run(directory, jobs)

    answer = dict(prior_sha256=digest(audit_raw), source_sha256=digest(source),
                  runner_sha256=digest(Path(__file__).read_bytes()),
                  input_sha256=input_hash, calibration_sha256=calibration_hash,
                  calibration=calibration, control_groups=control_groups, tiny_traces=oracle,
                  config=dict(nodes=NODES, seconds=SECONDS, workers=WORKERS),
                  trials=[m | dict(stages=s,status=s[-1]['status'])
                          for m,s in zip(trial_metadata,results,strict=True)])
    (HERE/'result.json').write_text(json.dumps(answer,indent=2)+'\n',encoding='utf-8')
    for r in answer['trials']:
        print(r['label'],r['steps'],r['panel'],r['end'],
              [(s['depth'],s['status'],s['nodes']) for s in r['stages']],flush=True)


if __name__ == '__main__':
    main()
