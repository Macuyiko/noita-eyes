from collections import Counter, defaultdict
import json
from pathlib import Path

from partition import (CAPACITY, HERE, TABLES, choose_panel, digest, native, serialize,
                       setup, source_bytes, target_task, tiny_partition_oracle)


def key(record):
    return record['label'], tuple(record['steps']), tuple(record['history'])


def main():
    setup()
    blob = (HERE/'result.json').read_bytes()
    previous = (CAPACITY/'audit.json').read_bytes()
    result, prior = json.loads(blob), json.loads(previous)
    assert result['prior_sha256'] == digest(previous)
    assert result['runner_sha256'] == digest((HERE/'partition.py').read_bytes())
    assert result['source_sha256'] == digest(source_bytes())
    assert result['tiny_traces'] == tiny_partition_oracle()
    by_history = defaultdict(list)
    for trial in result['trials']:
        by_history[key(trial)].append(trial)
    assert set(by_history) == {key(r) for r in prior['remaining']}
    jobs = []
    witnesses = 0
    report = []
    for original in prior['remaining']:
        rows, steps, history, quartets, depths = target_task(original,[8])
        depths.append(max(map(len, rows))+1)
        core = rows, steps, history, quartets, depths
        panel, endpoints = choose_panel(rows, steps, history)
        group = by_history[key(original)]
        assert [r['end'] for r in group] == endpoints
        assert all(r['panel'] == panel for r in group)
        assert len(endpoints) == len(set(endpoints))
        for trial in group:
            stages = trial['stages']
            assert stages[0]['depth'] == 8
            assert all(s['status']=='FIT' for s in stages[:-1])
            assert len(stages) == 2 or stages[-1]['status'] != 'FIT'
            assert trial['status'] == stages[-1]['status']
            for s in stages:
                if s['status']=='FIT':
                    actual = s['paths'][panel]
                    assert trial['end'] == (actual[1] if len(actual)>1 else len(rows[panel]))
                    native.verify_witness(rows,steps,s['depth'],s,quartets)
                    witnesses += 1
            jobs.append((core,panel,trial['end']))
        counts = Counter(r['status'] for r in group)
        report.append(original | dict(panel=panel, endpoints=endpoints, counts=counts,
                     total_nodes=sum(s['nodes'] for r in group for s in r['stages'])))
    assert result['input_sha256'] == digest(serialize(jobs))
    for i, count, expected in result['control_groups']:
        stages = result['calibration']
        assert stages[i][0]['status'] == expected
        outcomes = [s[-1]['status'] for s in stages[i+1:i+1+count]]
        assert 'CAP' not in outcomes and ('FIT' in outcomes) == (expected=='FIT')
    audit = dict(result_sha256=digest(blob), coverage=report, partial_replays=witnesses,
                 excluded=sum(r['counts'].get('NO',0)==len(r['endpoints']) for r in report))
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(audit,indent=2))


if __name__ == '__main__':
    main()
