import json
from pathlib import Path
from tempfile import TemporaryDirectory

import native
from resume import HERE, TABLES, digest, setup, unresolved

NODES, SECONDS = 10_000_000, 50


def main():
    from run_projection import control_catalog
    setup()
    blob = (HERE/'native.json').read_bytes()
    prior = json.loads(blob)
    cpp = (HERE/'search.cpp').read_bytes()
    assert digest(cpp) == prior['source_sha256']
    jobs = []
    capped = [r for r in prior['trials'] if r['status'] == 'CAP']
    assert len(capped) == 11
    for rec in capped:
        rows, catalog = TABLES[rec['label']]
        history = tuple(rec['history'])
        depths = [d for d in (6, 8, max(map(len, rows))+1) if d >= rec['stages'][-1]['depth']]
        jobs.append((rows, rec['steps'], history, catalog[history], depths))

    controls = []
    for record in unresolved({})[1]:
        fixture = record['fixture']
        rows = fixture['rows']
        history = tuple(record['true_history'])
        controls.append((rows, fixture['steps'], history, control_catalog(rows)[history],
                        [max(map(len, rows))+1]))

    native.NODES, native.SECONDS = NODES, SECONDS
    with TemporaryDirectory(prefix='eyes-long-native-') as temp:
        root = Path(temp)
        (root/'search.cpp').write_bytes(cpp)
        native.in_docker(root, 'g++', ('-std=c++17', '-O3', '-fopenmp', '-Wall',
                                       'search.cpp', '-o', 'search'), 60)
        calibrate, control_hash = native.run_native(root, controls)
        assert json.loads(json.dumps(calibrate)) == prior['calibration'][:2]
        print('confirmed both full-size control schedules', flush=True)
        stages, jobs_hash = native.run_native(root, jobs)

    result = dict(prior_sha256=digest(blob), code_sha256=digest(Path(__file__).read_bytes()),
                  input_sha256=jobs_hash, control_input_sha256=control_hash,
                  node_cap=NODES, seconds=SECONDS, workers=native.WORKERS,
                  trials=[dict(label=r['label'], steps=r['steps'], history=r['history'],
                               stages=events, status=events[-1]['status'])
                          for r, events in zip(capped, stages, strict=True)])
    (HERE/'long.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    for r in result['trials']:
        print(r['label'], r['steps'], r['history'],
              [(s['depth'],s['status'],s['nodes']) for s in r['stages']], flush=True)


if __name__ == '__main__':
    main()
