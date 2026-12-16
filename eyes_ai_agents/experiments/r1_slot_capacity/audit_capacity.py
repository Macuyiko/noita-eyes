import json
from pathlib import Path

from run_capacity import HERE, PREVIOUS, TABLES, digest, generated_source, native, setup, target_task, unresolved
from tight_start import checked_fallbacks


def key(rec):
    return rec['label'], tuple(rec['steps']), tuple(rec['history'])


def main():
    setup()
    result_blob = (HERE/'result.json').read_bytes()
    tight_blob = (HERE/'tight.json').read_bytes()
    prior_blob = (PREVIOUS/'long.json').read_bytes()
    result, tight, prior = map(json.loads, (result_blob, tight_blob, prior_blob))
    assert result['prior_sha256'] == digest(prior_blob)
    assert tight['capacity_sha256'] == digest(result_blob)
    assert tight['runner_sha256'] == digest((HERE/'tight_start.py').read_bytes())
    base = (PREVIOUS/'search.cpp').read_bytes()
    assert result['baseline_sha256'] == digest(base)
    assert result['generated_sha256'] == digest(generated_source(base))
    for filename, expected in result['source_sha256'].items():
        assert digest((HERE/filename).read_bytes()) == expected
    assert tight['physical_ordinary_checks'] == checked_fallbacks()
    old_caps = [r for r in prior['trials'] if r['status']=='CAP']
    first_caps = [r for r in result['trials'] if r['status']=='CAP']
    assert list(map(key, result['trials'])) == list(map(key, old_caps))
    assert list(map(key, tight['trials'])) == list(map(key, first_caps))
    for receipt, records, hash_name in ((result, old_caps, 'input_sha256'),
                                       (tight, first_caps, 'target_input_sha256')):
        jobs = [target_task(r, [8, max(map(len, TABLES[r['label']][0]))+1]) for r in records]
        assert receipt[hash_name] == digest(native.format_jobs(jobs))
        for trial in receipt['trials']:
            assert trial['status'] == trial['stages'][-1]['status']
            assert all(s['status'] == 'FIT' for s in trial['stages'][:-1])
            assert all(0 < s['nodes'] <= receipt['config']['nodes'] for s in trial['stages'])

    for record, loose, strict in zip(unresolved({})[1], result['controls'][:2],
                                     tight['controls'], strict=True):
        fixture = record['fixture']
        assert loose[0]['paths'] == strict[0]['paths'] == fixture['paths']
        size = max(map(len, fixture['rows']))+1
        known = dict(history=record['true_history'], paths=fixture['paths'], deck=fixture['root'])
        assert native.verify_witness(fixture['rows'], fixture['steps'], size, known,
                                     [tuple(sorted(fixture['root'][:4]))])
    final = {key(r): r['status'] for r in result['trials']}
    final.update({key(r): r['status'] for r in tight['trials']})
    remaining = []
    for (label, steps, positions), status in final.items():
        if status == 'CAP':
            remaining.append(dict(label=label, steps=steps, history=positions))
    excluded = sorted(set((label, steps) for label, steps, _ in final) -
                      set((r['label'], r['steps']) for r in remaining))
    audit = dict(capacity_sha256=digest(result_blob), tight_sha256=digest(tight_blob),
                 capacity_no=[dict(label=r['label'], steps=r['steps'], history=r['history'],
                                   nodes=r['stages'][-1]['nodes']) for r in result['trials'] if r['status']=='NO'],
                 tight_no=[dict(label=r['label'], steps=r['steps'], history=r['history'],
                                nodes=r['stages'][-1]['nodes']) for r in tight['trials'] if r['status']=='NO'],
                 excluded=excluded, remaining=remaining,
                 known_keys_sha256=[digest(bytes(c['fixture']['root'])) for c in unresolved({})[1]])
    (HERE/'audit.json').write_text(json.dumps(audit, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
