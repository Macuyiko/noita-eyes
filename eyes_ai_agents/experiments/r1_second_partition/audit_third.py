from collections import Counter, defaultdict
import json
from pathlib import Path

from partition import HERE, TABLES, digest, native, setup, target_task
from third import serialize_third, source_third, third_choices


def parent(rec):
    return rec['label'], tuple(rec['steps']), tuple(rec['history']), rec['panel'], rec['end']


def main():
    setup()
    earlier = (HERE/'result.json').read_bytes()
    third_blob = (HERE/'third.json').read_bytes()
    original, third = json.loads(earlier), json.loads(third_blob)
    assert third['previous_sha256'] == digest(earlier)
    assert third['source_sha256'] == digest(source_third())
    assert third['runner_sha256'] == digest((HERE/'third.py').read_bytes())
    assert len(third['controls']) == 2
    for result in third['controls']:
        assert result[0]['status'] == 'FIT'

    groups = defaultdict(list)
    for r in third['trials']:
        groups[parent(r)].append(r)
    previous_caps = [r for r in original['trials'] if r['status']=='CAP']
    assert set(groups) == {parent(r) for r in previous_caps}
    jobs, reports = [], []
    audits = 0
    for caps in previous_caps:
        rows, steps, history, quartets, depths = target_task(caps,[8])
        depths.append(max(map(len,rows))+1)
        core = rows, steps, history, quartets, depths
        panel, second = caps['panel'],caps['end']
        endpoints = third_choices(rows,steps,history,panel,second)
        group = groups[parent(caps)]
        assert [r['third'] for r in group] == endpoints
        for r in group:
            assert r['stages'][0]['depth'] == 8
            assert r['status'] == r['stages'][-1]['status']
            assert all(s['status']=='FIT' for s in r['stages'][:-1])
            assert len(r['stages'])==2 or r['status'] != 'FIT'
            for rec in r['stages']:
                if rec['status']=='FIT':
                    p = rec['paths'][panel]
                    assert p[1] == second
                    assert (p[2] if len(p)>2 else len(rows[panel])) == r['third']
                    native.verify_witness(rows,steps,rec['depth'],rec,quartets)
                    audits += 1
            jobs.append((core,panel,second,r['third']))
        reports.append(dict(label=caps['label'], counts=Counter(r['status'] for r in group),
                            remaining=[r['third'] for r in group if r['status']!='NO'],
                            panel=panel, second=second))
    assert third['input_sha256'] == digest(serialize_third(jobs))
    cohort = []
    for r in reports:
        offset = int(r['label'][-1])
        assert r['second']+offset == 3 and [t+offset for t in r['remaining']] == [5]
        rows, _ = TABLES[r['label']]
        peers = [i for i, row in enumerate(rows) if row[1-offset:6-offset] ==
                 rows[r['panel']][1-offset:6-offset]]
        assert peers == [3,4,5,6,7,8]
        cohort.append(dict(label=r['label'], raw_boundaries=[1,3,5], panels=peers))
    output = dict(third_sha256=digest(third_blob), second_sha256=digest(earlier),
                  coverage=reports, partial_replays=audits,
                  conditional_shared_prefix=cohort,
                  excluded=sum(not r['remaining'] for r in reports))
    (HERE/'audit_third.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(output,indent=2))


if __name__ == '__main__':
    main()
