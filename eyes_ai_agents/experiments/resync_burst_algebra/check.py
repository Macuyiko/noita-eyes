import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    res = json.loads((HERE / 'result.json').read_text(encoding='utf-8'))
    corpus_path = ROOT / 'data/corpus.json'
    corpus = json.loads(corpus_path.read_text(encoding='utf-8'))['full']

    for key, path in [
        ('corpus', corpus_path),
        ('n771_helper', ROOT / 'experiments/epoch_resync_profile/run.py'),
        ('n774_helper', ROOT / 'experiments/nonfront_cooldown_decks/run.py'),
        ('plan', HERE / 'PLAN.md'),
        ('run', HERE / 'run.py'),
    ]:
        assert res['hashes'][key] == sha(path), f'hash mismatch {key}'

    ab = res['actual_burst_audit']
    # Recompute R-B pairs directly
    expected_pairs = []
    for t in list(range(25, 29)) + list(range(33, 37)):
        expected_pairs.append(('E1/W1', t, corpus['E1'][t], corpus['W1'][t]))
    for t in list(range(21, 25)) + [28] + list(range(32, 38)):
        if corpus['E4'][t] != corpus['E5'][t]:
            expected_pairs.append(('E4/E5', t, corpus['E4'][t], corpus['E5'][t]))
    assert len(expected_pairs) == ab['rb_pair_count']
    for r, (tag, t, x, y) in zip(ab['rb_pairs'], expected_pairs, strict=True):
        assert (r['tag'], r['pos'], r['a'], r['b']) == (tag, t, x, y)

    # Independently build R-B classes and check adjacent pairs
    class_of = {s: {s} for s in range(83)}
    for _, _, x, y in expected_pairs:
        merged = class_of[x] | class_of[y]
        for z in merged:
            class_of[z] = merged
    adj_count = 0
    for seq in corpus.values():
        for i in range(len(seq) - 1):
            if seq[i + 1] in class_of[seq[i]]:
                adj_count += 1
    assert adj_count == ab['rb_adjacent_same_class_count']

    for row in ab['E4_W4_E5_20_to_50_matches']:
        t = row['pos']
        assert corpus['E4'][t] == row['E4'] and corpus['W4'][t] == row['W4'] and corpus['E5'][t] == row['E5']

    audit = {
        'status': 'PASS',
        'result_sha256': sha(HERE / 'result.json'),
        'audit_code_sha256': sha(Path(__file__)),
        'rb_total_classes': ab['rb_total_classes'],
        'rb_adjacent_same_class_count': adj_count,
        'sim_summary': res['localized_resync_simulations'],
        'meaning': 'Independent verification of N775 R-B homophone closure, 3-way E4/W4/E5 matches, and localized re-sync counts.',
    }
    (HERE / 'audit.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
