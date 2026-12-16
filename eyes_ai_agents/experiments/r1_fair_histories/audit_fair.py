from collections import Counter
import json
from resume import (HERE, TABLES, boundary_prefix, digest, one_stage, setup, unresolved,
                    target_inputs, verify_witness)


def key(rec):
    return rec['label'], tuple(rec['steps']), tuple(rec['history'])


def main():
    setup()
    hashes = {}
    eligible, controls = unresolved(hashes)
    fair_blob = (HERE/'fair.json').read_bytes()
    native_blob = (HERE/'native.json').read_bytes()
    long_blob = (HERE/'long.json').read_bytes()
    fair, native = json.loads(fair_blob), json.loads(native_blob)
    long = json.loads(long_blob)
    assert fair['input_hashes'] == (hashes | {'data/corpus.json': target_inputs()[0]})
    assert native['fair_sha256'] == digest(fair_blob)
    assert long['prior_sha256'] == digest(native_blob)
    assert long['code_sha256'] == digest((HERE/'long_native.py').read_bytes())
    assert native['source_sha256'] == digest((HERE/'search.cpp').read_bytes())
    assert native['runner_sha256'] == digest((HERE/'native.py').read_bytes())
    assert fair['code_sha256'] == digest((HERE/'resume.py').read_bytes())

    fair_rows = {key(rec): rec for rec in fair['trials']}
    native_rows = {key(rec): rec for rec in native['trials']}
    long_rows = {key(rec): rec for rec in long['trials']}
    assert set(fair_rows) == {(label, steps, history)
                              for (label, steps), group in eligible.items() for history in group}
    assert len(fair_rows) == len(fair['trials'])
    assert set(native_rows) == {k for k, r in fair_rows.items() if r['status'] == 'CAP'}
    assert len(native_rows) == len(native['trials'])
    assert set(long_rows) == {k for k, r in native_rows.items() if r['status'] == 'CAP'}
    assert len(long_rows) == len(long['trials'])
    assert len(native['calibration']) == 10

    witnesses = 0
    for rec in fair['trials']+native['trials']+long['trials']:
        label, steps, history = key(rec)
        rows, catalog = TABLES[label]
        assert rec['status'] == rec['stages'][-1]['status']
        for stage in rec['stages']:
            if stage['status'] == 'FIT':
                verify_witness(rows, steps, stage['depth'], stage, catalog[history])
                witnesses += 1

    for position, control in enumerate(controls):
        real = control['fixture']
        py = fair['controls'][position]['result']
        ref, = native['calibration'][position]
        assert py['paths'] == ref['paths'] == real['paths']
        assert py['nodes'] == ref['nodes']
        true = dict(deck=real['root'], paths=real['paths'], history=control['true_history'])
        assert verify_witness(real['rows'], real['steps'], py['depth'], true,
                              [tuple(sorted(real['root'][:4]))])

    by_case = {}
    standard = {}
    for case, histories in eligible.items():
        by_case[case] = Counter()
        standard[case] = Counter()
        for history in histories:
            k = (*case, history)
            trial = native_rows.get(k, fair_rows[k])
            standard[case][trial['status']] += 1
            by_case[case][long_rows.get(k, trial)['status']] += 1
    excluded = [(label, steps) for (label, steps), counts in by_case.items()
                if len(counts) == 1 and counts['NO']]
    fair_excluded = [(label, steps) for (label, steps), histories in eligible.items()
                     if all(fair_rows[label, steps, key]['status'] == 'NO' for key in histories)]

    crosschecks = []
    for offset in ('eyes_raw0', 'eyes_raw1'):
        negative = [r for r in native['trials'] if r['label'] == offset and r['status'] == 'NO']
        if not negative:
            continue
        smallest = min(negative, key=lambda r: r['stages'][-1]['nodes'])
        rows, catalog = TABLES[offset]
        history = tuple(smallest['history'])
        old = smallest['stages'][-1]
        new = one_stage(rows, smallest['steps'], old['depth'], history, catalog[history],
                        nodes=old['nodes']+1, seconds=55)
        assert new == old
        crosschecks.append(dict(label=offset, steps=smallest['steps'], history=history,
                                depth=old['depth'], nodes=old['nodes']))

    report = dict(fair_sha256=digest(fair_blob), native_sha256=digest(native_blob),
                  long_sha256=digest(long_blob),
                  fair_counts=Counter(r['status'] for r in fair_rows.values()),
                  native_counts=Counter(r['status'] for r in native_rows.values()),
                  long_counts=Counter(r['status'] for r in long_rows.values()),
                  fair_excluded=fair_excluded, excluded=excluded,
                  pre_long_excluded=[(label, steps) for (label, steps), counts in standard.items()
                                     if len(counts) == 1 and counts['NO']],
                  cases=[dict(label=key[0], steps=key[1], counts=dict(counts))
                         for key, counts in sorted(by_case.items())],
                  intermediate_witnesses=witnesses, crosschecks=crosschecks)
    print(json.dumps(report, indent=2))
    (HERE/'audit.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
