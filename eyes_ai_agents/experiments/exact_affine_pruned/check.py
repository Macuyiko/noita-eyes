"""Independent input regeneration, key replay and determinant exclusion audit."""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.exact_affine.check import (
    WINDOWS, NAMES, LENGTHS, SEED, file_hash, digest, verify_key, extract,
    make_key, plant, permute, determinant_audit,
)


def main():
    result_path = ROOT / 'results/exact_affine_pruned.json'
    report = json.loads(result_path.read_text())
    assert report['windows'] == [list(w) for w in WINDOWS]
    assert report['run_status'] in ('finished; independent audit still required', 'capability gate failed')
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    raw = json.loads((ROOT / 'data/corpus.json').read_text())
    assert raw['schema'] == 'eyes-full-ciphertext-v1'
    corpus = raw['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS
    assert sum(map(len, corpus.values())) == 1036
    lengths = dict(zip(NAMES, LENGTHS))
    audit_path = ROOT / 'results/exact_affine_pruned_audit.json'
    audit = {'schema': 'eyes-exact-affine-pruned-independent-audit-v2',
             'result_sha256': file_hash(result_path), 'checker_sha256': file_hash(Path(__file__)),
             'imported_checker_sha256': file_hash(ROOT / 'experiments/exact_affine/check.py'),
             'gate_passed': report['gate_passed'], 'dense_replayed': 0, 'sparse_replayed': 0,
             'known_planted_unknown': 0, 'dataset_audits': {}}

    def save():
        audit_path.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')

    for fitted in report['dense_predictive_recovery']:
        rng = random.Random(fitted['seed'])
        key = make_key(rng)
        assert digest(key) == fitted['planted_key_sha256']
        inverse = {v: i for i, v in enumerate(key['q'])}
        sources = [rng.sample(range(83), 83) for _ in WINDOWS]
        relations = [[(x, inverse[(key['slopes'][r] * key['q'][x] + key['intercepts'][r]) % 83])
                      for x in source] for r, source in enumerate(sources)]
        if fitted['status'] == 'COMPATIBLE':
            verify_key(fitted['key'], relations)
            assert digest(fitted['key']) == fitted['key_sha256']
            audit['dense_replayed'] += 1
        else:
            assert fitted['status'] == 'UNKNOWN'
            audit['known_planted_unknown'] += 1
    for fitted in report['sparse_overlap_recovery']:
        synthetic, key = plant(lengths, fitted['seed'])
        assert digest(synthetic) == fitted['synthetic_corpus_sha256']
        assert digest(key) == fitted['planted_key_sha256']
        verify_key(key, extract(synthetic))
        if fitted['status'] == 'COMPATIBLE':
            verify_key(fitted['key'], extract(synthetic))
            assert digest(fitted['key']) == fitted['key_sha256']
            audit['sparse_replayed'] += 1
        else:
            assert fitted['status'] == 'UNKNOWN'
            audit['known_planted_unknown'] += 1
    print('Independent recovery replay:', audit['dense_replayed'], 'dense,',
          audit['sparse_replayed'], 'sparse,', audit['known_planted_unknown'], 'known-compatible UNKNOWN', flush=True)
    if not report['gate_passed']:
        assert 'real' not in report
        audit['result'] = 'CAPABILITY_FAILURE_VERIFIED; no real-data fitting performed'
        save()
        print(audit['result'], flush=True)
        return
    assert audit['dense_replayed'] == 8 and audit['sparse_replayed'] == 16
    assert not audit['known_planted_unknown']
    datasets = [('real', corpus, report['real']),
                ('global_relabeling', permute(corpus, SEED + 300), report['global_relabeling_check'])]
    datasets += [('control_' + str(i), permute(corpus, SEED + 400 + i, True), fitted)
                 for i, fitted in enumerate(report['specificity_controls'])]
    if report['real']['status'] != 'UNKNOWN' and report['global_relabeling_check']['status'] != 'UNKNOWN':
        assert report['real']['status'] == report['global_relabeling_check']['status']
    for label, data, fitted in datasets:
        if fitted['status'] == 'COMPATIBLE':
            verify_key(fitted['key'], extract(data))
            assert digest(fitted['key']) == fitted['key_sha256']
            damaged = dict(fitted['key'], q=fitted['key']['q'][:])
            damaged['q'][0] = damaged['q'][1]
            try:
                verify_key(damaged, extract(data))
            except ValueError:
                pass
            else:
                raise AssertionError('nonbijection accepted')
            result = {'status': 'COMPATIBILITY_REPLAYED', 'key_sha256': fitted['key_sha256']}
        elif fitted['status'] == 'EXCLUDED':
            assert fitted['slope_triples_batched'] == 82 ** 3
            assert sum(fitted['rejection_counts'].values()) == 82 ** 3
            result = determinant_audit(extract(data))
        else:
            result = {'status': 'UNKNOWN_RETAINED', 'reason': fitted.get('stop_reason')}
        audit['dataset_audits'][label] = result
        save()
        print(label, result, flush=True)
    print('Audit result:', audit_path.relative_to(ROOT), 'sha256=' + file_hash(audit_path), flush=True)


if __name__ == '__main__':
    main()
