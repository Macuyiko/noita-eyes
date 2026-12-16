"""Drive the compiled search on independently checkable histories."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from resume import (HERE, TABLES, PRIOR, boundary_prefix, digest, setup, unresolved,
                    verify_witness)

IMAGE = 'eyes-kissat-proof-n859:latest'
NODES, SECONDS, WORKERS = 2_000_000, 18, 8
STATUSES = ('NO', 'FIT', 'CAP')


def format_jobs(jobs):
    lines = [str(len(jobs))]
    for i, (rows, steps, history, quartets, depths) in enumerate(jobs):
        lines.append(' '.join(map(str, (i, *steps, len(depths), len(rows), len(quartets)))))
        lines.append(' '.join(map(str, depths)))
        lines.extend(' '.join(map(str, (len(row), end, *row))) for row, end in zip(rows, history))
        lines.extend(' '.join(map(str, quartet)) for quartet in quartets)
    return ('\n'.join(lines)+'\n').encode()


def run_native(directory, jobs):
    serialized = format_jobs(jobs)
    (directory/'jobs').write_bytes(serialized)
    in_docker(directory, '/w/search', ('jobs', 'out', NODES, SECONDS),
              timeout=65+SECONDS*3*((len(jobs)+WORKERS-1)//WORKERS))
    result = [[] for _ in jobs]
    for line in (directory/'out').read_text().splitlines():
        index, depth, status, nodes, *deck = map(int, line.split())
        rec = dict(depth=depth, status=STATUSES[status], nodes=nodes)
        rows, steps, history, quartets, depths = jobs[index]
        assert depth == depths[len(result[index])]
        if rec['status'] == 'FIT':
            paths = [list(boundary_prefix(row, deck, steps, depth)) for row in rows]
            rec.update(deck=deck, paths=paths, history=history)
            verify_witness(rows, steps, depth, rec, quartets)
        else:
            assert not deck
        result[index].append(rec)
    assert all(records for records in result)
    for (_rows, _steps, _history, _quartets, depths), records in zip(jobs, result):
        assert all(s['status'] == 'FIT' for s in records[:-1])
        assert len(records) == len(depths) or records[-1]['status'] != 'FIT'
    return result, digest(serialized)


def in_docker(directory, program, argv, timeout):
    return subprocess.run(['docker', 'run', '--rm', f'--cpus={WORKERS}',
                           '-e', f'OMP_NUM_THREADS={WORKERS}',
                           '--mount', f'type=bind,source={directory},target=/w',
                           '-w', '/w', '--entrypoint', program, IMAGE, *map(str, argv)],
                          check=True, timeout=timeout)


def main():
    from run_projection import control_catalog
    setup()
    fair_bytes = (HERE/'fair.json').read_bytes()
    fair = json.loads(fair_bytes)
    _, controls = unresolved({})
    assert len(fair['trials']) == fair['knobs']['histories']
    expect = []
    calibration = []
    for fixture_record, prior in zip(controls, fair['controls']):
        fixture = fixture_record['fixture']
        rows, steps = fixture['rows'], fixture['steps']
        history = tuple(fixture_record['true_history'])
        catalog = control_catalog(rows)
        reference = prior['result']
        assert fixture['seed'] == prior['seed']
        calibration.append((rows, steps, history, catalog[history], [reference['depth']]))
        expect.append(reference)

    sample = {status: [] for status in ('NO', 'FIT')}
    for rec in sorted(fair['trials'], key=lambda r: (r['label'], r['steps'], r['history'])):
        for stage in rec['stages']:
            if stage['status'] in sample and 50 <= stage['nodes'] <= 12_000:
                sample[stage['status']].append((rec, stage))
    for group in sample.values():
        assert len(group) >= 4
        for rec, ref in group[:4]:
            rows, catalog = TABLES[rec['label']]
            history = tuple(rec['history'])
            calibration.append((rows, rec['steps'], history, catalog[history], [ref['depth']]))
            expect.append(ref)

    cpp = (HERE/'search.cpp').read_bytes()
    with TemporaryDirectory(prefix='eyes-fair-native-') as tmp:
        directory = Path(tmp)
        (directory/'search.cpp').write_bytes(cpp)
        in_docker(directory, 'g++', ('-std=c++17', '-O3', '-fopenmp', '-Wall',
                                     'search.cpp', '-o', 'search'), 60)
        calibration_results, controls_hash = run_native(directory, calibration)
        for native, reference in zip(calibration_results, expect, strict=True):
            stage, = native
            assert (stage['status'], stage['nodes']) == (reference['status'], reference['nodes']), (stage, reference)
            if stage['status'] == 'FIT':
                assert stage['paths'] == reference['paths']
        print('calibration', len(expect), 'exact parity with Python', flush=True)

        capped = sorted((r for r in fair['trials'] if r['status'] == 'CAP'),
                        key=lambda r: (r['label'], r['steps'], r['history']))
        jobs = []
        for rec in capped:
            rows, catalog = TABLES[rec['label']]
            history = tuple(rec['history'])
            smallest = rec['stages'][-1]['depth']
            depths = [d for d in (6, 8, max(map(len, rows))+1) if d >= smallest]
            jobs.append((rows, rec['steps'], history, catalog[history], depths))
        target, target_hash = run_native(directory, jobs)

    result = dict(fair_sha256=digest(fair_bytes), source_sha256=digest(cpp),
                  runner_sha256=digest(Path(__file__).read_bytes()), image=IMAGE,
                  config=dict(nodes=NODES, seconds=SECONDS, workers=WORKERS),
                  calibration_input_sha256=controls_hash, target_input_sha256=target_hash,
                  calibration=calibration_results,
                  trials=[dict(label=r['label'], steps=r['steps'], history=r['history'],
                               stages=stages, status=stages[-1]['status'])
                          for r, stages in zip(capped, target, strict=True)])
    (HERE/'native.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    counts = {status: sum(r['status'] == status for r in result['trials']) for status in STATUSES}
    print('native', counts, flush=True)


if __name__ == '__main__':
    main()
