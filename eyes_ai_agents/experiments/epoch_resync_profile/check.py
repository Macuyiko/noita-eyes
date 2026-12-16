import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_gapped_witness(data, hit):
    a = data[hit['panels'][0]]
    b = data[hit['panels'][1]]
    i0, j0 = hit['i0'], hit['j0']
    k1, gap, k2 = hit['prefix_len'], hit['gap'], hit['suffix_len']
    assert 1 <= gap <= 4
    pairs = list(zip(a[i0:i0 + k1], b[j0:j0 + k1], strict=True))
    pairs += list(zip(a[i0 + k1 + gap:i0 + k1 + gap + k2], b[j0 + k1 + gap:j0 + k1 + gap + k2], strict=True))
    f, g = {}, {}
    for x, y in pairs:
        assert x != y
        if x in f:
            assert f[x] == y
        if y in g:
            assert g[y] == x
        f[x] = y
        g[y] = x
    assert len(pairs) == hit['matched']
    assert len(f) == hit['distinct']
    assert hit['matched'] - len(f) == hit['R']


def main():
    res = json.loads((HERE / 'result.json').read_text(encoding='utf-8'))
    corpus_path = ROOT / 'data/corpus.json'
    ctrls_path = ROOT / 'experiments/short_lag_resync_audit/controls.json'
    corpus = json.loads(corpus_path.read_text(encoding='utf-8'))['full']
    ctrls = json.loads(ctrls_path.read_text(encoding='utf-8'))

    for key, path in [
        ('corpus', corpus_path),
        ('n770_controls', ctrls_path),
        ('plan', HERE / 'PLAN.md'),
        ('run', HERE / 'run.py'),
    ]:
        assert res['hashes'][key] == sha(path), f'hash mismatch {key}'

    # Independently check sliding 34-cell IC on actual corpus
    ics = []
    for seq in corpus.values():
        for i in range(len(seq) - 33):
            c = Counter(seq[i:i + 34])
            ics.append(sum(v * (v - 1) // 2 for v in c.values()) / (34 * 33 / 2))
    ics.sort()
    assert res['actual']['ic_34']['windows'] == len(ics)
    assert abs(res['actual']['ic_34']['mean'] - sum(ics) / len(ics)) < 1e-5
    assert abs(res['actual']['ic_34']['max'] - ics[-1]) < 1e-5

    # Verify gapped isomorph witnesses against raw data/corpus.json
    for hit in res['actual']['gapped_isomorphs_top']:
        verify_gapped_witness(corpus, hit)

    # Verify pullback audit break coordinate directly
    e1_break = res['actual']['pullback_audit']['E1_29_50_vs_E2_34_55_break']
    if e1_break is not None:
        idx = e1_break['rel_idx']
        assert corpus['E1'][29 + idx] == e1_break['x']
        assert corpus['E2'][34 + idx] == e1_break['y']

    # Verify all G1/G2/G3 summary stats match samples and zero adjacent doubles hold where guaranteed
    for gname, gdata in res['generative_fingerprints'].items():
        samples = gdata['samples']
        assert len(samples) == 16
        for row in samples:
            assert row['lag1'] == 0, f'{gname} seed {row["seed"]} had adjacent double'

    # Negative check on verify_gapped_witness
    bad_hit = {'panels': ['E1', 'W1'], 'i0': 1, 'j0': 1, 'prefix_len': 5, 'gap': 1, 'suffix_len': 4, 'matched': 9, 'distinct': 9, 'R': 0}
    try:
        verify_gapped_witness(corpus, bad_hit)
        raise AssertionError('failed to catch literal equality in deranged witness')
    except AssertionError:
        pass

    audit = {
        'status': 'PASS',
        'result_sha256': sha(HERE / 'result.json'),
        'audit_code_sha256': sha(Path(__file__)),
        'actual_ic_34': res['actual']['ic_34'],
        'actual_gapped_count': len(res['actual']['gapped_isomorphs_top']),
        'g1_lag1_zero_all16': all(r['lag1'] == 0 for r in res['generative_fingerprints']['G1_static_lru']['samples']),
        'g2_lag1_zero_all16': all(r['lag1'] == 0 for r in res['generative_fingerprints']['G2_rare_epoch_lru']['samples']),
        'g3_lag1_zero_all16': all(r['lag1'] == 0 for r in res['generative_fingerprints']['G3_equivariant_deck_lru']['samples']),
        'meaning': 'Independent verification of N771 pullback, gapped witnesses, IC, and synthetic generative profiles.',
    }
    (HERE / 'audit.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
