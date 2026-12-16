import gzip
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

from deeper import survivors
from run_depth import FIRST, PRIOR, batch, grouped, target_inputs

HERE = Path(__file__).resolve().parent


def full(rows, steps, catalog, keys):
    sys.setrecursionlimit(4000)
    return batch(rows, steps, catalog, keys, max(map(len, rows))+1)


def job(params):
    label, steps, keys = params
    _, inputs = target_inputs()
    _, rows, _, _ = next(rec for rec in inputs if rec[0] == label)
    table = gzip.decompress((FIRST/f'{label}.i16.gz').read_bytes())
    catalog = grouped(struct.iter_unpack('<13h', table))
    return dict(label=label, steps=steps, trial=full(rows, steps, catalog, keys))


def main():
    from run_projection import control_catalog
    blob = (HERE/'deeper.json').read_bytes()
    deeper = json.loads(blob)
    assert len(deeper['cases']+deeper['deferred']) == 24
    prior = json.loads((PRIOR/'result.json').read_bytes())
    print('starting full-panel calibration', flush=True)
    output = dict(deeper_sha256=sha256(blob).hexdigest(),
                  code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                  controls=[], cases=[])
    jobs = []
    for case in deeper['cases']:
        last = case['depths'][-1]
        keys = survivors(last)
        if last['depth'] == 8 and keys and len(keys) <= 2:
            jobs.append((case['label'], case['steps'], [tuple(h) for h in keys]))
    for control, projected in zip(prior['controls'], deeper['controls']):
        fixture = control['fixture']
        assert fixture['seed'] == projected['seed']
        keys = [tuple(h) for h in survivors(projected['depths'][-1])]
        trial = full(fixture['rows'], fixture['steps'], control_catalog(fixture['rows']), keys)
        output['controls'].append(dict(seed=fixture['seed'], trial=trial))
        print('plant', fixture['seed'], trial['counts'], flush=True)

    def save():
        (HERE/'full.json').write_text(json.dumps(output, separators=(',', ':'))+'\n',
                                     encoding='utf-8')

    save()
    if any(not c['trial']['counts']['FIT'] for c in output['controls']):
        return
    with ProcessPoolExecutor(max_workers=6) as pool:
        for trial in pool.map(job, jobs):
            output['cases'].append(trial)
            print(trial['label'], trial['steps'], trial['trial']['counts'], flush=True)
            save()


if __name__ == '__main__':
    main()
